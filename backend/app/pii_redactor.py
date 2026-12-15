"""Deterministic PII redactor applied before any external/demo inference or logging.

Patterns are intentionally conservative: each rule targets a distinctive identifier
shape or an explicit label so that invoice amounts, quantities, HSN codes and dates
survive extraction. Anything redacted here is also withheld from any third-party
model call (see ``backend.app.perception.external``).
"""

from __future__ import annotations

import re

# Context-labelled bank account first: a 12-digit account would otherwise look
# like an Aadhaar number.
_BANK_ACCOUNT_RE = re.compile(
    r"(?i)\b(?:a/c|ac(?:count)?|account)\s*(?:no\.?|number)?\s*[:#-]?\s*(\d{9,18})\b"
)
_AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]\b")
_IFSC_RE = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")
_UPI_VPA_RE = re.compile(
    r"\b[A-Za-z0-9._-]{2,}@(?:ok(?:axis|hdfcbank|icici|sbi)|paytm|ybl|ibl|upi|apl|axl)\b"
)
_CARD_RE = re.compile(r"\b(?:\d{4}[ -]){3}\d{4}\b")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def _mask_account(match: re.Match[str]) -> str:
    return match.group(0).replace(match.group(1), "[REDACTED_BANK_ACCOUNT]")


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Mask Indian identity, contact, tax and payment identifiers.

    Returns (redacted_text, list_of_redacted_categories). Categories are sorted so
    audit output is stable regardless of where each identifier appeared.
    """
    if not text:
        return "", []
    categories: list[str] = []
    out = text

    def apply(pattern: re.Pattern[str], replacement: str, category: str) -> None:
        nonlocal out
        if pattern.search(out):
            out = pattern.sub(replacement, out)
            categories.append(category)

    if _BANK_ACCOUNT_RE.search(out):
        out = _BANK_ACCOUNT_RE.sub(_mask_account, out)
        categories.append("BANK_ACCOUNT")
    # A formatted card is 16 digits; mask it before Aadhaar's 12-digit pattern.
    apply(_CARD_RE, "[REDACTED_CARD]", "CARD")
    apply(_AADHAAR_RE, "[REDACTED_AADHAAR]", "AADHAAR")
    apply(_PAN_RE, "[REDACTED_PAN]", "PAN")
    apply(_GSTIN_RE, "[REDACTED_GSTIN]", "GSTIN")
    apply(_IFSC_RE, "[REDACTED_IFSC]", "IFSC")
    apply(_UPI_VPA_RE, "[REDACTED_UPI_VPA]", "UPI_VPA")
    apply(_PHONE_RE, "[REDACTED_PHONE]", "PHONE")
    apply(_EMAIL_RE, "[REDACTED_EMAIL]", "EMAIL")

    return out, sorted(categories)
