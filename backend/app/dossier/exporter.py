"""Deterministic ledger JSON & ReportLab PDF dossier exporter + Mock PIBPL Sandbox Queue."""

from __future__ import annotations

import base64
import io
from pypdf import PdfWriter
import json
import sqlite3
import hashlib

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from xml.sax.saxutils import escape
from backend.app.dossier.provenance import provenance_for
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from backend.app.ledger.service import (
    compute_approval_token,
    compute_net_stock_paise,
    list_bahi_entries,
    record_audit,
    require_merchant_consent,
    utc_now_iso,
    verify_chain,
)
from backend.app.models.schemas import PolicyEvalRequest
from backend.app.money import format_inr
from backend.app.policy_z3.engine import evaluate_policy_z3
from backend.app.policy_z3.rules import POLICY_VERSION


def build_dossier_payload(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    peril: str = "monsoon_flood",
    loss_paise: int = 30_000_000,
    location_type: str = "insured_premises",
    entry_ids: list[str] | None = None,
) -> dict:
    merchant = require_merchant_consent(conn, merchant_id)
    entries = list_bahi_entries(conn, merchant_id)
    if entry_ids is not None:
        selected = set(entry_ids)
        entries = [entry for entry in entries if entry.entry_id in selected]
        if not entries or len(entries) != len(selected):
            raise ValueError("Selected counterfoils are unavailable in this merchant workspace.")
    chain = verify_chain(conn, merchant_id)
    stock_paise = compute_net_stock_paise(conn, merchant_id)
    eval_res = evaluate_policy_z3(
        stock_paise=stock_paise,
        sum_insured_paise=int(merchant["sum_insured_paise"]),
        req=PolicyEvalRequest(peril=peril, loss_paise=loss_paise, location_type=location_type),
    )
    expected_token = compute_approval_token(
        merchant_id=merchant_id,
        policy_version=POLICY_VERSION,
        merkle_root=chain.merkle_root,
        total_declared_stock_paise=stock_paise,
    )
    snapshot_at = max([merchant["consent_updated_at"], *(entry.created_at for entry in entries)])
    return {
        "banner": "DEMO — NOT AN INSURANCE DECISION (SANDBOX DOSSIER ONLY)",
        "generated_at": snapshot_at,
        "snapshot_at": snapshot_at,
        "merchant": {
            "merchant_id": merchant["merchant_id"],
            "display_name": merchant["display_name"],
            "consent_status": merchant["consent_status"],
            "consent_version": merchant["consent_version"],
            "consent_updated_at": merchant["consent_updated_at"],
            "sum_insured_paise": int(merchant["sum_insured_paise"]),
            "sum_insured_formatted": format_inr(int(merchant["sum_insured_paise"])),
        },
        "ledger_summary": {
            "total_confirmed_stock_paise": stock_paise,
            "total_confirmed_stock_formatted": format_inr(stock_paise),
            "entry_count": chain.total_entries,
            "selected_entry_count": len(entries),
            "merkle_root": chain.merkle_root,
            "chain_valid": chain.valid,
            "integrity_label": chain.label,
        },
        "expected_approval_token": expected_token,
        "entries": [e.model_dump() for e in entries],
        "verification": chain.model_dump(),
        "evidence": {e.entry_id: provenance_for(conn, e, include_document=True) for e in entries},
        "policy_evaluation": eval_res.model_dump(),
        "unresolved_items": eval_res.missing_facts,
    }


