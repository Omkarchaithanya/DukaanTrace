# DukaanTrace project status · 14 December 2026

> **Reading this file.** The section immediately below is the current verified
> state. Every section further down is a **historical log entry**: the test
> counts, run times, amounts and product names in those sections describe the
> build that existed at the time and are superseded. They are kept so the
> history of the project stays readable. Where a historical entry says
> “Parchi”, “Paytm Bahi-Sakshi”, “20/20” or “48 passes”, read it as the state
> of that earlier build, not of today’s.

## Current verified state · 14 December 2026

**Verification run against this branch**

| Suite | Command | Result |
|---|---|---|
| Backend regression | `.venv\Scripts\python.exe -m pytest backend/tests -q` | **83 passed**, 1 Starlette test-client deprecation warning |
| Offline evaluation | `.venv\Scripts\python.exe evals/run_evals.py` | **28/28 passed** |
| AI-task evaluation | `.venv\Scripts\python.exe evals/ai_task_eval.py` | no-AI path: **88.9 % field accuracy, 1 silent error, 11.1 % corrections, 55.6 % abstentions, ≈ 45–65 ms median (run-dependent)**. Model-assisted mode: **NOT RUN — no provider key configured** |
| Production frontend | `npm --prefix frontend run build` | built successfully |
| Browser acceptance | `node frontend/tests/workspaces.mjs` | five workspaces at six viewport widths; single-confirmation, stale-response, `aria-current` and fixed-fixture assertions passed |

**What changed in this round (nine ordered slices)**

1. **Approval permits.** Dossier export and broker-queue submission now need a
   server-side permit issued by `POST /api/v1/dossier/approve` against an
   observed snapshot digest. The permit is bound to the browser session, the
   purpose, the consent revision, the exact entry selection, the scenario, the
   policy version, the Merkle root and the stock total; it expires after ten
   minutes and is revoked by any consent or ledger change. The old
   deterministic public hash is gone and no credential appears in a GET URL.
2. **Purpose consent.** `intake`, `external_inference`, `export` and `queue`
   are separate permissions with an append-only revision history, readable at
   `GET /api/v1/merchant/consent/history`. External inference is **off by
   default**, is re-checked immediately before any transmission, and receives a
   redacted, de-duplicated, length-capped payload.
3. **Intake confirmation state.** A confirmed candidate becomes a sealed card
   with a link to the appended entry; the repeat-submit control disappears and
   a forced repeat POST returns **409** with no extra ledger row.
4. **One measurable AI task.** Reading an unfamiliar invoice into sourced
   fields, with per-field provenance and confidence, a clarification question
   and mandatory human confirmation. Measured by `evals/ai_task_eval.py` over
   nine held-out fixtures. The model-assisted arm reports **NOT RUN** when no
   provider is configured; no live-provider number is invented.
5. **Policy trust semantics.** The payout bound is proved by a counterexample
   query that must return **UNSAT**. An undecided or timed-out solver yields
   `ABSTAIN` with no figure. The electrical scenario is shop-stock-only, with
   an explicit note that equipment is not a valued class.
6. **Short write locks.** Idempotency is checked before inference, the
   provider call runs outside any write transaction, and consent and
   idempotency are re-checked inside a short commit transaction. A delayed
   provider no longer blocks a concurrent writer.
7. **Judge UX.** No stale post-confirmation state, stale policy responses are
   discarded, the active mobile tab exposes `aria-current="page"`, errors are
   announced, and the unfamiliar-invoice screenshot uses a fixed checked-in
   fixture.
8. **Demo script.** `docs/demo-script.md` is a tested clean-start script with
   exact control names, expected figures, timings and a recovery table.
9. **Hackathon package.** `docs/STAGE1_SUBMISSION.md` and
   `docs/CASE_STUDY.md` carry the eight Stage 1 sections and the detailed case
   study, with every assumption labelled.

