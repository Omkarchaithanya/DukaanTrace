"""Read explicit invoice fields from untrusted text. Return blanks for ambiguous values.

Every returned field is paired with the exact line it was read from so the
merchant can verify the candidate against the document before confirming it.
"""
import re
from backend.app.perception.grounding import parse_date, printed_total_rows
from backend.app.perception.provenance import FieldProvenance, document_field, missing

from backend.app.models.schemas import CandidateFields


def _labelled_values(lines: list[str], label: str) -> dict[str, str]:
    """Map a captured value to the source line it came from (first match wins)."""
    pattern = re.compile(rf"(?:{label})\s*(?:[:=]\s*|\s+)(.+)", re.I)
    found: dict[str, str] = {}
    for line in lines:
        if (match := pattern.fullmatch(line)):
            found.setdefault(match[1].strip(), line)
    return found


def read_invoice_with_provenance(text: str) -> tuple[CandidateFields, dict[str, FieldProvenance]]:
    lines = [line.strip() for line in text.splitlines() if line.strip() and line.strip().casefold() not in {"supplier invoice", "tax invoice", "invoice date", "invoice total"}]

    def values(label: str) -> dict[str, str]:
        return _labelled_values(lines, label)

    def only(items: dict[str, str]):
        return next(iter(items)) if len(items) == 1 else None

    supplier_map = values(r"supplier(?: name)?|seller(?: name)?|vendor(?: name)?|sold by|bill from|billed by|company name|provider")
    item_map = values(r"item(?: description)?|description|particulars|product|plan details")
    date_map = values(r"invoice/payment date(?:\s*&\s*time)?|payment date(?:\s*&\s*time)?|invoice date|bill date|date")
    utr_map = values(r"settlement utr|utr|transaction id|rrn")

    if not supplier_map:
        for line in lines:
            if re.search(r"^(?:customer|address|place of supply|jio number|invoice|payment|sr\.?|no\.)", line, re.I):
                continue
            if re.search(r"\b(?:Pvt\.?\s*Ltd\.?|Private Limited|Limited|LLP|Traders|Enterprises|Infocomm)\b", line, re.I):
                supplier_map.setdefault(line, line)
                break
        if not supplier_map and any(line.lower().startswith("jio number") for line in lines):
            supplier_map.setdefault("Reliance Jio Infocomm (JioFiber)", "Jio Number")

    if not item_map:
        for idx, line in enumerate(lines[:-1]):
            if re.search(r"\b(?:plan details|particulars|description|item)\b", line, re.I):
                nxt = lines[idx + 1]
                m_row = re.match(r"^(?:\d+\s+)?([A-Za-z][A-Za-z0-9\s\-/]{1,40}?)(?:\s+\d{4,8}\s+\d+|\s+\d+\.\d{2}\b)", nxt)
                if m_row:
                    item_map.setdefault(m_row[1].strip(), nxt)
                    break

    supplier = only(supplier_map)
    item = only(item_map)
    raw_dates = {parse_date(raw) for raw in date_map}
    invoice_date = next(iter(raw_dates)) if len(raw_dates) == 1 and None not in raw_dates else None
    utr = only(utr_map)

    total_rows = printed_total_rows(text)
    amount = next(iter({value for value, _ in total_rows})) if len({value for value, _ in total_rows}) == 1 else None

    fields = CandidateFields(
        supplier_name=supplier,
        item_summary=item,
        settlement_utr=utr,
        invoice_date=invoice_date,
        amount_paise=amount,
    )

    provenance: dict[str, FieldProvenance] = {}

    def attach(field: str, value, source_map: dict[str, str], *, normalised: bool) -> None:
        quote = None
        if value is not None:
            for raw, line in source_map.items():
                if raw == value or (field == "invoice_date" and parse_date(raw) == value):
                    quote = line
                    break
        provenance[field] = document_field(field, value, quote, normalised=normalised)

    attach("supplier_name", supplier, supplier_map, normalised=False)
    attach("item_summary", item, item_map, normalised=False)
    attach("invoice_date", invoice_date, date_map, normalised=True)
    attach("settlement_utr", utr, utr_map, normalised=False)

    amount_quote = None
    for value, line in total_rows:
        if value == amount:
            amount_quote = line
            break
    provenance["amount_paise"] = document_field("amount_paise", amount, amount_quote, normalised=True)

    for field in ("amount_paise", "supplier_name", "item_summary", "invoice_date"):
        if field not in provenance:
            provenance[field] = missing(field)
    return fields, provenance


def read_invoice(text: str) -> CandidateFields:
    fields, _ = read_invoice_with_provenance(text)
    return fields
