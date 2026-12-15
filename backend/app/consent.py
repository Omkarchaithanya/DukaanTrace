"""Purpose-specific DPDP demo consent.

Four purposes are tracked independently and each decision is appended to the
existing ``consent_records`` history (never updated or deleted):

``intake``              ingest merchant evidence and confirm ledger candidates
``external_inference``  send redacted invoice text to a third-party model
``export``              export an approved evidence dossier
``queue``               submit an approved dossier to the mock broker queue

The seeded demo grants intake/export/queue and deliberately leaves external
inference off. ``merchants.consent_status`` remains as a derived intake gate for
older read paths, but every write path asks for its own purpose.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from backend.app.ledger.service import utc_now_iso

PURPOSES = ("intake", "external_inference", "export", "queue")
DEFAULT_GRANTED = ("intake", "export", "queue")
NOTICE_VERSION = "DPDP-DEMO-v1"
LABELS = {
    "intake": "Ingest merchant evidence",
    "external_inference": "Send redacted invoice text to a third-party model",
    "export": "Export an approved dossier",
    "queue": "Submit an approved dossier to the mock broker queue",
}


@dataclass(frozen=True)
class PurposeState:
    purpose: str
    granted: bool
    revision: int
    updated_at: str | None


def _latest_rows(conn: sqlite3.Connection, merchant_id: str) -> dict[str, sqlite3.Row]:
    rows = conn.execute(
        """SELECT purpose, status, revision, occurred_at
           FROM consent_records
           WHERE merchant_id = ? AND purpose IN (?, ?, ?, ?)
           ORDER BY revision""",
        (merchant_id, *PURPOSES),
    ).fetchall()
    latest: dict[str, sqlite3.Row] = {}
    for row in rows:
        latest[row["purpose"]] = row
    return latest


def states(conn: sqlite3.Connection, merchant_id: str) -> list[PurposeState]:
    latest = _latest_rows(conn, merchant_id)
    return [
        PurposeState(
            purpose=purpose,
            granted=purpose in latest and latest[purpose]["status"] == "granted",
            revision=int(latest[purpose]["revision"]) if purpose in latest else 0,
            updated_at=latest[purpose]["occurred_at"] if purpose in latest else None,
        )
        for purpose in PURPOSES
    ]


def history(
    conn: sqlite3.Connection, merchant_id: str, *, limit: int = 100
) -> list[dict[str, object]]:
    """Every recorded decision, oldest first. Read-only; nothing is rewritten."""
    rows = conn.execute(
        """SELECT revision, purpose, status, notice_version, occurred_at, actor
           FROM consent_records
           WHERE merchant_id = ?
           ORDER BY revision
           LIMIT ?""",
        (merchant_id, limit),
    ).fetchall()
    return [dict(row) for row in rows]


def state_for(conn: sqlite3.Connection, merchant_id: str, purpose: str) -> PurposeState:
    if purpose not in PURPOSES:
        raise ValueError(f"Unknown consent purpose '{purpose}'")
    for state in states(conn, merchant_id):
        if state.purpose == purpose:
            return state
    raise AssertionError("unreachable")


def is_granted(conn: sqlite3.Connection, merchant_id: str, purpose: str) -> bool:
    return state_for(conn, merchant_id, purpose).granted


def require(conn: sqlite3.Connection, merchant_id: str, purpose: str) -> PurposeState:
    state = state_for(conn, merchant_id, purpose)
    if not state.granted:
        raise PermissionError(
            f"DPDP demo consent for '{LABELS[purpose]}' is not granted. "
            "Explicit purpose-specific opt-in is required."
        )
    return state


def revision(conn: sqlite3.Connection, merchant_id: str) -> int:
    """Monotonic revision across every purpose decision for one merchant."""
    row = conn.execute(
        "SELECT COALESCE(MAX(revision), 0) FROM consent_records WHERE merchant_id = ?",
        (merchant_id,),
    ).fetchone()
    return int(row[0])


def _append(
    conn: sqlite3.Connection,
    merchant_id: str,
    *,
    purpose: str,
    status: str,
    notice_version: str,
    actor: str,
    occurred_at: str,
) -> None:
    next_revision = revision(conn, merchant_id) + 1
    conn.execute(
        """INSERT INTO consent_records
               (merchant_id, revision, purpose, status, notice_version, occurred_at, actor)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (merchant_id, next_revision, purpose, status, notice_version, occurred_at, actor),
    )


def set_status(
    conn: sqlite3.Connection,
    merchant_id: str,
    *,
    status: str,
    purpose: str = "all",
    actor: str = "merchant_tap",
    occurred_at: str | None = None,
) -> list[PurposeState]:
    """Append a consent decision and refresh the derived merchant-level gate.

    Every purpose decision bumps ``merchants.consent_updated_at`` so that approval
    permits bound to the previous consent snapshot stop validating, even when the
    changed purpose is unrelated to the permitted action. That is deliberately
    strict: a human re-reviews rather than relying on stale consent.
    """
    if status not in ("granted", "revoked"):
        raise ValueError("Consent status must be 'granted' or 'revoked'")
    if purpose != "all" and purpose not in PURPOSES:
        raise ValueError(f"Unknown consent purpose '{purpose}'")
    merchant = conn.execute(
        "SELECT consent_version FROM merchants WHERE merchant_id = ?",
        (merchant_id,),
    ).fetchone()
    if merchant is None:
        raise KeyError(f"Unknown merchant '{merchant_id}'")
    targets = PURPOSES if purpose == "all" else (purpose,)
    now = occurred_at or utc_now_iso()
    for target in targets:
        _append(
            conn,
            merchant_id,
            purpose=target,
            status=status,
            notice_version=merchant["consent_version"] or NOTICE_VERSION,
            actor=actor,
            occurred_at=now,
        )
    aggregate = "granted" if is_granted(conn, merchant_id, "intake") else "revoked"
    conn.execute(
        "UPDATE merchants SET consent_status = ?, consent_updated_at = ? WHERE merchant_id = ?",
        (aggregate, now, merchant_id),
    )
    return states(conn, merchant_id)


def seed_baseline(
    conn: sqlite3.Connection,
    merchant_id: str,
    *,
    granted: tuple[str, ...] = DEFAULT_GRANTED,
) -> None:
    """Record the demo onboarding baseline, leaving external inference off."""
    merchant = conn.execute(
        "SELECT consent_version FROM merchants WHERE merchant_id = ?",
        (merchant_id,),
    ).fetchone()
    if merchant is None:
        raise KeyError(f"Unknown merchant '{merchant_id}'")
    now = utc_now_iso()
    for purpose in PURPOSES:
        _append(
            conn,
            merchant_id,
            purpose=purpose,
            status="granted" if purpose in granted else "revoked",
            notice_version=merchant["consent_version"] or NOTICE_VERSION,
            actor="demo_seed",
            occurred_at=now,
        )


def backfill_from_legacy(conn: sqlite3.Connection) -> int:
    """Give pre-purpose databases an explicit baseline instead of implicit access."""
    merchants = conn.execute(
        "SELECT merchant_id, consent_status FROM merchants"
    ).fetchall()
    migrated = 0
    for merchant in merchants:
        existing = conn.execute(
            "SELECT 1 FROM consent_records WHERE merchant_id = ? AND purpose IN (?, ?, ?, ?) LIMIT 1",
            (merchant["merchant_id"], *PURPOSES),
        ).fetchone()
        if existing:
            continue
        if merchant["consent_status"] == "granted":
            seed_baseline(conn, merchant["merchant_id"])
        migrated += 1
    return migrated
