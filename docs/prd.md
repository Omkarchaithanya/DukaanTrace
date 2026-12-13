# Paytm Bahi-Sakshi · Project Initiation Document and Product Requirements

**Decision requested** · Approve the scope and acceptance gates for a 48-hour Merchant Business Cover hackathon build. **Status** · Draft for project-owner review, 12 December 2026. This brief is derived from the project, its working prototype and the supplied requirements. The project owner appoints a policy reviewer before any rules can carry reviewed status.

## Why build it?

A kirana merchant can have invoices, a bank reference and an old sum-insured figure without a usable account of what was in the shop before a loss. A payment reference establishes a payment event. Identifying the goods, their owner, date, location and value requires separate evidence. The merchant needs to inspect what the system inferred, correct it and understand which questions remain open.

The proposed outcome is a local demo in which a merchant turns a bill into a confirmed record, checks its integrity and sees how a specified hypothetical loss behaves under a versioned rule. A judge can trace the result back to the exact evidence, consent, assumptions and arithmetic.

## Who participates?

| Role | Decision or responsibility |
|---|---|
| Merchant | Grants purpose-specific consent, corrects extracted facts, confirms each entry and approves a specific dossier. |
| Demo operator | Resets disposable shop state, runs five acts and shows live verification and evaluation results. |
| Engineering owner | Owns the deterministic writer, data migration, isolation, tests and offline build. |
| Policy reviewer | Checks source edition, schedule, valuation basis, limits, exclusions and examples. Records name, date and reviewed digest before activation. |
| Project owner | Approves scope, resolves the product decisions below and accepts the rehearsal evidence. |

## Merchant journey and acceptance

| ID | Observable result | Evidence for acceptance |
|---|---|---|
| M1 · Start | Open Bahi and see the synthetic shop, consent purposes, latest chain check, confirmed inventory by class and sum insured. | Totals match the ledger projection. Revoking intake consent blocks the next upload. |
| M2 · Review | Upload an invoice or use a labelled local sample. Inspect the original alongside candidate values. For an unreadable total, answer one concrete question. Review Hindi/Kannada sample transcripts and linked return entries separately. | Reload resumes the same case. No confirmed balance changes before the merchant taps confirm. Duplicate delivery returns the first receipt. |
| M3 · Seal | Open an evidence passport with the original, confirmed facts, counterfoil, hash and settlement provenance. Cross out returned goods through a linked entry. | Original remains readable. Replay verifies the root. A changed digit in a disposable verification copy identifies the affected entry. |
| M4 · Explain | Choose peril, class, premises and loss. See rule version, cited clause, confirmed facts and exact integer calculation or missing information. | For a single stock class worth ₹10,00,000 with ₹5,00,000 cover and ₹3,00,000 flood loss, the synthetic rule gives ₹1,50,000. A known customer scooter outside scope produces abstention. |
| M5 · Replay | Start from the privacy-safe Soundbox Emulator. Step through incident, clause, proof, arithmetic and outcome at the merchant’s pace. | Replay uses the same snapshot and evaluator as the proof screen. Completing evidence alone cannot raise the sum insured or increase a hypothetical payout. |
| M6 · Share | Preview the exact manifest, approve it and download a verifiable PDF/JSON pair or submit to the Mock PIBPL Broker Queue. | Scope or consent changes invalidate approval. Exports identify missing evidence and carry the demo notice. Queue replays create one receipt. |

## Scope and boundaries

Deliver the five views in the supplied design reference, with accessible mobile navigation, desktop judge controls, paper-and-ink counterfoils and the existing Bahi Blue navigation. Use restrained crimson for Bahi accents and cross-outs. This reconciles the supplied blue reference and red-cloth brief while retaining the current UI. Merchant-facing instructions, errors and approval prompts must work with keyboard input and fit a narrow screen. Use reviewed bilingual labels and label scripted speech explicitly.

The demo runs against synthetic merchant data on one laptop, offline with local fixtures. Live OCR/ASR adapters are optional and require separate consent for external inference. Public audio discloses only that the merchant should review the app. All exports bear “DEMO — NOT AN INSURANCE DECISION.” Insurance issuance, underwriting, payments, claims processing and external brokerage fall outside the project.

## Delivery, acceptance and dependencies

The four [implementation slices](../implementation_plan.md) cover five demo acts. Allocate 48 elapsed hours including rehearsal. The acceptance package consists of backend test output, a 20-case evaluation report, a clean frontend build, browser screenshots of the five acts, and a timed offline run under five minutes. A judge must be able to reproduce a failed integrity check, an abstention and a stale approval as well as the successful path.

| Risk or open decision | Owner and release condition |
|---|---|
| Existing seed combines shop stock and equipment | Engineering separates classes and uses explicit like-for-like stock inputs for the Average Clause example. |
| Published wording differs from the synthetic rules | Reviewer approves exact edition and schedule or the demo retains its synthetic label. |
| Worker permissions differ by host | Engineering demonstrates OS-level denials before enabling arbitrary document parsing. Label verified fixtures and manual entry on hosts without isolation. |
| Language and evidence retention | Owner approves sample translations, permitted purposes, deletion schedule for original bytes and the residual digest disclosure before use outside synthetic fixtures. |
| Formal signature or trusted timestamp | The approved baseline is a local hash-sealed record. A trusted signing provider, key management and timestamp service would require a separate decision. |

**Approval record** · Project owner pending. Architecture, policy review and implementation acceptance are distinct decisions. [Architecture and rule register](architecture.md) · [Phase 0 walkthrough and skills](../implementation_plan.md)
