<div align="center">
  <img src="docs/banner.jpg" alt="DukaanTrace — A local-first evidence ledger for Indian merchants" width="100%">
  <p>
    <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
    <img src="https://img.shields.io/badge/React-19%20%2B%20TypeScript-61DAFB?style=flat-square&logo=react&logoColor=111" alt="React 19 + TypeScript">
    <img src="https://img.shields.io/badge/FastAPI-SQLite-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI + SQLite">
    <img src="https://img.shields.io/badge/Policy%20Engine-Z3%20SMT-4F46E5?style=flat-square" alt="Z3 SMT">
    <img src="https://img.shields.io/badge/Tests-95%20Passed-059669?style=flat-square" alt="95 Tests Passed">
    <img src="https://img.shields.io/badge/Offline%20Evals-28%2F28%20Passed-0284C7?style=flat-square" alt="28/28 Evals">
  </p>
  <p>
    <a href="#features">Features</a> ·
    <a href="#architecture">Architecture</a> ·
    <a href="#tech-stack">Tech Stack</a> ·
    <a href="#quickstart">Quickstart</a> ·
    <a href="#verification">Verification</a> ·
    <a href="docs/STAGE1_SUBMISSION.md">Stage 1 Proposal</a> ·
    <a href="docs/CASE_STUDY.md">Case Study</a>
  </p>
</div>

**DukaanTrace** (codename *Paytm Bahi-Sakshi*) is a local-first merchant evidence ledger and insurance-readiness prototype built for the **Paytm Build for India AI Hackathon (Theme 4 · Merchant Business Cover)**.

> **"Evidence before the loss. A clear explanation before the decision."**

Small retail merchants often discover at claim time that flat sum-insured policies trigger Average Clause haircuts and missing-bill disputes. DukaanTrace turns merchant-confirmed supplier bills and vernacular voice notes into an append-only, SHA-256 hash-chained ledger, pairs it with a deterministic `z3-solver` policy engine and 30-second Disaster Replay, and exports permit-bound evidence dossiers.

---

## Features

- **Evidence Action Trace & Intake Studio:** Side-by-side bill/image/voice preview and candidate review with per-field source quotes, heuristic confidence labels, and explicit abstention when fields are missing or ambiguous.
- **Quarantine & PII Gate:** Isolates untrusted PDFs/images/transcripts (blocking prompt-injection and `3 Tr` / `0 Tf` hidden PDF text) and redacts PII before any optional external model call.
- **Single-Writer Append-Only Ledger:** All currency is stored and computed in integer paise (`amount_paise: int`). SQLite `BEFORE UPDATE` / `BEFORE DELETE` triggers prevent silent edits; corrections append `REVERSAL` / `CORRECTION` entries.
- **Cryptographic Counterfoil & Tamper Inspector:** Seals `SHA256(prev_hash || payload_digest || evidence_digest || settlement_utr || consent_ts)` into a Merkle-rooted chain with a non-destructive 1-digit DB tamper demo.
- **Deterministic Z3 Policy Lab & Disaster Replay:** Evaluates synthetic policy rules (`BSUS-DEMO-2026.2`) with explicit counterexample `UNSAT` proofs, abstains on out-of-scope or unknown facts, and drives an interactive 30-second flood/short-circuit rehearsal.
- **Purpose-Specific Consent & Expiring Permits:** Tracks append-only consent revisions (`intake`, `external_inference`, `export`, `queue`) and requires a 10-minute session- and snapshot-bound permit for PDF/JSON export or mock broker queueing.
- **Mobile Merchant Phone Preview & Bilingual Voice:** Responsive `390px` phone simulator alongside desktop, browser microphone dictation (`hi-IN` / `kn-IN`), and Sarvam `bulbul:v3` Soundbox closing nudge.

---

## Architecture

### System Architecture & Trust Boundaries

[![DukaanTrace System Architecture](docs/architecture-flow.svg)](docs/architecture-flow.svg)

### Evidence-to-Proof Flowchart

[![DukaanTrace Evidence Action Trace Flowchart](docs/evidence-proof-flow.svg)](docs/evidence-proof-flow.svg)

