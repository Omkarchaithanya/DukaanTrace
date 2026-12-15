"""Per-field provenance and a deterministic confidence rubric.

Every extracted field carries the exact source span it came from, so a merchant can
check the reader against the document before confirming a ledger entry.

The confidence numbers are **heuristic labels, not calibrated probabilities**.
They are produced by a fixed, documented rubric so that two runs of the same
document always score the same way:

``document_exact``       0.99  the value was copied from one unambiguous
                                labelled line in the document text
``document_normalised``  0.95  the value was parsed from a labelled line and
                                normalised (date format, decimal amount)
``model_quote_grounded`` 0.85  a third-party model proposed a quote that appears
                                verbatim in the document and was accepted
``demo_fixture``         0.90  a checked-in demo fixture (not a live reading)
``missing``              0.20  the field was not found and is being asked for

Invariant I5 still holds: these outputs are candidates only. Nothing here writes
to the confirmed ledger.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from backend.app.models.schemas import CandidateFields

FIELDS = ("amount_paise", "supplier_name", "item_summary", "invoice_date")

CONFIDENCE = {
    "document_exact": 0.99,
    "document_normalised": 0.95,
    "model_quote_grounded": 0.85,
    "demo_fixture": 0.90,
    "missing": 0.20,
}

RUBRIC_TEXT = (
    "Heuristic confidence labels, not calibrated probabilities: document_exact 0.99, "
    "document_normalised 0.95, model_quote_grounded 0.85, demo_fixture 0.90, missing 0.20."
)


@dataclass(frozen=True)
class FieldProvenance:
    field: str
    value: str | None
    confidence: float
    source: str
    quote: str | None

    def as_dict(self) -> dict:
        return asdict(self)


def missing(field: str) -> FieldProvenance:
    return FieldProvenance(field, None, CONFIDENCE["missing"], "missing", None)


def _as_text(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return str(value)


def document_field(field: str, value: str | None, quote: str | None, *, normalised: bool) -> FieldProvenance:
    if value is None:
        return missing(field)
    key = "document_normalised" if normalised else "document_exact"
    return FieldProvenance(field, _as_text(value), CONFIDENCE[key], "document", quote)


def model_field(field: str, value: str | None, quote: str | None) -> FieldProvenance:
    if value is None:
        return missing(field)
    return FieldProvenance(field, _as_text(value), CONFIDENCE["model_quote_grounded"], "model_quote", quote)


def fixture_field(field: str, value: str | None, quote: str | None = None) -> FieldProvenance:
    if value is None:
        return missing(field)
    return FieldProvenance(field, _as_text(value), CONFIDENCE["demo_fixture"], "demo_fixture", quote)


def provenance_for(
    fields: CandidateFields,
    provenance: dict[str, FieldProvenance] | None = None,
) -> list[FieldProvenance]:
    """Return one provenance row per required field, in a stable order."""
    provenance = provenance or {}
    rows: list[FieldProvenance] = []
    for field in FIELDS:
        row = provenance.get(field)
        if row is None:
            value = getattr(fields, field)
            if isinstance(value, int):
                value = str(value)
            row = missing(field) if value is None else document_field(field, value, None, normalised=True)
        rows.append(row)
    return rows


def confidence_map(rows: list[FieldProvenance]) -> dict[str, float]:
    return {row.field: row.confidence for row in rows}
