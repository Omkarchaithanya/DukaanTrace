# AGENTS.md — Paytm Bahi-Sakshi Engineering Invariants

## Project Identity
**Paytm Bahi-Sakshi** is a hackathon prototype (Theme 4: Merchant Business Cover) turning merchant-confirmed invoices, inventory evidence, and simulated settlement events into an append-only, tamper-evident Bahi ledger paired with a deterministic Z3 SMT demo policy engine and interactive Disaster Replay.
It is **not** Paytm production software, **not** an insurer, and **never** issues insurance, underwrites risk, promises coverage, settles claims, or moves money.

## Non-Negotiable Architecture Invariants
1. **Integer Minor Units (`amount_paise: int`)**: All currency amounts, stock totals, sum-insured limits, haircuts, and hypothetical payouts MUST be stored and computed in integer paise. No floats anywhere in money paths. LLMs never compute totals, ratios, or payouts.
2. **Append-Only Cross-Out Ledger**: Confirmed `bahi_entries` rows MUST NEVER be updated or deleted (`BEFORE UPDATE` and `BEFORE DELETE` SQLite triggers enforce this). Corrections MUST append a `REVERSAL` or `CORRECTION` entry referencing `prior_entry_hash`.
3. **Cryptographic Counterfoil Integrity**: Every confirmed entry seals `SHA256(prev_hash || payload_digest || evidence_digest || settlement_utr || consent_ts)` into an append-only chain with a Merkle root. Labelled honestly as a **tamper-evident local demo record** (not a legal digital signature unless a trusted timestamp/signing service is configured).
4. **Idempotent Ingestion**: Every upload and simulated settlement webhook requires an `idempotency_key` and `payload_hash`. Duplicate deliveries return the original receipt (`replayed: true`) without double-posting.
5. **Single Writer & Human Confirmation**: Extracted OCR/voice fields are **candidates** only (`review_state = pending`). Only deterministic backend services write confirmed ledger state after explicit human confirmation.
6. **Capability Separation (Quarantine)**: The untrusted-document extraction worker (`backend/app/quarantine/`) has zero DB write handles, zero policy-table access, and zero broker-queue access. Document text is untrusted data, never instructions.
7. **Hash-Bound Human Approval**: Dossier export and mock PIBPL queue submission require an approval token bound to `SHA256(merchant_id || policy_version || merkle_root || total_declared_stock_paise)`. Changing any underlying number invalidates the token.
8. **Deterministic Z3 Policy Engine & Provable Abstention**: Coverage checks and Average Clause arithmetic run deterministically in `z3-solver` with explicit rule IDs, `policy_version`, `document_id`, `page`, `section`, and `chunk_hash`. Unknown facts or out-of-scope perils MUST return `ABSTAIN` with the minimal missing-fact list.
9. **Merchant Scope & Consent Gate**: All operations resolve `merchant_id` from trusted server session/context (never trusting client-supplied IDs alone) and enforce granular DPDP demo consent before evidence ingestion or export.
10. **Honest Labelling**: Clearly label all simulated adapters (Soundbox Emulator, Paytm Settlement Webhook Simulator, Mock PIBPL Broker Queue, and demo/illustrative policy rules).

## Commands
- Backend tests: `.venv\Scripts\python.exe -m pytest backend/tests`
- Adversarial evals: `.venv\Scripts\python.exe evals/run_evals.py`
- Start backend: `.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8008`
- Start frontend: `npm --prefix frontend run dev`
