# DukaanTrace engineering handoff

**Implementation snapshot · 13 December 2026 · Windows workspace**

DukaanTrace helps a shopkeeper answer “What was on my shelves before the flood?” A merchant brings a bill, checks what the app read, corrects it and confirms the purchase. The app links that decision to the original evidence, maintains separate stock and equipment totals, and lets the merchant rehearse a loss against illustrative policy rules. A judge can follow the same path using a bill they supply.

**Reader update.** Unfamiliar non-JSON bill text can be sent to xAI after PII masking when the server has XAI_API_KEY. A single request asks for verbatim quotes. Code checks the spans, parses paise and rejects ambiguous totals. Check the per-bill method for the actual path. Labelled images and structured JSON bypass Grok. Live-provider verification is pending. See [the Stage 1 submission](STAGE1_SUBMISSION.md).

**Delivery status.** A working local hackathon demo spans intake, ledger, evidence verification, policy evaluation, replay and dossier export. The approved plan also contains engineering and acceptance gates that remain open. The project simulates Paytm settlements, Soundbox output and a PIBPL broker queue. It makes no insurance decision or payment. “Bahi-Sakshi” and “Parchi” are earlier product names. Existing Bahi identifiers, URLs, database names and download names can be intentional compatibility details.

## Start here

| To understand or change | Read first |
|---|---|
| Mandatory engineering invariants I1–I10 | [AGENTS.md](../AGENTS.md) |
| Product intent and approved target design | [PID](prd.md), [architecture](architecture.md), [four-slice plan](../implementation_plan.md) |
| Implemented HTTP and storage contracts | [API router](../backend/app/routers/api.py), [Pydantic schemas](../backend/app/models/schemas.py), [SQLite DDL](../backend/app/db.py) |
| Screen-to-API wiring | [App.tsx](../frontend/src/App.tsx), [frontend client](../frontend/src/api.ts), [client types](../frontend/src/types.ts) |
| Demo narrative and evidence of earlier work | [Judge pitch](JUDGE_PITCH.md), [demo script](demo-script.md), [chronological status](PROJECT_STATUS.md), [screenshots](screenshots/) |
| Repeatable verification | [Backend tests](../backend/tests/), [evaluation harness](../evals/run_evals.py), [browser harness](../frontend/tests/workspaces.mjs) |

Use the runtime router and DDL when an older document disagrees with the implementation. For example, the current settlement table is named `settlement_events`; the counterfoil is assembled from ledger and evidence records. The original architecture contains proposed contracts.

## Feature inventory and five-act walkthrough

| Act and workspace | What the user can do | Where the output comes from |
|---|---|---|
| 1 · Ledger | See confirmed stock versus demo cover, separate equipment, latest counterfoil, consent and suggested next review. Open bill intake, listen to the closing nudge where browser speech synthesis is available, or launch replay. | Merchant and ledger API responses. A fresh shop seeds ₹6 lakh of stock, ₹2.5 lakh of equipment and ₹5 lakh of demo cover. Subsequent confirmations and returns change the balances. The storefront picture is generated presentation artwork. |
| 2 · Intake | Upload a bill, compare “What DukaanTrace read” with the draft, edit supplier, description, date or amount, and explicitly confirm. Try a smudged sample, blocked document, Hindi/Kannada transcript or duplicate settlement. | A browser worker runs bundled Tesseract English OCR for unfamiliar printed image bills. The backend extracts PDF text layers and parses supported fields. Exact known sample images have labelled presets. Missing or conflicting fields request review. Original bytes, digest, redacted reading and the candidate are linked. |
| 3 · Counterfoil | Inspect a confirmed entry, view its available source, open the evidence passport, check the chain, scan its verification QR and select entries for a dossier. Simulate a one-digit change, see the failing entry and return to the merchant ledger. | The service re-hashes stored fields and checks chain linkage. Provenance resolves the actual source and candidate. Public verification shows limited information. A disposable database holds the tamper exercise. |
| 4 · Policy proof lab | Set a peril, premises and hypothetical loss. Inspect the calculation and cited synthetic rules. Try unsupported property or leave the premises unknown to exercise abstention. | Python handles scope and missing-fact decisions. Z3 integer constraints compute the in-scope result. The citeable rule catalog has 12 records; these are not 12 independent solver theorems. |
| 5 · Disaster replay and dossier | Select monsoon waterlogging or electrical short-circuit, advance five stages manually or play the 30-second rehearsal, review the evidence, approve the bundle, download PDF/JSON or submit it to the local mock queue. | The replay supplies a preset scenario loss to the evaluator against the active ledger. Outputs depend on those inputs. The exporter and mock queue check consent and snapshot integrity. Queue submission creates a local receipt. |

