"""Offline demo adapters for Vision OCR and Hindi/Kannada Voice Intake.

Invariant I5: Outputs are strictly CandidateFields with confidence scores.
They NEVER write to the confirmed ledger directly.
"""

from __future__ import annotations

import json
import os
from backend.app.perception.grounding import merge_quotes, parse_amount, parse_date
from backend.app.perception.llm_reader import (
    request_quotes,
    request_quotes_gemini,
    request_quotes_sarvam,
    request_vision_quotes_gemini,
)
import re
from dataclasses import dataclass, field as dataclass_field
from typing import Protocol

from backend.app.models.schemas import CandidateFields
from backend.app.perception.external import ProviderGate, minimize_provider_payload
from backend.app.perception.invoice_text import read_invoice_with_provenance
from backend.app.perception.provenance import (
    FieldProvenance,
    fixture_field,
    missing as missing_field,
    model_field,
    provenance_for,
)
from backend.app.pii_redactor import redact_pii


@dataclass(frozen=True)
class ExtractionOutput:
    candidate: CandidateFields
    confidence_map: dict[str, float]
    missing_fields: list[str]
    clarifying_question: str | None
    pii_redacted: list[str]
    adapter_label: str
    provider_payload_chars: int | None = None
    field_provenance: list[FieldProvenance] = dataclass_field(default_factory=list)
    model_assisted: bool = False


class EvidenceExtractor(Protocol):
    def extract(
        self,
        safe_filename: str,
        extracted_text: str,
        content_digest: str,
        gate: ProviderGate | None = None,
        *,
        raw_bytes: bytes | None = None,
        media_type: str | None = None,
    ) -> ExtractionOutput: ...


class DemoVisionExtractor:
    """Draft extractor with a transport seam for network-free verification."""

    def __init__(self, transport=None):
        self.transport = transport

    def extract(
        self,
        safe_filename: str,
        extracted_text: str,
        content_digest: str,
        gate: ProviderGate | None = None,
        *,
        raw_bytes: bytes | None = None,
        media_type: str | None = None,
    ) -> ExtractionOutput:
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
                field_provenance=[
                    missing_field("amount_paise"),
                    fixture_field("supplier_name", "Mahalaxmi Traders (Demo)"),
                    fixture_field("item_summary", "Assorted Kirana & Spice Sacks (Total Smudged)"),
                    fixture_field("invoice_date", "2026-12-12"),
                ],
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
                    field_provenance=[
                        fixture_field("amount_paise", amt),
                        fixture_field("supplier_name", data.get("supplier_name")),
                        fixture_field("item_summary", data.get("item_summary")),
                        fixture_field("invoice_date", data.get("invoice_date")),
                    ],
                )
            except Exception:
                pass

        # Default realistic crumpled Diwali dry-fruit GST bill fixture (₹4,00,000 or ₹1,80,000)
        if content_digest == "6bf595fb25165b83659869164467745769bca5381d1400b15ad25bdfcb53c1d1":
            amt = 40_000_000  # ₹4,00,000 pushes ₹6L baseline -> ₹10L
            summary = "Diwali Gift Hampers, Cashews & Almonds Bulk Stock"
            utr = "UTR20261212DIWALI04"
        else:
            fields, provenance = read_invoice_with_provenance(redacted_text)
            label = "LOCAL_DOCUMENT_READER"
            payload_chars: int | None = None
            model_assisted = False
            if os.getenv("BAHI_LLM", "live").lower() != "off" and not lower_name.endswith(".json"):
                if gate is None or not gate.enabled:
                    # No purpose-specific consent for third-party inference: stay local.
                    label = "EXTERNAL_INFERENCE_NOT_APPROVED"
                elif not gate.permits():
                    label = "EXTERNAL_INFERENCE_CONSENT_BLOCKED"
                else:
                    xai_key = os.getenv("XAI_API_KEY")
                    gemini_key = os.getenv("GEMINI_API_KEY")
                    sarvam_key = os.getenv("SARVAM_API_KEY")
                    if xai_key:
                        provider_tag, key, caller = "GROK", xai_key, request_quotes
                    elif gemini_key:
                        provider_tag, key, caller = "GEMINI", gemini_key, request_quotes_gemini
                    elif sarvam_key:
                        provider_tag, key, caller = "SARVAM", sarvam_key, request_quotes_sarvam
                    else:
                        provider_tag, key, caller = "GROK", None, request_quotes

                    label = f"{provider_tag}_UNAVAILABLE"
                    payload = minimize_provider_payload(redacted_text, gate.max_chars)
                    # Re-check consent at the last moment before the request leaves.
                    if key and payload.strip() and gate.permits():
                        payload_chars = len(payload)
                        quotes = caller(payload, key, self.transport)
                        if quotes is not None:
                            quotes = {name: value for name, value in quotes.items()
                                      if isinstance(value, str) and value in extracted_text}
                            local_fields = fields
                            fields, grounded, model_updates = merge_quotes(fields, redacted_text, quotes)
                            label = f"GROUNDED_{provider_tag}" if grounded else f"{provider_tag}_NO_GROUNDED_QUOTES"
                            model_assisted = True
                            for field, (value, quote) in model_updates.items():
                                if field == "amount_paise" and value is None:
                                    continue
                                # A value the local reader already found keeps its
                                # document provenance; only a gap is filled by the model.
                                if getattr(local_fields, field) is None and value is not None \
                                        and getattr(fields, field) == value:
                                    provenance[field] = model_field(field, str(value), quote)
                    # If this is an image and OCR text left gaps, use Gemini Vision when permitted.
                    has_gaps = any(
                        getattr(fields, k) is None
                        for k in ("supplier_name", "item_summary", "invoice_date", "amount_paise")
                    )
                    is_img = bool(
                        raw_bytes
                        and (
                            (media_type and media_type.startswith("image/"))
                            or lower_name.endswith((".png", ".jpg", ".jpeg", ".webp"))
                        )
                    )
                    if has_gaps and is_img and gemini_key and gate.permits():
                        mime = media_type if (media_type and media_type.startswith("image/")) else "image/jpeg"
                        v_quotes = request_vision_quotes_gemini(raw_bytes, mime, gemini_key, self.transport)
                        if v_quotes:
                            v_updates: dict = {}
                            for q_key, target in (
                                ("supplier_quote", "supplier_name"),
                                ("item_quote", "item_summary"),
                                ("utr_quote", "settlement_utr"),
                                ("date_quote", "invoice_date"),
                                ("total_quote", "amount_paise"),
                            ):
                                raw_q = v_quotes.get(q_key)
                                if not isinstance(raw_q, str) or not raw_q.strip():
                                    continue
                                if getattr(fields, target) is not None:
                                    continue
                                val = (
                                    parse_amount(raw_q)
                                    if target == "amount_paise"
                                    else parse_date(raw_q)
                                    if target == "invoice_date"
                                    else raw_q.strip()[:160]
                                )
                                if val is not None:
                                    v_updates[target] = val
                                    provenance[target] = model_field(target, str(val), f"[Vision] {raw_q.strip()[:120]}")
                            if v_updates:
                                fields = fields.model_copy(update=v_updates)
                                label = "GROUNDED_GEMINI_VISION"
                                model_assisted = True
            required = ("supplier_name", "item_summary", "invoice_date", "amount_paise")
            missing_fields = [key for key in required if getattr(fields, key) is None]
            questions = {"amount_paise": "What is the final INR invoice total?",
                         "invoice_date": "What date appears on the invoice?",
                         "supplier_name": "Which supplier issued this invoice?",
                         "item_summary": "What goods does this invoice describe?"}
            rows = provenance_for(fields, provenance)
            return ExtractionOutput(fields,
                                    {row.field: row.confidence for row in rows},
                                    missing_fields,
                                    questions[missing_fields[0]] if missing_fields else None,
                                    pii_cats, label, payload_chars,
                                    field_provenance=rows,
                                    model_assisted=model_assisted)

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
            field_provenance=[
                fixture_field("amount_paise", amt),
                fixture_field("supplier_name", "Deccan Dry Fruits & Spices (Demo)"),
                fixture_field("item_summary", summary),
                fixture_field("invoice_date", "2026-12-12"),
            ],
        )


