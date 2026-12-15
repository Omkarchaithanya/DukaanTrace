"""Append-only Bahi ledger, SHA-256 chain sealer, Merkle root, and tamper verifier."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone

from backend.app.models.schemas import BahiEntryOut, ChainVerifyResponse
from backend.app.money import format_inr, validate_currency, validate_paise

GENESIS_HASH = "0" * 64


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_hex(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def canonical_payload_digest(
    *,
    merchant_id: str,
    entry_type: str,
    amount_paise: int,
    currency: str,
    supplier_name: str,
    item_summary: str,
    invoice_date: str,
    prior_entry_hash: str | None,
) -> str:
    payload = {
        "merchant_id": merchant_id,
        "entry_type": entry_type,
        "amount_paise": amount_paise,
        "currency": currency,
        "supplier_name": supplier_name,
        "item_summary": item_summary,
        "invoice_date": invoice_date,
        "prior_entry_hash": prior_entry_hash or "",
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256_hex(encoded)


def compute_entry_hash(
    *,
    prev_hash: str,
    payload_digest: str,
    evidence_digest: str,
    settlement_utr: str | None,
    consent_timestamp: str,
) -> str:
    material = "|".join(
        [
            prev_hash,
            payload_digest,
            evidence_digest,
            settlement_utr or "",
            consent_timestamp,
        ]
    )
    return sha256_hex(material)


def compute_merkle_root(hashes: list[str]) -> str:
    """Compute binary SHA-256 Merkle root from ordered entry hashes."""
    if not hashes:
        return GENESIS_HASH
    layer = list(hashes)
    while len(layer) > 1:
        next_layer: list[str] = []
        for i in range(0, len(layer), 2):
            left = layer[i]
            right = layer[i + 1] if i + 1 < len(layer) else left
            next_layer.append(sha256_hex(left + right))
        layer = next_layer
    return layer[0]


def compute_approval_token(
    *,
    merchant_id: str,
    policy_version: str,
    merkle_root: str,
    total_declared_stock_paise: int,
) -> str:
    """Hash-bound human confirmation token (Invariant I7)."""
    validate_paise(total_declared_stock_paise, allow_zero=True)
    material = f"{merchant_id}|{policy_version}|{merkle_root}|{total_declared_stock_paise}"
    return sha256_hex(material)


def record_audit(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    actor_type: str,
    action: str,
    entity_ref: str,
    outcome: str,
    metadata: dict | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO audit_events (
            audit_id, merchant_id, actor_type, action, entity_ref, outcome,
            correlation_id, metadata_json, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            f"aud_{uuid.uuid4().hex[:12]}",
            merchant_id,
            actor_type,
            action,
            entity_ref,
            outcome,
            uuid.uuid4().hex[:16],
            json.dumps(metadata or {}, sort_keys=True),
            utc_now_iso(),
        ),
    )


def require_merchant_consent(conn: sqlite3.Connection, merchant_id: str) -> sqlite3.Row:
    """Gate evidence intake and ledger writes on purpose-specific DPDP consent.

    ``consent_records`` is authoritative for the ``intake`` purpose; the derived
    ``merchants.consent_status`` column is also checked so an aggregate revocation
    (including one written by older tooling) always blocks writes.
    """
    row = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if row is None:
        raise KeyError(f"Unknown merchant '{merchant_id}'")
    # Local import keeps ``consent`` (which imports ``utc_now_iso``) cycle-free.
    from backend.app.consent import is_granted

    if row["consent_status"] != "granted" or not is_granted(conn, merchant_id, "intake"):
        raise PermissionError(
            "DPDP consent for intake is not granted. Explicit purpose-specific opt-in "
            "is required before evidence ingestion or ledger writes."
        )
    return row


def append_bahi_entry(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    entry_type: str,
    amount_paise: int,
    currency: str,
    supplier_name: str,
    item_summary: str,
    invoice_date: str,
    evidence_id: str | None = None,
    evidence_digest: str | None = None,
    prior_entry_hash: str | None = None,
    settlement_utr: str | None = None,
    confirmed_by: str = "merchant_tap",
    commit: bool = True,
) -> BahiEntryOut:
    owns_transaction = not conn.in_transaction
    if owns_transaction:
        conn.execute("BEGIN IMMEDIATE")
    try:
        merchant = require_merchant_consent(conn, merchant_id)
        validate_paise(amount_paise, allow_zero=False)
        currency = validate_currency(currency)

        if entry_type in ("REVERSAL", "CORRECTION"):
            if not prior_entry_hash:
                raise ValueError(f"{entry_type} requires prior_entry_hash referencing the entry being corrected")
            prior = conn.execute(
                "SELECT entry_type, amount_paise FROM bahi_entries WHERE merchant_id = ? AND entry_hash = ?",
                (merchant_id, prior_entry_hash),
            ).fetchone()
            if prior is None:
                raise ValueError("prior_entry_hash does not match any confirmed entry for this merchant")

            if entry_type == "REVERSAL":
                if prior["entry_type"] not in ("ADD_STOCK", "ADD_ASSET", "CORRECTION"):
                    raise ValueError("A return must reference a positive inventory entry")
                # Remaining value follows the same projection as inventory totals, so a
                # CORRECTION that replaced an entry's value also caps how much of that
                # entry can still be returned (never returning more than is on the books).
                remaining = project_inventory(conn, merchant_id)[1].get(prior_entry_hash, 0)
                if amount_paise > remaining:
                    raise ValueError(f"Return exceeds remaining value of {remaining} paise")

        rows = conn.execute(
            "SELECT seq_no, entry_hash FROM bahi_entries WHERE merchant_id = ? ORDER BY seq_no ASC",
            (merchant_id,),
        ).fetchall()
        seq_no = (rows[-1]["seq_no"] + 1) if rows else 1
        prev_hash = rows[-1]["entry_hash"] if rows else GENESIS_HASH
        existing_hashes = [r["entry_hash"] for r in rows]

        ev_digest = evidence_digest or sha256_hex(f"manual:{merchant_id}:{seq_no}:{supplier_name}")
        consent_ts = merchant["consent_updated_at"]
        payload_digest = canonical_payload_digest(
            merchant_id=merchant_id,
            entry_type=entry_type,
            amount_paise=amount_paise,
            currency=currency,
            supplier_name=supplier_name.strip(),
            item_summary=item_summary.strip(),
            invoice_date=invoice_date.strip(),
            prior_entry_hash=prior_entry_hash,
        )
        entry_hash = compute_entry_hash(
            prev_hash=prev_hash,
            payload_digest=payload_digest,
            evidence_digest=ev_digest,
            settlement_utr=settlement_utr,
            consent_timestamp=consent_ts,
        )
        merkle_root = compute_merkle_root(existing_hashes + [entry_hash])
        entry_id = f"bahi_{uuid.uuid4().hex[:12]}"
        created_at = utc_now_iso()

        conn.execute(
            """
            INSERT INTO bahi_entries (
                entry_id, seq_no, merchant_id, entry_type, amount_paise, currency,
                supplier_name, item_summary, invoice_date, evidence_id, evidence_digest,
                prior_entry_hash, settlement_utr, consent_timestamp, payload_digest,
                prev_hash, entry_hash, merkle_root, confirmed_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry_id,
                seq_no,
                merchant_id,
                entry_type,
                amount_paise,
                currency,
                supplier_name.strip(),
                item_summary.strip(),
                invoice_date.strip(),
                evidence_id,
                ev_digest,
                prior_entry_hash,
                settlement_utr,
                consent_ts,
                payload_digest,
                prev_hash,
                entry_hash,
                merkle_root,
                confirmed_by,
                created_at,
            ),
        )
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type=confirmed_by,
            action="APPEND_BAHI_ENTRY",
            entity_ref=entry_id,
            outcome="committed",
            metadata={"entry_type": entry_type, "amount_paise": amount_paise, "seq_no": seq_no},
        )
        if commit:
            conn.commit()
        return _row_to_entry_out(
            conn.execute("SELECT * FROM bahi_entries WHERE entry_id = ?", (entry_id,)).fetchone()
        )
    except Exception:
        if owns_transaction:
            conn.rollback()
        raise