**Judge interface.** The home screen offers a five-act guided route with prompts and an exit at any stage. Advancing it changes screens without confirming a bill or approving a dossier. The separate Judge Controls drawer opens a clean workspace, exercises the disposable tamper case, navigates and shows audit events. The visual redesign includes offline shop artwork, gradients, an animated stock comparison, upload reading indicator, scenario-specific replay colors and reduced-motion support. On phones, navigation and the review panels adapt to the narrower screen. [Desktop](screenshots/bahi.png) · [Phone](screenshots/mobile-ledger.png) · [Judge’s own bill](screenshots/unfamiliar-bill-review.png)

## Backend and frontend architecture

```text
React / TypeScript / Vite / Tailwind
  Image upload -> local English OCR worker -> file, digest, key, untrusted text
  Other UI actions -> typed API client
                           |
                           v
FastAPI router -> loopback merchant context + optional disposable workspace
  -> consent / upload scan / extraction -> SQLite evidence and candidate
  -> explicit confirmation -> ledger writer -> entry, link, chain and totals
  -> settlement simulator -> idempotent payment receipt
  -> policy engine -> scope checks + Z3 arithmetic -> result and citations
  -> dossier service -> snapshot verification -> JSON, ReportLab PDF, mock queue
```

| Backend location (under backend/app) | Responsibility |
|---|---|
| `main.py`, `config.py` | Application lifespan initializes SQLite and seeds an empty merchant database. Serves API, production frontend assets and verification entry page. |
| `routers/api.py`, `models/schemas.py` | Routing, request validation, local merchant scope, consent and HTTP responses. Coordinates writes across services. |
| `db.py`, `demo_workspace.py` | Schema, connections, triggers, and process-local demo workspace mapping. A clean demo gets a separate seeded database. Tampering uses a copy. |
| `quarantine/scanner.py`, `pii_redactor.py` | Size/type checks, PDF parsing, heuristic hidden-text and instruction checks, and masking supported identifiers. The scanner has a narrow module interface but executes inside FastAPI. |
| `perception/adapters.py`, `perception/invoice_text.py` | Recognized sample handling, deterministic invoice-field parsing and transcript-to-candidate logic. These services produce drafts. |
| `ledger/service.py`, `money.py` | Canonical payloads, integer-paise validation and formatting, append operations, reversal limits, class totals, SHA-256 checks, Merkle root and snapshot token. |
| `webhooks/service.py` | Recomputes settlement payload digest and replays an existing receipt under the same key. A UTR records payment evidence. |
| `policy_z3/rules.py`, `policy_z3/engine.py` | Versioned synthetic rule material, citations, eligibility branches, missing facts and integer calculation. |
| `dossier/provenance.py`, `dossier/exporter.py` | Resolve source/candidate/settlement links, assemble evidence and proof trace, render PDF, and generate/reuse local queue receipts. |

Frontend entry points are `frontend/src/main.tsx` and `App.tsx`. The five workspace components are `BahiHome`, `IntakeReview`, `CounterfoilView`, `PolicyZ3View` and `DisasterReplayView`. Shared features include `Passport`, `OriginalEvidence`, `VerificationPortal`, `DossierActions`, `TrustInspector` and `JudgeControlDrawer`. For OCR asset loading or timeouts start with `readBillImage.ts`. For money input start with `money.ts`. Screens use hash navigation; a scanned QR uses its own verification URL.

## Storage, integrity and trust boundaries

| Actual SQLite tables | What they retain |
|---|---|
| `merchants`, `consent_records` | Current merchant profile and consent plus immutable consent revisions. Original grant and later decisions can be distinguished where recorded. |
| `evidence_assets`, `source_documents`, `evidence_readings` | Metadata and digest, original bytes, and extraction method plus masked reading. Masking the displayed text does not remove identifiers from the original bill. |
| `extracted_candidates`, `confirmation_links` | Candidate fields, confidence, missing fields, review state and link from confirmed entry to reviewed candidate. |
| `bahi_entries` | Ordered confirmed entries, amounts, source digest, prior-entry reference, UTR, consent timestamp and hashes. SQLite triggers reject updates and deletes. |
| `upload_receipts`, `settlement_events` | Merchant-scoped replay information and payment references. |
| `broker_dossier_queue`, `audit_events` | Local submission records and the technical audit trail. |

