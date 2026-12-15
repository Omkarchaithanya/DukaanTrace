"""Strict source-span checks and integer-only invoice amount parsing."""
import re
from datetime import datetime

from backend.app.money import MAX_PAISE

TOTAL_LABEL = r"(?:grand total|invoice total|total amount payable|total amount|total payable|amount payable|amount paid|bill amount|total)"
TOTAL_LINE = re.compile(rf"^{TOTAL_LABEL}(?:\s*\([^)]*\))?\s*(?:[:=]\s*|\s+)(.+)$", re.I)
MONEY = re.compile(r"(?:INR|Rs\.?|₹)?\s*((?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})*,[0-9]{3}))(?:\.([0-9]{1,2}))?(?:\s*(?:INR|/-))?", re.I)
QUOTE_KEYS = ("supplier_quote", "item_quote", "date_quote", "total_quote", "utr_quote")


def parse_amount(raw):
    raw = raw.strip()
    labelled = TOTAL_LINE.fullmatch(raw)
    value = labelled[1] if labelled else raw
    match = MONEY.fullmatch(value.strip())
    if not match or len(match[1]) > 20:
        return None
    paise = int(match[1].replace(",", "")) * 100 + int((match[2] or "").ljust(2, "0"))
    return paise if 0 < paise <= MAX_PAISE else None


def printed_total_rows(text):
    """Labelled total lines as ``(amount_paise, source_line)`` pairs."""
    rows = []
    for line in text.splitlines():
        match = TOTAL_LINE.fullmatch(line.strip())
        if match:
            rows.append((parse_amount(match[1]), line.strip()))
    return rows


def printed_totals(text):
    amounts = set()
    for amount, _ in printed_total_rows(text):
        amounts.add(amount)
    return amounts


def parse_date(raw):
    cleaned = re.sub(r"\s+\d{1,2}:\d{2}(?::\d{2})?(?:\s*[APap][Mm])?$", "", raw.strip())
    cleaned = re.sub(r"\s*,\s*", " ", cleaned)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y", "%d-%b-%Y"):
        try:
            return datetime.strptime(cleaned, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def merge_quotes(fields, text, quotes):
    """Merge model-proposed quotes that are grounded in the document.

    Returns ``(fields, grounded, provenance_updates)``. A quote only wins when it
    appears verbatim in the document text; the update records that the value came
    from a model quote rather than a direct labelled line.
    """
    spans = {}
    for key in QUOTE_KEYS:
        value = quotes.get(key)
        if isinstance(value, str) and 0 < len(value) <= 160 and value.strip() and value in text and "[REDACTED_" not in value:
            spans[key] = value

    updates = {}
    provenance_updates = {}
    for key, target in (("supplier_quote", "supplier_name"), ("item_quote", "item_summary"),
                        ("utr_quote", "settlement_utr"), ("date_quote", "invoice_date")):
        if key in spans and getattr(fields, target) is None:
            value = spans[key]
            parsed = parse_date(value) if key == "date_quote" else value
            updates[target] = parsed
            provenance_updates[target] = (parsed, spans[key])

    quote = spans.get("total_quote", "")
    amount = parse_amount(quote)
    # A substring such as "18" inside "218.50" cannot attest an amount.
    whole_span = quote and re.search(r"(?<![\d.,])" + re.escape(quote) + r"(?![\d.,])", text)
    totals = printed_totals(text)
    if whole_span and (not totals or totals == {amount}):
        updates["amount_paise"] = amount
        provenance_updates["amount_paise"] = (amount, quote)
    else:
        updates["amount_paise"] = None
    grounded = any(k in spans and (k != "total_quote" or updates["amount_paise"] is not None)
                   and (k != "date_quote" or parse_date(spans[k]) is not None) for k in QUOTE_KEYS)
    return fields.model_copy(update=updates), grounded, provenance_updates
