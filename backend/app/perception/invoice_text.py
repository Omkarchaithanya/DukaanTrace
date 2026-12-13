"""Read explicit invoice fields from untrusted text. Return blanks for ambiguous values."""
import re
from backend.app.perception.grounding import parse_date, printed_totals

from backend.app.models.schemas import CandidateFields



def read_invoice(text: str) -> CandidateFields:
    lines = [line.strip() for line in text.splitlines() if line.strip() and line.strip().casefold() not in {"supplier invoice", "tax invoice", "invoice date", "invoice total"}]

    def values(label: str) -> set[str]:
        pattern = re.compile(rf"(?:{label})\s*(?:[:=]\s*|\s+)(.+)", re.I)
        return {match[1].strip() for line in lines if (match := pattern.fullmatch(line))}

    def only(items):
        return next(iter(items)) if len(items) == 1 else None

    supplier = only(values(r"supplier(?: name)?|seller(?: name)?|vendor(?: name)?|sold by|bill from"))
    item = only(values(r"item(?: description)?|description|particulars|product"))
    dates = {parse_date(raw) for raw in values(r"invoice date|bill date|date")}
    return CandidateFields(supplier_name=supplier, item_summary=item,
                           settlement_utr=only(values(r"settlement utr|utr")),
                           invoice_date=only(dates), amount_paise=only(printed_totals(text)))
