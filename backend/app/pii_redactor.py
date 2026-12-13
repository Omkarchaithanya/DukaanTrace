"""Deterministic PII redactor applied before any external/demo inference or logging."""

from __future__ import annotations

import re

_AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Mask Aadhaar, PAN, Indian mobile numbers, and emails.

    Returns (redacted_text, list_of_redacted_categories).
    """
    if not text:
        return "", []
    categories: list[str] = []
    out = text

    if _AADHAAR_RE.search(out):
        out = _AADHAAR_RE.sub("[REDACTED_AADHAAR]", out)
        categories.append("AADHAAR")
    if _PAN_RE.search(out):
        out = _PAN_RE.sub("[REDACTED_PAN]", out)
        categories.append("PAN")
    if _PHONE_RE.search(out):
        out = _PHONE_RE.sub("[REDACTED_PHONE]", out)
        categories.append("PHONE")
    if _EMAIL_RE.search(out):
        out = _EMAIL_RE.sub("[REDACTED_EMAIL]", out)
        categories.append("EMAIL")

    return out, categories
