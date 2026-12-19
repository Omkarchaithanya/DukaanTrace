# DukaanTrace — Developer & Demo Handover (`handover.md`)

See [AGENT_HANDOFF.md](AGENT_HANDOFF.md) for the full HTTP map and historical slice notes.

## Quick Orientation
- **Backend entry point:** `backend/app/main.py` (mounts `backend/app/routers/api.py` at `/api/v1` and serves `frontend/dist/` at `/`).
- **Primary database:** `data/bahi_sakshi.db` (auto-created and seeded on first startup if empty).
- **Frontend entry point:** `frontend/src/App.tsx` with 6 views (`Ledger`, `Intake`, `Counterfoil`, `Policy Z3`, `Replay`, `Mobile`).

## Daily Developer Commands
```powershell
# 1. Rebuild frontend bundle (served by FastAPI on :8008)
npm --prefix frontend run build

# 2. Start FastAPI backend
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008

# 3. Run full test & eval gates
.venv\Scripts\python.exe -m pytest backend/tests -q
.venv\Scripts\python.exe evals/run_evals.py
.venv\Scripts\python.exe evals/ai_task_eval.py
```

## Video & Submission Assets in Workspace
- `docs/STAGE1_SUBMISSION.md` — 8-point hackathon proposal.
- `docs/CASE_STUDY.md` — detailed customer, market, regulatory, and pilot case study.
- `docs/system-architecture.svg` & `docs/evidence-proof-flow.svg` — animated light-mode diagrams.
- `DukaanTrace_Judge_Demo.mp4` & `DukaanTrace_Cinematic_Story.mp4` — local demo videos (untracked/not pushed).
