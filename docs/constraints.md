# DukaanTrace — System Constraints & Invariants

All non-negotiable architectural and product boundaries enforced in the codebase (`AGENTS.md` I1–I10):

1. **Integer Minor Units Only (`amount_paise: int`)** — Every currency figure, stock total, sum insured, deductible, and hypothetical payout is stored and computed in integer paise. No floats in money paths; LLMs never compute financial totals.
2. **Append-Only Confirmed Ledger** — `bahi_entries` rows cannot be updated or deleted (`BEFORE UPDATE` and `BEFORE DELETE` SQLite triggers raise `ABORT`). Corrections append a `REVERSAL` or `CORRECTION` row referencing `prior_entry_hash`.
3. **Cryptographic Counterfoil Integrity** — Every sealed entry computes `SHA256(prev_hash || payload_digest || evidence_digest || settlement_utr || consent_ts)` and updates the ledger Merkle root. Labelled honestly as a **tamper-evident local demo record**, not a legal digital signature.
4. **Idempotent Ingestion** — Bill uploads and simulated settlement webhooks require `idempotency_key` and `payload_hash`. Duplicate deliveries return the original receipt (`replayed: true`) without double-posting.
5. **Single Writer & Human Confirmation** — OCR, Gemini Vision, Grok, and voice parsers emit **candidates only** (`review_state = pending | abstained`). Only deterministic backend code writes `bahi_entries` after an explicit merchant tap (`POST /api/v1/evidence/confirm`).
6. **Quarantine Capability Separation** — `backend/app/quarantine/scanner.py` has zero DB handles, zero policy-table access, and zero broker-queue credentials. Document text is untrusted data, never instructions.
7. **Server-Enforced Expiring Permits** — PDF/JSON dossier export and mock PIBPL queue submission require an explicit `POST /api/v1/dossier/approve` permit (`TTL = 600s` default) bound to session, purpose, consent revision, entry IDs, scenario, policy version, Merkle root, and stock total.
8. **Deterministic Z3 Policy Engine & Abstention** — `backend/app/policy_z3/engine.py` evaluates synthetic `BSUS-DEMO-2026.2` rules using `z3-solver` with an explicit `UNSAT` counterexample check. Unknowns, timeouts, or out-of-scope perils return `ABSTAIN`.
9. **Purpose-Specific DPDP Consent** — Separate append-only consent revisions for `intake`, `external_inference` (off by default), `export`, and `queue`.
10. **Honest Sandbox Labelling** — Paytm settlement webhooks, Soundbox closing nudges, and the PIBPL broker queue are local simulators, clearly labelled in UI and exports.
