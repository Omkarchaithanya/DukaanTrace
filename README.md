<div align="center">
  <img src="frontend/public/bahi-mark.svg" width="72" height="72" alt="">
  <h1>DukaanTrace</h1>
  <p><strong>A local-first evidence ledger for Indian merchants</strong></p>
  <p><a href="#quickstart">Run locally</a> · <a href="#how-it-works">Architecture in motion</a> · <a href="#follow-one-bill">Judge walkthrough</a> · <a href="docs/demo-script.md">Demo script</a> · <a href="docs/STAGE1_SUBMISSION.md">Stage 1 submission</a> · <a href="docs/CASE_STUDY.md">Case study</a> · <a href="docs/AGENT_HANDOFF.md">Developer guide</a></p>
</div>

A payment receipt can tell a shopkeeper when money moved. After a flood, the harder question is **which goods were on the shelves?** DukaanTrace links the original supplier bill, the merchant’s corrections and a verifiable ledger entry. A merchant can then rehearse a loss against the recorded stock and assemble an evidence dossier.

Built for the **Paytm Build for India AI Hackathon · Merchant Business Cover**. The demo runs on one laptop with React, FastAPI, SQLite and Z3.

## What you can do

- **Bring your own bill.** Read a printed English invoice locally, inspect the extracted text and correct the draft before confirming it. Every field carries its source quote and a heuristic confidence label. [See an unfamiliar bill under review](docs/screenshots/unfamiliar-bill-review.png)
- **Trace a purchase or return.** Inspect the original evidence, verify the entry chain, or cross out a return while preserving the purchase history. [Open the evidence passport](docs/screenshots/passport.png)
- **Test a loss scenario.** Change the inputs, inspect the synthetic policy clause and see the calculation in integer paise. The payout bound is proved by a counterexample query, and an undecided solver publishes nothing. [See the policy lab](docs/screenshots/policy.png)
- **Control what leaves the shop.** Grant or revoke each purpose — intake, external inference, export, broker queue — and read the append-only revision history. [See the permissions panel](docs/screenshots/bahi.png)
- **Hand over the evidence.** Approve an exact snapshot for PDF or JSON export, or send it to the local mock broker queue. The approval is a short-lived permit bound to this browser session and purpose. [See the replay workspace](docs/screenshots/replay.png)

## Quickstart

