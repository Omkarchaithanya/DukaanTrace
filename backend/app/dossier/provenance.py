"""Resolve only evidence actually linked to a scoped counterfoil."""
import base64
import json

from backend.app.ledger.service import sha256_hex


def provenance_for(conn, entry, *, include_document=False):
    scope = (entry.merchant_id, entry.evidence_id)
    asset = conn.execute(
        "SELECT * FROM evidence_assets WHERE merchant_id=? AND evidence_id=?", scope
    ).fetchone()
    candidate = conn.execute(
        """SELECT c.* FROM confirmation_links l JOIN extracted_candidates c USING(candidate_id)
           WHERE l.entry_id=? AND c.merchant_id=? AND c.evidence_id=?""",
        (entry.entry_id, *scope),
    ).fetchone()
    if asset and not candidate:
        # Legacy records did not retain the candidate ID. A shared voice
        # source may produce several drafts, so never infer ambiguous lineage.
        matches = conn.execute(
            "SELECT * FROM extracted_candidates WHERE merchant_id=? AND evidence_id=? AND review_state='confirmed'",
            scope,
        ).fetchall()
        candidate = matches[0] if len(matches) == 1 else None
    settlement = conn.execute(
        "SELECT event_id, utr, amount_paise, status FROM settlement_events WHERE merchant_id=? AND utr=? ORDER BY created_at DESC LIMIT 1",
        (entry.merchant_id, entry.settlement_utr),
    ).fetchone()
    raw = conn.execute("SELECT original_bytes FROM source_documents WHERE evidence_id=?", (asset["evidence_id"],)).fetchone() if asset else None
    source_matches = sha256_hex(raw[0]) == entry.evidence_digest if raw else None
    return {
        "source": dict(asset) if asset else None,
        "document_available": source_matches is True,
        "source_digest_matches": source_matches,
        "candidate_id": candidate["candidate_id"] if candidate else None,
        "extracted": json.loads(candidate["candidate_json"]) if candidate else None,
        "missing_fields": json.loads(candidate["missing_fields_json"]) if candidate else [],
        "candidate_created_at": candidate["created_at"] if candidate else None,
        "settlement": dict(settlement) if settlement else None,
        **({"original_base64": base64.b64encode(raw[0]).decode("ascii")} if include_document and source_matches else {}),
    }
