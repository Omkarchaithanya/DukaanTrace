"""FastAPI endpoints for Paytm Bahi-Sakshi (trusted server boundary)."""

from __future__ import annotations

import os
import json
import sqlite3
import uuid
from typing import Iterator, Annotated
from contextlib import closing
from urllib.parse import quote
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from pydantic import BaseModel, Field

from backend.app.config import settings
from backend.app.demo_workspace import COOKIE, open_demo, is_tamper_copy, parent_workspace, public_scope, public_path, workspace_access, workspace_path
from backend.app.dossier.permits import (
    PermitError,
    SESSION_COOKIE,
    build_manifest,
    issue_permit,
    queue_receipt_exists,
    validate_permit,
)
from backend.app.dossier.provenance import provenance_for
from backend.app.db import get_connection
from backend.app.dossier.exporter import (
    build_dossier_payload,
    render_counterfoil_pdf,
    render_dossier_pdf,
    submit_to_mock_pibpl_queue,
)
from backend.app.ledger.service import (
    append_bahi_entry,
    compute_inventory_totals,
    compute_net_stock_paise,
    list_bahi_entries,
    record_audit,
    require_merchant_consent,
    sha256_hex,
    utc_now_iso,
    verify_chain,
)
from backend.app.models.schemas import (
    CandidateReviewResponse,
    ConfirmCandidateRequest,
    ConsentUpdateRequest,
    DossierApproveRequest,
    DossierExportRequest,
    DossierQueueRequest,
    DossierSelectionRequest,
    ManualEntryRequest,
    MerchantProfile,
    PolicyEvalRequest,
    PolicyEvalResponse,
    SettlementWebhookRequest,
)
from backend.app.money import format_inr
from backend.app import consent as consent_service
from backend.app.pii_redactor import redact_pii
from backend.app.perception.adapters import DemoSpeechTranscriber, DemoVisionExtractor
from backend.app.perception.external import ProviderGate
from backend.app.policy_z3.engine import evaluate_policy_z3
from backend.app.policy_z3.rules import POLICY_VERSION
from backend.app.quarantine.scanner import scan_untrusted_upload
from backend.app.webhooks.service import ingest_settlement_webhook

router = APIRouter(prefix="/api/v1")

SESSION_MERCHANT_ID = "merch_lakshmi_001"
_extractor = DemoVisionExtractor()
_transcriber = DemoSpeechTranscriber()


def request_session_id(request: Request) -> str | None:
    """The server-issued browser session that a dossier permit is bound to."""
    value = request.cookies.get(SESSION_COOKIE, "")
    return value if value else None


def require_session_id(request: Request) -> str:
    session_id = request_session_id(request)
    if not session_id:
        raise HTTPException(428, "Reload the demo page before approving a dossier.")
    return session_id


def get_db() -> Iterator[sqlite3.Connection]:
    conn = get_connection(settings.db_path)
    try:
        yield conn
    finally:
        conn.close()


def active_db(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    path = workspace_path(request.cookies.get(COOKIE))
    if path:
        if is_tamper_copy(path):
            if request.method != "GET" and not request.url.path.endswith(("/demo/reset", "/demo/leave")):
                raise HTTPException(409, "This tamper rehearsal is read-only. Return to the merchant ledger first.")
            if request.method == "GET":
                check_copy_consent(path)
        with closing(get_connection(path)) as copy:
            if request.method == "GET":
                copy.execute("BEGIN")
            yield copy
    else:
        if request.method == "GET":
            conn.execute("BEGIN")
        yield conn


def get_trusted_merchant_id(request: Request) -> str:
    """Trusted server-side merchant scope (never reads client-supplied merchant_id)."""
    workspace_access(request)
    return SESSION_MERCHANT_ID


def provider_gate(conn: sqlite3.Connection, merchant_id: str) -> ProviderGate:
    """Consent-gated third-party inference with a last-moment recheck."""

    def granted() -> bool:
        return consent_service.is_granted(conn, merchant_id, "external_inference")

    return ProviderGate(
        enabled=granted(),
        recheck=granted,
        max_chars=settings.external_inference_max_chars,
    )


class VoiceIntakeRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=4000)
    locale: str = "hi-IN"


@router.get("/health")
def health():
    return {
        "status": "ok",
        "demo_mode": settings.demo_mode,
        "policy_version": POLICY_VERSION,
        "external_providers_configured": {
            "xai": bool(os.getenv("XAI_API_KEY")),
            "gemini": settings.gemini_api_key_configured,
            "sarvam": settings.sarvam_api_key_configured,
        },
        "live_integrations_enabled": bool(os.getenv("XAI_API_KEY")) and os.getenv("BAHI_LLM", "live").lower() != "off",
    }


