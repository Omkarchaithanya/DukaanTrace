"""Deterministic Z3 SMT policy evaluator for Paytm Bahi-Sakshi.

Trust semantics (Slice 5):

* The payout formula is **defined** in the solver, never assumed.
* BSUS-R11 ("0 <= payout <= min(loss, sum insured)") is then **proved** by a
  counterexample query: Z3 is asked for any valuation in the rule domain that
  breaks the invariant. The proof only stands when that query returns UNSAT.
* If the solver cannot decide (``unknown``) or times out, the evaluator
  abstains with a service-unavailable message. It never guesses a payout.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Callable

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

SOLVER_TIMEOUT_MS = 2_000
SolverFactory = Callable[[], z3.Solver]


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


def _add_rule_definition(
    solver: z3.Solver,
    *,
    z_stock: z3.ArithRef,
    z_si: z3.ArithRef,
    z_loss: z3.ArithRef,
    z_capped: z3.ArithRef,
    z_payout: z3.ArithRef,
    z_haircut: z3.ArithRef,
) -> None:
    """Define the Average Clause arithmetic. No invariant is assumed here."""
    solver.add(z_capped == z3.If(z_loss <= z_stock, z_loss, z_stock))
    solver.add(
        z_payout
        == z3.If(
            z_stock <= z_si,
            z_capped,
            (z_capped * z_si) / z_stock,
        )
    )
    solver.add(z_haircut == z_capped - z_payout)


@lru_cache(maxsize=4)
def prove_payout_invariant(timeout_ms: int = SOLVER_TIMEOUT_MS) -> tuple[str, str]:
    """Counterexample query for BSUS-R11 over the whole rule domain.

    Returns ``(status, detail)`` where status is ``UNSAT`` (the invariant holds
    for every valuation, so the proof stands), ``SAT`` (a counterexample exists)
    or ``UNKNOWN`` (the solver could not decide; nothing may be claimed).
    """
    ctx = z3.Context()
    solver = z3.Solver(ctx=ctx)
    solver.set("timeout", timeout_ms)
    z_stock = z3.Int("stock_paise", ctx=ctx)
    z_si = z3.Int("sum_insured_paise", ctx=ctx)
    z_loss = z3.Int("loss_paise", ctx=ctx)
    z_capped = z3.Int("capped_loss_paise", ctx=ctx)
    z_payout = z3.Int("payout_paise", ctx=ctx)
    z_haircut = z3.Int("haircut_paise", ctx=ctx)

    # Domain: the same facts the evaluator accepts (stock is at least 1 paise,
    # both cover amounts and the loss are non-negative, stock is within the cap).
    solver.add(z_stock >= 1)
    solver.add(z_stock <= BSUS_MAX_RISK_PAISE)
    solver.add(z_si >= 0)
    solver.add(z_loss >= 0)
    _add_rule_definition(
        solver,
        z_stock=z_stock,
        z_si=z_si,
        z_loss=z_loss,
        z_capped=z_capped,
        z_payout=z_payout,
        z_haircut=z_haircut,
    )
    # Ask for a counterexample to BSUS-R11.
    solver.add(
        z3.Or(
            z_payout < 0,
            z_payout > z3.If(z_loss < z_si, z_loss, z_si),
        )
    )
    result = solver.check()
    if result == z3.unsat:
        return (
            "UNSAT",
            "Counterexample query 'payout < 0 OR payout > min(loss, sum_insured)' returned UNSAT "
            "over the whole BSUS-DEMO rule domain, so BSUS-R11 holds for every valuation.",
        )
    if result == z3.sat:
        model = solver.model()
        return (
            "SAT",
            f"Counterexample found: stock={model[z_stock]}, sum_insured={model[z_si]}, "
            f"loss={model[z_loss]}, payout={model[z_payout]}. BSUS-R11 does not hold.",
        )
    return ("UNKNOWN", f"Solver could not decide the BSUS-R11 counterexample query ({result}).")


def _unavailable_response(
    *,
    stock_paise: int,
    sum_insured_paise: int,
    req: PolicyEvalRequest,
    detail: str,
) -> PolicyEvalResponse:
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
        formula_text="ABSTAIN — Policy proof service unavailable. No payout is shown.",
        calculation_steps=[
            "The SMT solver did not return a definite answer for these facts.",
            detail,
            "BSUS-R08 abstention applies: no illustrative calculation is shown without a proof.",
        ],
        missing_facts=["Retry the evaluation; no figure is published while the proof service is unavailable."],
        citations=[_to_citation("BSUS-R08"), _to_citation("BSUS-R11")],
        z3_proven=False,
        z3_status="UNAVAILABLE",
        proof_detail=detail,
    )


def evaluate_policy_z3(
    *,
    stock_paise: int,
    sum_insured_paise: int,
    req: PolicyEvalRequest,
    timeout_ms: int = SOLVER_TIMEOUT_MS,
    solver_factory: SolverFactory | None = None,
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
            z3_status="NOT_APPLICABLE",
            proof_detail="Out-of-scope peril: no arithmetic proof was attempted (BSUS-R08).",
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
            z3_status="NOT_APPLICABLE",
            proof_detail="Required facts are missing, so no arithmetic proof was attempted (BSUS-R08).",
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
            z3_status="NOT_APPLICABLE",
            proof_detail="Excluded before any arithmetic: location check failed (BSUS-R06).",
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
            z3_status="NOT_APPLICABLE",
            proof_detail="Out of the rule domain (BSUS-R01 cap), so no arithmetic proof was attempted.",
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
            z3_status="NOT_APPLICABLE",
            proof_detail="No confirmed stock to value, so no arithmetic proof was attempted (BSUS-R12).",
        )

    # Z3 SMT integer-paise evaluation (isolated z3.Context per call for thread safety)
    ctx = z3.Context()
    s = (solver_factory or (lambda: z3.Solver(ctx=ctx)))()
    s.set("timeout", timeout_ms)
    z_stock = z3.Int("stock_paise", ctx=ctx)
    z_si = z3.Int("sum_insured_paise", ctx=ctx)
    z_loss = z3.Int("loss_paise", ctx=ctx)
    z_capped = z3.Int("capped_loss_paise", ctx=ctx)
    z_payout = z3.Int("payout_paise", ctx=ctx)
    z_haircut = z3.Int("haircut_paise", ctx=ctx)

    s.add(z_stock == stock_paise)
    s.add(z_si == sum_insured_paise)
    s.add(z_loss == req.loss_paise)
    _add_rule_definition(
        s,
        z_stock=z_stock,
        z_si=z_si,
        z_loss=z_loss,
        z_capped=z_capped,
        z_payout=z_payout,
        z_haircut=z_haircut,
    )

    check_res = s.check()
    if check_res == z3.unknown:
        return _unavailable_response(
            stock_paise=stock_paise,
            sum_insured_paise=sum_insured_paise,
            req=req,
            detail=(
                f"The SMT solver returned 'unknown' for these facts (timeout {timeout_ms} ms). "
                "No payout is published while the proof is undecided."
            ),
        )
    if check_res != z3.sat:
        return _unavailable_response(
            stock_paise=stock_paise,
            sum_insured_paise=sum_insured_paise,
            req=req,
            detail=f"The SMT solver returned '{check_res}' for these facts; no payout is published.",
        )

    model = s.model()
    payout_paise = model[z_payout].as_long()
    haircut_paise = model[z_haircut].as_long()
    capped_paise = model[z_capped].as_long()

    # BSUS-R11 is proved by a counterexample query over the whole rule domain.
    proof_status, proof_detail = prove_payout_invariant(timeout_ms)
    if proof_status != "UNSAT":
        return _unavailable_response(
            stock_paise=stock_paise,
            sum_insured_paise=sum_insured_paise,
            req=req,
            detail=proof_detail,
        )

    # Belt and braces: the published figure itself must respect the invariant.
    bound_paise = min(req.loss_paise, sum_insured_paise)
    if not (0 <= payout_paise <= bound_paise and payout_paise <= capped_paise):
        return _unavailable_response(
            stock_paise=stock_paise,
            sum_insured_paise=sum_insured_paise,
            req=req,
            detail=(
                f"Computed payout {payout_paise} paise falls outside the BSUS-R11 bound "
                f"[0, {bound_paise}]. No payout is published."
            ),
        )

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

    if peril_key == "electrical_short_circuit":
        # BSUS-R04 values shop stock only. Equipment has no class in this demo rule
        # set, so no equipment amount may enter the arithmetic.
        steps.append(
            "BSUS-R04 values insured shop stock only. Counter equipment is not a valued class in "
            f"{POLICY_VERSION}, so no equipment amount enters this illustration."
        )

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
        z3_status="PROVED",
        proof_detail=proof_detail,
    )
