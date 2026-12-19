# DukaanTrace — End-to-End Evidence & Data Flows

## 1. Bill / Photo / PDF Intake Flow
1. **Client Capture (`IntakeReview.tsx`):** Merchant drags/drops a file, clicks **From System**, or captures a JPEG via **From Camera** (`getUserMedia` / mobile `capture="environment"`). Optional client-side English OCR (`readBillImage.ts`) runs for images.
2. **Quarantine (`scanner.py`):** Validates filename, extension (`.pdf`, `.png`, `.jpg`, `.jpeg`, `.json`, `.txt`), 5 MB size cap, image magic bytes, PDF `BT ... ET` hidden text (`3 Tr`, `/F... 0 Tf`), and prompt-injection patterns. Blocked uploads return `HTTP 422` and log an audit row.
3. **Idempotency & Extraction (`api.py` + `adapters.py`):** Checks `upload_receipts` before running extraction outside write locks. Redacts PII (`pii_redactor.py`). If `external_inference` consent is granted and a key is configured, runs grounded Gemini/Grok extraction; otherwise runs local deterministic parsing.
4. **Evidence Action Trace & Merchant Review:** UI displays the 4-step trace (`Evidence → Checks & Proposal → Merchant Review → Ledger Record`) with per-field quotes and `Needs review` badges for missing fields.
5. **Confirmation (`POST /api/v1/evidence/confirm`):** Merchant edits/confirms fields. Single-writer `append_bahi_entry` seals `entry_hash` + `merkle_root`, marks the candidate `confirmed`, and rejects repeat submissions with `HTTP 409`.

## 2. Voice Note Flow
1. Merchant clicks **Speak** (Web Speech API in `hi-IN` / `kn-IN`) or **Load sample** to populate the transcript box, then clicks **Parse Voice Note**.
2. `POST /api/v1/evidence/voice` scans the transcript via quarantine, redacts PII, parses clauses and Indian currency units (`₹`, `Rs`, `lakh`, `hazaar`, `rupees`, Devanagari/Kannada), and emits `FieldProvenance` quotes linked to the spoken phrases.

## 3. Policy Z3 & Disaster Replay Flow
1. `POST /api/v1/policy/evaluate` runs `z3-solver` over `BSUS-DEMO-2026.2` using confirmed net stock (`total_confirmed_stock_paise`).
2. Returns `COVERED_WITH_HAIRCUT`, `COVERED`, or `ABSTAIN` (for missing facts, exclusions, or out-of-scope items), plus the `UNSAT` counterexample proof status.
3. `DisasterReplayView.tsx` consumes the exact same `/api/v1/policy/evaluate` service across its 5 steps (`Incident → Clause → Proof → Math → Outcome`).

## 4. Dossier Export & Mock Queue Flow
1. Merchant requests `POST /api/v1/dossier/approve` for `export` or `queue`, receiving a 10-minute server-side permit.
2. `POST /api/v1/dossier/export` (PDF/JSON) or `POST /api/v1/dossier/queue` consumes/validates the permit and rejects stale, revoked, expired, or cross-purpose permits.
