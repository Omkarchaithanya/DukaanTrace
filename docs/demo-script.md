# Judge demo script · DukaanTrace

A five-act, four-minute script that runs on one laptop. Every step below was
exercised against the current build with the browser harness in
`frontend/tests/workspaces.mjs`, so the expected outcomes are observed values,
not aspirations.

> **Honest labelling.** DukaanTrace is a hackathon prototype. The policy rules
> (`BSUS-DEMO-2026.2`), the settlement callback, the Soundbox nudge and the
> broker queue are **synthetic and sandbox-only**. Nothing here issues
> insurance, moves money or produces a legal digital signature.

---

## 0 · Clean start (do this before the judge arrives)

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install fastapi uvicorn pydantic z3-solver reportlab pypdf python-multipart pytest httpx
npm --prefix frontend ci
npm --prefix frontend run build
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008
```

Open **http://127.0.0.1:8008/**. The backend seeds the demo shop on first
start. Then reset to the known baseline inside the app:

1. Click **Judge Controls** (top right).
2. Click **Open clean demo**.

**Baseline you should see on the Ledger tab**

| Figure | Value |
|---|---|
| Confirmed stock | ₹6,00,000 |
| Confirmed equipment | ₹2,50,000 |
| Demo cover (sum insured) | ₹5,00,000 |
| Consent chip | `Intake consent granted · 3/4 purposes granted` |
| Chain | 2 seeded entries, verified |

> The port is **8008**, not 8000. If the page shows *Backend API Unreachable*,
> the server is not on 8008 — see [Recovery](#recovery).

---

## 1 · Act 1 — Evidence intake (70 s)

**Tab:** `Intake`

1. Click **Held-out invoice (fixed screenshot fixture) · real OCR read**.
2. The browser runs a local English OCR worker; the server re-reads the text
   with a strict label parser.

   **Expected:** supplier *Kadamba Packaging Works*, item *Corrugated sheets
   bundle*, amount **₹96,250.00** (9,625,000 paise). The invoice date is
   absent, so the candidate is **`abstained`** and the panel asks
   *“What date appears on the invoice?”* The **Field sources & confidence**
   block lists the exact document quote for every field and marks the missing
   date as `missing`.

   *The first read initialises the local OCR worker. The worker, the WASM core
   and the English traineddata are bundled into the build — nothing is
   downloaded at read time — but initialisation takes a few seconds, so wait
   for the candidate card to appear before clicking on.*

3. Type a date into **Invoice date** (any real date; use `2026-12-11`).
4. Click **Confirm & Write to Bahi**.

   **Expected:** a green sealed card appears — `Confirmed · counterfoil #3` —
   the **Confirm & Write to Bahi** button is gone, the text says *“This
   candidate is closed and cannot be confirmed again”*, and a
   **Open sealed counterfoil →** link appears. Confirmed stock becomes
   **₹6,96,250**. Exactly one ledger row was appended.

5. **Optional (if a judge pushes on the unfamiliar bill):** the same invoice can
   be sealed — that is the flow captured in
   `docs/screenshots/unfamiliar-bill-review.png` and asserted by the browser
   harness.

**Say this:** *“The model proposes; the merchant disposes. Nothing reaches the
ledger without my tap.”*

---

## 2 · Act 2 — Counterfoil and tamper (45 s)

**Tab:** `Counterfoil`

1. Click **Verify chain**.

   **Expected:** the chain reports **verified**, with the Merkle root and the
   per-entry hashes.

2. Click **Preview original evidence** → the original uploaded file opens in a
   dialog → press **Esc**.

3. Click **Simulate 1-digit tamper**, then click **Verify chain** again.

   **Expected:** the seal turns red and the failing `entry_id` is named. The
   tamper runs in a **disposable copy**; the merchant ledger is untouched.

4. Click **Return to merchant ledger**.

   **Expected:** the base shop verifies again.

---

## 3 · Act 3 — Formal policy proof (45 s)

**Tab:** `Policy Z3`

1. Confirm the controls read: peril **Monsoon Flood / Waterlogging**, loss
   **300000**, and open **Location and policy questions** → stock location
   **Inside Insured Shop / Godown**.
2. Click **Run Z3 Proof**.
3. Click **Show proof**.

   **Expected (fresh baseline, stock ₹6,00,000, cover ₹5,00,000, loss ₹3,00,000):**

   | Output | Value |
   |---|---|
   | Verdict badge | `Z3 VERDICT: PARTIAL` |
   | ■ Hypothetical Eligible | **₹2,50,000.00** |
   | ■ Average Clause Reduction | **₹50,000.00** |
   | Proof badge | `Invariant proved by counterexample query (UNSAT)` |
   | Policy version | `BSUS-DEMO-2026.2` |
   | Proof line | *Counterexample query … returned UNSAT … so BSUS-R11 holds for every valuation.* |

   If Act 1 sealed the ₹96,250 invoice, stock is **₹6,96,250** and the two
   figures become **₹2,15,439.85** and **₹84,560.15** — the same formula,
   floored to the paise. Say the arithmetic out loud:
   `₹3,00,000 × ₹5,00,000 ÷ stock`, floored to the paise.

4. Click **Test Out-of-Scope Abstain**.

   **Expected:** `Hypothetical amount: ABSTAIN`, two missing facts listed, and
   **no payout at all**.

**Say this:** *“The rule is proved by asking the solver for a counterexample.
If it cannot decide, the app publishes nothing — abstention is a result.”*

---

## 4 · Act 4 — Disaster replay and the evidence dossier (60 s)

**Tab:** `Replay`

