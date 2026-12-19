# DukaanTrace — Known Bugs, Resolved Fixes & Residual Risks (`bugs.md`)

## Resolved in Current Branch (`feat/evidence-action-trace`)
1. **Dossier approval bypass:** Fixed via expiring server-side permits in `backend/app/dossier/permits.py` bound to session, purpose, consent revision, entry IDs, and snapshot hashes.
2. **Missing purpose-specific consent:** Fixed via append-only consent revisions in `backend/app/consent.py` (`intake`, `external_inference`, `export`, `queue`).
3. **Stale post-confirmation UI state:** Fixed in `IntakeReview.tsx` (`SealedCandidateCard` + `confirmedEntries`); repeat `POST /api/v1/evidence/confirm` returns `HTTP 409`.
4. **Re-uploading a discarded/pre-AI file:** Fixed in `api.py` (syncs live `review_state` on `replayed` receipts) and `IntakeReview.tsx` (issues a fresh extraction key when re-uploading a rejected or pre-Gemini bill).
5. **PDF quarantine false positive on white fills:** Fixed in `backend/app/quarantine/scanner.py` so `1 1 1 rg` / `1 g` table/banner fills pass while `3 Tr` and `/F... 0 Tf` inside `BT ... ET` remain blocked.
6. **Voice intake missing provenance & auto-submitting:** Added `FieldProvenance` quotes to `adapters.py` / `api.py` and kept `Speak` in the draft box until **Parse Voice Note** is clicked.

## Open / Known Limitations
- **`frontend/tests/workspaces.mjs` walkthrough count:** `workspaces.mjs:111` checks `Act 1 of 5`, while `App.tsx` now has 6 navigation tabs (`Mobile` added), causing the legacy walkthrough assertion to time out unless updated for 6 acts.
- **In-process quarantine:** `scanner.py` runs inside the FastAPI process rather than an OS-isolated subprocess/container.
- **Simulated external rails:** Paytm settlement webhooks, Soundbox triggers, and PIBPL queue submissions are local sandboxes.
