# DukaanTrace · Stage 1 submission

**Theme 4 — Insurance for the merchant's business (Merchant Business Cover).**
Repository codename: Paytm Bahi-Sakshi. Product name: **DukaanTrace**.

> **How to read the numbers below.** Every market, licence and metric figure is
> quoted from the research bundle in `docs/research/` (retrieved 12 December
> 2026, reference numbers in brackets) and was **not re-verified online in this
> offline build**. Every engagement, result or partner statement that would
> require our own confirmation is written as an **assumption**, not a fact.
> Nothing here reports a merchant interview, a pilot result or a partnership
> that has not happened. See [research and assumptions](research-and-assumptions.md).

---

### 1. Team and theme

| | |
|---|---|
| **Team name** | DukaanTrace |
| **Theme** | 4 — Insurance · Merchant Business Cover |
| **Members** | `omkarchaithanya` (the repository's Git identity) — full-stack / AI engineering, repository owner and implementer. **Further member names, roles and contact details are to be filled in by the team lead before submission**; they are deliberately left blank rather than invented. |
| **Roles we will need to staff for the pilot** | 2 full-stack / AI engineers (multimodal intake, rule engine, Z3 proof), 1 product / field lead, 1 Paytm merchant-product sponsor, 1 PIBPL-or-insurer compliance reviewer, 2 field-servicing executives — a staffing *plan*, not a claim that these people are already on the team. |
| **Prototype** | One laptop: React + TypeScript, FastAPI, SQLite, Z3. No cloud dependency. [Judge script](demo-script.md) · [Case study](CASE_STUDY.md) |

### 2. Customer and problem

**Segment (evidence-based, not a guess).** Small Indian retail merchants —
kiranas, pharmacies, electronics dealers, textile and hardware shops — that
hold insurable stock and counter equipment and already collect payments
digitally. The segment is evidenced, not asserted:

- Paytm reports **52 million registered merchants** and **16.4 million
  subscription merchants including devices**, with **₹7.1 lakh crore of
  quarterly merchant GMV** and **51,832 average sales employees** (Q2 FY27
  results, 26 October 2026) [2]. This is the channel our product would sit in.
- Public accounts in the research bundle describe the same evidence wall: a
  shop owner whose **₹60** receipt was later traced into a fraud chain and who
  unfroze his account only by producing a bill, UPI details and GST
  information [48]; a **₹1,600** seller dispute [49]; and insurance threads
  describing repeated requests for documents already submitted [23] [24]. These
  are individual public accounts, **not** our interviews, and they do not
  establish national prevalence.
- The structural reason insurance fails for this segment is **under-insurance
  at claim time**: stock is recorded in crumpled GST bills, handwritten
  supplier *parchis* and phone photos, while a flat ₹5 lakh cover is bought
  by guesswork; seasonal stock surges then push real stock far past cover and
  the Average Clause proportionally reduces any partial-loss payout.

**The two jobs that break.** (1) *At purchase time* the merchant cannot prove
what stock and equipment exist, so the sum insured is a guess. (2) *At claim
time* the merchant cannot produce timestamped pre-loss proof, so the claim
becomes a document loop. DukaanTrace works on job (1) and prepares job (2).

### 3. The idea

**A living shop ledger, not a chatbot.** The merchant photographs a supplier
bill; a local reader proposes fields **with the exact document quote for each
field**; the merchant corrects and confirms; a single writer appends an
integer-paise entry to an append-only, hash-chained ledger. The same ledger
then feeds (a) a deterministic policy rehearsal and (b) an evidence dossier.

| Capability | How it works in the prototype |
|---|---|
| **Propose, never assert** | Every field carries its source quote and a heuristic confidence label. Missing facts produce a question, not a guess. One document deliberately hides a silent error, so accuracy is measured against human ground truth, not against the reader. |
| **Human confirmation is the only writer** | A model output never writes to the ledger. A confirmation appends exactly one row; a repeat POST is rejected with HTTP 409. Corrections append a reversal or correction entry — confirmed rows are never updated or deleted (SQLite triggers enforce it). |
| **Proved policy arithmetic** | The payout bound is proved by a counterexample query that must return `UNSAT`. If the solver cannot decide, the app publishes nothing and abstains. All money is integer paise. |
| **Consent and approval are server-side** | Four separate purposes (intake, external inference, export, broker queue) with an append-only revision history. Export and queue need a short-lived permit bound to the session, purpose, consent revision, entry selection, scenario, policy version, Merkle root and stock total. |
| **Honest adapters** | The settlement webhook, the Soundbox nudge and the broker queue are labelled simulators. The chain is a *tamper-evident local demo record*, not a legal digital signature. |

### 4. Market and capture

**Assumption-labelled 12–24-month capture scenario.** The only hard input is
Paytm's own reported merchant base; everything after it is an assumption:

| Step | Value | Status |
|---|---|---|
| Subscription merchants including devices | 16.4 million | **Reported** (Q2 FY27) [2] |
| Merchants holding insurable shop stock/equipment in an active servicing hub, reachable and eligible | 10% → **1.64 million** | **Assumption** (illustrative eligibility rate) |
| Capture over **12–24 months** | **1%–3% of the serviceable subset → 16,400–49,200 merchants** on existing insurer-filed commercial shop policies distributed through Paytm Insurance Broking | **Assumption** — a scenario, not a forecast |
| Revenue | Permitted IRDAI brokerage commissions on initial and renewed policies, plus optional merchant record-keeping value, measured as net incremental contribution after inference, broker review and field onboarding cost | **Assumption**; no revenue has been earned or quoted by a partner |

We deliberately do not publish a national TAM. The research bundle is explicit
that a "massive market" claim is not supported by the available evidence.

### 5. Why Paytm — the right to win

Paytm is the only participant that can reach all four parts of this loop at
once, and each part is already reported as existing:

1. **Merchant distribution** — 16.4 million subscription merchants and AI
   Soundbox counters where daily shop closing already happens [2] [8].
2. **Payment truth** — authenticated merchant settlement events give a
   continuous signal of seasonal stock and GMV surges, turning a once-a-year
   insurance pitch into a timely sum-insured review [2].
3. **Field servicing** — 51,832 average sales employees already visit shops
   for device onboarding, giving a trusted two-minute asset-capture channel
   [2].
4. **A regulated distribution route inside the ecosystem** — Paytm Insurance
   Broking Private Limited (PIBPL) holds a renewed IRDAI broking licence
   (17 February 2026 – 16 February 2029) [12].

**What only a Paytm-native build can do that a generic app cannot:** bind
payment-side truth, shop-side evidence and a regulated broker handoff into
**one** record. A standalone evidence app would have to rebuild the payment
relationship; a standalone broker app would have to rebuild the merchant
relationship. Note the boundary — Paytm already ships a Soundbox AI, a
Perplexity partnership, a Groq partnership and a Claude MCP reconciliation
connector [7] [8] [9] [10], so a generic assistant is not the product. The
differentiator is a **proof-carrying evidence file with a single writer**, not
a chat surface.

### 6. Regulatory and partner route

**Named licensed partner — and an honest statement about our status.**
**Paytm Insurance Broking Private Limited (PIBPL)** is the named route: the
research bundle records its IRDAI broking licence as renewed for 17 February
2026 through 16 February 2029 [12], and Bima Sugam as still in Motor Beta as
of 7 December 2026, with no documented live SME APIs [22].

**No partnership, licence, data-sharing agreement, underwriting approval or
policy access has been granted to this team.** Nothing in this repository
implies one. The **Mock PIBPL Broker Queue** in the prototype is a local
simulator whose output is a labelled file, not a submission to any broker.

Regulatory posture, per the research bundle:

- Distribution, quote issuance, underwriting, pricing and claim adjudication
  stay with PIBPL and its licensed general-insurer partners using existing
  filed/UIN products [11] [12]. The AI never underwrites, never invents a
  stock valuation and never approves a claim.
- Under the DPDP Rules notified 13 November 2025 with a phased 18-month
  rollout [50], granular purpose-specific opt-in consent, instant revocation,
  PII redaction before inference and India-hosted storage are required. The
  prototype implements the first three and a local store; it is **not** a
  production data-protection posture.
- Any published wording must be a human-reviewed, versioned rule table bound
  to an exact document, policy version, page, section and chunk hash. The
  prototype's `BSUS-DEMO-2026.2` table is **synthetic and explicitly
  unverified**.

### 7. First pilot — 30 to 60 days

**Shape.** Onboard **50 consenting Paytm subscription merchants in one
Bengaluru retail cluster** (electronics, pharmacy and kirana) into one
insurer-approved shop-cover workflow through PIBPL, benchmarked against a
**50-merchant control group** using standard manual document collection.
Merchant participation, the insurer approval and the cluster choice are
**requests to the partner teams, not commitments made on their behalf.**

**Exactly one primary metric.**

> **Primary metric — reviewer-accepted evidence dossier completeness.**
> The share of enrolled merchants who produce a complete asset-and-stock
> evidence dossier, accepted by the human reviewer, within **7 days**.

| Threshold | Value | Meaning |
|---|---|---|
| **Target** | **≥ 70%** | The workflow produces a usable dossier for most participants. |
| **Kill / redesign** | **< 50%** | Below this, stop and redesign rather than continue. |

Everything else is **secondary** and reported separately, never blended into
the headline number: minutes to assemble the pack, number of fields the
reviewer had to correct, abstention rate, and silent-error rate. Baseline for
the control group is measured, not assumed.

**We will not claim an improvement before the data exists.** The metric has
not been run.

### 8. What you need

| Ask | Why |
|---|---|
| **1 Paytm merchant product sponsor** | To confirm which settlement events and merchant surfaces are usable, and under what permission. |
| **1 PIBPL / insurer compliance reviewer** | To approve the policy rule table and to score the pilot dossiers. The prototype's synthetic rules cannot go near a real quote without this. |
| **1 field-operations contact** | To reach the pilot cluster. |
| **2 builders + 1 product/field lead** | To run the 30–60 day pilot and keep the single-writer discipline. |
| **Consented merchant records** | Appropriately redacted bills, or a consented merchant export — never live customer data in a hackathon environment. |
| **One approved policy wording PDF + claim/proposal checklist** | Required before any wording is turned into rules, and before the dossier can be scored. |
| **Confirmation on any AI Soundbox developer hook** | If none exists, the fallback is the Paytm for Business phone app — as the prototype does today with a labelled emulator. |
| **A real budget** | Cloud, reviewer time and field costs must come from our own quotes. We have not fabricated any. |

---

**Not built, not tested, not claimed:** no live xAI/Grok request; no licensed
partner; no merchant pilot; no production DPDP posture; no OS-level quarantine
process; no microphone speech recognition (Hindi/Kannada are **text
transcript** parsing); no legal digital signature; no insurer decision; no
money movement. [Case study](CASE_STUDY.md) · [Judge script](demo-script.md) ·
[Research and assumptions](research-and-assumptions.md) · [Source bundle](research/)
