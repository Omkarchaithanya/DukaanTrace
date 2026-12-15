"""Policy trust semantics: a real proof, fail-closed solver behaviour, honest scope.

* BSUS-R11 is proved by a counterexample query that must come back UNSAT.
* A solver that cannot decide (unknown/timeout) yields ABSTAIN + UNAVAILABLE,
  never a payout.
* The electrical scenario values shop stock only; equipment is not a valued class.
"""

from __future__ import annotations

import z3
import pytest

from backend.app.models.schemas import PolicyEvalRequest
from backend.app.policy_z3.engine import (
    evaluate_policy_z3,
    prove_payout_invariant,
)
from backend.app.policy_z3.rules import BSUS_MAX_RISK_PAISE, POLICY_VERSION


class UnknownSolver:
    """A solver that cannot decide, standing in for an unknown/timeout result."""

    def __init__(self, ctx=None):
        self.ctx = ctx

    def set(self, *args, **kwargs):
        return None

    def add(self, *args, **kwargs):
        return None

    def check(self):
        return z3.unknown

    def model(self):
        raise AssertionError("an unknown solver must never produce a model")


def _req(**kwargs) -> PolicyEvalRequest:
    base = {
        "peril": "monsoon_flood",
        "loss_paise": 30_000_000,
        "location_type": "insured_premises",
    }
    base.update(kwargs)
    return PolicyEvalRequest(**base)


def test_counterexample_query_must_be_unsat():
    status, detail = prove_payout_invariant()
    assert status == "UNSAT", detail
    assert "UNSAT" in detail and "BSUS-R11" in detail


def test_proved_response_states_the_proof_not_just_a_flag():
    result = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=_req(),
    )
    assert result.verdict == "PARTIAL"
    assert result.z3_proven is True
    assert result.z3_status == "PROVED"
    assert "Counterexample query" in result.proof_detail
    assert "UNSAT" in result.proof_detail
    assert result.hypothetical_payout_paise == 15_000_000


def test_unknown_solver_abstains_instead_of_publishing_a_payout():
    result = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=_req(),
        solver_factory=lambda: UnknownSolver(),
    )
    assert result.verdict == "ABSTAIN"
    assert result.z3_proven is False
    assert result.z3_status == "UNAVAILABLE"
    assert result.hypothetical_payout_paise is None
    assert result.hypothetical_payout_formatted is None
    assert result.haircut_paise is None
    assert "unavailable" in result.formula_text.lower()
    assert "unknown" in result.proof_detail.lower()


def test_solver_timeout_budget_is_bounded():
    # A one millisecond budget on a deliberately hard query must not raise; it may
    # only report a definite answer or fail closed.
    result = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=_req(),
        timeout_ms=1,
    )
    assert result.verdict in ("PARTIAL", "COVERED", "ABSTAIN")
    if result.verdict == "ABSTAIN":
        assert result.z3_status == "UNAVAILABLE"
        assert result.hypothetical_payout_paise is None


@pytest.mark.parametrize(
    ("stock", "sum_insured", "loss"),
    [
        (100_000_000, 50_000_000, 30_000_000),
        (60_000_000, 50_000_000, 400_000_000),
        (50_000_000, 50_000_000, 50_000_000),
        (1, 0, 1),
        (BSUS_MAX_RISK_PAISE, 1, BSUS_MAX_RISK_PAISE),
    ],
)
def test_published_payout_always_respects_the_bsus_r11_bound(stock, sum_insured, loss):
    result = evaluate_policy_z3(
        stock_paise=stock,
        sum_insured_paise=sum_insured,
        req=_req(loss_paise=loss),
    )
    if result.verdict in ("COVERED", "PARTIAL"):
        assert 0 <= result.hypothetical_payout_paise <= min(loss, sum_insured)
        assert result.haircut_paise >= 0
        assert result.hypothetical_payout_paise + result.haircut_paise == min(loss, stock)
    else:
        assert result.hypothetical_payout_paise is None


def test_electrical_scenario_values_shop_stock_only():
    result = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=_req(peril="electrical_short_circuit"),
    )
    assert result.verdict == "PARTIAL"
    # The published figure is derived from stock and sum insured only.
    assert result.hypothetical_payout_paise == 15_000_000
    assert any(
        "equipment is not a valued class" in step for step in result.calculation_steps
    ), result.calculation_steps
    assert any(c.clause_id == "BSUS-R04" for c in result.citations)


def test_policy_version_is_the_documented_demo_version():
    assert POLICY_VERSION == "BSUS-DEMO-2026.2"
