"""Strict Pydantic v2 schemas for Paytm Bahi-Sakshi API and domain boundaries."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, StrictInt


class StrictSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MerchantProfile(StrictSchema):
    merchant_id: str
    display_name: str
    locale: str
    sum_insured_paise: StrictInt
    sum_insured_formatted: str
    premises_type: str
    consent_status: Literal["granted", "revoked", "absent"]
    consent_purpose: str
    consent_version: str
    consent_updated_at: str


class ConsentUpdateRequest(StrictSchema):
    consent_status: Literal["granted", "revoked"]


class CandidateFields(StrictSchema):
    entry_type: Literal["ADD_STOCK", "ADD_ASSET", "REVERSAL", "CORRECTION"] = "ADD_STOCK"
    amount_paise: StrictInt | None = Field(default=None, ge=0)
    currency: str = "INR"
    supplier_name: str | None = None
    item_summary: str | None = None
    invoice_date: str | None = None
    settlement_utr: str | None = None
    prior_entry_hash: str | None = None


class CandidateReviewResponse(StrictSchema):
    read_method: str | None = None
    read_text: str | None = None
    candidate_id: str
    evidence_id: str
    safe_filename: str
    content_digest: str
    quarantine_status: str
    review_state: Literal["pending", "abstained", "confirmed", "rejected"]
    candidate: CandidateFields
    confidence_map: dict[str, float]
    missing_fields: list[str]
    clarifying_question: str | None = None
    duplicate_of_evidence_id: str | None = None
    replayed: bool = False
    pii_redacted: list[str] = Field(default_factory=list)


class ConfirmCandidateRequest(StrictSchema):
    candidate_id: str
    amount_paise: StrictInt = Field(gt=0)
    currency: str = "INR"
    supplier_name: str = Field(min_length=1, max_length=120)
    item_summary: str = Field(min_length=1, max_length=240)
    invoice_date: str = Field(min_length=8, max_length=32)
    entry_type: Literal["ADD_STOCK", "ADD_ASSET", "REVERSAL", "CORRECTION"] = "ADD_STOCK"
    settlement_utr: str | None = None
    prior_entry_hash: str | None = None


class ManualEntryRequest(StrictSchema):
    amount_paise: StrictInt = Field(gt=0)
    currency: str = "INR"
    supplier_name: str = Field(min_length=1, max_length=120)
    item_summary: str = Field(min_length=1, max_length=240)
    invoice_date: str = Field(min_length=8, max_length=32)
    entry_type: Literal["ADD_STOCK", "ADD_ASSET", "REVERSAL", "CORRECTION"] = "ADD_STOCK"
    settlement_utr: str | None = None
    prior_entry_hash: str | None = None


class BahiEntryOut(StrictSchema):
    entry_id: str
    seq_no: int
    merchant_id: str
    entry_type: str
    amount_paise: StrictInt
    amount_formatted: str
    currency: str
    supplier_name: str
    item_summary: str
    invoice_date: str
    evidence_id: str | None
    evidence_digest: str
    prior_entry_hash: str | None
    settlement_utr: str | None
    consent_timestamp: str
    payload_digest: str
    prev_hash: str
    entry_hash: str
    merkle_root: str
    confirmed_by: str
    created_at: str


class ChainVerifyResponse(StrictSchema):
    valid: bool
    total_entries: int
    merkle_root: str
    expected_hash: str | None = None
    observed_hash: str | None = None
    corrupted_entry_id: str | None = None
    reason: str
    label: str = "Tamper-evident local demo record (not a legal digital signature)"


class SettlementWebhookRequest(StrictSchema):
    merchant_id: str | None = None
    payload_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    merchant_id: str | None = None  # Ignored in favor of trusted server session scope
    utr: str = Field(min_length=6, max_length=64)
    amount_paise: StrictInt = Field(gt=0)
    currency: str = "INR"
    status: Literal["SETTLED", "PENDING"] = "SETTLED"
    idempotency_key: str = Field(min_length=4, max_length=128)


class SettlementWebhookResponse(StrictSchema):
    event_id: str
    utr: str
    amount_paise: StrictInt
    amount_formatted: str
    replayed: bool
    disclaimer: str = "Settlement UTR confirms payment event only — NOT proof of ownership, delivery, or stock on hand."


class PolicyEvalRequest(StrictSchema):
    peril: str = Field(min_length=1, max_length=64)
    loss_paise: StrictInt | None = Field(default=None, ge=0)
    location_type: str | None = None
    asset_owner: str = "merchant"
    question: str | None = None


class ClauseCitation(StrictSchema):
    clause_id: str
    document_id: str
    policy_version: str
    page: int
    section: str
    chunk_hash: str
    status: str
    summary: str


class PolicyEvalResponse(StrictSchema):
    verdict: Literal["COVERED", "PARTIAL", "EXCLUDED", "ABSTAIN"]
    policy_version: str
    rule_status_label: str
    stock_paise: StrictInt
    stock_formatted: str
    sum_insured_paise: StrictInt
    sum_insured_formatted: str
    loss_paise: StrictInt | None
    loss_formatted: str | None
    hypothetical_payout_paise: StrictInt | None
    hypothetical_payout_formatted: str | None
    haircut_paise: StrictInt | None
    haircut_formatted: str | None
    formula_text: str
    calculation_steps: list[str]
    missing_facts: list[str]
    citations: list[ClauseCitation]
    z3_proven: bool
    disclaimer: str = "DEMO — NOT AN INSURANCE DECISION. Hypothetical illustration under synthetic BSUS-DEMO rules."


class DossierApproveRequest(StrictSchema):
    consent_updated_at: str | None = None
    entry_ids: list[str] | None = None
    approval_token: str = Field(min_length=64, max_length=64)
    peril: str = "monsoon_flood"
    loss_paise: StrictInt = Field(default=30_000_000, ge=0)
    location_type: str = "insured_premises"
