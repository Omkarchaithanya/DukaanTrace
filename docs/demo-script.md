# Judge Demo Script (3–5 Minutes) — Paytm Bahi-Sakshi

> **Disclaimer:** Every number, policy rule (`BSUS-DEMO-2026.1`), Soundbox nudge, settlement webhook, and PIBPL queue entry in this demo is **synthetic / sandbox-only**.

## Setup / Clean Reset
1. Start backend (`uvicorn backend.app.main:app --port 8000`) and frontend (`npm --prefix frontend run dev`).
2. Open `http://localhost:5173`, click **Judge Controls → Reset Clean Shop (₹6L Baseline)**.

## 5-Act Live Walkthrough
1. **Act 1 — Messy Shop Intake & Honest Abstention (50s):**
   - Go to **Intake** tab → click **Demo: Smudged Bill (Abstain)**. Show that Bahi-Sakshi abstains (`review_state: abstained`) and asks one concrete Munimji question instead of guessing the ₹ total.
   - Click **Demo: Diwali ₹4L Bill** → **Send Diwali Settlement (₹4L)** → **Replay Same Idempotency Key** (proves `0x Double Count`).
   - Tap **Confirm & Seal Counterfoil in Bahi** (pushes confirmed stock from ₹6,00,000 → ₹10,00,000).
2. **Act 2 — Counterfoil Integrity & Live Tamper Catch (40s):**
   - Open **Counterfoil** tab → show the SHA-256 Merkle root (`Tamper-evident local demo record`).
   - Click **Simulate 1-Digit DB Tamper** → click **Verify Chain** → watch the UI flash red and pinpoint the exact tampered `entry_id`.
   - Click **Judge Controls → Reset Clean Shop** (or re-seed) and confirm Diwali ₹4L bill so the chain is clean for Act 3.
3. **Act 3 — Z3 SMT Formal Policy Proof (50s):**
   - Open **Policy Z3** tab → with ₹10,00,000 stock vs ₹5,00,000 demo cover and ₹3,00,000 Monsoon Flood loss, click **Run Z3 Proof**.
   - Show `VERDICT: PARTIAL`, exact Average Clause math (`₹1,50,000.00` payout, `₹1,50,000.00` haircut), and traceable clause citations (`BSUS-R10`, `p.12`).
4. **Act 4 — 30-Second Shop Disaster Replay (50s):**
   - On **Bahi Home**, show the clearly labelled **Soundbox Closing Nudge [SANDBOX / EMULATOR]**.
   - Tap **Simulate Monsoon Waterlogging Replay →** and step through all 5 states comparing Un-Evidenced Shop vs Bahi-Sakshi Sealed Shop.
   - Check the **Hash-Bound Consent** box and tap **Queue in Mock PIBPL Sandbox**.
5. **Act 5 — Adversarial Stress Tests & Dossier Export (40s):**
   - On **Intake**, click **Demo: Poisoned Injection** → show deterministic `422 Quarantined` block.
   - On **Policy Z3**, click **Test Out-of-Scope Abstain** (*"Is my customer's scooter parked outside covered?"*) → show `Z3 VERDICT: ABSTAIN`.
   - On **Replay**, click **Download Demo PDF** / **Export JSON** showing `DEMO — NOT AN INSURANCE DECISION`.
