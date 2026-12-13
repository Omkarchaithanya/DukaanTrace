"""Offline demo adapters for Vision OCR and Hindi/Kannada Voice Intake.

Invariant I5: Outputs are strictly CandidateFields with confidence scores.
They NEVER write to the confirmed ledger directly.
"""

from __future__ import annotations

import json
import os
from backend.app.perception.grounding import merge_quotes
from backend.app.perception.llm_reader import request_quotes
import re
from dataclasses import dataclass
from typing import Protocol

from backend.app.models.schemas import CandidateFields
from backend.app.perception.invoice_text import read_invoice
from backend.app.pii_redactor import redact_pii


@dataclass(frozen=True)
class ExtractionOutput:
    candidate: CandidateFields
    confidence_map: dict[str, float]
    missing_fields: list[str]
    clarifying_question: str | None
    pii_redacted: list[str]
    adapter_label: str


class EvidenceExtractor(Protocol):
    def extract(self, safe_filename: str, extracted_text: str, content_digest: str) -> ExtractionOutput: ...


class DemoVisionExtractor:
    """Draft extractor with a transport seam for network-free verification."""

    def __init__(self, transport=None):
        self.transport = transport

    def extract(self, safe_filename: str, extracted_text: str, content_digest: str) -> ExtractionOutput:
        redacted_text, pii_cats = redact_pii(extracted_text)
        lower_name = safe_filename.lower()

        # Deliberate smudged/abstention fixture
        if content_digest == "91abd153bbd071010c7e3d764ecb25b59d97b26722b2384573b9a3ba77ae5b2f":
            return ExtractionOutput(
                candidate=CandidateFields(
                    entry_type="ADD_STOCK",
                    amount_paise=None,
                    currency="INR",
                    supplier_name="Mahalaxmi Traders (Demo)",
                    item_summary="Assorted Kirana & Spice Sacks (Total Smudged)",
                    invoice_date="2026-12-12",
                    settlement_utr=None,
                ),
                confidence_map={
                    "amount_paise": 0.28,
                    "supplier_name": 0.89,
                    "item_summary": 0.82,
                    "invoice_date": 0.91,
                },
                missing_fields=["amount_paise"],
                clarifying_question="Munimji Check: The total rupee amount on this smudged bill is unclear (confidence 0.28). Please enter the exact ₹ total before sealing.",
                pii_redacted=pii_cats,
                adapter_label="DEMO_OFFLINE_VISION_FIXTURE",
            )

        # Try JSON structured fixture if uploaded
        if lower_name.endswith(".json") and redacted_text.strip().startswith("{"):
            try:
                data = json.loads(redacted_text)
                amt = data.get("amount_paise")
                missing = [k for k in ("amount_paise", "supplier_name", "item_summary", "invoice_date") if not data.get(k)]
                q = f"Munimji Check: Please supply missing field(s): {', '.join(missing)}." if missing else None
                return ExtractionOutput(
                    candidate=CandidateFields(
                        entry_type=data.get("entry_type", "ADD_STOCK"),
                        amount_paise=amt,
                        currency=data.get("currency", "INR"),
                        supplier_name=data.get("supplier_name"),
                        item_summary=data.get("item_summary"),
                        invoice_date=data.get("invoice_date"),
                        settlement_utr=data.get("settlement_utr"),
                    ),
                    confidence_map={
                        "amount_paise": 0.96 if amt else 0.20,
                        "supplier_name": 0.95 if data.get("supplier_name") else 0.20,
                        "item_summary": 0.93 if data.get("item_summary") else 0.20,
                        "invoice_date": 0.97 if data.get("invoice_date") else 0.20,
                    },
                    missing_fields=missing,
                    clarifying_question=q,
                    pii_redacted=pii_cats,
                    adapter_label="DEMO_OFFLINE_JSON_FIXTURE",
                )
            except Exception:
                pass

        # Default realistic crumpled Diwali dry-fruit GST bill fixture (₹4,00,000 or ₹1,80,000)
        if content_digest == "6bf595fb25165b83659869164467745769bca5381d1400b15ad25bdfcb53c1d1":
            amt = 40_000_000  # ₹4,00,000 pushes ₹6L baseline -> ₹10L
            summary = "Diwali Gift Hampers, Cashews & Almonds Bulk Stock"
            utr = "UTR20261212DIWALI04"
        else:
            fields = read_invoice(redacted_text)
            label = "LOCAL_DOCUMENT_READER"
            if os.getenv("BAHI_LLM", "live").lower() != "off" and not lower_name.endswith(".json"):
                label = "GROK_UNAVAILABLE"
                key = os.getenv("XAI_API_KEY")
                if key and redacted_text.strip():
                    quotes = request_quotes(redacted_text, key, self.transport)
                    if quotes is not None:
                        quotes = {name: value for name, value in quotes.items()
                                  if isinstance(value, str) and value in extracted_text}
                        fields, grounded = merge_quotes(fields, redacted_text, quotes)
                        label = "GROUNDED_GROK" if grounded else "GROK_NO_GROUNDED_QUOTES"
            required = ("supplier_name", "item_summary", "invoice_date", "amount_paise")
            missing = [key for key in required if getattr(fields, key) is None]
            questions = {"amount_paise": "What is the final INR invoice total?",
                         "invoice_date": "What date appears on the invoice?",
                         "supplier_name": "Which supplier issued this invoice?",
                         "item_summary": "What goods does this invoice describe?"}
            return ExtractionOutput(fields, {}, missing, questions[missing[0]] if missing else None,
                                    pii_cats, label)

        return ExtractionOutput(
            candidate=CandidateFields(
                entry_type="ADD_STOCK",
                amount_paise=amt,
                currency="INR",
                supplier_name="Deccan Dry Fruits & Spices (Demo)",
                item_summary=summary,
                invoice_date="2026-12-12",
                settlement_utr=utr,
            ),
            confidence_map={
                "amount_paise": 0.96,
                "supplier_name": 0.94,
                "item_summary": 0.92,
                "invoice_date": 0.98,
            },
            missing_fields=[],
            clarifying_question=None,
            pii_redacted=pii_cats,
            adapter_label="DEMO_OFFLINE_VISION_FIXTURE",
        )