**Naming.** The product is **DukaanTrace**. “Paytm Bahi-Sakshi” is the
repository codename used in `AGENTS.md` and the architecture notes, and
“Parchi” was an earlier working name; both are historical.

**Provider description.** The only optional external provider is **xAI
(Grok)**, reached through one quote request per eligible bill when
`XAI_API_KEY` is set **and** the `external_inference` purpose is granted. No
live xAI request has been made in this repository. Earlier notes about
Gemini, Groq or Sarvam integrations describe research candidates, not
shipped adapters.

**Still simulated or untested.** The settlement webhook, the Soundbox
emulator and the PIBPL broker queue are simulators. The hash chain is a local
tamper-evident record, not a legal signature. The document scanner runs inside
FastAPI rather than in a separate OS process. Hindi and Kannada intake parse
text transcripts, not microphone audio. The live xAI path, physical Soundbox
hardware, remote-device QR verification, a licensed insurance partner and
model-assisted evaluation numbers are all untested here.

## Historical record

## Stage 1 submission check

The current submission leads with an unfamiliar printed invoice. Diwali and smudged fixtures carry a sample label before upload. The policy screen opens with the amount and one citation; detailed proof is expandable. Backend regression checks returned 48 passes with one test-client warning. The four added upload cases cover an unambiguous GST amount, conflicting totals, a table row and a missing total. All four preserve confirmed stock before review.

## Bill-reader integration

Optional xAI quote extraction is wired for unfamiliar uploads. Only a successful grounded response earns the Grok read label. Verification against the live provider is deferred until a key and an authorized bill are available. No live xAI request was made. The offline suite passed 44 tests with one Starlette deprecation warning. All 20 evaluations and the production build passed. The no-key browser rehearsal read ₹920.83 from a newly generated PNG, asked for its date, and recorded one entry after confirmation. All five workspaces passed at six widths. Earlier offline-only descriptions are historical. [Current Stage 1 submission](STAGE1_SUBMISSION.md)

## Judge-facing redesign

The closing-time dashboard now uses locally bundled, generated kirana artwork. A merchant can review a bill directly. A judge can select **Start judge walkthrough** to move through five live workspaces with a prompt for each act. Advancing the guide changes the view only. Intake displays a scan indicator during reading, and replay changes its scene palette with the selected incident. The interface respects the system reduced-motion setting.

The production build and 28 backend tests passed (one test-client deprecation warning). Browser coverage includes all five walkthrough prompts, six viewport widths, a new bill outside the fixtures, verification, dossier and replay. [Desktop](screenshots/bahi.png) · [Phone](screenshots/mobile-ledger.png)

Skills used: frontend-design and motion-foundations. Skipped animejs-animation because the existing motion stack and CSS cover these interactions.

DukaanTrace replaces Parchi as the product name. The dashboard puts a flood scenario beside the latest confirmed ledger receipt. Judges can review a bill or rehearse a loss directly. The invoice desk places the source and editable candidate side by side on desktop and stacks them on mobile.

The production frontend built successfully. Backend verification returned **28 passed, 1 warning** (Starlette test-client deprecation). Browser checks passed across all five workspaces at six widths, including intake, policy proof, dossier, QR and tamper flows. An unfamiliar PNG yielded ₹1,831.37, prompted for a missing date, retained its extracted text after reload and produced one linked entry after confirmation.

[Dashboard screenshot](screenshots/bahi.png) · [Invoice review screenshot](screenshots/unfamiliar-bill-review.png) · [Judge pitch and remaining product gaps](JUDGE_PITCH.md)

## Earlier slice reports

The project owner approved Phase 0. Its deliverables are the [PID](prd.md), [architecture](architecture.md), [skills inventory](SKILLS_INVENTORY.md) and [four-slice plan](../implementation_plan.md).