1. **Upload versus confirmation.** A successful upload saves evidence and a draft. A repeat of the same key and bytes returns the receipt. Reusing a key for different bytes is a conflict. Identical bytes delivered with a fresh key are flagged for duplicate review. On confirmation, the server takes a write transaction, validates merchant and candidate, appends a ledger row, links it and marks the draft confirmed. The manual-entry endpoint is a separate path through the deterministic writer.
2. **Money and corrections.** Monetary values are integer paise. The app sums ledger entries by class. Returns reference the original hash and cannot consume more than its remaining balance. Concurrent settlements, uploads and competing returns have dedicated tests.
3. **Seal and verification.** A canonical JSON payload includes merchant, entry type, paise, currency, supplier, description, invoice date and prior reference. The entry seal hashes the pipe-delimited previous hash, payload digest, evidence digest, UTR and consent timestamp. The binary Merkle calculation duplicates the last hash on an odd layer. Verification reports mismatches. The result is a local tamper-evident history. External timestamping, independent anchoring and legal signing are outside this implementation.
4. **Policy example.** Under synthetic version `BSUS-DEMO-2026.2`, set capped loss to the smaller of loss and recorded stock. For underinsurance, floor `capped_loss × sum_insured / stock` in paise. ₹10 lakh of stock against ₹5 lakh of cover and ₹3 lakh of loss yields a hypothetical ₹1.5 lakh. With the fresh ₹6 lakh stock seed, the same inputs yield ₹2.5 lakh. Rule citations identify the demo document, version, page, section and content-hash prefix. Unsupported questions or missing facts can abstain before invoking the solver.
5. **Approval and privacy.** Snapshot approval hashes merchant, policy version, Merkle root and declared stock. The UI tracks consent, selection and scenario when requesting approval. The backend additionally issues a short-lived HMAC-bound cookie after queue approval. The explicit-token export path checks snapshot and consent revision; the snapshot token alone does not encode selection, scenario, purpose or authenticated human identity. Stronger uniform server-side authorization remains open.
6. **Deployment boundary.** Private operations use a server-selected demo merchant and loopback checks. Only limited counterfoil verification is designed for a separate read-only origin. There is no production identity system or multi-tenant deployment gate. Disposable workspaces, their QR mappings and approval state should be treated as process-local. Use the persistent base database for data expected to survive restarts.

## HTTP map

All routes below use `/api/v1`. The running server exposes exact generated request/response documentation at `/docs` and `/openapi.json`.

| Method | Paths |
|---|---|
| GET | `/health`, `/merchant`, `/ledger`, `/ledger/verify`, `/audit` |
| POST | `/merchant/consent`, `/evidence/upload`, `/evidence/voice`, `/evidence/confirm`, `/ledger/manual` |
| POST | `/webhooks/paytm-settlement`, `/policy/evaluate` |
| GET | `/counterfoil/{entry_id}/verify`, `/counterfoil/{entry_id}/source`, `/counterfoil/{entry_id}/export.json`, `/counterfoil/{entry_id}/export.pdf` |
| GET / POST | GET `/dossier/export.json` or `/dossier/export.pdf`; POST `/dossier/submit-pibpl` |
| POST | `/demo/reset`, `/demo/tamper-digit`, `/demo/leave` |

The QR browser surface is `/counterfoil/{entry_id}/verify` without the API prefix. Upload uses multipart form data and a 5 MB limit. Voice intake accepts transcript text and locale. State refresh uses conventional HTTP. The design document's SSE events are proposed.

## Run locally and reproduce verification

From the workspace root in PowerShell, with the existing virtual environment and frontend dependencies:

```powershell
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008
```

