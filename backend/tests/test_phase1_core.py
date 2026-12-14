"""Phase 1 tests: Money, Append-Only Ledger, Merkle Chain, Idempotent Webhooks, and Z3 Policy Engine."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from backend.app.db import get_connection, init_db
from backend.app.ledger.service import (
    append_bahi_entry,
    compute_inventory_totals,
    compute_net_stock_paise,
    reset_and_seed_demo,
    verify_chain,
)
from backend.app.demo_workspace import populate_tamper_copy
from backend.app.models.schemas import PolicyEvalRequest, SettlementWebhookRequest
from backend.app.money import format_inr, validate_currency, validate_paise
from backend.app.policy_z3.engine import evaluate_policy_z3
from backend.app.webhooks.service import ingest_settlement_webhook

MERCHANT_ID = "merch_lakshmi_001"


@pytest.fixture()
def db_conn(tmp_path: Path) -> sqlite3.Connection:
    db_file = tmp_path / "test_bahi.db"
    init_db(db_file)
    conn = get_connection(db_file)
    reset_and_seed_demo(conn, MERCHANT_ID)
    yield conn
    conn.close()


def test_money_integer_paise_and_formatting():
    assert format_inr(0) == "₹0.00"
    assert format_inr(15_000_000) == "₹1,50,000.00"
    assert format_inr(100_000_000) == "₹10,00,000.00"
    assert validate_currency("inr") == "INR"
    with pytest.raises(TypeError):
        validate_paise(150.50)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        validate_paise(True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        validate_paise(-100)
    with pytest.raises(ValueError):
        validate_currency("USD")


def test_append_only_triggers_block_update_and_delete(db_conn: sqlite3.Connection):
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db_conn.execute("UPDATE bahi_entries SET amount_paise = 999 WHERE seq_no = 1")
    with pytest.raises(sqlite3.DatabaseError, match="append-only"):
        db_conn.execute("DELETE FROM bahi_entries WHERE seq_no = 1")


def test_reversal_preserves_original_and_nets_stock(db_conn: sqlite3.Connection):
    assert compute_net_stock_paise(db_conn, MERCHANT_ID) == 60_000_000  # ₹6,00,000
    prior = db_conn.execute(
        "SELECT entry_hash FROM bahi_entries WHERE merchant_id = ? AND seq_no = 2",
        (MERCHANT_ID,),
    ).fetchone()
    append_bahi_entry(
        db_conn,
        merchant_id=MERCHANT_ID,
        entry_type="REVERSAL",
        amount_paise=4_200_000,  # ₹42,000 fridge return
        currency="INR",
        supplier_name="Metro Commercial Appliances (Demo)",
        item_summary="Returned faulty fridge unit",
        invoice_date="2026-12-10",
        prior_entry_hash=prior["entry_hash"],
    )
    assert compute_inventory_totals(db_conn, MERCHANT_ID) == {"stock": 60_000_000, "equipment": 20_800_000}
    rows = db_conn.execute("SELECT COUNT(*) AS c FROM bahi_entries WHERE merchant_id = ?", (MERCHANT_ID,)).fetchone()
    assert rows["c"] == 3


def test_correction_replaces_value_and_caps_returns(db_conn: sqlite3.Connection):
    original = db_conn.execute(
        "SELECT entry_hash, amount_paise FROM bahi_entries WHERE merchant_id = ? AND seq_no = 1",
        (MERCHANT_ID,),
    ).fetchone()
    assert original["amount_paise"] == 60_000_000  # ₹6,00,000 stock baseline

    correction = append_bahi_entry(
        db_conn,
        merchant_id=MERCHANT_ID,
        entry_type="CORRECTION",
        amount_paise=42_000_000,  # corrected stock value ₹4,20,000
        currency="INR",
        supplier_name="Kaveri Agro Wholesale (Demo)",
        item_summary="Corrected festive stock count",
        invoice_date="2026-12-12",
        prior_entry_hash=original["entry_hash"],
    )
    # A correction replaces the declared value; it never adds to it.
    assert compute_inventory_totals(db_conn, MERCHANT_ID) == {"stock": 42_000_000, "equipment": 25_000_000}

    # The corrected entry holds no remaining value, so it cannot also be returned.
    with pytest.raises(ValueError, match="remaining value of 0 paise"):
        append_bahi_entry(
            db_conn,
            merchant_id=MERCHANT_ID,
            entry_type="REVERSAL",
            amount_paise=1_000,
            currency="INR",
            supplier_name="Kaveri Agro Wholesale (Demo)",
            item_summary="Return against a superseded entry",
            invoice_date="2026-12-13",
            prior_entry_hash=original["entry_hash"],
        )

    reversal = append_bahi_entry(
        db_conn,
        merchant_id=MERCHANT_ID,
        entry_type="REVERSAL",
        amount_paise=2_000_000,  # ₹20,000 return against the corrected value
        currency="INR",
        supplier_name="Kaveri Agro Wholesale (Demo)",
        item_summary="Returned damaged stock",
        invoice_date="2026-12-13",
        prior_entry_hash=correction.entry_hash,
    )
    assert compute_inventory_totals(db_conn, MERCHANT_ID) == {"stock": 40_000_000, "equipment": 25_000_000}

    # Restating a return adjusts only the difference; it never restores the whole return.
    restated = append_bahi_entry(
        db_conn,
        merchant_id=MERCHANT_ID,
        entry_type="CORRECTION",
        amount_paise=1_500_000,
        currency="INR",
        supplier_name="Kaveri Agro Wholesale (Demo)",
        item_summary="Supplier confirmed only ₹15,000 was damaged",
        invoice_date="2026-12-13",
        prior_entry_hash=reversal.entry_hash,
    )
    assert restated.entry_type == "CORRECTION"
    assert compute_inventory_totals(db_conn, MERCHANT_ID) == {"stock": 39_500_000, "equipment": 25_000_000}


def test_chain_verification_and_tamper_detection(db_conn: sqlite3.Connection, tmp_path: Path):
    ok = verify_chain(db_conn, MERCHANT_ID)
    assert ok.valid is True
    assert ok.total_entries == 2

    path = tmp_path / "copy.db"
    init_db(path)
    copy = get_connection(path)
    try:
        tampered_id = populate_tamper_copy(db_conn, copy, MERCHANT_ID)
        bad = verify_chain(copy, MERCHANT_ID)
    finally:
        copy.close()
    assert verify_chain(db_conn, MERCHANT_ID).valid
    assert bad.valid is False
    assert bad.corrupted_entry_id == tampered_id


def test_webhook_idempotency_replay_posts_once(db_conn: sqlite3.Connection):
    req = SettlementWebhookRequest(
        utr="UTR20261212TEST99",
        amount_paise=18_000_000,
        currency="INR",
        status="SETTLED",
        idempotency_key="idem-test-001",
        payload_hash="74306dcef7ac1da7e3707b6c5148b84412429f5d1e90c9d998e67b4c12bf73c6",
    )
    with pytest.raises(ValueError, match="hash mismatch"):
        ingest_settlement_webhook(db_conn, merchant_id=MERCHANT_ID, payload=req.model_copy(update={"amount_paise": 1}))
    r1 = ingest_settlement_webhook(db_conn, merchant_id=MERCHANT_ID, payload=req)
    assert r1.replayed is False
    r2 = ingest_settlement_webhook(db_conn, merchant_id=MERCHANT_ID, payload=req)
    assert r2.replayed is True
    assert r2.event_id == r1.event_id
    count = db_conn.execute(
        "SELECT COUNT(*) AS c FROM settlement_events WHERE merchant_id = ? AND idempotency_key = ?",
        (MERCHANT_ID, "idem-test-001"),
    ).fetchone()["c"]
    assert count == 1


def test_z3_average_clause_and_abstention():
    # ₹10L stock vs ₹5L policy, ₹3L flood loss => ₹1.5L payout + ₹1.5L haircut
    res = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(peril="monsoon_flood", loss_paise=30_000_000, location_type="insured_premises"),
    )
    assert res.verdict == "PARTIAL"
    assert res.hypothetical_payout_paise == 15_000_000
    assert res.haircut_paise == 15_000_000
    assert res.z3_proven is True
    assert any(c.clause_id == "BSUS-R10" for c in res.citations)

    # Full cover (₹4L stock vs ₹5L policy, ₹2L fire loss => ₹2L payout)
    full = evaluate_policy_z3(
        stock_paise=40_000_000,
        sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(peril="fire", loss_paise=20_000_000, location_type="insured_premises"),
    )
    assert full.verdict == "COVERED"
    assert full.hypothetical_payout_paise == 20_000_000
    assert full.haircut_paise == 0

    # Open footpath exclusion
    excl = evaluate_policy_z3(
        stock_paise=40_000_000,
        sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(peril="monsoon_flood", loss_paise=10_000_000, location_type="open_footpath"),
    )
    assert excl.verdict == "EXCLUDED"
    assert excl.hypothetical_payout_paise == 0

    # Out-of-scope parked scooter => ABSTAIN
    abstain_scooter = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(
            peril="fire",
            loss_paise=5_000_000,
            location_type="insured_premises",
            question="Is my customer's scooter parked outside covered?",
        ),
    )
    assert abstain_scooter.verdict == "ABSTAIN"
    assert len(abstain_scooter.missing_facts) >= 1

    # Missing location => ABSTAIN
    abstain_loc = evaluate_policy_z3(
        stock_paise=100_000_000,
        sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(peril="monsoon_flood", loss_paise=10_000_000, location_type=None),
    )
    assert abstain_loc.verdict == "ABSTAIN"
    assert any("Premises location" in m for m in abstain_loc.missing_facts)


def test_z3_concurrent_thread_safety():
    from concurrent.futures import ThreadPoolExecutor

    def _run(_i: int) -> int | None:
        r = evaluate_policy_z3(
            stock_paise=100_000_000,
            sum_insured_paise=50_000_000,
            req=PolicyEvalRequest(peril="monsoon_flood", loss_paise=30_000_000, location_type="insured_premises"),
        )
        return r.hypothetical_payout_paise

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_run, range(24)))
    assert all(x == 15_000_000 for x in results)


def test_consent_revoked_blocks_ledger_writes(db_conn: sqlite3.Connection):
    db_conn.execute("UPDATE merchants SET consent_status = 'revoked' WHERE merchant_id = ?", (MERCHANT_ID,))
    db_conn.commit()
    with pytest.raises(PermissionError, match="DPDP consent"):
        append_bahi_entry(
            db_conn,
            merchant_id=MERCHANT_ID,
            entry_type="ADD_STOCK",
            amount_paise=100_000,
            currency="INR",
            supplier_name="Test",
            item_summary="Test",
            invoice_date="2026-12-12",
        )

@pytest.mark.parametrize(("stock","expected"), [(5_000_000_000, "PARTIAL"), (5_000_000_001, "ABSTAIN")])
def test_versioned_demo_enterprise_cap(stock, expected):
    result = evaluate_policy_z3(stock_paise=stock, sum_insured_paise=50_000_000,
        req=PolicyEvalRequest(peril="monsoon_flood", loss_paise=30_000_000, location_type="insured_premises"))
    assert result.policy_version == "BSUS-DEMO-2026.2"
    assert result.verdict == expected
