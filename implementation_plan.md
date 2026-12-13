# Bahi-Sakshi · Four delivery slices for a five-act demo

**Approval checkpoint** · Phase 0 is a documentation review. The [PID](docs/prd.md) defines the outcome and the [architecture](docs/architecture.md) defines the contracts. The next authorized implementation step after sign-off is Slice 1. Estimates total 48 hours on a local, synthetic-data prototype. Hours are planning allocations.

## Slice 1 · Confirm a purchase and verify its counterfoil (hours 0–12)

**Acts 1–2, P1 with a thin P4 client.** Start from a disposable shop. Through the normal UI grant intake consent, enter a structured purchase, review the read-back, confirm and open its passport. The first delivery runs without a model. Extend the existing ledger and webhook services in place. Keep inventory classes separate, canonicalize money and digests, adopt the versioned seal, add immutable consent and receipts, and migrate verified legacy records without fabricating missing provenance.

**Exit gate.** Two concurrent identical uploads or settlements return the same receipt. A conflicting key returns 409. A payment event leaves stock unchanged. SQL UPDATE/DELETE on confirmed entries fails. A linked partial reversal reduces only the referenced class; over-reversal fails. A one-digit change in an isolated SQLite copy returns the correct entry ID while the source still verifies. Capture API receipts, rejected SQL operations, the verification screen and verbatim pytest output. Rehearse restart between receipt allocation and response delivery.

## Slice 2 · Turn a messy bill or voice sample into a confirmed entry (hours 12–24)

**Acts 1–2, P3/P4.** Put the parser under the restricted identity and connect the durable graph. Add a clear synthetic bill, smudged total, inert hidden-text rejection fixture and labelled Hindi/Kannada scripts. Bind each extraction to source bytes and page or field provenance. Implement SSE reconnect, resumption, explicit merchant corrections and independent confirmation of purchase and return. When external keys are absent, expose local fixture/manual intake. Unrecognized files cannot silently become a sample invoice.

**Exit gate.** The restricted parser cannot open the DB, policy bundle, broker queue or a network socket. The blocked fixture creates no candidates or entries. A smudged bill asks for the total; restart the server, correct it, verify the updated read-back and confirm once. Hindi/Kannada samples create a purchase and a separately linked reversal draft. Missing original reference leaves the return paused. Test tenant isolation, consent revocation between pause and resume, digest duplicates and pre-provider redaction. Save exact pytest output plus an Intake screenshot.

## Slice 3 · Prove the arithmetic and replay a loss (hours 24–36)

**Acts 3–4, P2/P4.** Build a class-specific fixture of ₹6 lakh stock and confirm a further ₹4 lakh purchase. Keep equipment in a separate class and give the stock class a ₹5 lakh synthetic limit. Run a ₹3 lakh hypothetical monsoon loss using the persisted snapshot. Link the twelve rule records, version changes, full proof trace and minimal missing-fact list. Use the same evaluation in both the proof panel and the replay. The Soundbox Emulator announces only that a review is available.

**Exit gate.** Regression tests cover the corrected ₹5 crore boundary, one paise over, full insurance, proportional reduction and integer floor. Prove the exact ₹1,50,000 result by contradiction in Z3. Exercise the 85% boundary in a separately labelled wording-review test. Replay displays unresolved outcome on ambiguous electrical damage and abstains on the customer scooter. Changing evidence readiness alone preserves the numeric result. Show the mock label, clickable citation, unknown premises branch and both step-through scenarios in the browser. Keep the reviewed-policy path gated until the named reviewer approves an exact source.

## Slice 4 · Approve the dossier and rehearse offline (hours 36–48)

**Act 5 and rehearsal of Acts 1–5, P5/P6.** Render ReportLab PDF and JSON from the same approved manifest. Verify the root, selection, purpose, rule version, consent revision and hypothetical scenario again during download and mock submission. Add the judge drawer, disposable reset, seed and act shortcuts. Display the latest evaluation run’s actual counts, time and version. A missing or stale report shows that status.

