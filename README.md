<div align="center">
  <img src="docs/banner.jpg" alt="DukaanTrace — A local-first evidence ledger for Indian merchants" width="100%">
  <p>
    <a href="#idea-proposal-paytm-hackathon">Hackathon Pitch (8 Points)</a> ·
    <a href="#system-architecture">Architecture &amp; Flowchart</a> ·
    <a href="#quickstart">Run Locally</a> ·
    <a href="#verification">Verification</a> ·
    <a href="docs/STAGE1_SUBMISSION.md">Stage 1 One-Pager</a> ·
    <a href="docs/CASE_STUDY.md">Case Study</a>
  </p>
</div>

> **"Evidence before the loss. A clear explanation before the decision."**
>
> A payment receipt tells a shopkeeper when money moved. After a flood or fire, the harder question is **which goods were on the shelves?** **DukaanTrace** (codename *Paytm Bahi-Sakshi*) turns merchant-confirmed supplier bills and voice notes into an append-only, SHA-256 hash-chained ledger paired with a deterministic Z3 policy engine and interactive Disaster Replay.

---

## System Architecture

[![Animated DukaanTrace Architecture Diagram](docs/architecture-flow.svg)](docs/architecture-flow.svg)

### End-to-End Evidence Flowchart

```mermaid
flowchart LR
    A["1. Supplier Bill / PDF / Voice"] --> B["2. Quarantine & PII Redactor<br/>(Zero DB/Policy Access)"]
    B -->|Blocked| X["HTTP 422 · Quarantined"]
    B -->|Clean| C{"3. Consent Gate<br/>external_inference"}
    C -->|Off - Default| D["Local OCR / Strict Parser"]
    C -->|Opt-In| E["Gemini / Grok Grounded Quotes"]
    D --> F["4. Merchant Review<br/>(Source Quotes + Abstention)"]
    E --> F
    F -->|Explicit Merchant Tap| G["5. Single-Writer SQLite Ledger<br/>(Integer Paise + SHA-256 Chain)"]
    G --> H["6. Z3 Policy Lab &amp; Replay<br/>(UNSAT Proof / Abstain)"]
    G --> I["7. Counterfoil &amp; 1-Digit Tamper Check"]
    H --> J["8. 10-Min Permit-Bound Dossier<br/>(PDF / JSON / Mock PIBPL)"]
    I --> J
```

---

## Idea Proposal (Paytm Hackathon)

Built for the **Paytm Build for India AI Hackathon** (local prototype on React, TypeScript, FastAPI, SQLite, and `z3-solver`; all Paytm/Soundbox/PIBPL integrations are clearly labelled sandboxes).

### 1. Team and Theme
- **Team:** `DukaanTrace` (`omkarchaithanya` — full-stack, AI, and security engineering; additional team member details to be finalized before submission).
- **Theme:** **Theme 4 — Insurance for the Merchant's Business (Merchant Business Cover)**.

### 2. Customer and Problem
- **Target user:** Small Indian retail merchants (*kiranas*, pharmacies, electronics, textile, and hardware shops) holding insurable stock and counter equipment.
- **What is broken today:**
  1. *At policy purchase:* Stock sits in crumpled GST bills, handwritten supplier *parchis*, and WhatsApp photos, so merchants buy a flat ₹5 lakh cover by guesswork. Seasonal surges push stock past cover and trigger the **Average Clause** haircut on partial losses.
  2. *At claim time:* Merchants cannot produce timestamped pre-loss proof, turning claims into repeated document loops.

### 3. The Idea
DukaanTrace is a **living shop ledger, not a chatbot**. A merchant uploads a supplier bill or records a vernacular voice note; a quarantined reader extracts candidate fields **with exact document source quotes** and abstains when uncertain; the merchant edits and taps **Confirm**; and a single deterministic writer seals an integer-paise entry into an append-only, SHA-256 hash-chained SQLite ledger that drives a Z3 policy check and Disaster Replay.

**Why AI is core (and measurable):** Removing AI from the unfamiliar-invoice evaluation (`evals/ai_task_eval.py`) drops field accuracy from **94.4% (`0` silent errors)** with Gemini to **88.9% (`1` silent financial error)** on the regex baseline, while keeping arithmetic 100% deterministic in Python/Z3 and human confirmation mandatory.

### 4. Market and Capture
- **Base channel:** Paytm reports **16.4 million subscription merchants including devices** and **52 million registered merchants** (Q2 FY27 results, 26 Oct 2026).
- **Addressable subset *(assumption)*:** 10% holding insurable stock/equipment in active servicing hubs → **1.64 million merchants**.
- **12–24 Month Capture *(assumption scenario, not a forecast)*:** **1%–3% → 16,400–49,200 merchants** on existing insurer-filed commercial shop policies distributed via **Paytm Insurance Broking Private Limited (PIBPL)**, earning permitted IRDAI brokerage commissions.

### 5. Why Paytm
Only Paytm combines all four pieces of the loop:
1. **Distribution:** 16.4M subscription merchants and Soundbox counters where daily shop closing happens.
2. **Payment Truth:** Merchant settlement history signals seasonal GMV/stock surges for timely cover reviews.
3. **Field Servicing:** 51,832 average sales employees already visiting shops for device onboarding.
4. **Regulated Broking Route:** **PIBPL** holds a renewed IRDAI broking licence (17 Feb 2026 – 16 Feb 2029).

