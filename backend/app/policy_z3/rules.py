"""Versioned, explicitly demo-only BSUS rule table with provenance hashes."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

POLICY_VERSION = "BSUS-DEMO-2026.2"
DOCUMENT_ID = "IRDAI-BSUS-DEMO-WORDING-2026"
RULE_STATUS_LABEL = "UNVERIFIED_DEMO_RULE (Synthetic / Illustrative Only — Not an Insurer Decision)"
BSUS_MAX_RISK_PAISE = 5_000_000_000  # ₹5,00,00,000.00 (₹5 Cr)


@dataclass(frozen=True)
class PolicyRule:
    clause_id: str
    page: int
    section: str
    summary: str
    chunk_text: str

    @property
    def chunk_hash(self) -> str:
        return hashlib.sha256(
            f"{DOCUMENT_ID}|{POLICY_VERSION}|{self.clause_id}|{self.chunk_text}".encode("utf-8")
        ).hexdigest()[:16]


BSUS_RULES: dict[str, PolicyRule] = {
    "BSUS-R01": PolicyRule(
        clause_id="BSUS-R01",
        page=1,
        section="Sec 1.1 — Enterprise Eligibility",
        summary="Illustrative micro-enterprise total value at risk up to ₹5,00,00,000 (₹5 Cr).",
        chunk_text="Demo BSUS scope applies to commercial establishments with total value at risk <= INR 5,00,00,000.",
    ),
    "BSUS-R02": PolicyRule(
        clause_id="BSUS-R02",
        page=3,
        section="Sec 2.1(a) — Fire & Lightning",
        summary="Illustrative named peril: Fire & Lightning inside insured premises.",
        chunk_text="Covers physical loss or damage to insured stock and counter assets caused by Fire or Lightning.",
    ),
    "BSUS-R03": PolicyRule(
        clause_id="BSUS-R03",
        page=3,
        section="Sec 2.1(b) — Storm, Flood & Inundation",
        summary="Illustrative named peril: Monsoon flood, cyclone, storm, and inundation.",
        chunk_text="Covers physical loss or damage to insured stock caused by Storm, Cyclone, Flood, or Inundation.",
    ),
    "BSUS-R04": PolicyRule(
        clause_id="BSUS-R04",
        page=4,
        section="Sec 2.1(c) — Electrical Short-Circuit / Impact",
        summary="Illustrative named peril: Electrical short-circuit fire/damage to insured stock.",
        chunk_text="Covers accidental electrical short-circuit damage resulting in fire/loss to insured shop stock.",
    ),
    "BSUS-R05": PolicyRule(
        clause_id="BSUS-R05",
        page=6,
        section="Sec 3.1 — Insured Premises Requirement",
        summary="Property must be located inside the declared insured shop or godown.",
        chunk_text="Coverage applies only while insured stock/assets are situated inside the declared enclosed shop/godown.",
    ),
    "BSUS-R06": PolicyRule(
        clause_id="BSUS-R06",
        page=7,
        section="Sec 4.2 — Open-Yard / Footpath Exclusion",
        summary="Stock kept in open yard, pavement, or footpath outside enclosed premises is excluded.",
        chunk_text="Excludes stock stored in open yards, footpaths, or unenclosed roadside extensions.",
    ),
    "BSUS-R07": PolicyRule(
        clause_id="BSUS-R07",
        page=8,
        section="Sec 4.5 — Third-Party & Customer Property Exclusion",
        summary="Customer-owned property (e.g. parked vehicles) is out of scope of shop stock cover.",
        chunk_text="Excludes vehicles or property belonging to customers, visitors, or third parties.",
    ),
    "BSUS-R08": PolicyRule(
        clause_id="BSUS-R08",
        page=9,
        section="Sec 5.1 — Insufficient Facts Abstention",
        summary="Evaluator must abstain when peril, location, or loss amount is unknown or unverified.",
        chunk_text="No illustrative calculation may proceed when required material facts are missing or unverified.",
    ),
    "BSUS-R09": PolicyRule(
        clause_id="BSUS-R09",
        page=11,
        section="Sec 6.1 — Full Sum Insured (No Haircut)",
        summary="When confirmed stock <= sum insured, Average Clause does not reduce hypothetical payout.",
        chunk_text="If total value at risk <= sum insured, hypothetical payout = min(loss, stock) with zero haircut.",
    ),
    "BSUS-R10": PolicyRule(
        clause_id="BSUS-R10",
        page=12,
        section="Sec 6.2 — Under-Insurance Average Clause",
        summary="When confirmed stock > sum insured, hypothetical payout scales by (Sum Insured / Stock).",
        chunk_text="If Stock > Sum Insured, Payout = floor(min(Loss, Stock) * Sum Insured / Stock); Haircut = min(Loss, Stock) - Payout.",
    ),
    "BSUS-R11": PolicyRule(
        clause_id="BSUS-R11",
        page=12,
        section="Sec 6.3 — Payout Upper-Bound Invariant",
        summary="Hypothetical payout can never exceed min(loss, sum insured) or be negative.",
        chunk_text="Invariant: 0 <= hypothetical_payout_paise <= min(loss_paise, sum_insured_paise).",
    ),
    "BSUS-R12": PolicyRule(
        clause_id="BSUS-R12",
        page=14,
        section="Sec 7.1 — Pre-Loss Evidence Completeness",
        summary="Pre-loss counterfoil + settlement linkage check (settlement UTR != ownership proof).",
        chunk_text="Confirmed Bahi counterfoils establish pre-loss record; UTR alone does not prove ownership or stock on hand.",
    ),
}

COVERED_PERILS = {
    "fire": "BSUS-R02",
    "monsoon_flood": "BSUS-R03",
    "storm_cyclone": "BSUS-R03",
    "electrical_short_circuit": "BSUS-R04",
}
