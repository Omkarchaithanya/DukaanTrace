"""Server-side, session-bound, expiring approval permits for dossier actions.

A permit replaces the old deterministic public approval hash. It is issued only after
an explicit approval gesture against a previewed manifest, and every field that a human
reviewed is bound into an append-only ``approvals`` row:

    purpose, consent revision, exact entry selection, scenario, policy version,
    ledger Merkle root, declared stock, sum insured and the session that approved it.

Validation recomputes the manifest from the live ledger. Any mismatch is rejected;
the permit is never silently re-bound. Queue permits are single use (enforced by an
append-only queue row), while export permits stay valid for the same snapshot until
they expire because exporting is read-only and produces no durable business state.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone

from backend.app.config import settings
from backend.app.consent import require as require_purpose
from backend.app.ledger.service import (
    compute_net_stock_paise,
    list_bahi_entries,
    record_audit,
    verify_chain,
)
from backend.app.policy_z3.rules import POLICY_VERSION

PURPOSES = ("export", "queue")
SESSION_COOKIE = "bahi_session"
_SESSION_RE = re.compile(r"[0-9a-f]{32}")


class PermitError(Exception):
    """Rejection carrying a stable reason code for the UI and tests."""

    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}")


def sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def session_binding(session_id: str) -> str:
    return sha256_hex(f"bahi-session|{session_id}")


def current_consent_revision(conn: sqlite3.Connection, merchant_id: str) -> int:
    row = conn.execute(
        "SELECT COALESCE(MAX(revision), 0) FROM consent_records WHERE merchant_id = ?",
        (merchant_id,),
    ).fetchone()
    return int(row[0])


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def build_manifest(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    purpose: str,
    peril: str,
    loss_paise: int | None,
    location_type: str,
    entry_ids: list[str] | None,
) -> dict:
    """Compute the exact snapshot a human is about to approve, plus its digest."""
    if purpose not in PURPOSES:
        raise PermitError(422, "PURPOSE_INVALID", "Approval purpose must be 'export' or 'queue'.")
    merchant = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if merchant is None:
        raise PermitError(404, "MERCHANT_NOT_FOUND", "Merchant record not found.")
    try:
        require_purpose(conn, merchant_id, purpose)
    except PermissionError as exc:
        raise PermitError(403, "CONSENT_REQUIRED", str(exc)) from exc

    chain = verify_chain(conn, merchant_id)
    entries = list_bahi_entries(conn, merchant_id)
    by_id = {entry.entry_id: entry for entry in entries}
    # The selection is always serialised in canonical ledger order so that a preview,
    # the issued permit and every later re-validation agree on one digest.
    requested = None if entry_ids is None else set(entry_ids)
    if requested is not None:
        missing = sorted(entry_id for entry_id in requested if entry_id not in by_id)
        if missing:
            raise PermitError(
                409, "SELECTION_UNAVAILABLE", "A selected counterfoil is no longer in this merchant ledger."
            )
        if not requested:
            raise PermitError(409, "SELECTION_EMPTY", "Select at least one counterfoil before preparing a dossier.")
    selection = [entry.entry_id for entry in entries if requested is None or entry.entry_id in requested]

    manifest = {
        "merchant_id": merchant_id,
        "purpose": purpose,
        "policy_version": POLICY_VERSION,
        "merkle_root": chain.merkle_root,
        "chain_valid": chain.valid,
        "stock_paise": compute_net_stock_paise(conn, merchant_id),
        "sum_insured_paise": int(merchant["sum_insured_paise"]),
        "consent_revision": current_consent_revision(conn, merchant_id),
        "consent_updated_at": merchant["consent_updated_at"],
        "entry_ids": selection,
        "entry_hashes": [by_id[entry_id].entry_hash for entry_id in selection],
        "peril": peril,
        "loss_paise": loss_paise,
        "location_type": location_type,
    }
    manifest["manifest_hash"] = sha256_hex(
        _canonical({key: value for key, value in manifest.items() if key != "purpose"})
    )
    return manifest


def preview_manifest(conn: sqlite3.Connection, **kwargs) -> dict:
    return build_manifest(conn, **kwargs)


def issue_permit(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    session_id: str,
    purpose: str,
    peril: str,
    loss_paise: int | None,
    location_type: str,
    entry_ids: list[str] | None,
    observed_manifest_hash: str,
) -> dict:
    """Create an approval permit, refusing if the reviewed snapshot already moved."""
    manifest = build_manifest(
        conn,
        merchant_id=merchant_id,
        purpose=purpose,
        peril=peril,
        loss_paise=loss_paise,
        location_type=location_type,
        entry_ids=entry_ids,
    )
    if not manifest["chain_valid"]:
        raise PermitError(409, "CHAIN_INVALID", "Ledger integrity failed. Resolve it before approving a dossier.")
    if not observed_manifest_hash or observed_manifest_hash != manifest["manifest_hash"]:
        raise PermitError(
            409,
            "SNAPSHOT_CHANGED",
            "The ledger changed after you reviewed it. Preview the dossier again before approving.",
        )

    approval_id = f"apr_{uuid.uuid4().hex[:16]}"
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    existing = conn.execute(
        """SELECT * FROM approvals
           WHERE merchant_id = ? AND manifest_hash = ? AND purpose = ? AND session_binding = ?
             AND expires_at > ?
           ORDER BY approved_at DESC LIMIT 1""",
        (merchant_id, manifest["manifest_hash"], purpose, session_binding(session_id), now_iso),
    ).fetchone()
    if existing is not None:
        return {
            "permit_id": existing["approval_id"],
            "manifest_hash": existing["manifest_hash"],
            "purpose": existing["purpose"],
            "issued_at": existing["approved_at"],
            "expires_at": existing["expires_at"],
            "manifest": json.loads(existing["manifest_json"]),
        }

    expires_at = now + timedelta(seconds=max(0, int(settings.approval_permit_ttl_seconds)))
    conn.execute(
        """
        INSERT INTO approvals (
            merchant_id, approval_id, purpose, consent_revision, policy_version,
            merkle_root, total_declared_stock_paise, manifest_hash, manifest_json,
            actor, session_binding, approved_at, expires_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            merchant_id,
            approval_id,
            purpose,
            manifest["consent_revision"],
            manifest["policy_version"],
            manifest["merkle_root"],
            manifest["stock_paise"],
            manifest["manifest_hash"],
            _canonical(manifest),
            "merchant_tap",
            session_binding(session_id),
            now.isoformat(),
            expires_at.isoformat(),
        ),
    )
    record_audit(
        conn,
        merchant_id=merchant_id,
        actor_type="merchant_tap",
        action="APPROVE_DOSSIER",
        entity_ref=approval_id,
        outcome=purpose,
        metadata={"manifest_hash": manifest["manifest_hash"], "entry_count": len(manifest["entry_ids"])},
    )
    return {
        "permit_id": approval_id,
        "manifest_hash": manifest["manifest_hash"],
        "purpose": purpose,
        "issued_at": now.isoformat(),
        "expires_at": expires_at.isoformat(),
        "manifest": manifest,
    }