From the repository root in **Windows PowerShell**, use Python 3.13 and Node.js 22.12 or newer. Initial dependency installation requires internet access. After installation and build, OCR and the strict label reader work without provider keys. Set XAI_API_KEY in the server environment **and** grant the `external_inference` consent purpose to enable one xAI quote request per eligible bill. That permission is **off by default**; the local reader runs instead and the app states that Grok did not run. BAHI_LLM_MODEL overrides grok-4-fast. Sample images bypass the model.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install fastapi uvicorn pydantic z3-solver reportlab pypdf python-multipart pytest httpx
npm --prefix frontend ci
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008
```

Open the [merchant workspace](http://127.0.0.1:8008/) or [interactive API docs](http://127.0.0.1:8008/docs). On first start, the backend seeds an empty database with the demo shop. For a fresh rehearsal, choose **Judge Controls → Open clean demo**.

<details>
<summary><strong>Frontend development and local configuration</strong></summary>

Keep the backend on port 8008 and run `npm --prefix frontend run dev` in a second terminal. Vite serves the [development UI](http://localhost:5173) and proxies API calls to FastAPI. The npm package lives in `frontend/`.

| Setting | When to use it |
|---|---|
| `BAHI_DB_PATH` | Give a rehearsal its own persistent SQLite file. Defaults to `data/bahi_sakshi.db`. |
| `BAHI_API_ORIGIN` | Point the Vite development proxy at a different backend port. |
| `BAHI_VERIFICATION_ORIGIN` | Set a reachable read-only verification origin for QR scans on another device. |

</details>

### Your first API call

With the server running, verify the current merchant ledger from a second PowerShell terminal.

```powershell
$chain = Invoke-RestMethod http://127.0.0.1:8008/api/v1/ledger/verify
$chain | Select-Object valid, total_entries, merkle_root, corrupted_entry_id
```

On a fresh seeded shop, expect a valid chain with two entries. The service computes the root from the stored records. The judge’s tamper exercise runs in a separate browser workspace, so a fresh terminal request continues to verify the base shop.

## How it works

[![Animated architecture diagram showing bill intake, merchant confirmation, ledger, policy evaluation, counterfoil verification and dossier approval](docs/architecture-flow.svg)](docs/architecture-flow.svg)

Read across the top row to the first amber card. **Confirm** appends the entry. From there, the ledger feeds two readers: the policy engine rehearses a hypothetical loss, and the counterfoil resolves the source evidence. Their outputs meet at the second amber card, where the merchant chooses what to export. The dashed line is an optional settlement reference. [Open the full-size SVG](docs/architecture-flow.svg) · [Read the backend contracts](docs/AGENT_HANDOFF.md#http-map)

## Follow one bill

![Merchant dashboard showing confirmed stock, demo cover and the latest receipt](docs/screenshots/bahi.png)

Start with an unfamiliar English invoice. Upload it, compare the reading with the original, supply any missing fields and confirm. Then open a clean demo and use the labelled Diwali fixture for this repeatable experiment. Watch the **confirmed stock** column as you go.

| What you do | What the shop records | Confirmed stock |
|---|---|---:|
| Open the seeded ledger | ₹5 lakh of illustrative cover. Equipment has its own balance. | ₹6,00,000 |
| In **Intake**, open **Diwali ₹4L GST Bill** | A candidate with a supplier, items and amount, ready for review. | ₹6,00,000 |
| Send the ₹4 lakh settlement, then replay it | One payment receipt. The duplicate delivery returns the original receipt. | ₹6,00,000 |
| Check the fields and confirm the bill once | A new ledger entry linked to the bill digest and the merchant’s confirmation. | ₹10,00,000 |
| Rehearse a ₹3 lakh flood loss at the insured premises | The synthetic average-clause calculation returns ₹1.5 lakh: ₹3 lakh × ₹5 lakh ÷ ₹10 lakh. | ₹10,00,000 |

Open **Counterfoil** to inspect the evidence passport and verify the chain. Try **Simulate 1-digit tamper** to see which entry fails verification in a disposable copy. The merchant can also approve a PDF or JSON dossier and submit it to the **Mock PIBPL Broker Queue**; the approval is a ten-minute permit bound to the session, the purpose, the selected entries and the consent revision, so any later change invalidates it.

<details>
<summary><strong>Try a bill the demo has never seen</strong></summary>

Upload a clear printed English PNG or JPEG, or a PDF with selectable text, up to 5 MB. Images use an English OCR worker bundled with the app. Open **What DukaanTrace read** to compare the masked transcription with the proposed fields. Correct the supplier, item, date or amount, then confirm. For a scanned PDF, upload a clear page image. Hindi and Kannada intake currently accepts transcripts.

![Review of an unfamiliar invoice showing extracted text and editable fields before confirmation](docs/screenshots/unfamiliar-bill-review.png)

</details>

[Phone layout](docs/screenshots/mobile-ledger.png) · [Evidence passport](docs/screenshots/passport.png) · [Tamper detection](docs/screenshots/tamper.png) · [Disaster replay](docs/screenshots/replay.png)

> [!NOTE]
> This is a hackathon sandbox. Policy outputs are hypothetical. Settlement events, Soundbox nudges and broker submissions are simulated. The local hash chain supports integrity checks. Insurance decisions, money movement and legal digital signatures are outside the demo.

## Repository guide

| If you are working on… | Start here |
|---|---|
| Merchant UI, judge walkthrough or bill reading | [React and TypeScript screens](frontend/src/components/), [browser OCR worker setup](frontend/src/readBillImage.ts) |
| HTTP requests, consent and persistence | [FastAPI router](backend/app/routers/api.py), [Pydantic schemas](backend/app/models/schemas.py), [SQLite tables and triggers](backend/app/db.py) |
| Money, returns and evidence integrity | [Ledger service](backend/app/ledger/service.py), [settlement service](backend/app/webhooks/service.py). Amounts use integer paise. Returns append a linked entry and cannot exceed the original entry’s remaining value. |
| Rules, abstention and exports | [Synthetic rule catalog](backend/app/policy_z3/rules.py), [Z3 evaluator](backend/app/policy_z3/engine.py), [dossier generation](backend/app/dossier/). Missing facts or unsupported questions can yield an abstention. |

## Verify a change

```powershell
.venv\Scripts\python.exe -m pytest backend/tests -q
.venv\Scripts\python.exe evals/run_evals.py
.venv\Scripts\python.exe evals/ai_task_eval.py
npm --prefix frontend run build
```

The last recorded backend run passed **83 tests** with one Starlette test-client deprecation warning. The separate evaluation harness recorded **28/28 cases** across financial integrity, document handling, policy trust, intake and consent. The suites overlap. [Case-by-case results](evals/latest_report.json)

`evals/ai_task_eval.py` is the reproducible AI-task measurement: it reads nine held-out unfamiliar invoices and reports field accuracy, silent errors, correction rate, abstention rate and median latency for the **no-AI** path. The model-assisted path is reported as **NOT RUN** when no provider key is configured — no live-provider number is ever invented. [Report](evals/ai_task_report.json)

For browser acceptance, run `node frontend/tests/workspaces.mjs` after building, with Playwright and Chromium available. The harness starts an isolated backend, reads the checked-in unfamiliar invoice fixture through the documented control, exercises a single confirmation, forces a repeat confirmation to prove it is rejected with HTTP 409, verifies the chain, catches a tampered digit, rejects a stale policy response, checks the active mobile tab's `aria-current`, and exercises all five workspaces at six viewport widths. [Browser harness](frontend/tests/workspaces.mjs) · [Engineering handoff](docs/AGENT_HANDOFF.md)

The judge-facing script is [docs/demo-script.md](docs/demo-script.md): every control name, expected figure and recovery step in it is exercised against the current build.

## Contributing and roadmap

Start with the [engineering invariants](AGENTS.md). For a change to money, ingestion or exports, include the input, the expected ledger effect and a reproducible check. For an interface change, include desktop and phone screenshots and exercise the affected step in the judge walkthrough. Use synthetic bills in contributions to keep merchant data private.

The next engineering milestones are OS-level isolation for the document parser, durable pause/resume for invoice review, and human review of insurer wording before any wording is published. Purpose-specific consent, server-side approval permits and a proved policy invariant are already implemented. Today’s scanner runs inside FastAPI, and the policy lab uses a versioned synthetic rule set. [Delivery plan](implementation_plan.md) · [Completed work and open gates](docs/AGENT_HANDOFF.md)

**License status.** The repository currently has no project-level license file.
