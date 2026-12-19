# DukaanTrace — Architecture Decision Records (ADRs)

## ADR-001: Modular Monolith (FastAPI + SQLite + React/Vite)
- **Decision:** Single-process FastAPI backend with local SQLite (`data/bahi_sakshi.db`) serving a built React 19 + TypeScript + Vite SPA (`frontend/dist/`).
- **Rationale:** Zero external infrastructure dependency for hackathon judging on one laptop, while keeping clean internal module boundaries (`quarantine/`, `perception/`, `ledger/`, `policy_z3/`, `dossier/`, `webhooks/`).

## ADR-002: Integer Paise & SQLite Immutability Triggers
- **Decision:** Store all money as integer `amount_paise` and enforce ledger immutability in SQLite triggers (`BEFORE UPDATE` / `BEFORE DELETE`) rather than application-only checks.
- **Rationale:** Eliminates floating-point rounding drift and ensures accidental or buggy writes cannot mutate confirmed history.

## ADR-003: Purpose-Specific Consent & Off-by-Default External AI
- **Decision:** Split consent into four append-only purposes (`intake`, `external_inference`, `export`, `queue`) with `external_inference` disabled by default.
- **Rationale:** Aligns with DPDP opt-in principles and guarantees the app works offline with local OCR/parsers if no external API key or consent is present.

## ADR-004: Expiring Server Permits Instead of Static Public Hashes
- **Decision:** Replaced reusable public approval tokens with server-issued expiring permits (`backend/app/dossier/permits.py`) bound to session, purpose, consent revision, entry IDs, and snapshot hashes.
- **Rationale:** Prevents direct API callers from bypassing the merchant's explicit export/queue confirmation gesture.

## ADR-005: Deterministic `z3-solver` with Counterexample `UNSAT` Proof
- **Decision:** Pair concrete scenario evaluation with a negated-bound counterexample query requiring `UNSAT`, and map `unknown`/timeout to `ABSTAIN`.
- **Rationale:** Prevents overstating satisfiability as a universal proof and guarantees safe abstention when inputs or solver state are incomplete.
