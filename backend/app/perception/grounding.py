"""Strict source-span checks and integer-only invoice amount parsing."""
import re
from datetime import datetime

from backend.app.money import MAX_PAISE

TOTAL_LABEL = r"(?:grand total|invoice total|total amount|total payable|amount payable|total)"
TOTAL_LINE = re.compile(rf"^{TOTAL_LABEL}\s*(?:[:=]\s*|\s+)(.+)$", re.I)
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


def printed_totals(text):
    amounts = set()
    for line in text.splitlines():
        match = TOTAL_LINE.fullmatch(line.strip())
        if match:
            amounts.add(parse_amount(match[1]))
    return amounts


def parse_date(raw):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def merge_quotes(fields, text, quotes):
    spans = {}
    for key in QUOTE_KEYS:
        value = quotes.get(key)
        if isinstance(value, str) and 0 < len(value) <= 160 and value.strip() and value in text and "[REDACTED_" not in value:
            spans[key] = value

    updates = {}
    for key, target in (("supplier_quote", "supplier_name"), ("item_quote", "item_summary"),
                        ("utr_quote", "settlement_utr"), ("date_quote", "invoice_date")):
        if key in spans and getattr(fields, target) is None:
            value = spans[key]
            updates[target] = parse_date(value) if key == "date_quote" else value

    quote = spans.get("total_quote", "")
    amount = parse_amount(quote)
    # A substring such as "18" inside "218.50" cannot attest an amount.
    whole_span = quote and re.search(r"(?<![\d.,])" + re.escape(quote) + r"(?![\d.,])", text)
    totals = printed_totals(text)
    updates["amount_paise"] = amount if whole_span and (not totals or totals == {amount}) else None
    grounded = any(k in spans and (k != "total_quote" or updates["amount_paise"] is not None)
                   and (k != "date_quote" or parse_date(spans[k]) is not None) for k in QUOTE_KEYS)
    return fields.model_copy(update=updates), grounded
