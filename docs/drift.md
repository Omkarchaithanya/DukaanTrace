# DukaanTrace — Documentation & Runtime Drift Log (`drift.md`)

Tracks areas where older docs/tests diverged from runtime and how they were reconciled:

| Topic | Historical / Older State | Current Runtime Truth |
|---|---|---|
| **Product Name** | `Parchi` / `Paytm Bahi-Sakshi` | **DukaanTrace** (codename *Paytm Bahi-Sakshi*) |
| **Policy Version** | `BSUS-DEMO-2026.1` | `BSUS-DEMO-2026.2` (`backend/app/policy_z3/rules.py`) |
| **Backend Port** | Older script cited `:8000` | FastAPI & Vite proxy default to **`127.0.0.1:8008`** |
| **AI Providers** | Older docs mentioned Grok only | Supports `GEMINI_API_KEY` (Vision & text), `XAI_API_KEY` (Grok), and `SARVAM_API_KEY` (quotes + `bulbul:v3` TTS) behind `external_inference` consent |
| **Test & Eval Counts** | README once cited `48` or `83` tests / `20` evals | Currently **`95 passed`** (`pytest backend/tests`) and **`28/28 passed`** (`evals/run_evals.py`) |
| **Navigation Tabs** | Originally 5 tabs | Now 6 tabs (`Ledger`, `Intake`, `Counterfoil`, `Policy Z3`, `Replay`, `Mobile`); `frontend/tests/workspaces.mjs:111` still asserts `Act 1 of 5` |
