import json

import httpx
import pytest

from backend.app.perception.adapters import DemoVisionExtractor
from backend.app.perception.external import ProviderGate
from backend.app.perception.grounding import parse_amount

GRANTED = ProviderGate(enabled=True, recheck=lambda: True)


def reader(monkeypatch, handler):
    monkeypatch.delenv("BAHI_LLM")
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    return DemoVisionExtractor(httpx.MockTransport(handler))


def reply(quotes):
    return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(quotes)}}]})


def test_grounded_wire_and_integer_amount(monkeypatch):
    doc = "Vendor: Fern Traders\nMixed spices\nAmount payable: ₹18.00\naccounts@example.org"
    calls = []

    def handle(request):
        calls.append(request)
        body = json.loads(request.content)
        assert str(request.url) == "https://api.x.ai/v1/chat/completions"
        assert body["model"] == "grok-4-fast" and body["temperature"] == 0
        assert request.extensions["timeout"]["read"] == 8
        assert "Mixed spices" in body["messages"][1]["content"]
        assert "accounts@example.org" not in body["messages"][1]["content"]
        return reply({"supplier_quote": "Mixed spices", "item_quote": "Mixed spices",
                      "total_quote": "₹18.00", "amount_paise": 900000, "utr_quote": "made up"})

    monkeypatch.delenv("BAHI_LLM_MODEL", raising=False)
    result = reader(monkeypatch, handle).extract("unseen.txt", doc, "unseen", gate=GRANTED)
    assert len(calls) == 1 and result.adapter_label == "GROUNDED_GROK"
    assert result.candidate.supplier_name == "Fern Traders"
    assert result.candidate.item_summary == "Mixed spices" and result.candidate.settlement_utr is None
    assert result.candidate.amount_paise == 1800


@pytest.mark.parametrize(("text", "quote"), [
    ("Amount due ₹18.00", "₹99.00"),
    ("Grand total: ₹18.00\nTotal: ₹19.00", "₹18.00"),
    ("Grand total: ₹18.00 and ₹19.00", "₹18.00 and ₹19.00"),
    ("Amount due ₹218.00", "18.00"),
    ("Total: ₹18.00", None),
])
def test_abstains_on_unsupported_amount(monkeypatch, text, quote):
    result = reader(monkeypatch, lambda _: reply({"total_quote": quote})).extract("bill.txt", text, "unseen", gate=GRANTED)
    assert result.candidate.amount_paise is None and "amount_paise" in result.missing_fields


@pytest.mark.parametrize("digest", [
    "91abd153bbd071010c7e3d764ecb25b59d97b26722b2384573b9a3ba77ae5b2f",
    "6bf595fb25165b83659869164467745769bca5381d1400b15ad25bdfcb53c1d1",
])
def test_labelled_sample_bypasses_xai(monkeypatch, digest):
    result = reader(monkeypatch, lambda _: pytest.fail("fixture called xAI")).extract("renamed.png", "invoice", digest, gate=GRANTED)
    assert result.adapter_label == "DEMO_OFFLINE_VISION_FIXTURE"


@pytest.mark.parametrize("status", [401, 402, 403, "timeout", "missing-key"])
def test_unavailable_keeps_only_printed_fields(monkeypatch, status):
    calls = []
    def handle(request):
        calls.append(request)
        if status == "timeout":
            raise httpx.ReadTimeout("deadline", request=request)
        return httpx.Response(status)
    extractor = reader(monkeypatch, handle)
    if status == "missing-key":
        monkeypatch.delenv("XAI_API_KEY", raising=False)
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    result = extractor.extract("diwali.png", "Supplier: Fern Traders\nSubtotal: ₹18.00", "unseen", gate=GRANTED)
    assert len(calls) == (0 if status == "missing-key" else 1)
    assert result.adapter_label == "GROK_UNAVAILABLE"
    assert result.candidate.supplier_name == "Fern Traders"
    assert result.candidate.amount_paise is None and result.candidate.item_summary is None


def test_indian_paise():
    assert parse_amount("₹1,23,456.78") == 12345678
    assert parse_amount("₹123,45.67") is None


def test_flood_question_about_stock_and_customer():
    from backend.app.models.schemas import PolicyEvalRequest
    from backend.app.policy_z3.engine import evaluate_policy_z3
    def verdict(question):
        req = PolicyEvalRequest(peril="monsoon_flood", loss_paise=30000000,
                                location_type="insured_premises", question=question)
        return evaluate_policy_z3(stock_paise=100000000, sum_insured_paise=50000000, req=req).verdict
    assert verdict("A customer saw my shop stock flood. What is the hypothetical amount?") == "PARTIAL"
    assert verdict("Is my customer's scooter parked outside covered?") == "ABSTAIN"


def test_gemini_and_sarvam_providers_grounded(monkeypatch):
    monkeypatch.delenv("BAHI_LLM", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    for env_key, expected_label in (("GEMINI_API_KEY", "GROUNDED_GEMINI"), ("SARVAM_API_KEY", "GROUNDED_SARVAM")):
        monkeypatch.delenv("GEMINI_API_KEY", raising=False)
        monkeypatch.delenv("SARVAM_API_KEY", raising=False)
        monkeypatch.setenv(env_key, "test-key")
        ext = DemoVisionExtractor(httpx.MockTransport(lambda _req: reply({"total_quote": "₹450.00"})))
        res = ext.extract("bill.txt", "Amount due ₹450.00", "digest-test-123", gate=GRANTED)
        assert res.adapter_label == expected_label
        assert res.candidate.amount_paise == 45000