### 6. Regulatory and Partner Route
- **Licensed Route:** **Paytm Insurance Broking Private Limited (PIBPL)** distributes existing insurer-filed commercial policies; AI never underwrites, prices, or adjudicates claims.
- **DPDP Posture:** Purpose-specific opt-in consent (`intake`, `external_inference`, `export`, `queue`) with append-only revision history, PII redaction before external inference, and India-hosted storage requirements.
- **Honest Status:** **No partnership, licence, or insurer approval has been granted to this team.** Settlement webhooks, Soundbox triggers, and PIBPL broker submissions in the app are labelled local simulators.

### 7. First Pilot (30 to 60 Days)
- **Design:** Onboard **50 consenting Paytm subscription merchants** in one Bengaluru retail cluster against a **50-merchant control group** using manual document collection (proposed partner test, not yet executed).
- **Single Primary Metric:** **Reviewer-accepted evidence dossier completeness** within **7 days** of onboarding.
  - **Target:** `>= 70%`
  - **Kill / Redesign Threshold:** `< 50%`

### 8. What You Need
- **People:** 2 full-stack/AI engineers, 1 product/field lead, 1 Paytm merchant-product sponsor, 1 PIBPL/insurer compliance reviewer, and field-servicing executives.
- **Data & Approvals:** Redacted consented merchant invoices, one approved insurer policy wording PDF (to replace synthetic `BSUS-DEMO-2026.2`), and confirmation of Soundbox / Paytm for Business app hooks.

---

## Quickstart

From the repository root in **Windows PowerShell** (Python 3.12/3.13 + Node.js 22+):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install fastapi uvicorn pydantic z3-solver reportlab pypdf python-multipart pytest httpx python-dotenv
npm --prefix frontend ci
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008
```

Open **[http://127.0.0.1:8008/](http://127.0.0.1:8008/)** (UI) or **[http://127.0.0.1:8008/docs](http://127.0.0.1:8008/docs)** (OpenAPI).

<details>
<summary><strong>Environment variables &amp; frontend dev mode</strong></summary>

- Create `.env` from `.env.example` for optional `GEMINI_API_KEY` (Vision/text extraction when `external_inference` consent is granted), `SARVAM_API_KEY` (Soundbox `bulbul:v3` TTS), or `XAI_API_KEY`.
- External inference is **off by default** until the merchant grants `external_inference` consent in the UI.
- For live Vite hot-reload during development, run `npm --prefix frontend run dev` while keeping FastAPI on port `8008`.

</details>

---

## Verification

```powershell
.venv\Scripts\python.exe -m pytest backend/tests -q
.venv\Scripts\python.exe evals/run_evals.py
.venv\Scripts\python.exe evals/ai_task_eval.py
npm --prefix frontend run build
```

| Check | Result | Scope |
|---|---|---|
| **Backend tests (`pytest`)** | **95 passed**, 1 warning | Integer paise, append-only SQLite triggers, quarantine, permits, consent, Z3 counterexample proofs, voice provenance, concurrency. |
| **Offline adversarial evals (`run_evals.py`)** | **28 / 28 passed** | Crypto/tamper detection, prompt-injection & PII gates, Z3 proofs & abstentions, multimodal/voice slots. |
| **AI task eval (`ai_task_eval.py`)** | `no_ai`: **88.9%** (1 silent error) · `model_assisted` (Gemini): **94.4%** (**0 silent errors**) | 9 held-out unfamiliar invoices; measures AI lift without fabricating numbers. |
| **Frontend production build** | **Passed** | TypeScript (`tsc -b`) + Vite bundle. |

---

## Repository Guide

| Area | Location |
|---|---|
| **Frontend UI & OCR** | [frontend/src/components/](frontend/src/components/), [readBillImage.ts](frontend/src/readBillImage.ts) |
| **Backend API & Consent** | [api.py](backend/app/routers/api.py), [consent.py](backend/app/consent.py), [db.py](backend/app/db.py) |
| **Ledger, Quarantine & Perception** | [ledger/service.py](backend/app/ledger/service.py), [scanner.py](backend/app/quarantine/scanner.py), [adapters.py](backend/app/perception/adapters.py) |
| **Z3 Policy Engine & Dossier** | [policy_z3/engine.py](backend/app/policy_z3/engine.py), [dossier/permits.py](backend/app/dossier/permits.py), [dossier/exporter.py](backend/app/dossier/exporter.py) |
| **Docs & Engineering Invariants** | [AGENTS.md](AGENTS.md), [architecture.md](docs/architecture.md), [STAGE1_SUBMISSION.md](docs/STAGE1_SUBMISSION.md), [CASE_STUDY.md](docs/CASE_STUDY.md) |

> [!NOTE]
> **Hackathon Prototype Notice:** DukaanTrace is not Paytm production software, not an insurer, and does not move money, issue quotes, or settle claims. Settlement webhooks, Soundbox triggers, and PIBPL queue submissions are local simulators, and the SHA-256 hash chain is a tamper-evident local demo record rather than a legal digital signature.