def _row_to_entry_out(row: sqlite3.Row) -> BahiEntryOut:
    return BahiEntryOut(
        entry_id=row["entry_id"],
        seq_no=row["seq_no"],
        merchant_id=row["merchant_id"],
        entry_type=row["entry_type"],
        amount_paise=row["amount_paise"],
        amount_formatted=format_inr(row["amount_paise"]),
        currency=row["currency"],
        supplier_name=row["supplier_name"],
        item_summary=row["item_summary"],
        invoice_date=row["invoice_date"],
        evidence_id=row["evidence_id"],
        evidence_digest=row["evidence_digest"],
        prior_entry_hash=row["prior_entry_hash"],
        settlement_utr=row["settlement_utr"],
        consent_timestamp=row["consent_timestamp"],
        payload_digest=row["payload_digest"],
        prev_hash=row["prev_hash"],
        entry_hash=row["entry_hash"],
        merkle_root=row["merkle_root"],
        confirmed_by=row["confirmed_by"],
        created_at=row["created_at"],
    )


def list_bahi_entries(conn: sqlite3.Connection, merchant_id: str) -> list[BahiEntryOut]:
    rows = conn.execute(
        "SELECT * FROM bahi_entries WHERE merchant_id = ? ORDER BY seq_no ASC",
        (merchant_id,),
    ).fetchall()
    return [_row_to_entry_out(r) for r in rows]


