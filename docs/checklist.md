# DukaanTrace — Release & Judge Demo Checklist (`checklist.md`)

## Pre-Demo Verification Gates
- [ ] `.venv\Scripts\python.exe -m pytest backend/tests -q` passes (`95 passed`).
- [ ] `.venv\Scripts\python.exe evals/run_evals.py` passes (`28/28 passed`).
- [ ] `.venv\Scripts\python.exe evals/ai_task_eval.py` runs cleanly (`no_ai` baseline + `model_assisted` when key set).
- [ ] `npm --prefix frontend run build` succeeds with zero TypeScript errors.
- [ ] `.env` is **not** tracked by Git and no API keys appear in `git diff` or `frontend/dist/`.

## Live Demo Readiness
- [ ] FastAPI is running on `http://127.0.0.1:8008` and `/api/v1/merchant` returns `200`.
- [ ] Database is reset to clean seeded state (`Judge Controls → Open clean demo` or clean `data/bahi_sakshi.db`).
- [ ] `external_inference` consent is **off** at start (so judges see the opt-in gate before enabling Gemini Vision).
- [ ] Confirming one candidate appends exactly one entry (`seq_no` increments by 1) and disables repeat submit.
- [ ] `Counterfoil → Verify chain` passes, and `Simulate 1-digit tamper` reliably flags the altered entry.
- [ ] `Policy Z3 → Run Z3 Proof` shows `UNSAT` counterexample bound, and `Test Out-of-Scope Abstain` returns `ABSTAIN`.