| Area | Completed or available | Remaining acceptance work |
|---|---|---|
| Design | Proposed database schema exercised in memory, ledger mutation triggers checked, 12 synthetic clause hashes checked and the example payout proved in Z3. | Ship the versioned schema and migrate or archive historical data. |
| Ledger and settlements | Integer-paise writer, linked adjustments, SQLite triggers, hash-chain and Merkle verification, basic replay receipt. | Enforce both ingestion credentials on every path, handle concurrent deliveries, separate equipment from stock and test reversal limits. |
| Intake | Upload and candidate review, sample voice transcripts, scanner and low-confidence flow. | Restricted OS process, granular consent, durable LangGraph interrupts, restart and reconnect tests. |
| Policy | Synthetic versioned evaluator and abstention UI. | Correct the mis-scaled enterprise ceiling in a new version, separate insured classes and obtain human review before enabling real wording. |
| Interface and exports | Five views, responsive layout, evidence passport, replay, mock queue and PDF/JSON downloads. | Bind approved selection and scenario to a session and purpose, verify stable exports, and rehearse both replay scenarios offline. |
| QA and startup | Earlier prototype verification recorded 19 backend tests and 20 evaluation cases passing. A direct API health probe returned OK during startup troubleshooting. | Record new results after each implementation change. Confirm the frontend and API work through one browser origin. The frontend package runs with npm --prefix frontend run dev from the repository root. |

Historical passes describe the prototype tested at that time. Completion requires the gates in the approved plan, including a timed five-act browser run, current screenshots and an offline runbook.

## First implementation checkpoint after approval

The settlement simulator now requires a client payload hash. It recomputes that hash before looking up a receipt and serializes concurrent writers before checking the idempotency key. The frontend generates the matching digest. A regression assertion verifies that changing the amount while retaining the old digest fails.

The workspace pytest run using a fresh temporary directory returned **19 passed, 1 warning in 8.50s**. The warning concerns the FastAPI test client's HTTP dependency. The UTF-8 evaluation run returned **20/20 passed**. The following upload checkpoint supersedes this initial test count. The five-act browser rehearsal and restricted-process checks remain open.


## Latest verified status

Uploads now require both an idempotency key and SHA-256 digest. Missing either returns HTTP 422. Final pytest output was **20 passed, 1 warning in 6.33s**. The evaluation harness returned **20/20 passed** and the production frontend build succeeded. In a separate synthetic database the browser displayed a duplicate settlement receipt for the same key and one unconfirmed candidate after a Diwali bill upload. The review instance runs at http://127.0.0.1:8020/. The remaining Slice 1 work includes concurrent-delivery regression tests, class-aware inventory, reversal bounds and the versioned schema migration.

## Slice 1 concurrency, returns and class balances · 13 December

Two API requests were released together from a thread barrier. Each request opened its own SQLite connection. For both invoice upload and settlement delivery, the responses shared the same business receipt, exactly one response indicated replay, and the database contained one receipt and no additional confirmed ledger entries.

The ledger writer now takes a write transaction before reading remaining value. After a partial return, a request exceeding the remaining value by one paise failed. Two concurrent requests then tried to return the exact remainder. One succeeded, the other received HTTP 400, subsequent returns failed, and chain verification passed.

Stock and equipment project separately from the original entry type. A fridge return reduces equipment only. New disposable fixtures seed ₹6 lakh of stock and ₹2.5 lakh of equipment. Existing entries retain their recorded values. The tamper simulation now changes a digit while populating a separate database, and fresh-workspace seeding no longer disables ledger triggers.

Verification: **23 passed, 1 warning in 12.32s**; **20/20** offline evaluation cases; production frontend built in **7.18s**. The warning is the existing Starlette test-client deprecation. Remaining Slice 1 gates include the versioned seal/schema, consent history and migration rehearsal. Slices 2–4 remain open.

Consent decisions now append an immutable revision in the same transaction as the current consent state. Historical decisions are not reconstructed. Independent permissions for intake, inference, export and queue remain pending. The browser showed ₹6,00,000 stock and ₹2,50,000 equipment separately on the new review instance at http://127.0.0.1:8021/.
Latest verification after the consent-history change: **24 passed, 1 warning in 11.56s** and **20/20 evaluations passed**. Frontend production build passed. Skills used: designing-data-intensive-applications and database-design for transaction boundaries, projections and append-only history.