def project_inventory(conn: sqlite3.Connection, merchant_id: str) -> tuple[dict[str, int], dict[str, int]]:
    """Project confirmed balances by purchase class plus each entry's remaining value.

    A REVERSAL subtracts from the referenced entry's class and consumes that entry's
    remaining value. A CORRECTION *replaces* the remaining declared value of the entry
    it references, so correcting a ₹1,000 entry to ₹600 nets ₹600 — never ₹1,600.
    Confirmed rows are never rewritten (Invariant I2); only this projection changes.
    """
    totals = {"stock": 0, "equipment": 0}
    remaining: dict[str, int] = {}
    classes: dict[str, str] = {}
    signs: dict[str, int] = {}
    rows = conn.execute(
        """SELECT entry_type, entry_hash, prior_entry_hash, amount_paise
           FROM bahi_entries WHERE merchant_id = ? ORDER BY seq_no""",
        (merchant_id,),
    )
    for row in rows:
        kind = row["entry_type"]
        amount = int(row["amount_paise"])
        prior = row["prior_entry_hash"]
        if kind == "ADD_STOCK":
            item_class = "stock"
            totals[item_class] += amount
            remaining[row["entry_hash"]] = amount
            signs[row["entry_hash"]] = 1
        elif kind == "ADD_ASSET":
            item_class = "equipment"
            totals[item_class] += amount
            remaining[row["entry_hash"]] = amount
            signs[row["entry_hash"]] = 1
        elif prior in classes:
            item_class = classes[prior]
            if kind == "REVERSAL":
                totals[item_class] -= amount
                remaining[prior] = max(0, remaining.get(prior, 0) - amount)
                # Tracked so a later CORRECTION can restate a return instead of
                # restoring the whole returned amount.
                remaining[row["entry_hash"]] = amount
                signs[row["entry_hash"]] = -1
            else:  # CORRECTION replaces the remaining value of its linked entry
                sign = signs.get(prior, 1)
                totals[item_class] += sign * (amount - remaining.get(prior, 0))
                remaining[prior] = 0
                remaining[row["entry_hash"]] = amount
                signs[row["entry_hash"]] = sign
        else:
            # Legacy v1 rows whose origin predates this projection.
            item_class = "equipment"
            totals[item_class] += -amount if kind == "REVERSAL" else amount
            remaining[row["entry_hash"]] = 0 if kind == "REVERSAL" else amount
            signs[row["entry_hash"]] = -1 if kind == "REVERSAL" else 1
        classes[row["entry_hash"]] = item_class
    return totals, remaining