@router.get("/merchant", response_model=MerchantProfile)
def get_merchant(
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    row = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return MerchantProfile(
        merchant_id=row["merchant_id"],
        display_name=row["display_name"],
        locale=row["locale"],
        sum_insured_paise=row["sum_insured_paise"],
        sum_insured_formatted=format_inr(int(row["sum_insured_paise"])),
        premises_type=row["premises_type"],
        consent_status=row["consent_status"],
        consent_purpose=row["consent_purpose"],
        consent_version=row["consent_version"],
        consent_updated_at=row["consent_updated_at"],
        consent_purposes=[
            {
                "purpose": state.purpose,
                "label": consent_service.LABELS[state.purpose],
                "granted": state.granted,
                "revision": state.revision,
                "updated_at": state.updated_at,
            }
            for state in consent_service.states(conn, merchant_id)
        ],
    )


@router.get("/merchant/consent/history")
def get_consent_history(
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    return {
        "merchant_id": merchant_id,
        "notice_version": consent_service.NOTICE_VERSION,
        "append_only": True,
        "history": consent_service.history(conn, merchant_id),
    }


@router.post("/merchant/consent", response_model=MerchantProfile)
def update_consent(
    body: ConsentUpdateRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    conn.execute("BEGIN IMMEDIATE")
    try:
        states = consent_service.set_status(
            conn,
            merchant_id,
            status=body.consent_status,
            purpose=body.purpose,
            actor="merchant_tap",
        )
    except (KeyError, ValueError) as exc:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    record_audit(
        conn,
        merchant_id=merchant_id,
        actor_type="merchant_tap",
        action="UPDATE_DPDP_CONSENT",
        entity_ref=merchant_id,
        outcome=body.consent_status,
        metadata={"purpose": body.purpose, "revision": max(s.revision for s in states)},
    )
    conn.commit()
    return get_merchant(conn=conn, merchant_id=merchant_id)


@router.get("/ledger")
def get_ledger(
    request: Request,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    merchant = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")
    entries = list_bahi_entries(conn, merchant_id)
    totals = compute_inventory_totals(conn, merchant_id)
    stock_paise = totals["stock"]
    chain = verify_chain(conn, merchant_id)
    candidates = conn.execute(
        """
        SELECT c.*, e.safe_filename, e.content_digest, e.quarantine_status, r.method, r.redacted_text
        FROM extracted_candidates c
        JOIN evidence_assets e ON c.evidence_id = e.evidence_id
        LEFT JOIN evidence_readings r ON r.evidence_id=e.evidence_id
        WHERE c.merchant_id = ? AND c.review_state IN ('pending', 'abstained')
        ORDER BY c.created_at DESC
        """,
        (merchant_id,),
    ).fetchall()
    settlements = conn.execute(
        "SELECT * FROM settlement_events WHERE merchant_id = ? ORDER BY created_at DESC",
        (merchant_id,),
    ).fetchall()
    pibpl_queue = conn.execute(
        "SELECT * FROM broker_dossier_queue WHERE merchant_id = ? ORDER BY created_at DESC",
        (merchant_id,),
    ).fetchall()

    triggers = conn.execute("SELECT sql FROM sqlite_master WHERE type='trigger' AND tbl_name='bahi_entries'").fetchall()
    definitions = [" ".join(row["sql"].upper().split()) for row in triggers]
    append_only = all(any(f"BEFORE {op} ON BAHI_ENTRIES" in sql and "RAISE(ABORT" in sql for sql in definitions)
                      for op in ("UPDATE", "DELETE"))
    exposure = max(0, stock_paise - merchant["sum_insured_paise"])
    return {
        "policy_version": POLICY_VERSION,
        "append_only_triggers": append_only,
        "verification_origin": settings.verification_origin or None,
        "verification_scope": public_scope(request.cookies.get(COOKIE)),
        "exposure_formatted": format_inr(exposure),
        "ratio_percent": (stock_paise * 100 // merchant["sum_insured_paise"]) if merchant["sum_insured_paise"] else None,
        "consent_status": merchant["consent_status"],
        "consent_updated_at": merchant["consent_updated_at"],
        "consent_purposes": {
            state.purpose: state.granted
            for state in consent_service.states(conn, merchant_id)
        },
        "merchant_id": merchant_id,
        "total_confirmed_equipment_paise": totals["equipment"],
        "total_confirmed_equipment_formatted": format_inr(totals["equipment"]),
        "total_confirmed_stock_paise": stock_paise,
        "total_confirmed_stock_formatted": format_inr(stock_paise),
        "sum_insured_paise": int(merchant["sum_insured_paise"]),
        "sum_insured_formatted": format_inr(int(merchant["sum_insured_paise"])),
        "chain": chain.model_dump(),
        "entries": [e.model_dump() for e in entries],
        "pending_candidates": [
            {
                "candidate_id": c["candidate_id"],
                "evidence_id": c["evidence_id"],
                "safe_filename": c["safe_filename"],
                "read_text": c["redacted_text"],
                "read_method": c["method"],
                "content_digest": c["content_digest"],
                "quarantine_status": c["quarantine_status"],
                "review_state": c["review_state"],
                "candidate": json.loads(c["candidate_json"]),
                "confidence_map": json.loads(c["confidence_map_json"]),
                "missing_fields": json.loads(c["missing_fields_json"]),
                "clarifying_question": c["clarifying_question"],
                "duplicate_of_evidence_id": c["duplicate_of_evidence_id"],
                "field_provenance": json.loads(c["field_provenance_json"] or "[]"),
                "model_assisted": bool(c["model_assisted"]),
            }
            for c in candidates
        ],
        "settlements": [
            {
                "event_id": s["event_id"],
                "utr": s["utr"],
                "amount_paise": s["amount_paise"],
                "amount_formatted": format_inr(int(s["amount_paise"])),
                "status": s["status"],
                "idempotency_key": s["idempotency_key"],
                "source_label": s["source_label"],
                "created_at": s["created_at"],
            }
            for s in settlements
        ],
        "pibpl_queue": [dict(q) for q in pibpl_queue],
    }


@router.get("/ledger/verify")
def verify_ledger_chain(
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    return verify_chain(conn, merchant_id)


@router.post("/evidence/upload", response_model=CandidateReviewResponse)
def upload_evidence(
    file: Annotated[UploadFile, File()],
    idempotency_key: Annotated[str, Form(min_length=4, max_length=128)],
    payload_hash: Annotated[str, Form(pattern=r"^[0-9a-f]{64}$")],
    image_transcript: Annotated[str, Form(max_length=32000)] = "",
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        require_merchant_consent(conn, merchant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    raw_bytes = file.file.read(settings.max_upload_bytes + 1)
    try:
        q_res = scan_untrusted_upload(file.filename or "", raw_bytes, image_transcript)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not q_res.passed:
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type="quarantine_worker",
            action="QUARANTINE_BLOCK",
            entity_ref=q_res.safe_filename,
            outcome="blocked",
            metadata={"threat_flags": q_res.threat_flags},
        )
        conn.commit()
        raise HTTPException(status_code=422, detail=q_res.reason)

    digest = sha256_hex(raw_bytes)
    if digest != payload_hash:
        raise HTTPException(422, "Upload payload hash differs from file bytes.")
    key = idempotency_key

    # Phase 1 — read-only checks. No write transaction is held while the
    # idempotency lookup or any inference runs, so a slow provider call can
    # never block another writer.
    receipt = conn.execute(
        "SELECT * FROM upload_receipts WHERE merchant_id=? AND idempotency_key=?",
        (merchant_id, key),
    ).fetchone()
    if receipt:
        if receipt["payload_hash"] != digest:
            raise HTTPException(409, "Upload key already used for different content.")
        cached = json.loads(receipt["receipt_json"])
        row = conn.execute(
            "SELECT review_state FROM extracted_candidates WHERE candidate_id=?",
            (cached.get("candidate_id"),),
        ).fetchone()
        if row is not None:
            cached["review_state"] = row["review_state"]
        return {**cached, "replayed": True}

    # Phase 2 — bounded extraction (and an optional provider call) with no write
    # transaction open. The provider gate re-checks consent immediately before
    # any transmission.
    ext_out = _extractor.extract(
        q_res.safe_filename,
        q_res.extracted_text,
        digest,
        gate=provider_gate(conn, merchant_id),
        raw_bytes=raw_bytes,
        media_type=file.content_type,
    )
    read_text, _ = redact_pii(q_res.extracted_text)
    suffix = q_res.safe_filename.lower().rsplit(".", 1)[-1]
    method = {"pdf": "PDF text layer", "png": "Local English image OCR", "jpg": "Local English image OCR",
              "jpeg": "Local English image OCR", "json": "Structured document", "txt": "Document text"}[suffix]
    if ext_out.adapter_label.startswith("DEMO_") and suffix in ("png", "jpg", "jpeg"):
        method, read_text = "Preset demo sample", ""
    elif ext_out.adapter_label == "GROUNDED_GROK":
        method = "Grok, checked against this document"
    elif ext_out.adapter_label == "GROK_UNAVAILABLE":
        method += " · Grok did not run"
    elif ext_out.adapter_label == "GROK_NO_GROUNDED_QUOTES":
        method += " · Grok returned no usable quotes"
    elif ext_out.adapter_label == "EXTERNAL_INFERENCE_NOT_APPROVED":
        method += " · third-party inference not approved"
    elif ext_out.adapter_label == "EXTERNAL_INFERENCE_CONSENT_BLOCKED":
        method += " · third-party inference consent withdrawn"

    # Phase 3 — short write transaction. Consent and idempotency are re-checked
    # here, immediately before the commit.
    conn.execute("BEGIN IMMEDIATE")
    try:
        if conn.execute(
            "SELECT consent_status FROM merchants WHERE merchant_id=?", (merchant_id,)
        ).fetchone()[0] != "granted":
            raise HTTPException(403, "Evidence consent was revoked.")
        receipt = conn.execute(
            "SELECT * FROM upload_receipts WHERE merchant_id=? AND idempotency_key=?",
            (merchant_id, key),
        ).fetchone()
        if receipt:
            if receipt["payload_hash"] != digest:
                raise HTTPException(409, "Upload key already used for different content.")
            cached = json.loads(receipt["receipt_json"])
            row = conn.execute(
                "SELECT review_state FROM extracted_candidates WHERE candidate_id=?",
                (cached.get("candidate_id"),),
            ).fetchone()
            if row is not None:
                cached["review_state"] = row["review_state"]
            conn.rollback()
            return {**cached, "replayed": True}

        # The duplicate check runs inside the write transaction so it sees the
        # latest committed state, not a snapshot from before extraction.
        dup = conn.execute(
            "SELECT evidence_id FROM evidence_assets WHERE merchant_id = ? AND content_digest = ?",
            (merchant_id, digest),
        ).fetchone()

        evidence_id = f"ev_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        conn.execute(
            """
            INSERT INTO evidence_assets (
                evidence_id, merchant_id, safe_filename, media_type, byte_size,
                content_digest, source_label, extraction_status, quarantine_status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                evidence_id,
                merchant_id,
                q_res.safe_filename,
                file.content_type or "application/octet-stream",
                len(raw_bytes),
                digest,
                "DEMO_UPLOAD",
                "extracted",
                "passed",
                now,
            ),
        )

        conn.execute("INSERT INTO source_documents VALUES (?, ?)", (evidence_id, raw_bytes))
        conn.execute("INSERT INTO evidence_readings VALUES (?, ?, ?)", (evidence_id, method, read_text[:32000]))
        review_state = "abstained" if ext_out.missing_fields else "pending"
        candidate_id = f"cand_{uuid.uuid4().hex[:12]}"
        dup_id = dup["evidence_id"] if dup else None
        question = ext_out.clarifying_question
        if dup_id:
            dup_note = f"Duplicate file detected (matches {dup_id}). Review carefully before confirming."
            question = f"{dup_note} {question}" if question else dup_note

        conn.execute(
            """
            INSERT INTO extracted_candidates (
                candidate_id, evidence_id, merchant_id, candidate_json, confidence_map_json,
                missing_fields_json, clarifying_question, duplicate_of_evidence_id, review_state, created_at,
                field_provenance_json, model_assisted
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                candidate_id,
                evidence_id,
                merchant_id,
                ext_out.candidate.model_dump_json(),
                json.dumps(ext_out.confidence_map),
                json.dumps(ext_out.missing_fields),
                question,
                dup_id,
                review_state,
                now,
                json.dumps([row.as_dict() for row in ext_out.field_provenance]),
                1 if ext_out.model_assisted else 0,
            ),
        )
        receipt = CandidateReviewResponse(
            read_method=method, read_text=read_text[:32000],
            candidate_id=candidate_id,
            evidence_id=evidence_id,
            safe_filename=q_res.safe_filename,
            content_digest=digest,
            quarantine_status="passed",
            review_state=review_state,
            candidate=ext_out.candidate,
            confidence_map=ext_out.confidence_map,
            missing_fields=ext_out.missing_fields,
            clarifying_question=question,
            duplicate_of_evidence_id=dup_id,
            pii_redacted=ext_out.pii_redacted,
            field_provenance=[row.as_dict() for row in ext_out.field_provenance],
            model_assisted=ext_out.model_assisted,
        )

        conn.execute("INSERT INTO upload_receipts VALUES (?, ?, ?, ?)", (merchant_id, key, digest, receipt.model_dump_json()))
        record_audit(conn, merchant_id=merchant_id, actor_type="demo_extractor", action="EXTRACT_CANDIDATE",
                     entity_ref=candidate_id, outcome=review_state,
                     metadata={
                         "read_method": method,
                         "pii_redacted": ext_out.pii_redacted,
                         "provider_payload_chars": ext_out.provider_payload_chars,
                     })
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return receipt


@router.post("/evidence/voice")
def ingest_voice_note(
    body: VoiceIntakeRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        require_merchant_consent(conn, merchant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    try:
        q_res = scan_untrusted_upload(f"voice_note_{body.locale}.txt", body.transcript.encode("utf-8"))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not q_res.passed:
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type="quarantine",
            action="QUARANTINE_BLOCK",
            entity_ref=q_res.safe_filename,
            outcome="blocked",
            metadata={"flags": q_res.threat_flags, "channel": "voice"},
        )
        conn.commit()
        raise HTTPException(status_code=422, detail=q_res.reason)

    drafts = _transcriber.parse_transcript(body.transcript, locale=body.locale)
    now = utc_now_iso()
    digest = sha256_hex(body.transcript.encode("utf-8"))
    evidence_id = f"ev_voice_{uuid.uuid4().hex[:10]}"
    conn.execute(
        """
        INSERT INTO evidence_assets (
            evidence_id, merchant_id, safe_filename, media_type, byte_size,
            content_digest, source_label, extraction_status, quarantine_status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            evidence_id,
            merchant_id,
            f"voice_note_{body.locale}.txt",
            "text/plain",
            len(body.transcript.encode("utf-8")),
            digest,
            "DEMO_INDIC_VOICE",
            "extracted",
            "passed",
            now,
        ),
    )
    redacted_voice, _ = redact_pii(body.transcript)
    read_method = f"Offline voice transcript parser ({body.locale})"
    conn.execute("INSERT INTO source_documents VALUES (?, ?)", (evidence_id, body.transcript.encode("utf-8")))
    conn.execute("INSERT INTO evidence_readings VALUES (?, ?, ?)", (evidence_id, read_method, redacted_voice[:32000]))
    out = []
    for d in drafts:
        candidate_id = f"cand_{uuid.uuid4().hex[:12]}"
        review_state = "abstained" if d.missing_fields else "pending"
        prov_rows = [p.as_dict() for p in d.field_provenance]
        conn.execute(
            """
            INSERT INTO extracted_candidates (
                candidate_id, evidence_id, merchant_id, candidate_json, confidence_map_json,
                missing_fields_json, clarifying_question, duplicate_of_evidence_id, review_state, created_at,
                field_provenance_json, model_assisted
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                candidate_id,
                evidence_id,
                merchant_id,
                d.candidate.model_dump_json(),
                json.dumps(d.confidence_map),
                json.dumps(d.missing_fields),
                d.clarifying_question,
                None,
                review_state,
                now,
                json.dumps(prov_rows),
                0,
            ),
        )
        out.append(
            CandidateReviewResponse(
                candidate_id=candidate_id,
                evidence_id=evidence_id,
                safe_filename=f"voice_note_{body.locale}.txt",
                content_digest=digest,
                quarantine_status="passed",
                review_state=review_state,
                candidate=d.candidate,
                confidence_map=d.confidence_map,
                missing_fields=d.missing_fields,
                clarifying_question=d.clarifying_question,
                pii_redacted=d.pii_redacted,
                read_method=read_method,
                read_text=redacted_voice[:32000],
                field_provenance=prov_rows,
                model_assisted=False,
            ).model_dump()
        )
    conn.commit()
    return {"evidence_id": evidence_id, "drafts": out}


@router.post("/candidates/{candidate_id}/reject")
def reject_candidate(
    candidate_id: str,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    conn.execute("BEGIN IMMEDIATE")
    try:
        cand = conn.execute(
            "SELECT candidate_id, evidence_id, review_state FROM extracted_candidates WHERE candidate_id = ? AND merchant_id = ?",
            (candidate_id, merchant_id),
        ).fetchone()
        if cand is None:
            raise HTTPException(status_code=404, detail="Candidate not found for this merchant")
        if cand["review_state"] == "confirmed":
            raise HTTPException(
                status_code=409,
                detail="Confirmed records cannot be discarded; append a reversal instead.",
            )
        conn.execute(
            "UPDATE extracted_candidates SET review_state = 'rejected' WHERE candidate_id = ?",
            (candidate_id,),
        )
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type="merchant",
            action="REJECT_CANDIDATE",
            entity_ref=candidate_id,
            outcome="rejected",
            metadata={"evidence_id": cand["evidence_id"]},
        )
        conn.commit()
        return {"candidate_id": candidate_id, "review_state": "rejected"}
    except HTTPException:
        conn.rollback()
        raise


@router.post("/evidence/confirm")
def confirm_candidate(
    body: ConfirmCandidateRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    conn.execute("BEGIN IMMEDIATE")
    try:
        cand = conn.execute(
            """
            SELECT c.*, e.content_digest
            FROM extracted_candidates c
            JOIN evidence_assets e ON c.evidence_id = e.evidence_id
            WHERE c.candidate_id = ? AND c.merchant_id = ?
            """,
            (body.candidate_id, merchant_id),
        ).fetchone()
        if cand is None:
            raise HTTPException(status_code=404, detail="Candidate not found for this merchant")
        if cand["review_state"] == "confirmed":
            raise HTTPException(status_code=409, detail="Candidate already confirmed")
        if cand["duplicate_of_evidence_id"]:
            dup_confirmed = conn.execute(
                "SELECT entry_id FROM bahi_entries WHERE merchant_id = ? AND evidence_id = ? LIMIT 1",
                (merchant_id, cand["duplicate_of_evidence_id"]),
            ).fetchone()
            if dup_confirmed is not None:
                raise HTTPException(
                    status_code=409,
                    detail="Duplicate evidence has already been confirmed in the ledger.",
                )

        try:
            entry = append_bahi_entry(
                conn,
                merchant_id=merchant_id,
                entry_type=body.entry_type,
                amount_paise=body.amount_paise,
                currency=body.currency,
                supplier_name=body.supplier_name,
                item_summary=body.item_summary,
                invoice_date=body.invoice_date,
                evidence_id=cand["evidence_id"],
                evidence_digest=cand["content_digest"],
                prior_entry_hash=body.prior_entry_hash,
                settlement_utr=body.settlement_utr,
                confirmed_by="merchant_tap",
                commit=False,
            )
        except (ValueError, PermissionError) as exc:
            raise HTTPException(status_code=400 if isinstance(exc, ValueError) else 403, detail=str(exc))

        conn.execute("INSERT INTO confirmation_links VALUES (?, ?)", (entry.entry_id, body.candidate_id))
        conn.execute(
            "UPDATE extracted_candidates SET review_state = 'confirmed' WHERE candidate_id = ?",
            (body.candidate_id,),
        )
        conn.commit()
        return entry
    except HTTPException:
        conn.rollback()
        raise


@router.post("/ledger/manual")
def create_manual_entry(
    body: ManualEntryRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        return append_bahi_entry(
            conn,
            merchant_id=merchant_id,
            entry_type=body.entry_type,
            amount_paise=body.amount_paise,
            currency=body.currency,
            supplier_name=body.supplier_name,
            item_summary=body.item_summary,
            invoice_date=body.invoice_date,
            prior_entry_hash=body.prior_entry_hash,
            settlement_utr=body.settlement_utr,
            confirmed_by="merchant_manual",
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/webhooks/paytm-settlement")
def receive_settlement_webhook(
    request: Request,
    body: SettlementWebhookRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        return ingest_settlement_webhook(
            conn,
            merchant_id=merchant_id,
            payload=body,
            signature_header=request.headers.get("x-paytm-signature"),
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        status = 409 if "Idempotency key reused" in str(exc) else 422
        raise HTTPException(status_code=status, detail=str(exc)) from exc


@router.post("/policy/evaluate", response_model=PolicyEvalResponse)
def evaluate_policy(
    body: PolicyEvalRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    merchant = conn.execute("SELECT * FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")
    stock_paise = compute_net_stock_paise(conn, merchant_id)
    result = evaluate_policy_z3(
        stock_paise=stock_paise,
        sum_insured_paise=int(merchant["sum_insured_paise"]),
        req=body,
    )
    record_audit(conn, merchant_id=merchant_id, actor_type="demo_policy_engine",
                 action="EVALUATE_POLICY", entity_ref=result.policy_version, outcome=result.verdict,
                 metadata={"peril": body.peril, "location": body.location_type, "loss_paise": body.loss_paise,
                           "solver_model_verified": result.z3_proven, "rules": [c.clause_id for c in result.citations]})
    conn.commit()
    return result


def _permit_error(exc: PermitError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=f"{exc.code}: {exc.message}")


@router.post("/dossier/preview")
def preview_dossier(
    body: DossierSelectionRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    """Compute the exact snapshot a human must review before approving anything."""
    try:
        manifest = build_manifest(
            conn,
            merchant_id=merchant_id,
            purpose=body.purpose,
            peril=body.peril,
            loss_paise=body.loss_paise,
            location_type=body.location_type,
            entry_ids=body.entry_ids,
        )
    except PermitError as exc:
        raise _permit_error(exc)
    if not manifest["chain_valid"]:
        raise HTTPException(409, "CHAIN_INVALID: Ledger integrity failed. Resolve it before preparing a dossier.")
    return {"manifest": manifest, "manifest_hash": manifest["manifest_hash"]}


@router.post("/dossier/approve")
def approve_dossier(
    request: Request,
    body: DossierApproveRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    """Issue a short-lived, session-bound permit after an explicit merchant gesture."""
    if body.confirm is not True:
        raise HTTPException(422, "Approval requires an explicit confirmation gesture.")
    session_id = require_session_id(request)
    try:
        conn.execute("BEGIN IMMEDIATE")
        permit = issue_permit(
            conn,
            merchant_id=merchant_id,
            session_id=session_id,
            purpose=body.purpose,
            peril=body.peril,
            loss_paise=body.loss_paise,
            location_type=body.location_type,
            entry_ids=body.entry_ids,
            observed_manifest_hash=body.observed_manifest_hash,
        )
        conn.commit()
    except PermitError as exc:
        conn.rollback()
        raise _permit_error(exc)
    except Exception:
        conn.rollback()
        raise
    return permit


@router.post("/dossier/export")
def export_dossier(
    request: Request,
    body: DossierExportRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    """Render a dossier for an approved snapshot. The permit travels in the body, never a URL."""
    session_id = require_session_id(request)
    try:
        conn.execute("BEGIN")
        manifest = validate_permit(
            conn,
            merchant_id=merchant_id,
            session_id=session_id,
            permit_id=body.permit_id,
            purpose="export",
        )
        payload = build_dossier_payload(conn, merchant_id=merchant_id, manifest=manifest)
    except PermitError as exc:
        raise _permit_error(exc)
    except PermissionError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(409, str(exc))
    finally:
        conn.rollback()
    content = (
        json.dumps(payload, ensure_ascii=False).encode()
        if body.format == "json"
        else render_dossier_pdf(payload)
    )
    return Response(
        content,
        media_type=f"application/{body.format}",
        headers={
            "Content-Disposition": f'attachment; filename="bahi_dossier.{body.format}"',
            "Cache-Control": "no-store",
        },
    )


@router.post("/dossier/submit-pibpl")
def submit_pibpl_dossier(
    request: Request,
    body: DossierQueueRequest,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    """Queue an approved dossier into the local mock broker sandbox."""
    session_id = require_session_id(request)
    try:
        conn.execute("BEGIN IMMEDIATE")
        manifest = validate_permit(
            conn,
            merchant_id=merchant_id,
            session_id=session_id,
            permit_id=body.permit_id,
            purpose="queue",
        )
        replay = queue_receipt_exists(conn, merchant_id, body.permit_id)
        if replay is not None:
            conn.rollback()
            return {
                "dossier_id": replay["dossier_id"],
                "replayed": True,
                "status": replay["status"],
                "disclaimer": (
                    "LOCAL MOCK ONLY — Not submitted to Paytm Insurance Broking Pvt. Ltd. or any insurer."
                ),
                "created_at": replay["created_at"],
                "manifest_hash": manifest["manifest_hash"],
            }
        result = submit_to_mock_pibpl_queue(
            conn, merchant_id=merchant_id, approval_id=body.permit_id, manifest=manifest
        )
        conn.commit()
        return result
    except PermitError as exc:
        conn.rollback()
        raise _permit_error(exc)
    except PermissionError as exc:
        conn.rollback()
        raise HTTPException(status_code=403, detail=str(exc))
    except ValueError as exc:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        conn.rollback()
        raise


@router.post("/demo/reset")
def demo_reset(
    response: Response,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    open_demo(response, conn, merchant_id, tamper=False)
    return {"status": "reset_complete", "merchant_id": merchant_id}


@router.post("/demo/tamper-digit")
def trigger_demo_tamper(
    response: Response,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        require_merchant_consent(conn, merchant_id)
        entry_id = open_demo(response, conn, merchant_id, tamper=True)
    except PermissionError as exc:
        raise HTTPException(403, str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"status": "tampered_for_demo", "entry_id": entry_id}


def check_copy_consent(path):
    parent = parent_workspace(path)
    if parent:
        with closing(get_connection(parent)) as source, closing(get_connection(path)) as snapshot:
            query = "SELECT consent_updated_at, consent_status FROM merchants WHERE merchant_id=?"
            live = source.execute(query, (SESSION_MERCHANT_ID,)).fetchone()
            original = snapshot.execute(query, (SESSION_MERCHANT_ID,)).fetchone()
            if not live or not original or tuple(live) != tuple(original) or live["consent_status"] != "granted":
                raise HTTPException(403, "Access restricted because the original merchant consent has changed.")


@router.post("/demo/leave")
def leave_demo(request: Request, response: Response, merchant_id: str = Depends(get_trusted_merchant_id)):
    path = workspace_path(request.cookies.get(COOKIE))
    parent = parent_workspace(path)
    if parent and workspace_path(parent.name) == parent:
        response.set_cookie(COOKIE, parent.name, httponly=True, samesite="strict", path="/api/v1")
    else:
        response.delete_cookie(COOKIE, path="/api/v1")
    return {"status":"restored"}


def verification_db(request: Request, lab: str | None = None, conn: sqlite3.Connection = Depends(get_db)):
    if lab == "ledger":
        conn.execute("BEGIN")
        yield conn
    elif lab:
        path = public_path(lab)
        if not path:
            raise HTTPException(404, "Demo workspace expired.")
        check_copy_consent(path)
        with closing(get_connection(path)) as scoped:
            scoped.execute("BEGIN")
            yield scoped
    else:
        yield from active_db(request, conn)


@router.get("/counterfoil/{entry_id}/verify")
def verify_single_counterfoil(
    entry_id: str,
    conn: sqlite3.Connection = Depends(verification_db),
):
    merchant_id = SESSION_MERCHANT_ID
    merchant = conn.execute("SELECT consent_status FROM merchants WHERE merchant_id = ?", (merchant_id,)).fetchone()
    if merchant is None:
        return {
            "status": "NOT_FOUND",
            "entry_id": entry_id,
            "reason": "Merchant record not found.",
            "disclaimer": "Tamper-evident local demo record only. Not a legal digital signature.",
        }
    if merchant["consent_status"] != "granted":
        return {
            "status": "CONSENT_REVOKED",
            "entry_id": entry_id,
            "reason": "Merchant DPDP consent is revoked or absent; verification disclosure paused.",
            "disclaimer": "Tamper-evident local demo record only.",
        }

    entries = list_bahi_entries(conn, merchant_id)
    target = next((e for e in entries if e.entry_id == entry_id), None)
    if target is None:
        return {
            "status": "NOT_FOUND",
            "entry_id": entry_id,
            "reason": "Counterfoil ID does not exist in this merchant's ledger.",
            "disclaimer": "Tamper-evident local demo record only.",
        }

    chain = verify_chain(conn, merchant_id)
    if not chain.valid:
        return {
            "status": "INTEGRITY_FAILED",
            "entry_id": target.entry_id,
            "seq_no": target.seq_no,
            "entry_type": target.entry_type,
            "entry_hash_prefix": target.entry_hash[:16],
            "merkle_root_prefix": chain.merkle_root[:16],
            "corrupted_entry_id": chain.corrupted_entry_id,
            "reason": chain.reason,
            "disclaimer": "Tamper-evident local demo record only. Integrity check failed.",
        }

    if target.entry_type == "REVERSAL" or any(e.prior_entry_hash == target.entry_hash for e in entries):
        return {
            "status": "REVERSED",
            "entry_id": target.entry_id,
            "seq_no": target.seq_no,
            "entry_type": target.entry_type,
            "entry_hash_prefix": target.entry_hash[:16],
            "merkle_root_prefix": chain.merkle_root[:16],
            "reason": "This verified record participates in an append-only cross-out or correction.",
            "disclaimer": "Tamper-evident local demo record only. Not proof of ownership or insurance eligibility.",
        }

    return {
        "status": "VERIFIED",
        "entry_id": target.entry_id,
        "seq_no": target.seq_no,
        "entry_type": target.entry_type,
        "entry_hash_prefix": target.entry_hash[:16],
        "merkle_root_prefix": chain.merkle_root[:16],
        "reason": f"Counterfoil #{target.seq_no} verified in intact SHA-256 chain from genesis.",
        "disclaimer": "Tamper-evident local demo record only. Not a legal digital signature or proof of ownership.",
    }


@router.get("/counterfoil/{entry_id}/export.json")
def export_counterfoil_json(
    entry_id: str,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        merchant = require_merchant_consent(conn, merchant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    entries = list_bahi_entries(conn, merchant_id)
    target = next((e for e in entries if e.entry_id == entry_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Counterfoil not found")
    chain = verify_chain(conn, merchant_id)
    return {
        "banner": "DEMO — NOT AN INSURANCE DECISION (DIGITAL EVIDENCE PASSPORT)",
        "merchant_id": merchant["merchant_id"],
        "merchant_name": merchant["display_name"],
        "status": verify_single_counterfoil(entry_id, conn)["status"],
        "chain_valid": chain.valid,
        "provenance": provenance_for(conn, target),
        "counterfoil": target.model_dump(),
        "disclaimer": "Tamper-evident local demo record only. Settlement UTR is payment proof only, not ownership.",
    }


@router.get("/counterfoil/{entry_id}/export.pdf")
def export_counterfoil_pdf(
    request: Request,
    entry_id: str,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    try:
        merchant = require_merchant_consent(conn, merchant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))

    entries = list_bahi_entries(conn, merchant_id)
    target = next((e for e in entries if e.entry_id == entry_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Counterfoil not found")
    origin = settings.verification_origin or str(request.base_url).rstrip("/")
    verify_url = origin + f"/counterfoil/{quote(entry_id)}/verify"
    scope = public_scope(request.cookies.get(COOKIE))
    verify_url += f"?lab={scope or 'ledger'}"
    pdf_bytes = render_counterfoil_pdf(target.model_dump(), dict(merchant), verify_single_counterfoil(entry_id, conn)["status"], verify_url)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="counterfoil_{entry_id}.pdf"'},
    )


@router.get("/counterfoil/{entry_id}/source")
def original_document(entry_id: str, conn: sqlite3.Connection = Depends(active_db), merchant_id: str = Depends(get_trusted_merchant_id)):
    passport = export_counterfoil_json(entry_id, conn, merchant_id)
    info = passport["provenance"]
    if not info["document_available"]:
        raise HTTPException(404, "No matching original file retained for this entry.")
    asset = info["source"]
    content = conn.execute("SELECT original_bytes FROM source_documents WHERE evidence_id=?", (asset["evidence_id"],)).fetchone()[0]
    media = {".pdf":"application/pdf", ".png":"image/png", ".jpg":"image/jpeg", ".jpeg":"image/jpeg"}.get(Path(asset["safe_filename"]).suffix.lower(), "text/plain")
    return Response(content, media_type=media, headers={"Content-Security-Policy":"sandbox", "X-Content-Type-Options":"nosniff", "Cache-Control":"no-store", "Content-Disposition": f"inline; filename*=UTF-8''{quote(asset['safe_filename'])}"})


@router.get("/audit")
def list_audit_events(
    limit: int = 25,
    conn: sqlite3.Connection = Depends(active_db),
    merchant_id: str = Depends(get_trusted_merchant_id),
):
    safe_limit = max(1, min(limit, 100))
    rows = conn.execute(
        "SELECT * FROM audit_events WHERE merchant_id = ? ORDER BY created_at DESC LIMIT ?",
        (merchant_id, safe_limit),
    ).fetchall()
    return {"events": [dict(r) for r in rows]}


class SoundboxTtsRequest(BaseModel):
    gap: bool = False


@router.post("/soundbox/tts")
def soundbox_tts(body: SoundboxTtsRequest):
    """Privacy-safe Soundbox audio via Sarvam bulbul:v3 when SARVAM_API_KEY is configured."""
    import base64
    import os
    import httpx

    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=503, detail="SARVAM_API_KEY is not configured.")

    text = (
        "Namaste! Your stock has crossed the demo cover limit. Review your Bahi on your phone."
        if body.gap
        else "Namaste! Your daily Bahi closing check is ready. Review your bills on your phone."
    )
    try:
        res = httpx.post(
            "https://api.sarvam.ai/text-to-speech",
            headers={"api-subscription-key": api_key},
            json={"text": text, "target_language_code": "en-IN", "model": "bulbul:v3"},
            timeout=12.0,
        )
        res.raise_for_status()
        audios = res.json().get("audios") or []
        if not audios:
            raise HTTPException(status_code=502, detail="Sarvam TTS returned empty audio.")
        wav_bytes = base64.b64decode(audios[0])
        return Response(content=wav_bytes, media_type="audio/wav", headers={"Cache-Control": "no-store"})
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Sarvam TTS unavailable: {type(exc).__name__}")
