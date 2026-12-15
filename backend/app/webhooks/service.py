"""Idempotent Paytm settlement webhook simulator (Sandbox Only)."""

from __future__ import annotations

import hmac
import hashlib
import json
import os
import sqlite3
import uuid

from backend.app.ledger.service import record_audit, require_merchant_consent, sha256_hex, utc_now_iso
from backend.app.models.schemas import SettlementWebhookRequest, SettlementWebhookResponse
from backend.app.money import format_inr, validate_currency, validate_paise


def ingest_settlement_webhook(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    payload: SettlementWebhookRequest,
    signature_header: str | None = None,
) -> SettlementWebhookResponse:
    validate_paise(payload.amount_paise, allow_zero=False)
    currency = validate_currency(payload.currency)

    if payload.merchant_id is not None and payload.merchant_id != merchant_id:
        raise ValueError("Merchant differs from the active shop")

    canonical_body = json.dumps(
        {
            **({"merchant_id": merchant_id} if payload.merchant_id is not None else {}),
            "utr": payload.utr.strip(),
            "amount_paise": payload.amount_paise,
            "currency": currency,
            "status": payload.status,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    payload_hash = sha256_hex(canonical_body)

    if payload.payload_hash != payload_hash:
        raise ValueError("Settlement payload hash mismatch")

    secret = os.getenv("BAHI_WEBHOOK_SECRET", "").strip()
    mode = "sandbox_payload_hash"
    if secret:
        expected_sig = hmac.new(secret.encode("utf-8"), canonical_body.encode("utf-8"), hashlib.sha256).hexdigest()
        if not signature_header or not hmac.compare_digest(signature_header.strip(), expected_sig):
            raise PermissionError("Invalid or missing webhook HMAC signature")
        mode = "hmac_sha256"

    conn.execute("BEGIN IMMEDIATE")
    require_merchant_consent(conn, merchant_id)
    existing = conn.execute(
        "SELECT * FROM settlement_events WHERE merchant_id = ? AND idempotency_key = ?",
        (merchant_id, payload.idempotency_key),
    ).fetchone()
    if existing is not None:
        if existing["payload_hash"] != payload_hash:
            raise ValueError("Idempotency key reused with a different payload")
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type="webhook_sandbox",
            action="SETTLEMENT_WEBHOOK_REPLAY",
            entity_ref=existing["event_id"],
            outcome="replayed_no_double_post",
        )
        conn.commit()
        return SettlementWebhookResponse(
            event_id=existing["event_id"],
            utr=existing["utr"],
            amount_paise=existing["amount_paise"],
            amount_formatted=format_inr(existing["amount_paise"]),
            replayed=True,
            verification_mode=mode,
        )

    event_id = f"settle_{uuid.uuid4().hex[:12]}"
    conn.execute(
        """
        INSERT INTO settlement_events (
            event_id, merchant_id, utr, amount_paise, currency, status,
            idempotency_key, payload_hash, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            merchant_id,
            payload.utr.strip(),
            payload.amount_paise,
            currency,
            payload.status,
            payload.idempotency_key,
            payload_hash,
            utc_now_iso(),
        ),
    )
    record_audit(
        conn,
        merchant_id=merchant_id,
        actor_type="webhook_sandbox",
        action="SETTLEMENT_WEBHOOK_INGEST",
        entity_ref=event_id,
        outcome="recorded",
        metadata={"utr": payload.utr, "amount_paise": payload.amount_paise},
    )
    conn.commit()
    return SettlementWebhookResponse(
        event_id=event_id,
        utr=payload.utr.strip(),
        amount_paise=payload.amount_paise,
        amount_formatted=format_inr(payload.amount_paise),
        replayed=False,
        verification_mode=mode,
    )