Open [the local app](http://127.0.0.1:8008/) and [API docs](http://127.0.0.1:8008/docs). Build before starting FastAPI so the static assets are mounted. For development, leave FastAPI running and run `npm --prefix frontend run dev` in a second terminal. Vite defaults to port 5173 and proxies API calls to 8008. A previous review session used 8022; it is optional. For fresh-machine dependency setup see the [README](../README.md). The npm package is inside `frontend`.

| Configuration | Role |
|---|---|
| `BAHI_DB_PATH` | Persistent SQLite location. Default is `data/bahi_sakshi.db`. Choose a separate file for rehearsals. |
| `BAHI_VERIFICATION_ORIGIN` | Optional reachable origin for QR links. A phone's loopback address points to the phone. |
| `BAHI_API_ORIGIN` | Override Vite's development proxy target when the backend uses another port. |
| `BAHI_PLAYWRIGHT`, `BAHI_CHROMIUM`, `BAHI_PYTHON` | Optional paths for the browser harness to reuse installed tools. |
| `XAI_API_KEY`, `BAHI_LLM_MODEL` | Optional xAI (Grok) quote extraction. The request only runs when this key is present **and** the merchant has granted the `external_inference` consent purpose. Health reports the configuration state. |

```powershell
.venv\Scripts\python.exe -m pytest backend/tests -q
.venv\Scripts\python.exe evals/run_evals.py
.venv\Scripts\python.exe evals/ai_task_eval.py
npm --prefix frontend run build
node frontend/tests/workspaces.mjs
```

The browser harness expects Playwright and Chromium. It starts its own backend against a temporary database and writes screenshots. If Windows denies pytest access to its default temp directory, pass a **fresh, unused** path via `--basetemp`.

| Latest available evidence | Result and scope |
|---|---|
| Backend regression run | **83 passed, 1 warning**. The warning is the Starlette TestClient dependency deprecation. Includes concurrency, returns, immutable entries, purpose consent and its revision history, approval permits, unfamiliar inputs with field provenance, the proved policy invariant, short write locks and verification. |
| Offline eval artifact | **28/28 passed** across finance/crypto, security checks, policy, policy trust, intake, consent and the AI-task contract. Some cases overlap pytest. [Saved case-by-case results](../evals/latest_report.json) |
| AI-task evaluation | Nine held-out unfamiliar invoices read by the no-AI path: **88.9 % field accuracy, 1 silent error, 11.1 % corrections, 55.6 % abstentions, ≈ 45–65 ms median (run-dependent)**. The model-assisted arm reports **NOT RUN** when no provider key is configured. [Report](../evals/ai_task_report.json) |
| Production frontend | TypeScript and Vite production build passed. OCR language data, worker, runtime and shop artwork are bundled locally. |
| Browser run | Five workspaces at 390, 768, 1024, 1280, 1440 and 1920 CSS pixels. Covered guided navigation, OCR of the fixed checked-in fixture, a single confirmation that appends exactly once, a forced repeat confirmation rejected with 409, a discarded stale policy response, `aria-current` on the mobile tab, policy, replay, dossier, QR and tamper workflows. [Harness](../frontend/tests/workspaces.mjs) |
| Judge script | `docs/demo-script.md` lists exact control names, expected figures, timings and recovery steps for a clean start on port 8008. Every named control is exercised by the browser harness. |

## Open work by approved slice

| Slice | Delivered | Remaining acceptance work |
|---|---|---|
| 1 · Deterministic ledger | Integer money, class balances, immutable entries, duplicate receipts, concurrent-delivery and over-return tests, disposable tamper demonstration. | Versioned schema/seal migration and recovery rehearsal, including restart between commit and receipt delivery. Preserve existing hashes and source links during migration. |
| 2 · Bounded intake | Local printed-English image OCR, PDF text extraction, visible readings with per-field provenance and confidence, editable drafts, manual confirmation, transcript-based Hindi/Kannada examples, and four separate consent purposes with an append-only revision history. | OS-confined parser with capability tests, durable LangGraph interrupt/resume, server restart and consent-revocation tests across that workflow, real audio capture/ASR. Handwriting, full invoice line-item reconciliation and scanned-PDF OCR remain limited. |
| 3 · Policy and replay | Synthetic rules with citations, integer Z3 evaluator whose payout bound is proved by a counterexample query, abstention on an undecided solver, both rehearsal scenarios and live ledger inputs. | Human review against an exact insurer wording/version, separate acceptance for wording-specific thresholds and ambiguous electrical damage. The current rules are synthetic and the evaluator proves only the stated bound. |
| 4 · Export and judge readiness | Evidence passport, provenance, minimum-data QR page, selected-record dossiers, stable same-snapshot PDF check, duplicate-safe local queue, guided UI, server-side approval permits bound to session and purpose, a tested clean-start demo script and responsive tests. | Timed offline venue rehearsal, second-device QR and printer checks, audible Soundbox rehearsal, and a measured merchant usability outcome. The technical drawer exposes audit activity; the eval results live in report files. |

**Next agent’s first engineering task.** Start with the quarantine boundary in Slice 2 if preparing for unfamiliar third-party documents. Preserve the current review experience and candidate schema. Acceptance should demonstrate that the parser cannot open the ledger, read policy material, contact the network or submit a dossier, then repeat the unfamiliar-bill test. For a demo-only handover, start instead with the five-act walkthrough on a disposable workspace and record the actual offline completion time.