1. Click **Monsoon Waterlogging**, then step through **1 Incident**,
   **2 Clause**, **3 Proof**, **4 Math**, **5 Outcome** with **Next Step**.
2. Click **Review exact snapshot**.

   **Expected:** a snapshot digest, the Merkle root, the counterfoil count,
   stock and sum insured **in paise**, the scenario, the consent revision and
   the policy version `BSUS-DEMO-2026.2`.

3. Tick **“I approve exactly this snapshot. Any later ledger or consent change
   invalidates the permit.”**
4. Click **Download PDF** → a `bahi-dossier.pdf` download starts.
5. Click **Review exact snapshot** again, tick the box, then click
   **Queue in broker sandbox**.

   **Expected:** `Queued in Mock PIBPL Sandbox · <dossier id>` and a
   `Latest queued dossier · <id>` line. The footer states that the permit
   *“expires ten minutes after approval and is bound to this browser session
   and purpose.”*

**Say this:** *“The merchant approves an exact snapshot, not a file. Change one
number and the permit stops working.”*

---

## 5 · Act 5 — Adversarial checks and permissions (45 s)

1. **Tab** `Intake` → click **Poisoned Injection Demo**.

   **Expected:** the upload is rejected with HTTP **422** and the banner
   *“The document was not accepted.”* No candidate is created and confirmed
   stock does not move.

2. **Tab** `Ledger` → click the consent chip
   (`Intake consent granted · 3/4 purposes granted`).

   **Expected:** the **Data-use permissions** panel lists four purposes with
   their revision numbers. **External inference** reads **Not granted** — it is
   off by default, and the local reader runs instead.

3. Click **Revoke intake**, then click **Grant intake**.

   **Expected:** the chip changes to `2/4` and back to `3/4 purposes granted`.
   Every decision is appended to a revision history; nothing is edited in
   place. Revoking a purpose also invalidates any open dossier approval.

4. **Optional:** the **Real Backend Audit Trace** at the bottom of the
   **Judge Controls** drawer lists the actions this run actually performed
   (`EXTRACT_CANDIDATE`, `APPEND_BAHI_ENTRY`, `EVALUATE_POLICY`,
   `APPROVE_DOSSIER`, `SUBMIT_MOCK_PIBPL_DOSSIER`, `UPDATE_DPDP_CONSENT`,
   `QUARANTINE_BLOCK`).

---

## Timing summary

| Act | Target | Hard ceiling |
|---|---:|---:|
| 0 · Clean start | 90 s | — (before the demo) |
| 1 · Evidence intake | 70 s | 120 s |
| 2 · Counterfoil and tamper | 45 s | 90 s |
| 3 · Formal policy proof | 45 s | 90 s |
| 4 · Replay and dossier | 60 s | 120 s |
| 5 · Adversarial checks | 45 s | 90 s |
| **On stage total** | **4 min 25 s** | **8 min 30 s** |

If the OCR read is slow on the first attempt, skip Act 1's held-out invoice and
use **Diwali ₹4L GST Bill · Labelled sample, not OCR** instead — it is
pre-labelled, so it opens instantly. That path takes stock from ₹6,00,000 to
₹10,00,000 and makes Act 3's figures exactly **₹1,50,000.00** eligible and
**₹1,50,000.00** haircut.

---

## Recovery

| Symptom | What it means | What to do |
|---|---|---|
| *Backend API Unreachable* on the workspace | The server is not answering on port 8008 | Start it with `.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8008`, then click **Retry Connection** |
| The page is blank or 404 | The frontend has not been built | Run `npm --prefix frontend run build`, then restart the server |
| Intake says *Grant evidence intake consent* | The intake purpose was revoked in an earlier run | On **Ledger**, click the consent chip → **Grant intake** |
| The OCR read takes more than ~30 s | The OCR worker is still initialising | Wait once; the worker, WASM core and English traineddata are bundled locally, so nothing is being downloaded. Then re-run the fixture |
| The held-out invoice reads no amount | The image was altered or the OCR is still loading | Regenerate the fixture with `.venv\Scripts\python.exe evals/make_invoice_fixture.py`, rebuild, and retry |
| The chain shows *Integrity check failed* | A tamper simulation is still open | Click **Return to merchant ledger**, then **Judge Controls → Open clean demo** |
| **Queue in broker sandbox** is disabled | The broker-queue purpose is not granted, or the chain is invalid | Grant the queue purpose in the consent panel; re-check the chain |
| The download does not start | The permit expired (10 minutes) or the snapshot changed | Click **Review exact snapshot**, tick the approval box again, then retry |
| A dossier says *Dossier export consent is not granted* | The export purpose was revoked | Grant **export** in the consent panel |
| A stale snapshot is rejected | The ledger or consent changed after approval | Click **Refresh snapshot**, review the new values, approve again |
| The proof says *Proof service unavailable* | The solver could not decide within its time budget | Click **Retry**. The app never publishes a figure it could not prove |

**Full reset at any time:** **Judge Controls → Open clean demo**. This re-seeds
the baseline ledger and restores the default consent set. Use it between acts
whenever the state has drifted.

---

## What this demo does **not** show

- Any real merchant data, real insurer wording, real broker, real payment rail
  or live Soundbox hardware. Every adapter is labelled as simulated.
- The xAI/Grok quote path is optional and was **not** exercised against a live
  provider in this run; without a key the app states that Grok did not run and
  the local reader is used.
- A legal digital signature. The hash chain is a **local tamper-evident
  record**.
- Hindi and Kannada intake parse **text transcripts**, not microphone audio.
- Any claim about model accuracy. The reproducible evaluation is
  `evals/ai_task_eval.py`; its report states explicitly when the
  model-assisted mode was **not run**.