```mermaid
flowchart LR
    A["Bill / PDF / Voice"] --> B["Quarantine & PII Redactor"]
    B -->|Blocked| X["HTTP 422 · Audit Logged"]
    B -->|Clean| C{"external_inference Consent"}
    C -->|Off - Default| D["Local OCR / Strict Parser"]
    C -->|Opt-In| E["Gemini / Grok Grounded Quotes"]
    D --> F["Merchant Review (Source Quotes + Abstain)"]
    E --> F
    F -->|Explicit Tap| G["Append-Only SQLite Ledger (Integer Paise)"]
    G --> H["Z3 Policy Lab & Disaster Replay"]
    G --> I["Counterfoil & Merkle Verify"]
    H --> J["10-Min Permit-Bound PDF / JSON / Mock Queue"]
    I --> J
```

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Lucide Icons, Tesseract.js (local English OCR), Web Speech API |
| **Backend** | Python 3.12+, FastAPI, Uvicorn, Pydantic v2, ReportLab (PDF), `pypdf` |
| **Database & Integrity** | SQLite with `BEFORE UPDATE` / `BEFORE DELETE` triggers, SHA-256 counterfoil chain, Merkle root |
| **AI & Speech (Opt-In)** | Google Gemini Vision/Text, xAI Grok, Sarvam AI `bulbul:v3` TTS |
| **Formal Verification** | `z3-solver` (SMT counterexample proofs & deterministic abstention) |
| **Testing & Evals** | `pytest`, custom offline adversarial eval suite (`evals/run_evals.py`), AI lift benchmark (`evals/ai_task_eval.py`), Playwright |

---

## Quickstart

From the repository root in **Windows PowerShell** (Python 3.12+ and Node.js 22+):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install fastapi uvicorn pydantic z3-solver reportlab pypdf python-multipart pytest httpx python-dotenv
npm --prefix frontend ci
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008
```

- **App UI:** [http://127.0.0.1:8008/](http://127.0.0.1:8008/)
- **OpenAPI Docs:** [http://127.0.0.1:8008/docs](http://127.0.0.1:8008/docs)

<details>
<summary><strong>Environment variables &amp; frontend dev mode</strong></summary>

1. Copy `.env.example` to `.env` to configure optional `GEMINI_API_KEY`, `SARVAM_API_KEY`, or `XAI_API_KEY`.
2. External inference stays **off by default** until the merchant grants `external_inference` consent in the UI.
3. For frontend hot-reload, run `npm --prefix frontend run dev` in a second terminal while FastAPI runs on port `8008`.

</details>

---

## Verification

```powershell
.venv\Scripts\python.exe -m pytest backend/tests -q
.venv\Scripts\python.exe evals/run_evals.py
.venv\Scripts\python.exe evals/ai_task_eval.py
npm --prefix frontend run build
```

| Suite | Result | What It Proves |
|---|---|---|
| **Backend `pytest`** | **95 passed**, 1 warning | Integer paise, append-only triggers, quarantine, permits, consent, Z3 proofs, voice provenance, concurrency. |
| **Offline Evals (`run_evals.py`)** | **28 / 28 passed** | Tamper detection, prompt-injection & PII gates, Z3 `UNSAT` counterexample proofs & abstentions, voice slots. |
| **AI Task Eval (`ai_task_eval.py`)** | `no_ai`: **88.9%** (1 silent error) · `model_assisted` (Gemini): **94.4%** (**0 silent errors**) | Measured on 9 held-out unfamiliar invoices; proves AI lift without fabricating metrics. |
| **Frontend Build** | **Passed** | TypeScript (`tsc -b`) + Vite production bundle. |

---

## Project Structure

```text
├── backend/
│   ├── app/
│   │   ├── consent.py            # Append-only purpose consent ledger
│   │   ├── db.py                 # SQLite schema + append-only triggers
│   │   ├── dossier/              # Expiring permits + PDF/JSON exporter
│   │   ├── ledger/               # Integer-paise writer + Merkle chain verifier
│   │   ├── perception/           # Quarantine adapters, Gemini/Grok/OCR, provenance
│   │   ├── policy_z3/            # Synthetic BSUS rules + Z3 SMT solver
│   │   ├── quarantine/           # Untrusted PDF/image/text scanner
│   │   └── routers/api.py        # FastAPI endpoints
│   └── tests/                    # 95 unit & integration tests
├── frontend/
│   ├── src/components/           # Ledger, Intake, Counterfoil, Policy Z3, Replay, Mobile
│   └── tests/workspaces.mjs      # Playwright E2E harness
├── evals/                        # Offline adversarial + AI lift benchmarks
└── docs/                         # SVGs, Stage 1 one-pager, case study, architecture
```

---

## Hackathon Submission & Sandbox Notice

- **Stage 1 Proposal (8-Point Pitch):** [docs/STAGE1_SUBMISSION.md](docs/STAGE1_SUBMISSION.md)
- **Detailed Case Study:** [docs/CASE_STUDY.md](docs/CASE_STUDY.md)
- **Architecture & Engineering Handoff:** [docs/architecture.md](docs/architecture.md) · [docs/AGENT_HANDOFF.md](docs/AGENT_HANDOFF.md)

> [!NOTE]
> **Hackathon Prototype Notice:** DukaanTrace is not Paytm production software, not an insurer, and does not move money, issue quotes, or settle claims. Settlement webhooks, Soundbox triggers, and PIBPL broker submissions are labelled local simulators, and the SHA-256 hash chain is a tamper-evident local demo record rather than a legal digital signature.