## Judge acceptance run · 13 December 2026

| Judge surface | Evidence and result |
|---|---|
| Bahi and judge drawer | Stock and equipment shown separately, consent revoked and granted, drawer opened/closed, fresh demo reset. Soundbox Play control exercised in headless Edge. Physical audio and pronunciation require an audible device rehearsal. |
| Intake | Exact sample image opens a pending candidate; confirmation affects the ledger. Smudged image abstains, suspicious text is blocked, renamed ordinary input receives no invented invoice amount. Structured JSON and original-evidence preview exercised. Hindi and Kannada text samples produce purchase and return drafts. A novel INR 127.65 purchase gives 12,765 paise; a separate return without an amount asks for clarification. |
| Settlement and ledger | A duplicate delivery replays the original receipt. Concurrent delivery, immutable rows, partial returns, over-returns, merchant consent, chain verification, safe copy tamper and restoration are covered by the backend suite. |
| Counterfoil and verification | Original evidence preview, full-screen passport, selected dossier, entry JSON/PDF endpoints, QR/public page in a separate browser context, verified/tampered states, limited public fields and service-unavailable state. |
| Policy | Synthetic Z3 rule version 2026.2. Tests at the ₹5 crore boundary and one paise above. Non-round losses vary the computed output, unknown premises and unsupported questions abstain. The ₹10 lakh stock / ₹5 lakh cover illustration uses backend arithmetic. |
| Replay and exports | Both scenarios and all five stages exercised. PDF and JSON download, mock queue, stale consent/snapshot rejection, duplicate submission returning one receipt and repeat PDF byte equality were tested. |
| Layout and runtime | Bahi, Intake, Counterfoil, Policy and Replay at 390, 768, 1024, 1280, 1440 and 1920 CSS pixels. Browser harness checks horizontal overflow and uncaught page errors. Screenshots are under docs/screenshots. |

Fixed during review: filename-triggered synthetic amounts, a fabricated ₹42,000 voice-return fallback and prefilled voice metadata, an incorrect enterprise-cap unit, unrecognized free-text queries falling through to numeric policy results, repeat queue inserts, export-time PDF variance and a narrow-screen receipt overflow.

Final backend test output: **27 passed, 1 warning in 7.65s**. The warning is the existing Starlette TestClient dependency deprecation. Evaluation output: **20/20 passed**. TypeScript and production Vite build passed. These are separate suites with overlapping cases.

**Limits of acceptance.** Known invoice images and text examples are explicitly synthetic. Offline intake does not perform general image OCR or microphone transcription. The worker capability evaluation checks imports; it does not demonstrate OS confinement. Durable LangGraph restart/resume, granular purpose/session approval and human approval of insurer wording remain open. Hash seals demonstrate local integrity. Physical Soundbox hardware, remote-device QR connectivity, printer output, and live broker/provider integrations were outside this local browser run. A same-snapshot PDF equality check covers the dossier export path.

## Parchi identity and judge introduction

The merchant-facing prototype is now **Parchi**. The overview opens with a hypothetical flood question, live ledger and cover figures and a direct route to invoice intake. The paper-slip mark is used in navigation, verification, passports and the favicon. See [judge pitch and product review](JUDGE_PITCH.md).

## Unfamiliar invoice intake · implemented and browser-tested

A judge can now upload an unfamiliar PNG/JPEG bill for local English OCR, or a PDF with an embedded text layer. Intake presents **What Parchi read** beside the editable candidate. A text view with supported PII patterns masked is stored separately from the original bytes. Both the text and pending candidate survive a reload. The two named demo images retain their explicit preset label.