def submit_to_mock_pibpl_queue(
    conn: sqlite3.Connection,
    *,
    merchant_id: str,
    approval_token: str,
    peril: str,
    loss_paise: int,
    location_type: str,
    entry_ids: list[str] | None = None,
) -> dict:
    payload = build_dossier_payload(
        conn,
        merchant_id=merchant_id,
        peril=peril,
        loss_paise=loss_paise,
        location_type=location_type, entry_ids=entry_ids,
    )
    if not payload["ledger_summary"]["chain_valid"]:
        raise ValueError("Cannot submit dossier: Bahi Merkle chain failed integrity verification.")
    if approval_token != payload["expected_approval_token"]:
        raise ValueError(
            "Hash-bound approval token is invalid or stale (stock/merkle_root changed after approval). Please re-confirm."
        )

    selection = sorted(entry["entry_id"] for entry in payload["entries"])
    scope = [merchant_id, approval_token, payload["merchant"]["consent_updated_at"],
             selection, peril, loss_paise, location_type]
    digest = hashlib.sha256(json.dumps(scope, separators=(",", ":")).encode()).hexdigest()
    dossier_id = f"pibpl_demo_{digest}"
    existing = conn.execute(
        "SELECT created_at FROM broker_dossier_queue WHERE merchant_id=? AND dossier_id=?",
        (merchant_id, dossier_id),
    ).fetchone()
    now = existing["created_at"] if existing else utc_now_iso()
    if existing is None:
        conn.execute(
            """
            INSERT INTO broker_dossier_queue (
                dossier_id, merchant_id, policy_version, merkle_root,
                total_stock_paise, approval_token, evaluation_json, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                dossier_id,
                merchant_id,
                POLICY_VERSION,
                payload["ledger_summary"]["merkle_root"],
                payload["ledger_summary"]["total_confirmed_stock_paise"],
                approval_token,
                json.dumps({**payload["policy_evaluation"], "entry_ids": [e["entry_id"] for e in payload["entries"]]}),
                "QUEUED_IN_MOCK_PIBPL_SANDBOX",
                now,
            ),
        )
        record_audit(
            conn,
            merchant_id=merchant_id,
            actor_type="merchant_tap",
            action="SUBMIT_MOCK_PIBPL_DOSSIER",
            entity_ref=dossier_id,
            outcome="queued_sandbox",
        )
        conn.commit()
    return {
        "dossier_id": dossier_id,
        "replayed": existing is not None,
        "status": "QUEUED_IN_MOCK_PIBPL_SANDBOX",
        "disclaimer": "LOCAL MOCK ONLY — Not submitted to Paytm Insurance Broking Pvt. Ltd. or any insurer.",
        "created_at": now,
        "approval_token": approval_token,
    }


def render_dossier_pdf(payload: dict) -> bytes:
    """Render server-validated dossier payload into a paginated ReportLab PDF."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="DukaanTrace Demo Dossier", invariant=1)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("<b>DEMO — NOT AN INSURANCE DECISION (SANDBOX DOSSIER)</b>", styles["Title"]),
        Spacer(1, 8),
        Paragraph(
            f"<b>Merchant:</b> {payload['merchant']['display_name']} ({payload['merchant']['merchant_id']})<br/>"
            f"<b>Snapshot timestamp:</b> {payload['snapshot_at']}<br/>"
            f"<b>DPDP Consent:</b> {payload['merchant']['consent_status']} ({payload['merchant']['consent_version']})<br/>"
            f"<b>Confirmed Stock:</b> {payload['ledger_summary']['total_confirmed_stock_formatted'].replace('₹', 'INR ')} | "
            f"<b>Sum Insured:</b> {payload['merchant']['sum_insured_formatted'].replace('₹', 'INR ')}<br/>"
            f"<b>Merkle Root:</b> {payload['ledger_summary']['merkle_root']}<br/>"
            f"<b>Chain Status:</b> {'VERIFIED' if payload['ledger_summary']['chain_valid'] else 'TAMPER DETECTED'} "
            f"({payload['ledger_summary']['integrity_label']})",
            styles["Normal"],
        ),
        Spacer(1, 12),
        Paragraph("<b>Confirmed Bahi Counterfoil Entries</b>", styles["Heading2"]),
    ]

    table_data = [["Seq", "Type", "Supplier & Item", "Amount", "UTR (Payment Only)"]]
    for e in payload["entries"]:
        table_data.append(
            [
                str(e["seq_no"]),
                e["entry_type"],
                Paragraph(escape(f"{e['supplier_name']} — {e['item_summary']}"), styles["BodyText"]),
                e["amount_formatted"].replace("₹", "INR "),
                e["settlement_utr"] or "—",
            ]
        )
    t = Table(table_data, colWidths=[30, 68, 220, 85, 110])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#002970")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.extend([t, Spacer(1, 12)])

    for entry in payload["entries"]:
        info = payload["evidence"][entry["entry_id"]]
        source = info["source"]
        story.append(Paragraph(escape(f"Counterfoil #{entry['seq_no']} • {entry['entry_id']}"), styles["Heading3"]))
        for line in [f"Source: {source['safe_filename'] if source else 'Manual or seed entry'}",
                     f"Confirmed: {entry['created_at']} by {entry['confirmed_by']}",
                     f"Evidence digest: {entry['evidence_digest']}", f"Entry hash: {entry['entry_hash']}",
                     f"Linked candidate: {info['candidate_id'] or 'Unavailable'}",
                     f"Settlement event: {(info['settlement'] or {}).get('event_id', 'No matching event')}"]:
            story.append(Paragraph(escape(line), styles["Normal"]))
    pe = payload["policy_evaluation"]
    story.append(Paragraph(f"<b>Z3 Policy Evaluation ({pe['policy_version']})</b>", styles["Heading2"]))
    story.append(
        Paragraph(
            f"<b>Rule Status:</b> {pe['rule_status_label']}<br/>"
            f"<b>Verdict:</b> {pe['verdict']}<br/>"
            f"<b>Formula:</b> {pe['formula_text']}<br/>"
            f"<b>Hypothetical Payout:</b> {pe['hypothetical_payout_formatted'] or 'ABSTAIN'} | "
            f"<b>Haircut:</b> {pe['haircut_formatted'] or '—'}<br/>"
            f"<b>Disclaimer:</b> {pe['disclaimer']}",
            styles["Normal"],
        )
    )

    def _footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(40, 24, "DEMO — NOT AN INSURANCE DECISION | DukaanTrace Prototype")
        canvas.drawRightString(555, 24, f"Page {_doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    # Preserve original source files as attachments, including non-PDF evidence.
    documents = {info["source"]["evidence_id"]: info for info in payload["evidence"].values() if info.get("original_base64")}
    if documents:
        writer = PdfWriter(clone_from=io.BytesIO(buf.getvalue()))
        for key, info in documents.items():
            writer.add_attachment(f"{key}_{info['source']['safe_filename']}", base64.b64decode(info["original_base64"]))
        out = io.BytesIO()
        writer.write(out)
        return out.getvalue()
    return buf.getvalue()


def render_counterfoil_pdf(entry: dict, merchant: dict, status: str, verify_url: str) -> bytes:
    """Produce a printable landscape passport from the same verified record."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), topMargin=38, bottomMargin=32,
                            leftMargin=44, rightMargin=44, title="DukaanTrace Digital Evidence Passport")
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#002970")
    def field(label, value):
        return Paragraph(f"<b>{escape(label)}</b><br/>{escape(str(value)).replace('₹', 'INR ')}", styles["BodyText"])

    qr = QrCodeWidget(verify_url)
    drawing = Drawing(92, 92)
    drawing.add(qr)
    heading = Paragraph("DukaanTrace<br/><font size='15'>Digital Evidence Passport</font>", styles["Title"])
    seal = "SEALED IN BAHI" if status == "VERIFIED" else status.replace("_", " ")
    story = [Table([[heading, field("Verification", seal), drawing]], colWidths=[390, 215, 95]), Spacer(1, 6)]
    rows = [
        [field("Merchant", merchant["display_name"]), field("Counterfoil", entry["entry_id"]), field("Sequence", entry["seq_no"])],
        [field("Supplier", entry["supplier_name"]), field("Item", entry["item_summary"]), field("Confirmed amount", entry["amount_formatted"])],
        [field("Entry type", entry["entry_type"]), field("Invoice date", entry["invoice_date"]), field("Confirmed by", entry["confirmed_by"])],
        [field("Confirmation timestamp", entry["created_at"]), field("Payment reference", entry["settlement_utr"] or "None linked"), field("Merchant ID", merchant["merchant_id"])],
    ]
    table = Table(rows, colWidths=[240, 260, 200], style=[
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#F4F8FC")),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#DCE8F2")), ("VALIGN",(0,0),(-1,-1),"TOP")])
    story.extend([table, Spacer(1, 10)])
    for label, key in [("Evidence digest", "evidence_digest"), ("Previous hash", "prev_hash"), ("Entry hash", "entry_hash"), ("Merkle root at seal", "merkle_root")]:
        story.append(Paragraph(f"<b>{label}</b>  <font name='Courier' size='8'>{entry[key]}</font>", styles["Normal"]))
    story.extend([Spacer(1, 10), Paragraph("Tamper-evident local demo record. A UTR identifies a payment reference. This demo does not establish ownership, a legal digital signature or an insurance decision.", styles["Normal"])])
    def frame(canvas, _doc):
        canvas.setStrokeColor(colors.HexColor("#007BC4"))
        canvas.roundRect(20, 20, landscape(A4)[0]-40, landscape(A4)[1]-40, 12)
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    return buf.getvalue()