class DemoSpeechTranscriber:
    """Offline Hindi/Kannada code-switched voice note parser (Candidate drafts only)."""

    _AMOUNT = re.compile(
        r"(?<![\w.])(?P<currency>₹|Rs\.?|INR)?\s*(?P<number>\d[\d,]*(?:\.\d+)?)\s*(?P<scale>lakhs?|lacs?|hazaar|thousand|rupees?|rupaye|रुपये|रुपए|लाख|हजार|ರೂಪಾಯಿ|ಲಕ್ಷ|ಸಾವಿರ)?(?![\w.])",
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
            amount_quote = None
            if len(mentions) == 1:
                mention = mentions[0]
                number = mention["number"].replace(",", "")
                scale = (mention["scale"] or "").lower()
                places = (
                    7
                    if scale.startswith(("la", "ला", "ಲ"))
                    else 5
                    if scale.startswith(("h", "t", "ह", "ಸ"))
                    else 2
                )
                whole, _, fraction = number.partition(".")
                if len(fraction.rstrip("0")) <= places and len(whole) <= 16:
                    parsed = int(whole + fraction[:places].ljust(places, "0"))
                    if 0 < parsed <= 9007199254740991:
                        amount = parsed
                        amount_quote = mention.group(0).strip()
            item = re.sub(r"\s+", " ", clause).strip(" ,") or None
            fields = CandidateFields(entry_type="REVERSAL" if returned else "ADD_STOCK",
                                     amount_paise=amount, item_summary=item)
            missing = ["supplier_name", "invoice_date"]
            if amount is None:
                missing.insert(0, "amount_paise")
            if returned:
                missing.append("prior_entry_hash")
            prov = [
                FieldProvenance("amount_paise", str(amount), 0.85, "document", amount_quote)
                if amount is not None
                else missing_field("amount_paise"),
                missing_field("supplier_name"),
                FieldProvenance("item_summary", item, 0.90, "document", item)
                if item
                else missing_field("item_summary"),
                missing_field("invoice_date"),
            ]
            conf = {p.field: p.confidence for p in prov}
            question = "What was the amount for this entry?" if amount is None else "Which supplier issued this bill?"
            drafts.append(
                ExtractionOutput(
                    fields,
                    conf,
                    missing,
                    question,
                    pii,
                    "DEMO_OFFLINE_INDIC_VOICE",
                    field_provenance=prov,
                )
            )
        if not drafts:
            prov = [
                missing_field("amount_paise"),
                missing_field("supplier_name"),
                missing_field("item_summary"),
                missing_field("invoice_date"),
            ]
            drafts.append(
                ExtractionOutput(
                    CandidateFields(),
                    {p.field: p.confidence for p in prov},
                    ["amount_paise", "supplier_name", "item_summary", "invoice_date"],
                    "What amount should be recorded?",
                    pii,
                    "DEMO_OFFLINE_INDIC_VOICE",
                    field_provenance=prov,
                )
            )
        return drafts