def compute_inventory_totals(conn: sqlite3.Connection, merchant_id: str) -> dict[str, int]:
    """Project confirmed balances by original purchase class, including legacy v1 adjustments."""
    return project_inventory(conn, merchant_id)[0]


def compute_net_stock_paise(conn: sqlite3.Connection, merchant_id: str) -> int:
    return compute_inventory_totals(conn, merchant_id)["stock"]


def verify_chain(conn: sqlite3.Connection, merchant_id: str) -> ChainVerifyResponse:
    rows = conn.execute(
        "SELECT * FROM bahi_entries WHERE merchant_id = ? ORDER BY seq_no ASC",
        (merchant_id,),
    ).fetchall()
    if not rows:
        return ChainVerifyResponse(
            valid=True,
            total_entries=0,
            merkle_root=GENESIS_HASH,
            reason="Empty ledger at genesis.",
        )

    expected_prev = GENESIS_HASH
    hashes: list[str] = []
    missing_evidence_entries: list[str] = []
    for seq, r in enumerate(rows, start=1):
        if r["seq_no"] != seq:
            return ChainVerifyResponse(valid=False, total_entries=len(rows), merkle_root=r["merkle_root"],
                                       corrupted_entry_id=r["entry_id"], reason="Ledger sequence is discontinuous.")
        if r["evidence_id"]:
            original = conn.execute(
                """SELECT d.original_bytes FROM source_documents d JOIN evidence_assets a USING(evidence_id)
                   WHERE a.merchant_id=? AND a.evidence_id=?""", (merchant_id, r["evidence_id"])
            ).fetchone()
            if original:
                observed = sha256_hex(original[0])
                if observed != r["evidence_digest"]:
                    return ChainVerifyResponse(valid=False, total_entries=len(rows), merkle_root=r["merkle_root"],
                                               corrupted_entry_id=r["entry_id"], expected_hash=r["evidence_digest"],
                                               observed_hash=observed, reason="Original document differs from the sealed evidence digest.")
            else:
                missing_evidence_entries.append(r["entry_id"])
        if r["prev_hash"] != expected_prev:
            return ChainVerifyResponse(
                valid=False,
                total_entries=len(rows),
                merkle_root=r["merkle_root"],
                corrupted_entry_id=r["entry_id"],
                expected_hash=expected_prev, observed_hash=r["prev_hash"],
                reason=f"Chain link broken at {r['entry_id']} (seq {r['seq_no']}): prev_hash mismatch.",
            )
        recomputed_payload = canonical_payload_digest(
            merchant_id=r["merchant_id"],
            entry_type=r["entry_type"],
            amount_paise=int(r["amount_paise"]),
            currency=r["currency"],
            supplier_name=r["supplier_name"],
            item_summary=r["item_summary"],
            invoice_date=r["invoice_date"],
            prior_entry_hash=r["prior_entry_hash"],
        )
        if recomputed_payload != r["payload_digest"]:
            return ChainVerifyResponse(
                valid=False,
                total_entries=len(rows),
                merkle_root=r["merkle_root"],
                corrupted_entry_id=r["entry_id"],
                expected_hash=r["payload_digest"],
                observed_hash=recomputed_payload,
                reason=f"Payload tampered at {r['entry_id']} (seq {r['seq_no']}): recomputed payload_digest does not match stored digest.",
            )
        recomputed_entry = compute_entry_hash(
            prev_hash=r["prev_hash"],
            payload_digest=recomputed_payload,
            evidence_digest=r["evidence_digest"],
            settlement_utr=r["settlement_utr"],
            consent_timestamp=r["consent_timestamp"],
        )
        if recomputed_entry != r["entry_hash"]:
            return ChainVerifyResponse(
                valid=False,
                total_entries=len(rows),
                merkle_root=r["merkle_root"],
                corrupted_entry_id=r["entry_id"],
                expected_hash=r["entry_hash"], observed_hash=recomputed_entry,
                reason=f"Entry hash tampered at {r['entry_id']} (seq {r['seq_no']}).",
            )
        hashes.append(recomputed_entry)
        if seq < len(rows) and compute_merkle_root(hashes) != r["merkle_root"]:
            return ChainVerifyResponse(valid=False, total_entries=len(rows), merkle_root=r["merkle_root"],
                                       corrupted_entry_id=r["entry_id"], expected_hash=compute_merkle_root(hashes),
                                       observed_hash=r["merkle_root"], reason="Historical Merkle root mismatch.")
        expected_prev = recomputed_entry

    recomputed_merkle = compute_merkle_root(hashes)
    if recomputed_merkle != rows[-1]["merkle_root"]:
        return ChainVerifyResponse(
            valid=False,
            total_entries=len(rows),
            merkle_root=recomputed_merkle,
            corrupted_entry_id=rows[-1]["entry_id"],
            expected_hash=recomputed_merkle, observed_hash=rows[-1]["merkle_root"],
            reason="Merkle root mismatch at head of ledger.",
        )

    reason = (
        f"Chain hashes verified across {len(rows)} counterfoil entries; original source bytes unavailable for {len(missing_evidence_entries)} entry(s)."
        if missing_evidence_entries
        else f"All {len(rows)} counterfoil entries verified cleanly from genesis."
    )
    return ChainVerifyResponse(
        valid=True,
        total_entries=len(rows),
        merkle_root=recomputed_merkle,
        evidence_unavailable_entries=missing_evidence_entries,
        reason=reason,
    )


