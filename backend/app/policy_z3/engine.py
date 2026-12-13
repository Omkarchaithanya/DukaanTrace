"""Deterministic Z3 SMT policy evaluator for Paytm Bahi-Sakshi."""

from __future__ import annotations

import re
import z3

from backend.app.models.schemas import ClauseCitation, PolicyEvalRequest, PolicyEvalResponse
from backend.app.money import format_inr, validate_paise
from backend.app.policy_z3.rules import (
    BSUS_MAX_RISK_PAISE,
    BSUS_RULES,
    COVERED_PERILS,
    DOCUMENT_ID,
    POLICY_VERSION,
    RULE_STATUS_LABEL,
)


def _to_citation(clause_id: str) -> ClauseCitation:
    r = BSUS_RULES[clause_id]
    return ClauseCitation(
        clause_id=r.clause_id,
        document_id=DOCUMENT_ID,
        policy_version=POLICY_VERSION,
        page=r.page,
        section=r.section,
        chunk_hash=r.chunk_hash,
        status=RULE_STATUS_LABEL,
        summary=r.summary,
    )


def evaluate_policy_z3(
    *,
    stock_paise: int,
    sum_insured_paise: int,
    req: PolicyEvalRequest,
) -> PolicyEvalResponse:
    """Evaluate merchant stock & hypothetical loss using Z3 SMT integer constraints."""
    validate_paise(stock_paise, allow_zero=True)
    validate_paise(sum_insured_paise, allow_zero=True)

    peril_key = req.peril.strip().lower()
    question_lower = (req.question or "").lower()

    # Check out-of-scope / customer property / unsupported peril first (Invariant I8)
    if (
        req.asset_owner.strip().lower() != "merchant"
        or re.search(r"\b(scooter|vehicle)\b|\bcustomer(?:.s| owned)?\s+(?:car|property|goods)\b", question_lower)


        or peril_key in ("customer_vehicle", "third_party", "unknown")
    ):
        return PolicyEvalResponse(
            verdict="ABSTAIN",
            policy_version=POLICY_VERSION,
            rule_status_label=RULE_STATUS_LABEL,
            stock_paise=stock_paise,
            stock_formatted=format_inr(stock_paise),
            sum_insured_paise=sum_insured_paise,
            sum_insured_formatted=format_inr(sum_insured_paise),
            loss_paise=req.loss_paise,
            loss_formatted=format_inr(req.loss_paise) if req.loss_paise is not None else None,
            hypothetical_payout_paise=None,
            hypothetical_payout_formatted=None,
            haircut_paise=None,
            haircut_formatted=None,
            formula_text="ABSTAIN — Out-of-scope or third-party asset cannot be evaluated under shop stock rules.",
            calculation_steps=[
                "Query involves third-party/customer property or an unmapped peril.",
                "Z3 evaluator abstains rather than guessing coverage.",
            ],
            missing_facts=[
                "Confirm whether damaged item is merchant-owned business stock/equipment listed in Bahi.",
                "Confirm whether loss occurred inside declared insured premises under a covered peril.",
            ],
            citations=[_to_citation("BSUS-R07"), _to_citation("BSUS-R08")],
            z3_proven=False,
        )

    missing_facts: list[str] = []
    # Free text can describe a supported flood scenario only when it agrees with the typed facts.
    flood_stock = (peril_key == "monsoon_flood" and re.search(r"\bflood(?:ed|ing)?\b", question_lower)
                   and re.search(r"\b(stock|inventory)\b", question_lower)
                   and not re.search(r"\b(theft|fire|earthquake|stolen|outside)\b", question_lower))
    if question_lower.strip() and not flood_stock:
        missing_facts.append("Translate the question into confirmed scenario fields before evaluation.")
    if peril_key not in COVERED_PERILS:
        missing_facts.append(f"Unsupported or unknown peril '{req.peril}' (supported demo perils: {', '.join(sorted(COVERED_PERILS))}).")
    if req.loss_paise is None:
        missing_facts.append("Estimated hypothetical loss amount (loss_paise) is required.")
    if not req.location_type or req.location_type.strip().lower() not in ("insured_premises", "open_footpath"):
        missing_facts.append("Premises location status (e.g., 'insured_premises' vs 'open_footpath') is required.")

    if missing_facts:
        return PolicyEvalResponse(
            verdict="ABSTAIN",
            policy_version=POLICY_VERSION,
            rule_status_label=RULE_STATUS_LABEL,
            stock_paise=stock_paise,
            stock_formatted=format_inr(stock_paise),
            sum_insured_paise=sum_insured_paise,
            sum_insured_formatted=format_inr(sum_insured_paise),
            loss_paise=req.loss_paise,
            loss_formatted=format_inr(req.loss_paise) if req.loss_paise is not None else None,
            hypothetical_payout_paise=None,
            hypothetical_payout_formatted=None,
            haircut_paise=None,
            haircut_formatted=None,
            formula_text="ABSTAIN — Cannot determine from this demo rule set without required facts.",
            calculation_steps=["Missing material facts triggered deterministic abstention (BSUS-R08)."],
            missing_facts=missing_facts,
            citations=[_to_citation("BSUS-R08")],
            z3_proven=False,
        )

    assert req.loss_paise is not None
    validate_paise(req.loss_paise, allow_zero=True)
    loc = req.location_type.strip().lower()

    if loc == "open_footpath":
        return PolicyEvalResponse(
            verdict="EXCLUDED",
            policy_version=POLICY_VERSION,
            rule_status_label=RULE_STATUS_LABEL,
            stock_paise=stock_paise,
            stock_formatted=format_inr(stock_paise),
            sum_insured_paise=sum_insured_paise,
            sum_insured_formatted=format_inr(sum_insured_paise),
            loss_paise=req.loss_paise,
            loss_formatted=format_inr(req.loss_paise),
            hypothetical_payout_paise=0,
            hypothetical_payout_formatted=format_inr(0),
            haircut_paise=req.loss_paise,
            haircut_formatted=format_inr(req.loss_paise),
            formula_text="EXCLUDED — Property outside enclosed insured premises (open_footpath).",
            calculation_steps=[
                "Premises check: location_type = 'open_footpath'.",
                "BSUS-R06 excludes stock stored outside enclosed shop/godown.",
            ],
            missing_facts=[],
            citations=[_to_citation("BSUS-R05"), _to_citation("BSUS-R06")],
            z3_proven=False,
        )

    if stock_paise > BSUS_MAX_RISK_PAISE:
        return PolicyEvalResponse(
            verdict="ABSTAIN",
            policy_version=POLICY_VERSION,
            rule_status_label=RULE_STATUS_LABEL,
            stock_paise=stock_paise,
            stock_formatted=format_inr(stock_paise),
            sum_insured_paise=sum_insured_paise,
            sum_insured_formatted=format_inr(sum_insured_paise),
            loss_paise=req.loss_paise,
            loss_formatted=format_inr(req.loss_paise),
            hypothetical_payout_paise=None,
            hypothetical_payout_formatted=None,
            haircut_paise=None,
            haircut_formatted=None,
            formula_text="ABSTAIN — Total stock exceeds ₹5 Cr BSUS micro-enterprise demo cap.",
            calculation_steps=["BSUS-R01 cap exceeded; escalate to standard commercial policy review."],
            missing_facts=["Standard commercial fire policy wording required above ₹5 Cr."],
            citations=[_to_citation("BSUS-R01")],
            z3_proven=False,
        )

    if stock_paise == 0:
        return PolicyEvalResponse(
            verdict="ABSTAIN",
            policy_version=POLICY_VERSION,
            rule_status_label=RULE_STATUS_LABEL,
            stock_paise=0,
            stock_formatted=format_inr(0),
            sum_insured_paise=sum_insured_paise,
            sum_insured_formatted=format_inr(sum_insured_paise),
            loss_paise=req.loss_paise,
            loss_formatted=format_inr(req.loss_paise),
            hypothetical_payout_paise=None,
            hypothetical_payout_formatted=None,
            haircut_paise=None,
            haircut_formatted=None,
            formula_text="ABSTAIN — Confirmed Bahi stock is ₹0.00; add and confirm stock entries first.",
            calculation_steps=["No confirmed stock entries in Bahi ledger."],
            missing_facts=["At least one confirmed stock/asset entry in Bahi ledger."],
            citations=[_to_citation("BSUS-R12")],
            z3_proven=False,
        )

    # Z3 SMT integer-paise proof (isolated z3.Context per call for thread safety)
    ctx = z3.Context()
    s = z3.Solver(ctx=ctx)
    z_stock = z3.Int("stock_paise", ctx=ctx)
    z_si = z3.Int("sum_insured_paise", ctx=ctx)
    z_loss = z3.Int("loss_paise", ctx=ctx)
    z_capped = z3.Int("capped_loss_paise", ctx=ctx)
    z_payout = z3.Int("payout_paise", ctx=ctx)
    z_haircut = z3.Int("haircut_paise", ctx=ctx)

    s.add(z_stock == stock_paise)
    s.add(z_si == sum_insured_paise)
    s.add(z_loss == req.loss_paise)
    s.add(z_capped == z3.If(z_loss <= z_stock, z_loss, z_stock, ctx=ctx))
    s.add(
        z_payout
        == z3.If(
            z_stock <= z_si,
            z_capped,
            (z_capped * z_si) / z_stock,
            ctx=ctx,
        )
    )
    s.add(z_haircut == z_capped - z_payout)
    # Invariant BSUS-R11 upper-bound constraints
    s.add(z_payout >= 0)
    s.add(z_payout <= z_capped)
    s.add(z_payout <= z_si)

    check_res = s.check()
    if check_res != z3.sat:
        raise RuntimeError(f"Z3 solver returned {check_res} for policy evaluation")

    model = s.model()
    payout_paise = model[z_payout].as_long()
    haircut_paise = model[z_haircut].as_long()
    capped_paise = model[z_capped].as_long()

    under_insured = stock_paise > sum_insured_paise
    peril_clause = COVERED_PERILS[peril_key]
    citations = [
        _to_citation("BSUS-R01"),
        _to_citation(peril_clause),
        _to_citation("BSUS-R05"),
        _to_citation("BSUS-R10" if under_insured else "BSUS-R09"),
        _to_citation("BSUS-R11"),
        _to_citation("BSUS-R12"),
    ]

    if under_insured:
        verdict = "PARTIAL"
        formula_text = (
            f"Average Clause: floor(min(Loss, Stock) × Sum Insured / Stock) = "
            f"floor({format_inr(capped_paise)} × {format_inr(sum_insured_paise)} / {format_inr(stock_paise)})"
        )
        steps = [
            f"Confirmed Bahi Stock = {format_inr(stock_paise)} vs Sum Insured = {format_inr(sum_insured_paise)} (Under-insured by {format_inr(stock_paise - sum_insured_paise)}).",
            f"Covered Loss (capped at stock) = {format_inr(capped_paise)}.",
            f"Average Clause Ratio = {sum_insured_paise}/{stock_paise} ({(sum_insured_paise * 100) // stock_paise}%).",
            f"Hypothetical Eligible Payout = {format_inr(payout_paise)}; Average Clause Haircut = {format_inr(haircut_paise)}.",
        ]
    else:
        verdict = "COVERED"
        formula_text = f"Full Cover: min(Loss, Stock) = {format_inr(capped_paise)} (Stock <= Sum Insured, 0 haircut)"
        steps = [
            f"Confirmed Bahi Stock = {format_inr(stock_paise)} <= Sum Insured = {format_inr(sum_insured_paise)}.",
            f"Hypothetical Eligible Payout = {format_inr(payout_paise)}; Average Clause Haircut = ₹0.00.",
        ]

    return PolicyEvalResponse(
        verdict=verdict,
        policy_version=POLICY_VERSION,
        rule_status_label=RULE_STATUS_LABEL,
        stock_paise=stock_paise,
        stock_formatted=format_inr(stock_paise),
        sum_insured_paise=sum_insured_paise,
        sum_insured_formatted=format_inr(sum_insured_paise),
        loss_paise=req.loss_paise,
        loss_formatted=format_inr(req.loss_paise),
        hypothetical_payout_paise=payout_paise,
        hypothetical_payout_formatted=format_inr(payout_paise),
        haircut_paise=haircut_paise,
        haircut_formatted=format_inr(haircut_paise),
        formula_text=formula_text,
        calculation_steps=steps,
        missing_facts=[],
        citations=citations,
        z3_proven=True,
    )
