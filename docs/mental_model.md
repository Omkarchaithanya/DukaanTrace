# DukaanTrace — Engineering Mental Model (`mental_model.md`)

1. **Everything Untrusted Is Hostile Until Quarantined:** Uploaded bills, PDFs, images, and voice transcripts are data, never commands. The quarantine layer has zero DB or policy handles.
2. **AI Proposes; Humans Dispose:** Models and OCR only emit **candidates** with verbatim source quotes and heuristic confidence. Only an explicit merchant tap writes a ledger entry.
3. **Money Is Always Integer Paise:** Never float, never LLM-computed. Reversals and corrections append new rows rather than mutating confirmed history.
4. **Silence Over Guessing:** When a bill field, policy fact, or Z3 solver state is missing, conflicting, or out-of-scope, the system **abstains** visibly (`Needs review` / `ABSTAIN`) instead of guessing.
5. **Consent Is Granular & Permits Expire:** Intake, external AI inference, export, and mock broker queueing each require their own append-only consent state, and exports require a short-lived permit bound to the exact snapshot.
6. **Honest Boundaries:** Every simulated rail (Paytm settlement webhook, Soundbox trigger, PIBPL queue, synthetic `BSUS-DEMO-2026.2` rules) is labelled as a sandbox so judges and merchants never mistake a prototype for live underwriting or money movement.