def reset_and_seed_demo(conn: sqlite3.Connection, merchant_id: str = "merch_lakshmi_001") -> None:
    """Populate a fresh demo workspace; an existing ledger cannot be reset in place."""
    if conn.execute("SELECT 1 FROM merchants LIMIT 1").fetchone():
        raise ValueError("Seed requires an empty demo workspace")

    now = utc_now_iso()
    conn.execute(
        """
        INSERT INTO merchants (
            merchant_id, display_name, locale, sum_insured_paise, premises_type,
            consent_status, consent_purpose, consent_version, consent_updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            merchant_id,
            "Sri Lakshmi Kirana & Dry Fruits (Demo)",
            "en-IN",
            50_000_000,  # ₹5,00,000.00 existing demo policy cover
            "insured_premises",
            "granted",
            "Pre-loss evidence vaulting & illustrative BSUS cover check (Demo)",
            "DPDP-DEMO-v1",
            now,
        ),
    )
    # Seed a second merchant to test tenant isolation (Release Blocker #3)
    conn.execute(
        """
        INSERT INTO merchants (
            merchant_id, display_name, locale, sum_insured_paise, premises_type,
            consent_status, consent_purpose, consent_version, consent_updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "merch_other_002",
            "Bengaluru Hardware Mart (Demo)",
            "en-IN",
            30_000_000,
            "insured_premises",
            "granted",
            "Pre-loss evidence vaulting (Demo)",
            "DPDP-DEMO-v1",
            now,
        ),
    )
    # Purpose-specific consent baseline: intake/export/queue granted, external
    # third-party inference deliberately withheld until the merchant opts in.
    from backend.app.consent import seed_baseline

    seed_baseline(conn, merchant_id)
    seed_baseline(conn, "merch_other_002")
    conn.commit()

    append_bahi_entry(
        conn,
        merchant_id=merchant_id,
        entry_type="ADD_STOCK",
        amount_paise=60_000_000,  # Stock-only pre-Diwali baseline
        currency="INR",
        supplier_name="Kaveri Agro Wholesale (Demo)",
        item_summary="Rice, Dal, Edible Oil & Festive Dry-Fruit Stock",
        invoice_date="2026-11-28",
        settlement_utr="UTR20261128DEMO01",
        confirmed_by="seed_demo",
    )
    append_bahi_entry(
        conn,
        merchant_id=merchant_id,
        entry_type="ADD_ASSET",
        amount_paise=25_000_000,  # ₹2,50,000
        currency="INR",
        supplier_name="Metro Commercial Appliances (Demo)",
        item_summary="Counter Visi-Cooler Fridge & POS Rack",
        invoice_date="2026-12-02",
        settlement_utr="UTR20261202DEMO02",
        confirmed_by="seed_demo",
    )
