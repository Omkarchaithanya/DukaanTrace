"""The one measurable AI task: sourced fields, per-field confidence, clarification.

These tests pin the contract of the held-out unfamiliar-invoice path:
every field carries the exact source span it came from, anything unclear is
asked for instead of guessed, and nothing reaches the confirmed ledger without
an explicit human confirmation.
"""

from __future__ import annotations

import hashlib
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app import config
from backend.app.db import get_connection, init_db
from backend.app.ledger.service import reset_and_seed_demo
from backend.app.main import create_app
from backend.app.perception.adapters import DemoVisionExtractor
from backend.app.perception.external import ProviderGate
from backend.app.routers.api import get_db

MERCHANT = "merch_lakshmi_001"

UNFAMILIAR_INVOICE = (
    "Vendor: Blue Wave Logistics\n"
    "Invoice date: 2026-11-28\n"
    "Item description: Palletised detergents\n"
    "Amount payable: INR 32,000.00\n"
)

# The supplier is a letterhead line, so only a model (or the merchant) can supply it.
LETTERHEAD_INVOICE = (
    "BLUE WAVE LOGISTICS\n"
    "Invoice date: 2026-11-28\n"
    "Item description: Palletised detergents\n"
    "Amount payable: INR 32,000.00\n"
)


@pytest.fixture()
def client(tmp_path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_file = tmp_path / "ai_task.db"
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
    client.get("/api/v1/merchant")
    return client


def _upload(client: TestClient, text: str, key: str = "ai-task") -> dict:
    raw = text.encode("utf-8")
    response = client.post(
        "/api/v1/evidence/upload",
        data={"idempotency_key": key, "payload_hash": hashlib.sha256(raw).hexdigest()},
        files={"file": (f"{key}.txt", raw, "text/plain")},
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_unfamiliar_invoice_fields_carry_their_source_span(client: TestClient):
    receipt = _upload(client, UNFAMILIAR_INVOICE)
    assert receipt["review_state"] == "pending"
    rows = {row["field"]: row for row in receipt["field_provenance"]}
    assert set(rows) == {"amount_paise", "supplier_name", "item_summary", "invoice_date"}
    assert rows["supplier_name"]["quote"] == "Vendor: Blue Wave Logistics"
    assert rows["supplier_name"]["source"] == "document"
    assert rows["supplier_name"]["value"] == "Blue Wave Logistics"
    assert rows["amount_paise"]["quote"] == "Amount payable: INR 32,000.00"
    assert rows["amount_paise"]["value"] == "3200000"  # integer paise, rendered as text
    assert rows["invoice_date"]["quote"] == "Invoice date: 2026-11-28"
    assert rows["invoice_date"]["value"] == "2026-11-28"
    assert rows["item_summary"]["value"] == "Palletised detergents"
    # Heuristic labels, clearly labelled as such.
    assert rows["supplier_name"]["confidence"] == 0.99
    assert rows["amount_paise"]["confidence"] == 0.95
    assert "not calibrated probabilities" in receipt["confidence_rubric"]
    assert receipt["model_assisted"] is False


def test_unclear_fields_are_asked_for_and_never_invented(client: TestClient):
    receipt = _upload(
        client,
        "Nova Packaging Works\nDescription: Stretch wrap rolls 500mm\nTotal amount: INR 9,875.00\n",
        key="no-date",
    )
    assert receipt["review_state"] == "abstained"
    rows = {row["field"]: row for row in receipt["field_provenance"]}
    assert rows["invoice_date"]["source"] == "missing"
    assert rows["invoice_date"]["value"] is None
    assert rows["invoice_date"]["quote"] is None
    assert receipt["missing_fields"] == ["supplier_name", "invoice_date"]
    assert receipt["clarifying_question"]
    # The supplier really is on the page; the reader cannot reach it unlabelled.
    assert receipt["candidate"]["supplier_name"] is None


def test_reading_an_invoice_never_writes_the_confirmed_ledger(client: TestClient):
    before = client.get("/api/v1/ledger").json()
    receipt = _upload(client, UNFAMILIAR_INVOICE, key="no-write")
    after = client.get("/api/v1/ledger").json()
    assert after["entries"] == before["entries"]
    assert after["total_confirmed_stock_paise"] == before["total_confirmed_stock_paise"]
    assert receipt["review_state"] == "pending"
    # The candidate waits for a human confirmation that supplies the final values.
    confirmed = client.post(
        "/api/v1/evidence/confirm",
        json={
            "candidate_id": receipt["candidate_id"],
            "amount_paise": 3_200_000,
            "currency": "INR",
            "supplier_name": "Blue Wave Logistics",
            "item_summary": "Palletised detergents",
            "invoice_date": "2026-11-28",
        },
    )
    assert confirmed.status_code == 200, confirmed.text
    sealed = client.get("/api/v1/ledger").json()
    assert len(sealed["entries"]) == len(before["entries"]) + 1
    assert sealed["entries"][-1]["amount_paise"] == 3_200_000
    assert sealed["chain"]["valid"] is True


def test_model_assisted_values_are_marked_and_must_appear_in_the_document(monkeypatch):
    """A model quote is only accepted when it is present verbatim in the document."""
    calls: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        body = json.loads(request.content)
        assert "Palletised detergents" in body["messages"][1]["content"]
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "supplier_quote": "BLUE WAVE LOGISTICS",
                                    "total_quote": "INR 32,000.00",
                                }
                            )
                        }
                    }
                ]
            },
        )

    monkeypatch.delenv("BAHI_LLM", raising=False)
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    extractor = DemoVisionExtractor(httpx.MockTransport(handle))
    result = extractor.extract(
        "unfamiliar.txt",
        LETTERHEAD_INVOICE,
        "held-out-digest",
        gate=ProviderGate(enabled=True, recheck=lambda: True),
    )
    assert len(calls) == 1
    assert result.adapter_label == "GROUNDED_GROK"
    assert result.model_assisted is True
    rows = {row.field: row for row in result.field_provenance}
    # The supplier came from the model and is marked as such, with its quote.
    assert rows["supplier_name"].source == "model_quote"
    assert rows["supplier_name"].quote == "BLUE WAVE LOGISTICS"
    assert rows["supplier_name"].confidence == 0.85
    # The amount was read straight from the document, so it stays a document value.
    assert rows["amount_paise"].source == "document"
    assert rows["amount_paise"].quote == "Amount payable: INR 32,000.00"


def test_model_quote_absent_from_the_document_is_discarded(monkeypatch):
    def handle(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"supplier_quote": "A Supplier That Is Not On The Page"}
                            )
                        }
                    }
                ]
            },
        )

    monkeypatch.delenv("BAHI_LLM", raising=False)
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    extractor = DemoVisionExtractor(httpx.MockTransport(handle))
    result = extractor.extract(
        "unfamiliar.txt",
        UNFAMILIAR_INVOICE,
        "held-out-digest",
        gate=ProviderGate(enabled=True, recheck=lambda: True),
    )
    rows = {row.field: row for row in result.field_provenance}
    assert result.candidate.supplier_name == "Blue Wave Logistics"  # read from the document
    assert rows["supplier_name"].source == "document"
