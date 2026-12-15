# Research & Assumptions Ledger — DukaanTrace (repository codename: Paytm Bahi-Sakshi)

## 1. Source Ledger (From Supplied Research Bundle)
The workspace includes 16 research markdown files extracted to `docs/research/`. Per our claim-hygiene policy, numbers and regulatory claims from research files are treated as input context, not authoritative live data, unless independently verified.

| Claim / Context | Source in Bundle | Verification Status | Product Usage |
|---|---|---|---|
| Paytm Build for India AI Hackathon (Theme 4: Insurance — Merchant Business Cover) | `docs/research/Paytm Bahi-Sakshi_...md` | Context from user brief | Framing & demo narrative only |
| Paytm Q2 FY27 metrics (52M merchants, 16.4M subscription devices, ₹7.1L Cr GMV) | `docs/research/Paytm Bahi-Sakshi_...md` [2] | Unverified externally in this offline build; omitted from app UI | Cited in `docs/CASE_STUDY.md` only with source attribution |
| PIBPL IRDAI broking licence (renewed 17 Feb 2026 – 16 Feb 2029) | `docs/research/Paytm Bahi-Sakshi_...md` [12] | Unverified externally in this build | Used only to frame why Mock PIBPL Queue is a broker handoff, not underwriting |
| Bima Sugam in Motor Beta (Dec 2026); no open SME APIs | `docs/research/Paytm Bahi-Sakshi_...md` [22] | Unverified assumption | Prototype uses local Mock PIBPL Queue |
| IRDAI Bharat Sookshma Udyam Suraksha (BSUS) Average Clause concept | `docs/research/Paytm Bahi-Sakshi_...md` | Illustrative formula implemented in demo rule set | Tagged `DEMO_ILLUSTRATIVE_RULE` in Z3 engine & UI |
| DPDP Rules (granular opt-in consent, revocation, PII redaction) | `docs/research/Paytm Bahi-Sakshi_...md` [50] | Design principle implemented | Consent gate & PII redactor implemented in prototype |

## 2. Explicit Unverified Assumptions & Demo Boundaries
1. **Policy Wording (`BSUS-DEMO-2026.2`)**: Because an official insurer-signed BSUS PDF is not bundled in this repo, all 12 Z3 rules are explicitly tagged `status: "demo"` (`UNVERIFIED_DEMO_RULE`) with illustrative section/page references and an explicit banner: *"DEMO — NOT AN INSURANCE DECISION"*. The published payout bound (BSUS-R11) is proved by a counterexample query that must return `UNSAT`; if the solver cannot decide, the app publishes nothing.
2. **Average Clause Illustrative Formula**:
   $$\text{Eligible Payout (paise)} = \left\lfloor \frac{\min(\text{Loss}, \text{Stock}) \times \min(\text{Sum Insured}, \text{Stock})}{\text{Stock}} \right\rfloor$$
   where $\text{Stock} > \text{Sum Insured}$ triggers proportional under-insurance reduction (e.g., ₹5,00,000 Sum Insured, ₹10,00,000 Stock, ₹3,00,000 Loss $\Rightarrow$ ₹1,50,000 hypothetical payout). Computed strictly in integer paise.
3. **OCR / Vision / Indic Voice**: No external API keys are required. The browser runs a local English OCR worker; the server re-reads the text with a strict label parser (`read_invoice_with_provenance`) and never treats document text as instructions. `DemoSpeechTranscriber` parses sample Hindi/Kannada **text transcripts**, not microphone audio. The one optional external provider is **xAI (Grok)**: it receives one quote request per eligible bill only when `XAI_API_KEY` is set **and** the merchant has granted the `external_inference` consent purpose, and a model quote is accepted only when it appears verbatim in the document and only for a field the local reader could not read. Other providers named in the research bundle (Gemini, Groq, Sarvam) are research candidates, not shipped adapters.
4. **Tamper-Evident Local Demo Record**: SHA-256 chaining + Merkle root detects local DB tampering deterministically, but without a third-party RFC-3161 TSA or hardware HSM, it is labelled **"tamper-evident local demo record"**, not a legally binding digital signature.
5. **Soundbox & Settlement Webhooks**: Both are clearly labelled local sandbox emulators. Matching a settlement UTR proves payment reconciliation only—never ownership, delivery, or physical stock on hand.
6. **Consent and Approval**: Data use is granted per purpose (`intake`, `external_inference`, `export`, `queue`), each decision is appended to an immutable revision history, and external inference is off by default. Dossier export and broker-queue submission require a server-side permit bound to the session, purpose, consent revision, entry selection, scenario, policy version, Merkle root and stock total, expiring after ten minutes.