def load_permit(conn: sqlite3.Connection, merchant_id: str, permit_id: str) -> sqlite3.Row:
    row = conn.execute(
        "SELECT * FROM approvals WHERE merchant_id = ? AND approval_id = ?",
        (merchant_id, permit_id),
    ).fetchone()
    if row is None:
        raise PermitError(403, "PERMIT_UNKNOWN", "This approval permit is unknown or was issued to another merchant.")
    return row


def validate_permit(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    session_id: str,
    permit_id: str,
    purpose: str,
) -> dict:
    """Re-check a permit against the live snapshot and return its bound manifest."""
    row = load_permit(conn, merchant_id, permit_id)
    if row["purpose"] != purpose:
        raise PermitError(
            403,
            "PERMIT_PURPOSE_MISMATCH",
            f"This permit approves '{row['purpose']}', not '{purpose}'. Approve that action separately.",
        )
    if not session_id or not re.fullmatch(_SESSION_RE, session_id) or session_binding(session_id) != row["session_binding"]:
        raise PermitError(403, "PERMIT_SESSION_MISMATCH", "This approval belongs to a different browser session.")
    expires_at = datetime.fromisoformat(row["expires_at"])
    if datetime.now(timezone.utc) >= expires_at:
        raise PermitError(403, "PERMIT_EXPIRED", "This approval expired. Review the dossier and approve again.")

    manifest = json.loads(row["manifest_json"])
    if row["manifest_hash"] != manifest.get("manifest_hash"):
        raise PermitError(409, "PERMIT_CORRUPT", "The stored approval manifest does not match its digest.")

    merchant = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if merchant is None or merchant["consent_status"] != "granted":
        raise PermitError(403, "CONSENT_REVOKED", "Merchant DPDP consent is revoked; this approval is no longer valid.")
    try:
        require_purpose(conn, merchant_id, purpose)
    except PermissionError as exc:
        raise PermitError(403, "CONSENT_REVOKED", str(exc)) from exc
    if (
        int(merchant["consent_updated_at"] != manifest["consent_updated_at"])
        or current_consent_revision(conn, merchant_id) != manifest["consent_revision"]
    ):
        raise PermitError(403, "PERMIT_CONSENT_CHANGED", "Consent changed after approval. Review and approve again.")

    current = build_manifest(
        conn,
        merchant_id=merchant_id,
        purpose=manifest["purpose"],
        peril=manifest["peril"],
        loss_paise=manifest["loss_paise"],
        location_type=manifest["location_type"],
        entry_ids=manifest["entry_ids"],
    )
    if current["manifest_hash"] != manifest["manifest_hash"]:
        raise PermitError(
            409,
            "PERMIT_STALE",
            "This approval is for an older ledger snapshot. Refresh, review the dossier and approve again.",
        )
    return manifest


def queue_receipt_exists(conn: sqlite3.Connection, merchant_id: str, approval_id: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT * FROM broker_dossier_queue WHERE merchant_id = ? AND approval_id = ?",
        (merchant_id, approval_id),
    ).fetchone()