**Observed end-to-end:** The browser rendered a new Orchard Paper House invoice to PNG with a run-specific total of ₹4,789.70 and an unreadable date. It uploaded the image through the normal file input. Parchi read the supplier, “Packing cartons” and **478,970 paise**, requested the date and left the confirmed stock unchanged. After reload, the reviewer entered 11 December 2026 and changed the description to “Packing cartons, 2 bundles”. Confirmation appended exactly one entry with those corrections and the original file digest. Stock increased by exactly 478,970 paise and the chain verified. [Browser review screenshot](screenshots/unfamiliar-bill-review.png)

A separately generated PDF contained two conflicting grand totals. The backend read its supplier and date, masked its contact email, and requested the amount. The backend run returned **28 passed, 1 warning in 11.92s**; the offline evaluation harness returned **20/20 passed**. The production build passed and the five-workspace browser harness exercised the image flow alongside the existing demo.

**Scope:** The reader proposes fields from recognizable printed labels. It does not reconcile arbitrary multi-line item tables or establish ownership. For handwritten, non-English or image-only PDF bills, a judge may need to enter fields manually or upload a clear page image. The browser supplies untrusted OCR text; the server validates and scans it, and the merchant confirms the actual ledger values.

Final repeat on the shipped build: a newly rendered bill for **₹3,149.11** also passed OCR, reload, correction, one-entry confirmation and chain verification. The linked screenshot shows this second run. All five workspaces passed at six viewport widths.

## Correction projection and verification tooling — 13 December 2026

**Defect found and fixed.** A `CORRECTION` entry was added to the running balance instead of replacing the corrected entry's remaining declared value, so correcting a ₹6,00,000 stock line to ₹4,20,000 projected ₹10,20,000. Because that projection feeds the ledger totals, the Z3 policy context and the hash-bound dossier stock total, the over-count could inflate declared stock and shift cover arithmetic. Corrections are now projected as a replacement, and a return of an already-corrected entry is capped at its remaining value rather than its original amount. A correction restating a return adjusts only the difference. Confirmed rows are still never updated; only the projection changed.

**Tooling fixed.** `evals/run_evals.py` now bootstraps the repository root on `sys.path`, so the documented command runs without a wrapper, and it prints through the console encoding, which removes the Windows `cp1252` `UnicodeEncodeError` on the rupee case name that previously produced a spurious exit code 1. A duplicated `merchant_id` field was removed from `SettlementWebhookRequest`, and an unused chain verification was dropped from the counterfoil PDF route. The README verification block no longer needs the `PYTHONIOENCODING` workaround.

**Verification:** backend suite **49 passed, 1 warning in 11.68s** (one new correction/return test); offline evaluations **20/20 passed** directly through `.venv\Scripts\python.exe evals/run_evals.py`; production frontend build passed. A headless Chrome runtime smoke test clicked all four tabs plus both verification outcomes (verified and not found) with zero console errors, exceptions or `HTTP >= 400` responses.

**Frontend defects fixed.** Four confirmed defects were repaired. The policy loss field was a numeric input parsed inside the solver's `try`, so typing `3e5` reported a Z3 solver failure and pasting `3,00,000` was silently swallowed into an `ABSTAIN`; the field now accepts Indian digit grouping and reports a field-level error without contacting the solver. Clearing the intake amount fell back to the hidden OCR amount on confirmation, so a reviewer could seal a total the field no longer showed; a cleared field now blocks confirmation. Evidence upload and the settlement simulator used `crypto.subtle` without a secure-context check, and the counterfoil copy button used `navigator.clipboard` unconditionally, so both failed with opaque errors on a plain-HTTP LAN address; each now explains what is missing. A demo invoice fixture that failed to load left an unhandled rejection and a dead button, and is now routed through the error toast. Browser-observed results: `3e5` produced the inline message "Enter rupees with up to two decimal places." with no solver error, `3,00,000` evaluated to a ₹2,50,000 hypothetical amount, a cleared amount blocked confirmation with the ledger left at two entries, and an untouched field still sealed ₹4,00,000.00 as before.