class DemoSpeechTranscriber:
    """Offline Hindi/Kannada code-switched voice note parser (Candidate drafts only)."""

    _AMOUNT = re.compile(
        r"(?<![\w.])(?P<currency>₹|Rs\.?|INR)?\s*(?P<number>\d[\d,]*(?:\.\d+)?)\s*(?P<scale>lakhs?|lacs?|hazaar|thousand)?(?![\w.])",
        re.I,
    )

    def parse_transcript(self, transcript: str, locale: str = "hi-IN") -> list[ExtractionOutput]:
        text, pii = redact_pii(transcript)
        clauses = re.split(r",\s+|\b(?:but|aadare|par|and|aur)\b", text, flags=re.I)
        drafts = []
        for clause in clauses:
            returned = bool(re.search(r"\b(return(?:ed)?|wapas)\b", clause, re.I))
            mentions = [m for m in self._AMOUNT.finditer(clause) if m["currency"] or m["scale"]]
            if not returned and not mentions:
                continue
            amount = None
            if len(mentions) == 1:
                mention = mentions[0]
                number = mention["number"].replace(",", "")
                scale = (mention["scale"] or "").lower()
                places = 7 if scale.startswith("la") else 5 if scale else 2
                whole, _, fraction = number.partition(".")
                if len(fraction.rstrip("0")) <= places and len(whole) <= 16:
                    parsed = int(whole + fraction[:places].ljust(places, "0"))
                    if 0 < parsed <= 9007199254740991:
                        amount = parsed
            item = re.sub(r"\s+", " ", clause).strip(" ,") or None
            fields = CandidateFields(entry_type="REVERSAL" if returned else "ADD_STOCK",
                                     amount_paise=amount, item_summary=item)
            missing = ["supplier_name", "invoice_date"]
            if amount is None:
                missing.insert(0, "amount_paise")
            if returned:
                missing.append("prior_entry_hash")
            question = "What was the amount for this entry?" if amount is None else "Which supplier issued this bill?"
            drafts.append(ExtractionOutput(fields, {}, missing, question, pii, "DEMO_OFFLINE_INDIC_VOICE"))
        if not drafts:
            drafts.append(ExtractionOutput(CandidateFields(), {}, ["amount_paise", "supplier_name", "item_summary", "invoice_date"],
                                           "What amount should be recorded?", pii, "DEMO_OFFLINE_INDIC_VOICE"))
        return drafts