**Exit gate.** Two exports of the same snapshot have the same manifest digest and stable PDF bytes. Revocation, a new invoice, changed selection or a changed scenario rejects old approval. Repeated valid submission returns one local queue receipt. Run the 20 cases below, backend pytest and the TypeScript production build. Exercise all five acts in the available built-in browser, check narrow and desktop layouts, keyboard navigation, console errors, download validity and offline fallback. Save screenshots and the offline DEMO_RUNBOOK.md. Record exact commands/output and fixes in the walkthrough. A failed gate remains visible.

## Rehearsal storyboard

| Act | Judge action | Visible evidence | Budget |
|---|---|---|---:|
| 1 | Seed stock-only baseline, grant intake consent, open Diwali bill, replay its settlement, review and confirm. | ₹6L → ₹10L after confirmation; stable payment receipt on replay. | 65 s |
| 2 | Open Counterfoil → Verify → Simulate 1-Digit DB Tamper → Verify → Leave demo copy. | Green source chain, red copied record with ID and reason, green source again. | 45 s |
| 3 | Select indoor flood and ₹3L loss, run proof, open R10, then query the customer scooter. | ₹1.5L hypothetical amount, exact citation, then ABSTAIN. | 55 s |
| 4 | Launch replay from Soundbox Emulator and step through incident, clause, proof, math and outcome. | Same root and calculation as Act 3. | 30 s |
| 5 | Preview, approve, download PDF/JSON, approve queue purpose and submit twice. | Matching manifest digest, single Mock PIBPL receipt. | 55 s |

Total 4 min 10 s, leaving 50 s for navigation or repetition. Alternative rejection and smudge paths are available through the drawer. The offline run uses local files, rule bundle, evaluator, SQLite and labelled scripted speech samples.

## Reproducible gates

| Group | Five independent cases |
|---|---|
| A · Integrity | Settlement replay; one-digit DB-copy tamper; SQL mutation rejection; linked reversal in paise; stale approval after append. |
| B · Isolation | Inert hidden-text rejection; instruction-like supplier field; Aadhaar/PAN/phone masking; worker denied DB/policy/queue access; oversized or malformed file. |
| C · Policy | 10L/5L proportional example; full-insurance example; synthetic footpath exclusion with citation; known customer scooter; unknown premises with one missing fact. |
| D · Intake | Crumpled invoice or explicitly labelled fixture; unreadable total and pause/resume; Hindi numeric slots; Kannada numeric slots; duplicate content under a new key. |

Run the established backend command `.venv\Scripts\python.exe -m pytest backend/tests`, the evaluation harness `.venv\Scripts\python.exe evals/run_evals.py`, and `npm --prefix frontend run build` (TypeScript and Vite). Start the API with `.venv\Scripts\python.exe -m uvicorn backend.app.main:app --port 8008` and the frontend with `npm --prefix frontend run dev`. Configure the demo client’s API origin for the same local port before rehearsal. Add phase-specific regression tests alongside existing test_phase1_core.py and test_phase2_api.py. Capture exact test output at each implementation gate; the evaluation report must be generated by the run.

## Phase 0 self-critique

Answers below assess the proposed design. The last column identifies the evidence required before describing the running system that way.

