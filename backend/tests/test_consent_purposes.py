"""Purpose-specific DPDP consent, provider gating, payload minimisation and PII tests."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app import config
from backend.app.db import get_connection, init_db
from backend.app.ledger.service import reset_and_seed_demo
from backend.app.main import create_app
from backend.app.perception.adapters import DemoVisionExtractor
from backend.app.perception.external import ProviderGate, minimize_provider_payload
from backend.app.pii_redactor import redact_pii
from backend.app.routers import api
from backend.app.routers.api import get_db

MERCHANT = "merch_lakshmi_001"


@dataclass
class ApiContext:
    client: TestClient
    db_path: Path


@pytest.fixture()
def api_ctx(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ApiContext:
    db_file = tmp_path / "consent_test.db"
    monkeypatch.setattr(config, "settings", config.Settings(db_path=db_file))
    init_db(db_file)
    conn = get_connection(db_file)
    reset_and_seed_demo(conn, MERCHANT)
    conn.close()
    app = create_app()

    def _override_db():
        c = get_connection(db_file)
        try:
            yield c
        finally:
            c.close()

    app.dependency_overrides[get_db] = _override_db
    client = TestClient(app)
    client.get("/api/v1/merchant")  # receive the bahi_session cookie for permit flows
    return ApiContext(client=client, db_path=db_file)


def _purposes(client: TestClient) -> dict[str, dict]:
    profile = client.get("/api/v1/merchant")
    assert profile.status_code == 200
    return {state["purpose"]: state for state in profile.json()["consent_purposes"]}


def _consent(client: TestClient, status: str, purpose: str) -> None:
    response = client.post(
        "/api/v1/merchant/consent",
        json={"consent_status": status, "purpose": purpose},
    )
    assert response.status_code == 200, response.text


def _upload(client: TestClient, name: str, text: str, key: str) -> dict:
    raw = text.encode("utf-8")
    response = client.post(
        "/api/v1/evidence/upload",
        files={"file": (name, raw, "text/plain")},
        data={"idempotency_key": key, "payload_hash": hashlib.sha256(raw).hexdigest()},
    )
    assert response.status_code == 200, response.text
    return response.json()


def _preview(client: TestClient, purpose: str):
    return client.post("/api/v1/dossier/preview", json={"purpose": purpose})


def _approve(client: TestClient, purpose: str) -> dict:
    preview = _preview(client, purpose)
    assert preview.status_code == 200, preview.text
    approved = client.post(
        "/api/v1/dossier/approve",
        json={
            "purpose": purpose,
            "observed_manifest_hash": preview.json()["manifest_hash"],
            "confirm": True,
        },
    )
    assert approved.status_code == 200, approved.text
    return approved.json()


# --------------------------------------------------------------------------- consent


def test_seed_grants_intake_export_queue_but_not_external_inference(api_ctx: ApiContext):
    states = _purposes(api_ctx.client)
    assert states["intake"]["granted"] is True
    assert states["export"]["granted"] is True
    assert states["queue"]["granted"] is True
    assert states["external_inference"]["granted"] is False
    assert states["external_inference"]["revision"] >= 1


def test_purpose_consent_history_is_append_only_and_revision_monotonic(api_ctx: ApiContext):
    before = _purposes(api_ctx.client)
    _consent(api_ctx.client, "revoked", "export")
    after_revoke = _purposes(api_ctx.client)
    assert after_revoke["export"]["granted"] is False
    assert after_revoke["export"]["revision"] > before["export"]["revision"]
    assert after_revoke["intake"]["granted"] is True

    _consent(api_ctx.client, "granted", "export")
    final = _purposes(api_ctx.client)
    assert final["export"]["granted"] is True
    assert final["export"]["revision"] > after_revoke["export"]["revision"]

    conn = get_connection(api_ctx.db_path)
    try:
        rows = conn.execute(
            "SELECT revision, purpose, status FROM consent_records WHERE merchant_id=? ORDER BY revision",
            (MERCHANT,),
        ).fetchall()
        assert [row["revision"] for row in rows] == list(range(1, len(rows) + 1))
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("UPDATE consent_records SET status='granted' WHERE merchant_id=?", (MERCHANT,))
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM consent_records WHERE merchant_id=?", (MERCHANT,))
    finally:
        conn.rollback()
        conn.close()


def test_revoking_intake_returns_403(api_ctx: ApiContext):
    _consent(api_ctx.client, "revoked", "intake")
    raw = b"Supplier: X\nAmount: INR 10.00"
    response = api_ctx.client.post(
        "/api/v1/evidence/upload",
        files={"file": ("blocked.txt", raw, "text/plain")},
        data={"idempotency_key": "blocked-2", "payload_hash": hashlib.sha256(raw).hexdigest()},
    )
    assert response.status_code == 403
    assert "intake is not granted" in response.json()["detail"]


def test_export_and_queue_require_their_own_purpose(api_ctx: ApiContext):
    _consent(api_ctx.client, "revoked", "export")
    export_blocked = _preview(api_ctx.client, "export")
    assert export_blocked.status_code == 403
    assert "CONSENT_REQUIRED" in export_blocked.json()["detail"]
    assert _preview(api_ctx.client, "queue").status_code == 200

    _consent(api_ctx.client, "revoked", "queue")
    queue_blocked = _preview(api_ctx.client, "queue")
    assert queue_blocked.status_code == 403
    assert "CONSENT_REQUIRED" in queue_blocked.json()["detail"]


def test_revoking_purpose_invalidates_already_issued_permit(api_ctx: ApiContext):
    permit = _approve(api_ctx.client, "export")
    allowed = api_ctx.client.post(
        "/api/v1/dossier/export", json={"permit_id": permit["permit_id"], "format": "json"}
    )
    assert allowed.status_code == 200, allowed.text

    _consent(api_ctx.client, "revoked", "export")
    denied = api_ctx.client.post(
        "/api/v1/dossier/export", json={"permit_id": permit["permit_id"], "format": "json"}
    )
    assert denied.status_code == 403
    assert "CONSENT" in denied.json()["detail"]


# ------------------------------------------------------------- external inference gate


def test_external_inference_off_by_default_never_calls_provider(api_ctx: ApiContext, monkeypatch):
    calls: list[str] = []

    def forbidden(request):
        calls.append(request.url.host)
        return httpx.Response(200, json={"choices": [{"message": {"content": "{}"}}]})

    monkeypatch.setenv("BAHI_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    monkeypatch.setattr(api._extractor, "transport", httpx.MockTransport(forbidden))

    draft = _upload(
        api_ctx.client,
        "default-off.txt",
        "Supplier: Local Only\nItem: Rice\nAmount payable: INR 100.00\nDate: 2026-12-11",
        "default-off",
    )
    assert calls == []
    assert "third-party inference not approved" in draft["read_method"]
    assert draft["candidate"]["amount_paise"] == 10000


def test_recheck_blocks_transmission_when_consent_flips(monkeypatch):
    calls: list[str] = []
    monkeypatch.setenv("BAHI_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    extractor = DemoVisionExtractor(httpx.MockTransport(lambda request: calls.append("sent")))
    gate = ProviderGate(enabled=True, recheck=lambda: False)
    out = extractor.extract("flip.txt", "Supplier: A\nAmount payable: INR 5.00", "unseen", gate=gate)
    assert calls == []
    assert out.adapter_label == "EXTERNAL_INFERENCE_CONSENT_BLOCKED"


def test_recheck_exception_fails_closed(monkeypatch):
    calls: list[str] = []
    monkeypatch.setenv("BAHI_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    extractor = DemoVisionExtractor(httpx.MockTransport(lambda request: calls.append("sent")))

    def broken() -> bool:
        raise RuntimeError("consent store unavailable")

    gate = ProviderGate(enabled=True, recheck=broken)
    out = extractor.extract("broken.txt", "Supplier: A\nAmount payable: INR 5.00", "unseen", gate=gate)
    assert calls == []
    assert out.adapter_label == "EXTERNAL_INFERENCE_CONSENT_BLOCKED"


def test_granted_inference_sends_only_minimised_redacted_payload(api_ctx: ApiContext, monkeypatch):
    _consent(api_ctx.client, "granted", "external_inference")
    calls: list[dict] = []

    def respond(request):
        body = json.loads(request.content)
        calls.append(body)
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({
            "supplier_quote": "PII Test Traders",
            "item_quote": "Packing tape",
            "total_quote": "INR 1,234.50",
        })}}]})

    monkeypatch.setenv("BAHI_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    monkeypatch.setattr(api._extractor, "transport", httpx.MockTransport(respond))

    pii_lines = [
        "GSTIN: 27AAPFU0939F1ZV",
        "Supplier: PII Test Traders",
        "Aadhaar: 1234 5678 9012",
        "PAN: ABCDE1234F",
        "Phone: 9876543210",
        "Email: owner@example.com",
        "UPI: shop@okhdfcbank",
        "A/c No: 123456789012",
        "Card: 4111 1111 1111 1111",
        "Item: Packing tape",
        "Date: 2026-12-11",
        "Amount payable: INR 1,234.50",
    ]
    filler = [f"Line {i}: assorted packing material lot {i}" for i in range(120)]
    draft = _upload(api_ctx.client, "pii-bill.txt", "\n".join(pii_lines + filler), "pii-bill")

    assert len(calls) == 1, draft
    payload = calls[0]["messages"][1]["content"]
    assert 0 < len(payload) <= 1600
    assert len(payload) < len("\n".join(pii_lines + filler))
    assert "merch_lakshmi_001" not in payload
    for secret in (
        "27AAPFU0939F1ZV",
        "1234 5678 9012",
        "ABCDE1234F",
        "9876543210",
        "owner@example.com",
        "shop@okhdfcbank",
        "123456789012",
        "4111 1111 1111 1111",
    ):
        assert secret not in payload
    assert "[REDACTED_" in payload
    assert "third-party inference" not in draft["read_method"]
    assert draft["candidate"]["supplier_name"] == "PII Test Traders"


def test_revoked_external_inference_blocks_provider_even_with_key(api_ctx: ApiContext, monkeypatch):
    calls: list[str] = []
    monkeypatch.setenv("BAHI_LLM", "live")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    monkeypatch.setattr(
        api._extractor,
        "transport",
        httpx.MockTransport(lambda request: calls.append("sent")),
    )
    _consent(api_ctx.client, "granted", "external_inference")
    _consent(api_ctx.client, "revoked", "external_inference")
    draft = _upload(
        api_ctx.client,
        "revoked.txt",
        "Supplier: Back Local\nItem: Sugar\nAmount payable: INR 20.00\nDate: 2026-12-11",
        "revoked-inference",
    )
    assert calls == []
    assert "third-party inference not approved" in draft["read_method"]


# ------------------------------------------------------------------------ PII surface


def test_pii_redactor_covers_more_than_contact_and_identity_ids():
    text = (
        "GSTIN 27AAPFU0939F1ZV; IFSC HDFC0001234; "
        "UPI shop@okhdfcbank; A/c No: 123456789012; "
        "Card 4111 1111 1111 1111; Aadhaar 1234 5678 9012; "
        "PAN ABCDE1234F; phone +91 9876543210; owner@example.com"
    )
    redacted, categories = redact_pii(text)
    assert categories == sorted(
        ["AADHAAR", "BANK_ACCOUNT", "CARD", "EMAIL", "GSTIN", "IFSC", "PAN", "PHONE", "UPI_VPA"]
    )
    for secret in (
        "27AAPFU0939F1ZV",
        "HDFC0001234",
        "shop@okhdfcbank",
        "123456789012",
        "4111 1111 1111 1111",
        "1234 5678 9012",
        "ABCDE1234F",
        "9876543210",
        "owner@example.com",
    ):
        assert secret not in redacted


def test_pii_redaction_keeps_amounts_and_dates_readable():
    text = "Amount payable: INR 1,23,456.78 on 2026-12-11 for 24 bags; HSN 1006"
    redacted, categories = redact_pii(text)
    assert categories == []
    assert redacted == text


def test_minimiser_drops_blank_duplicates_and_caps_length():
    text = "Alpha\n\nAlpha\n-----\n" + "\n".join(f"row {i}" for i in range(500))
    bounded = minimize_provider_payload(text, max_chars=200)
    assert len(bounded) <= 200
    assert bounded.splitlines().count("Alpha") == 1
    assert "-----" not in bounded


def test_consent_history_endpoint_is_ordered_and_complete(api_ctx: ApiContext):
    client = api_ctx.client
    _consent(client, "revoked", "export")
    _consent(client, "granted", "external_inference")
    response = client.get("/api/v1/merchant/consent/history")
    assert response.status_code == 200
    body = response.json()
    assert body["append_only"] is True
    assert body["merchant_id"] == MERCHANT
    revisions = [row["revision"] for row in body["history"]]
    assert revisions == sorted(revisions)
    assert len(revisions) == len(set(revisions))
    # Baseline (4 purposes) + two decisions, nothing rewritten.
    assert len(revisions) == 6
    latest = {row["purpose"]: row for row in body["history"]}
    assert latest["export"]["status"] == "revoked"
    assert latest["external_inference"]["status"] == "granted"
    assert latest["intake"]["status"] == "granted"
