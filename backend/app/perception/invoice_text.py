"""Read explicit invoice fields from untrusted text. Return blanks for ambiguous values."""
import re
from datetime import datetime

from backend.app.models.schemas import CandidateFields
from backend.app.money import MAX_PAISE


def read_invoice(text: str) -> CandidateFields:
    lines = [line.strip() for line in text.splitlines() if line.strip() and line.strip().casefold() not in {"supplier invoice", "tax invoice", "invoice date", "invoice total"}]

    def values(label: str) -> set[str]:
        pattern = re.compile(rf"(?:{label})\s*(?:[:=]\s*|\s+)(.+)", re.I)
        return {match[1].strip() for line in lines if (match := pattern.fullmatch(line))}

    def only(items):
        return next(iter(items)) if len(items) == 1 else None

    supplier = only(values(r"supplier(?: name)?|seller(?: name)?|vendor(?: name)?|sold by|bill from"))
    item = only(values(r"item(?: description)?|description|particulars|product"))
    dates = set()
    for raw in values(r"invoice date|bill date|date"):
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
            try:
                dates.add(datetime.strptime(raw, fmt).date().isoformat())
                break
            except ValueError:
                continue
        else:
            dates.add(None)

    totals = values(r"grand total|invoice total|total amount|total payable")
    if not totals:
        totals = values(r"total")
    amounts = set()
    for raw in totals:
        match = re.fullmatch(r"(?:INR|Rs\.?|₹)?\s*((?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3}))(?:\.(\d{1,2}))?(?:\s*(?:INR|/-))?", raw, re.I)
        if match and len(match[1]) <= 20:
            paise = int(match[1].replace(",", "")) * 100 + int((match[2] or "").ljust(2, "0"))
            amounts.add(paise if 0 < paise <= MAX_PAISE else None)
        else:
            amounts.add(None)
    return CandidateFields(supplier_name=supplier, item_summary=item,
                           invoice_date=only(dates), amount_paise=only(amounts))