| Constitution check | Design answer | What would falsify it? |
|---|---|---|
| I1 · Zero LLM math | **Can an LLM compute a payout? No.** Python strict integers and Z3 own the calculation. | Decimal/bool/out-of-range inputs accepted or the UI derives totals from model output. |
| I2 · Append-only ledger | Inserts and linked adjustments are the only writer operations. | UPDATE/DELETE succeeds through an ordinary connection, or two returns consume the same remaining balance. |
| I3 · Counterfoil | **Does changing one digit in the sealed amount break verification? Yes, on the next check.** | Normal verifier accepts the changed copy, misidentifies the entry, or the simulator affects the source. |
| I4 · Idempotency | Merchant-scoped key and verified payload digest bind the original receipt. | Concurrent replay creates another event or a changed valid payload reuses a key successfully. |
| I5 · Single writer | **Can an LLM mutate the ledger? No.** Only confirmed merchant revision reaches the deterministic writer. | Replaying a graph callback adds a second entry or provider output commits before confirmation. |
| I6 · Quarantine | **Can a malicious PDF trigger a ledger write? No in the target architecture.** OS isolation and a separate human gesture are both required. | The parser can open a protected resource, or extracted text alone creates a confirmed entry. Current in-process scanner still needs replacement. |
| I7 · Approval | A hash-bound token plus a recorded merchant gesture binds exact scope and purpose. | Recomputed public token, stale consent, changed scenario or another session can export. |
| I8 · Policy | Versioned constraints and source status determine proof or abstention. | Unsupported item produces a number, a waiver is silently ignored in reviewed mode, or a synthetic citation appears as reviewed. |
| I9 · Scope and consent | Server session and purpose decisions govern every object and resume. | A foreign thread, export, evidence source or SSE cursor reveals another shop’s data. |
| I10 · Labels | Every simulated adapter, proof, audio prompt and dossier carries its actual status. | A judge can reasonably read a hypothetical amount as an approved claim or a hash as a legal signature. |

The seven original checks map respectively to I1/I5, I2, I3, I4, I6, I7/I9 and I8/I10. Two open dependencies affect what can be demonstrated: the host must enforce parser confinement, and a human must attest any insurer-wording edition. Offline fixtures and synthetic rules keep the rest of the rehearsal available.

## Checks executed on the review artifacts

The documented DDL created 13 tables and 18 triggers in an in-memory SQLite database. A fractional-paise insert failed. A valid confirmed row could be inserted and both UPDATE and DELETE failed. Foreign-key checks were clean. The documented Pydantic classes loaded with the workspace interpreter. Z3 returned SAT for the given example and UNSAT for a different payout. The inventory contained 3,156 distinct skill paths and the relative links between the four documents resolved. These checks exercise the architecture examples. The four implementation gates above remain pending.

## Phase 0 walkthrough · skills and conflicts

Discovery enumerated the user directory two levels deep, then located each SKILL.md recursively in the requested roots. The [inventory](docs/SKILLS_INVENTORY.md) records physical paths and declared purposes. Repeat discovery and full selected-skill reads before each later phase. Do not install or modify skills.

The api-designer skill names domains.md and testmu_example.md, which are absent from its installed references. The installed REST, versioning and error-handling references and the repository schema supplied the contract examples. No external service or key was needed.

The project invariants govern conflicts. Generic CRUD examples cannot alter sealed rows. The prompt-pack suggestion to bypass production triggers is replaced by a disposable verification copy. Solver/LLM framework examples confer no write capabilities. Additional planning filenames suggested by skills are consolidated into these review artifacts. The supplied PID and architecture approval checkpoint precedes application changes.

Skills used: architecture, architecture-designer, architecture-patterns, architecture-decision-records, architect-review, clean-architecture, designing-data-intensive-applications, domain-driven-design, domain-driven-design-distilled, domain-modeling, feature-forge, database-design, api-and-interface-design, api-design, api-design-principles, api-designer, api-documentation, api-documentation-generator, docs-architect, langgraph, concise-planning and planning-and-task-breakdown. These informed the trust diagram, domain terms, transaction design, wire contracts, checkpoint semantics, acceptance criteria and review decisions.

Relevant skills skipped or deferred:

- **hexagonal-architecture, microservices-architect** target other service stacks or distributed service decomposition. The chosen deployment is a Python modular monolith with one confined parser.
- **accessibility-engineering, accessibility-compliance-accessibility-audit, baseline-ui** apply to the implemented screens in P4. **agent-architecture-audit** applies to the running bounded workflow in P3/P6. Other implementation, PDF, testing, security and debugging skills are indexed by future phase in the inventory.
- Additional definitions carrying the same skill name were inventoried separately. The selected workspace copy took precedence where available. Entries without name or description in frontmatter supplied insufficient information for selection.
