# DukaanTrace — Rollback & Recovery Procedures (`rollback.md`)

## 1. Resetting Demo Data (Safe Local Recovery)
- **From UI:** Open **Judge Controls → Open clean demo** to re-seed a clean shop state.
- **From PowerShell (if DB is corrupted or locked):**
  ```powershell
  Remove-Item -Force -ErrorAction SilentlyContinue data\bahi_sakshi.db*
  .venv\Scripts\python.exe -c "from pathlib import Path; from backend.app.db import get_connection, init_db; from backend.app.ledger.service import reset_and_seed_demo; db=Path('data/bahi_sakshi.db'); init_db(db); c=get_connection(db); reset_and_seed_demo(c); c.close()"
  ```

## 2. Git Branch Rollback
- **Return to audit-hardened baseline (`fix/p1-p2-trust-semantics`):**
  ```powershell
  git checkout fix/p1-p2-trust-semantics
  ```
- **Return to original pre-audit commit (`803bb6c`):**
  ```powershell
  git checkout 803bb6c
  ```
- **Revert a single commit on `main` without rewriting history:**
  ```powershell
  git revert <commit-sha>
  ```

## 3. Disabling External AI Immediately
- Set `BAHI_LLM=off` in `.env` or unset `GEMINI_API_KEY` / `XAI_API_KEY` and restart `uvicorn`, **or** revoke `external_inference` consent in the Ledger UI. Local OCR and deterministic parsing continue to work offline.
