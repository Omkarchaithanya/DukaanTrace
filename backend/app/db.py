"""SQLite database initialization, immutability triggers, and synthetic demo seed."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS merchants (
    merchant_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    locale TEXT NOT NULL DEFAULT 'en-IN',
    sum_insured_paise INTEGER NOT NULL CHECK (sum_insured_paise >= 0),
    premises_type TEXT NOT NULL DEFAULT 'insured_premises',
    consent_status TEXT NOT NULL CHECK (consent_status IN ('granted', 'revoked', 'absent')),
    consent_purpose TEXT NOT NULL,
    consent_version TEXT NOT NULL,
    consent_updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS consent_records (
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    revision INTEGER NOT NULL CHECK(revision > 0),
    purpose TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('granted', 'revoked')),
    notice_version TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    actor TEXT NOT NULL,
    PRIMARY KEY (merchant_id, revision)
);
CREATE TRIGGER IF NOT EXISTS consent_no_update BEFORE UPDATE ON consent_records
BEGIN SELECT RAISE(ABORT, 'consent_records is append-only'); END;
CREATE TRIGGER IF NOT EXISTS consent_no_delete BEFORE DELETE ON consent_records
BEGIN SELECT RAISE(ABORT, 'consent_records is append-only'); END;

CREATE TABLE IF NOT EXISTS evidence_assets (
    evidence_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    safe_filename TEXT NOT NULL,
    media_type TEXT NOT NULL,
    byte_size INTEGER NOT NULL CHECK (byte_size >= 0),
    content_digest TEXT NOT NULL,
    source_label TEXT NOT NULL,
    extraction_status TEXT NOT NULL,
    quarantine_status TEXT NOT NULL DEFAULT 'passed',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evidence_readings (
    evidence_id TEXT PRIMARY KEY REFERENCES evidence_assets(evidence_id) ON DELETE CASCADE,
    method TEXT NOT NULL,
    redacted_text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS extracted_candidates (
    candidate_id TEXT PRIMARY KEY,
    evidence_id TEXT NOT NULL REFERENCES evidence_assets(evidence_id),
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    candidate_json TEXT NOT NULL,
    confidence_map_json TEXT NOT NULL,
    missing_fields_json TEXT NOT NULL,
    clarifying_question TEXT,
    duplicate_of_evidence_id TEXT,
    review_state TEXT NOT NULL CHECK (review_state IN ('pending', 'abstained', 'confirmed', 'rejected')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bahi_entries (
    entry_id TEXT PRIMARY KEY,
    seq_no INTEGER NOT NULL,
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    entry_type TEXT NOT NULL CHECK (entry_type IN ('ADD_STOCK', 'ADD_ASSET', 'REVERSAL', 'CORRECTION')),
    amount_paise INTEGER NOT NULL CHECK (amount_paise >= 0),
    currency TEXT NOT NULL CHECK (currency = 'INR'),
    supplier_name TEXT NOT NULL,
    item_summary TEXT NOT NULL,
    invoice_date TEXT NOT NULL,
    evidence_id TEXT REFERENCES evidence_assets(evidence_id),
    evidence_digest TEXT NOT NULL,
    prior_entry_hash TEXT,
    settlement_utr TEXT,
    consent_timestamp TEXT NOT NULL,
    payload_digest TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    entry_hash TEXT NOT NULL,
    merkle_root TEXT NOT NULL,
    confirmed_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (merchant_id, seq_no)
);

CREATE TRIGGER IF NOT EXISTS trg_bahi_no_update
BEFORE UPDATE ON bahi_entries
BEGIN
    SELECT RAISE(ABORT, 'bahi_entries is append-only: UPDATE is forbidden');
END;

CREATE TRIGGER IF NOT EXISTS trg_bahi_no_delete
BEFORE DELETE ON bahi_entries
BEGIN
    SELECT RAISE(ABORT, 'bahi_entries is append-only: DELETE is forbidden');
END;

CREATE TABLE IF NOT EXISTS source_documents (
    evidence_id TEXT PRIMARY KEY REFERENCES evidence_assets(evidence_id) ON DELETE CASCADE,
    original_bytes BLOB NOT NULL
);

CREATE TABLE IF NOT EXISTS confirmation_links (
    entry_id TEXT PRIMARY KEY REFERENCES bahi_entries(entry_id) ON DELETE CASCADE,
    candidate_id TEXT UNIQUE NOT NULL REFERENCES extracted_candidates(candidate_id)
);

CREATE TABLE IF NOT EXISTS upload_receipts (
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id) ON DELETE CASCADE,
    idempotency_key TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    receipt_json TEXT NOT NULL,
    PRIMARY KEY (merchant_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS settlement_events (
    event_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    utr TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise >= 0),
    currency TEXT NOT NULL CHECK (currency = 'INR'),
    status TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    source_label TEXT NOT NULL DEFAULT 'PAYTM_SETTLEMENT_SANDBOX',
    created_at TEXT NOT NULL,
    UNIQUE (merchant_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS broker_dossier_queue (
    dossier_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    policy_version TEXT NOT NULL,
    merkle_root TEXT NOT NULL,
    total_stock_paise INTEGER NOT NULL,
    approval_token TEXT NOT NULL,
    evaluation_json TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_events (
    audit_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL,
    actor_type TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_ref TEXT NOT NULL,
    outcome TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    metadata_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection with row_factory and foreign keys enabled."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path) -> None:
    """Initialize schema and triggers idempotently."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()
