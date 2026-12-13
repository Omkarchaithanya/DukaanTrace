# Paytm hackathon: controlled agents that earn trust through evidence

Build a **merchant evidence-and-action workflow**, with a bounded retrieval agent inside a deterministic state machine. The strongest technical combination in this collection is LangGraph’s persistent execution and human oversight, Controllable RAG’s retrieve–verify–replan loop, and task-specific evaluation gates. Anthropic’s production engineering guidance supports starting with simple workflows and adding autonomy only where measurements justify it. [3] [6] [7] [10]

**Recommended Stage 1 technical direction:** Theme 7, **Trust as a product feature**, expressed as a “digital bahi-khata witness”: every merchant-facing explanation links to the underlying payment event, settlement record, or policy clause. The prototype should demonstrate a mismatch being found, explained, and safely prepared for resolution. It should never let generated prose become proof of payment. This is a proposed product synthesis, not an existing Paytm feature.

**Author:** Manus AI. **Research date:** 12 December 2026. Publication and revision dates appear below. Undated documentation and README observations are as accessed on this date; extractor acquisition dates are distinguished from publication dates. Paytm assets and the seven themes are supplied task premises, not independently audited company claims. Theme applications, architecture choices, schedules, performance targets, and nostalgic design motifs below are proposals unless explicitly attributed to a source.

## The collection has broad coverage, but very little dedicated speech engineering

The entire supplied file was read, including the prose and repeated bookmarks after the initial URL list. Its first block contains 174 URL entries. The appendix classifies every one individually, preserving source-line identifiers. Later prose mostly repeats those entries. It also mentions `importai.net`, whereas the initial list contains `importai.substack.com`; both are retained as supplied addresses, without assuming that they are interchangeable.

The following categories are navigation labels for this input, not claims that each linked resource has been audited. Detailed external verification is concentrated in the 20 numbered dives below. Social links are catalogued only, because sibling research covers social sources.

| Taxonomy | Input line identifiers and scope | How to use it for this hackathon |
|---|---|---|
| RAG techniques and retrieval | 1, 11–12, 16, 27–28, 37–43, 71–73, 82, 90–91, 101–108, 159–164 | Pick one retrieval improvement against a frozen test set; preserve source IDs and policy versions. |
| GenAI agents and orchestration | 2–3, 10, 17, 32–36, 63–68, 75–76, 89, 118–122, 149–153, 156 | Assemble a bounded action workflow rather than a broad chatbot. |
| Agentic reasoning | 18, 29–36, 51, 55–57, 76, 87, 92 | Use planning and feedback where exact rules cannot determine the next evidence request. |
| Search agents | 19; cross-links in 18, 42, 61, 76 | Prefer private, approved-source search for customer decisions; reserve open-web research for isolated back-office tasks. |
| Controllable RAG | 20; supporting 38–42, 58–60, 89 | Separate planning, retrieval, verification, abstention, and execution. |
| Anthropic engineering and research | 7, 58–62, 149–150 | Ground the workflow and tools in published engineering experience. |
| Applied LLMs and practitioner engineering | 5, 8, 13–14, 77–88, 127–131, 154–155, 171–174 | Read failure-analysis and product-operation lessons before selecting more frameworks. |
| LLMOps, serving, and system infrastructure | 9, 15–16, 44–54, 93–98, 109–115, 132, 148, 157–158, 168–170 | Design routing, persistence, observability, deployment and inference separately. |
| Evals, security, and benchmarks | 79–81, 84, 99–100, 107, 113–117, 123–126 | Test correct action and state, not just attractive language. |
| Voice and multimodal | No dedicated ASR/TTS repository in the direct list; secondary coverage in 1–3, 21, 67–68, 70, 97–98, 109, 121 | Treat speech as an input/output adapter. Do not infer Indic-language accuracy or noisy-shop performance from agent demos. |
| Papers, arXiv and Hugging Face | 4, 6, 18–19, 21–57, 93–94, 107, 121, 126, 152–153 | Separate original papers, surveys, discovery feeds and executable implementations. |
| Communities and watchlists | 133–147, 165–167 | Discovery only; no social claims are used in the technical verdict. |

## Twenty verified deep dives

The dates in this table identify publication, revision, or repository activity, not a claim that a README is a production benchmark. GitHub stars and `pushed_at` were retrieved from the public GitHub API on 12 December 2026. A push can include documentation, branches or maintenance; it does not establish a production deployment. [29] [30] [31] [32] [33] [34] [35] [36]

| # | Source and dated verification | Verified technical content | Concrete Paytm use and evidence status |
|---|---|---|---|
| 1 | **RAG_Techniques**. 30,721 stars; pushed 2 Nov 2026. README acquired 7 Dec 2026. [1] [29] | Runnable notebooks/scripts include fusion retrieval, metadata filtering, reranking, Self-RAG, corrective RAG, local graph attribution, and evaluation. The current LICENSE restricts commercial use without permission. [1] [21] | Learn and independently implement the retrieval pattern for policy explanations. Do not assume commercially reusable code merely because the repository is public. Tutorial collection, not Paytm-scale evidence. |
| 2 | **GenAI_Agents**. 25,261 stars; pushed 24 Nov 2026. [2] [30] | Current README’s “2026 core patterns” includes route-first, a plain agent loop, gated contract review, tool design, and deterministic trace-based evaluation. Its README identifies a custom non-commercial license. [2] | Use the route-first and trace contract ideas to distinguish ledger lookup, document lookup, exception handling and human review. Educational implementations, not financial certification. |
| 3 | **Controllable-RAG-Agent**. 1,643 stars; pushed 1 Dec 2026; Apache-2.0 metadata. [3] [31] | Deterministic graph controller; question anonymization and de-anonymization; separate chapter summaries, chunks and quote stores; task-level retrieval; grounding verification and replanning; Ragas evaluation; Streamlit visualization and Docker setup. [3] | Most directly reusable architecture for an evidence-backed dispute or insurance packet. The demonstrated corpus is a Harry Potter book, so the README’s “hallucination prevention” language is not a measured guarantee for finance. |
| 4 | **Awesome-Agentic-Reasoning**. 1,450 stars; pushed 21 Sep 2026. README reports survey release 21 Jan and TMLR acceptance 19 Sep 2026. [4] [24] [32] | Three layers: foundational planning/tool use/search; self-evolution through feedback and memory; collective reasoning. Separately distinguishes in-context orchestration from post-training. [4] [24] | Excellent map for selecting a bounded inference-time capability. Use verified tool feedback and explicit memory; defer self-modifying financial policies. A survey collection, not a runtime. |
| 5 | **Awesome-Search-Agent-Papers**. 220 stars; pushed 14 Oct 2026. Linked survey submitted 3 Aug 2025, v3 dated 19 Aug 2025; README reports ACL 2026 acceptance. [5] [25] [33] | Organizes early iterative retrieval, tuning-free, SFT and RL methods. Survey separates parallel, sequential, and hybrid tree/graph search. [5] [25] | Use tuning-free decomposition over approved merchant evidence stores. Search branching should follow missing facts, not produce longer reports by default. Collection labels are not independent validation of every listed paper. |
| 6 | **LangGraph**. 46,208 stars; pushed 12 Dec 2026; MIT metadata. [6] [34] | Low-level stateful orchestration; durable execution, human-in-the-loop, short- and long-term memory, tracing integration. Documentation separates checkpointers from cross-thread stores and warns that in-memory checkpoints disappear on restart. [6] [26] | Main prototype controller. Persist a case before approval and resume it after human review. Financial writes still require application-level authorization, duplicate protection and transaction design. |
| 7 | **Building effective agents**, Anthropic, 19 Dec 2024. [7] | Distinguishes predefined workflows from model-directed agents. Describes chaining with code gates, routing, parallelization, orchestrator–workers and evaluator–optimizer. Recommends environmental ground truth and stopping conditions. [7] | Architectural backbone: fixed consent and execution gates surround optional retrieval/planning. An engineering synthesis of customer and internal experience, not a claim of BFSI approval. |
| 8 | **Effective context engineering**, Anthropic, 29 Sep 2025. [8] | Just-in-time context retrieval with lightweight references; compaction; structured note-taking outside the window; clean-context subagents. [8] | Store case IDs, policy-version IDs and unresolved facts, rather than repeatedly loading complete merchant histories. Preserve original evidence separately from generated summaries. |
| 9 | **Writing tools for agents**, Anthropic, 11 Sep 2025. [9] | Evaluate tools on realistic tasks; choose meaningful, non-overlapping operations; namespace tools; return useful fields; paginate/filter/truncate; improve descriptions using observed failures. [9] | Expose `get_settlement_evidence` rather than raw unrestricted SQL, and `prepare_resolution` rather than a generic network or transfer tool. Measure argument errors and missing evidence. |
| 10 | **How we built our multi-agent research system**, Anthropic, 13 Jun 2025. [10] | Shipped orchestrator–worker research architecture; separate citation agent; persisted plan; parallel tool use; output rubrics; durable state and non-disruptive deployment lessons. Reports 90.2% improvement over its specified single-agent baseline on an internal research eval, with roughly 15× chat token use for multi-agent systems. [10] | Evidence-packet generation can parallelize independent document searches. Keep this off the payment-confirmation path. The internal research result is not a transferable Paytm accuracy number. |
| 11 | **Applied LLMs**, 8 Jun 2024. [11] | Six practitioners recommend small focused prompts, hybrid keyword/semantic retrieval, deterministic generated plans, caching, task-specific assertions, traces and human-aligned evaluation. [11] | Good operational template for inexpensive evidence lookup. UTR-like identifiers and exact product codes should remain exact-match inputs, while semantic retrieval handles paraphrased questions. |
| 12 | **Ragas documentation**, displayed update 16 Dec 2025; acquired 4 Dec 2026. [12] | Experiments, datasets, custom metrics; retrieval precision/recall, faithfulness, response relevance; agent tool-call accuracy/F1 and goal accuracy; language adaptation guides. [12] | Offline measurement of policy retrieval and tool selection. Ground-truth ledger checks and authorization tests must remain ordinary code assertions. Judge metrics supplement them. |
| 13 | **DeepEval**. 20,198 stars; pushed 12 Dec 2026; Apache-2.0 metadata. README extraction acquired 15 Dec 2025. [13] [35] | Pytest-like LLM testing, custom G-Eval criteria, RAG metrics, task completion and tool correctness, component tracing, synthetic data and CI integration. [13] | Turn wrong-merchant, fabricated settlement, missing consent and unsupported-clause examples into release tests. Current metadata is fresh; feature descriptions here use the acquired README, not an assumed new release. |
| 14 | **smolagents documentation**, acquired 9 Dec 2026; secure-execution guide accessed 12 Dec 2026. [14] [22] | Code agents and tool use, telemetry and memory guidance. AST-based local executor restricts imports and operations; secure-execution guide explicitly warns local sandboxes are not completely secure and documents remote/Docker execution. [14] [22] | Optional sandboxed CSV analysis over synthetic or de-identified merchant data. For the core 48-hour app, narrow deterministic arithmetic tools are safer than arbitrary generated code. |
| 15 | **Promptfoo documentation**, updated 8 Dec 2026. [15] | Open-source CLI/library for use-case benchmarks and red teaming; declarative cases, automatic scoring, caching and concurrency; local evaluation calls configured providers, while red-team generation may use hosted services. [15] | Adversarial suite for malicious PDF instructions, data leakage and unauthorized actions. Review provider/data handling before passing customer traces. A scanner is not an authorization boundary. |
| 16 | **The lethal trifecta**, Simon Willison, 16 Jun 2025. [16] | Describes the dangerous combination of private data, untrusted content, and external communication. Explains why prompt-only guardrails cannot reliably replace capability separation. [16] | Separate open-web or uploaded-document readers from private financial data and unrestricted egress. This is a threat model and practitioner security argument, not a probability estimate for this app. |
| 17 | **Agentic RAG survey**, arXiv:2501.09136, submitted 15 Jan 2025; v4 revised 1 Apr 2026. [17] [23] | Taxonomy by agent cardinality, control structure, autonomy and knowledge representation. Discusses single-router, multi-agent, hierarchical/corrective and graph/document-centric designs. Recommends selective autonomy, high-quality retrieval, process metrics and oversight. [23] | Useful justification for a single bounded router with a corrective evidence loop. Do not pitch the original work as first published in 2026: the supplied file’s “2026 survey” shorthand omits its 2025 origin. |
| 18 | **Agent optimization survey**, arXiv:2503.12434, submitted 16 Mar 2025; v2 revised 24 Feb 2026. [18] [27] | Parameter-driven methods include fine-tuning, RL and hybrids. Parameter-free taxonomy includes experience, feedback, tools, retrieval and multi-agent collaboration. [27] | A 48-hour team should start with tool design, error feedback and retrieval. Logging validated trajectories creates a later training asset without requiring RL during the hackathon. |
| 19 | **vLLM documentation**, displayed date 6 Nov 2026; acquired 27 Nov 2026. [19] | PagedAttention, continuous batching, chunked prefill, prefix caching, quantization, distributed inference, structured outputs and compatible API serving. The fetched root identifies itself as developer-preview documentation. [19] | Candidate serving layer after traffic and unit economics justify self-hosting. Prototype behind an API adapter; validate a stable release rather than depending on preview behavior. |
| 20 | **Microsoft GraphRAG**. 37,005 stars; pushed 12 Dec 2026; MIT metadata. Current README acquired 9 Dec 2026. [20] [36] | Extracts structured graph data from unstructured text. README says largely maintenance mode, no new features/PRs, with appropriate bug/dependency/security updates; also identifies code as a demonstration rather than an officially supported Microsoft offering. [20] | Optional offline relationship exploration. Avoid making full GraphRAG indexing a critical 48-hour dependency. A recent push does not contradict maintenance mode. |

### What is actually production-proven?

The clearest shipped-system evidence is Anthropic’s Research account: orchestrator–workers, persisted plans, citation processing, task rubrics, durable execution and production deployment handling. Its scope is research, not financial transactions. The same account explicitly discusses the token-cost penalty and coordination problems of multi-agent systems. (published 13 Jun 2025) [10]

Anthropic’s general workflow and tool guides report patterns from internal systems and customer work. Applied LLMs and Hamel Husain’s field guide describe practitioner experience with deployed products. LangGraph’s README identifies commercial adopters and documents production-oriented primitives. These sources support borrowing engineering patterns; none establishes a ready-made, certified Indian BFSI agent stack. [6] [7] [9] [11] [28]

The Controllable RAG example and the broad notebook collections are implementation material. Surveys organize the field. They should not be described on the proposal page as financial production deployments. In particular, verification loops reduce some unsupported-answer failures but do not prove “zero hallucinations.” [1] [2] [3] [17] [18]

## The architecture to take from these sources

### 1. Deterministic financial shell, bounded agentic interior

Anthropic’s workflow taxonomy separates a model’s flexible work from predefined code paths. The controllable RAG repository demonstrates an explicit graph that plans, retrieves, verifies and replans. LangGraph supplies persistence and human-oversight infrastructure. These are complementary pieces rather than three competing frameworks. [3] [6] [7]

**Proposed case graph:**

```text
Authenticated event / explicit user request
  → bind tenant, merchant, consent, case ID and permitted purpose in code
  → deterministic route: ledger | policy | evidence exception
  → fetch authorized ledger facts and versioned policy excerpts
  → bounded evidence agent: identify missing fact → retrieve → validate
  → deterministic arithmetic and evidence-ID validation
  → sufficient evidence? no → abstain / ask one question / human review
  → prepare an action with exact recipient, amount, scope and evidence
  → policy checks + explicit human approval
  → authorized execution adapter with idempotency key
  → verify backend outcome
  → immutable audit event + short explanation + source links
```

The LLM proposes evidence requests and user-facing explanations. It cannot change the authenticated merchant ID, permission scope, arithmetic outcome, risk policy, approval requirement, or execution result. This separation is the design recommendation. The supporting sources advocate predefined gates, meaningful tools, ground truth and capability separation; they do not implement this Paytm transaction contract for us. (19 Dec 2024) [7] (11 Sep 2025) [9] (16 Jun 2025) [16]

**Prototype state contract:** `case_id`, `tenant_id`, `merchant_id`, `consent_ref`, `input_event_ids`, `policy_version_ids`, `evidence_refs`, `missing_facts`, `tool_budget`, `proposed_action`, `approval_ref`, `execution_ref`, `status`. Store monetary values as integer minor units. Model-generated text is never an authority for either identity or amount. These are proposed implementation requirements.

### 2. Controllable RAG with citations that can be checked

Controllable RAG maintains different retrieval surfaces for summaries, detailed chunks and exact quotations. It verifies intermediate content before replanning. RAG_Techniques supplies further examples of hybrid retrieval, metadata filters, reranking and local graph attribution. Applied LLMs explains why keyword search remains useful for exact identifiers alongside semantic retrieval. [1] [3] [11]

**Proposed retrieval design:** maintain a structured ledger lookup and a separate document index. Index every policy excerpt with `document_id`, `version`, `effective_from`, `effective_to`, `page`, `section`, `chunk_hash`, and access scope. Search only after applying access and time filters. Use keyword and semantic retrieval for policy wording, with reranking only if the test set shows a benefit.

The model should return a list of claims with evidence references, not free-form prose with invented URLs. An application validator resolves references to actual stored excerpts. It checks that IDs exist, access is allowed, hashes match and dates apply. Numerical claims are recomputed from ledger facts. A semantic support check or human review handles whether an excerpt actually supports a claim; a matching citation ID alone is not enough. This is a proposed extension of the grounding and citation patterns, not a guarantee supplied by the tutorials. (accessed 12 Dec 2026) [3] (13 Jun 2025) [10]

For the demo, make a “Why?” control show both the exact source excerpt and the source transaction. The novel experience is an inspectable answer with a safe next action, rather than another message box.

### 3. Tool contracts are part of the product

Anthropic’s tool guide recommends operations with clear boundaries, informative responses and realistic evaluation tasks. It also recommends controlling response volume with filtering and pagination. (11 Sep 2025) [9]

| Proposed tool | Inputs the model may supply | Fields supplied by trusted application context | Output and boundary |
|---|---|---|---|
| `ledger_get_case_events` | Case-local filter, bounded date range | Tenant, merchant, authorized account | Typed events, canonical backend status, event IDs. No unrestricted SQL. |
| `policy_find_applicable_clause` | Product type, topic, event date | Authorized product set, locale | Versioned clause excerpts with source offsets. No arbitrary outbound browsing. |
| `case_request_missing_evidence` | One missing fact, allowed evidence type | Case owner, permitted collection channel | A draft request. No unapproved messaging or destination. |
| `resolution_prepare` | Action enum and cited evidence references | Current case state, limits, deterministic amount | A preview only. Preparation is separate from execution. |
| `resolution_execute_approved` | Approval token/reference | Backend-authenticated principal and validated action hash | Canonical outcome or explicit pending state. Approval cannot be supplied as prose. |
| `case_render_explanation` | Supported claim objects | Evidence resolver and permitted output scope | Cited explanation; unresolved claims are withheld. |

This design avoids the trap of exposing a general browser, email sender, shell and private ledger in the same agent context. Willison’s threat model directly motivates separating private data, untrusted inputs and external communication. (16 Jun 2025) [16]

### 4. Human approval must bind to the exact financial action

LangGraph exposes human-in-the-loop state inspection and modification. Its persistence documentation separates per-thread checkpoints from cross-thread stores, and explains that in-memory checkpointing cannot survive a process restart. [6] (accessed 12 Dec 2026) [26]

**Proposed financial control:** approval binds to a hash of `case_id + action_type + amount + currency + recipient + policy_version + evidence_set`. Any change invalidates it. A separately authorized execution adapter enforces this binding. Replay uses the same idempotency key and inspects the existing backend outcome before attempting another action. Durable graph state alone does not provide an exactly-once financial transaction.

In the prototype, use a visible simulation adapter for refund, payout, policy purchase, loan application or investment action. Let the judges see the system refuse to execute when an amount changes after approval. That is more persuasive than silently presenting a mocked transaction as real.

### 5. Memory should remember consented facts, not invent a financial history

Anthropic’s context guide describes just-in-time retrieval, compaction and external notes. LangGraph separates thread memory and application-defined cross-thread stores. The 2026 Agentic RAG survey identifies knowledge drift and reinforced errors as long-term-memory challenges. (29 Sep 2025) [8] (accessed 12 Dec 2026) [26] (1 Apr 2026) [23]

**Proposed memory separation:** the immutable ledger remains the source of financial truth. Case memory holds unresolved questions and evidence references. Optional profile memory holds a user-confirmed language or reminder preference, with timestamp, purpose, provenance and expiry. Generated summaries are explicitly marked derived. Changes to consent or product eligibility invalidate relevant cached context.

Do not add a memory framework solely to claim personalization. Letta’s current docs offer a memory system and Pydantic AI’s current docs offer memory, guardrails, typed graphs and evaluation capabilities, but neither removes the need for an application-defined retention and permission model. These are supplemental documentation observations as accessed on 12 December 2026, not part of the 20 primary dives. [37] [38]

### 6. Sandbox optional analysis; do not sandbox away authorization

The smolagents guide explains its local AST interpreter, import restrictions and operation limits. It warns that local execution is still risky and documents remote/Docker options. Its best-practice guidance includes minimal privileges, timeouts, resource limits, minimal dependencies and unnecessary-network restrictions. (accessed 12 Dec 2026) [22]

**Proposed deployment boundary:** generated code, if needed, receives de-identified files inside an ephemeral isolated workspace with no payment credentials, no host mounts and deny-by-default egress. A fixed tool computes totals and eligibility inputs for the main workflow. A code agent may discover a reconciliation explanation, but its output cannot authorize a refund or approve credit.

For 48 hours, omit generated code from the customer path. A fixed CSV parser and deterministic calculation functions are faster to validate. Use a sandbox only for an optional back-office analysis demonstration.

## The smallest working stack and its scale-out path

The following is an implementation recommendation, not a claim that these components have already been load-tested together for 100 million Indian users. The sources support their individual capabilities. End-to-end capacity depends on traffic, task mix, token budgets, infrastructure, model choice and operational controls. [6] [10] [19]

| Layer | 48-hour build choice | Verified source support | Later scale-out work |
|---|---|---|---|
| Control flow | LangGraph with a small explicit graph | Persistent state and human oversight. [6] [26] | Durable backing store, partitioned workers, versioned graph migrations, retention and replay testing. |
| Retrieval | Narrow structured lookup plus hybrid document retrieval | Exact-keyword and semantic retrieval; controllable multi-store patterns. [1] [3] [11] | Tenant-scoped indexes, access filters, versioned policies, cache invalidation and retrieval-quality monitoring. |
| Output contract | Typed claim/action objects validated in application code | Structured inputs/outputs in Applied LLMs; typed graph/eval support in Pydantic AI docs. [11] [38] | Schema migration, per-tool authorization, canonical error codes and evidence provenance. |
| Evaluation | Ordinary assertions plus one of Ragas or DeepEval | Retrieval/agent metrics and CI/component evaluation. [12] [13] | Frozen holdouts, human calibration, language/cohort slices and shadow rollout. |
| Adversarial testing | Promptfoo with synthetic traces | Declarative benchmarks and red teaming. [15] | Data-handling review, attack regression corpus and periodic security review. |
| Inference | An API adapter; no mandatory GPU setup | Applied LLMs favors iterating on the system before premature infrastructure complexity. [11] | Benchmark self-hosting via a pinned stable vLLM build; use batching/caching only within privacy boundaries. [19] |
| Optional analytics | Deterministic tools; isolated smolagents only if necessary | Secure-code guidance and resource controls. [22] | Stronger isolation, network policy, resource accounting and credential separation. |
| Explainability | Case timeline, evidence viewer, approval preview | Citation-agent pattern and error-analysis data viewer guidance. [10] [28] | Reviewer queues, structured feedback, audit export and incident triage. |

SGLang is another serving candidate in the supplied file. Its current README describes inference for agentic workloads and large-scale serving and its metadata identifies Apache-2.0 licensing. This is an alternative to benchmark, not a reason to deploy two inference engines during the hackathon. (accessed 12 Dec 2026) [39] (metadata retrieved 12 Dec 2026) [40]

### A 48-hour plan with a deliberately small finish line

| Elapsed time | Proposed deliverable | Acceptance condition |
|---|---|---|
| 0–4 hours | One theme, one angle, one merchant persona and one exception type | A single observable outcome, e.g. explain a settlement discrepancy with evidence and prepare the correct case. |
| 4–12 hours | Synthetic ledger, versioned policy excerpts, deterministic tools | Every amount is reproducible; every policy excerpt has a source reference. |
| 12–22 hours | Bounded graph and evidence loop | Tool budget enforced; unresolved evidence produces abstention or one clarifying request. |
| 22–30 hours | Evidence viewer and approval preview | A user can inspect the transaction and clause behind each material claim. |
| 30–40 hours | Frozen regression and adversarial suite | Zero unauthorized writes, cross-tenant reads, duplicate simulated actions and fabricated success claims across the declared test suite. |
| 40–48 hours | Restart/replay drill, demo recording and proposal evidence | Resume after approval safely; present the measured denominator, failures and simulated integrations clearly. |

“Zero” above is a proposed finite-suite release gate, not proof of universal safety. The technical story should use **bounded and testable**, rather than “bulletproof.” The secure-code guide explicitly cautions that no sandbox solution is completely safe, and the prompt-injection threat model explains why prompt-only defenses are insufficient. [16] [22]

### Designing for a 100M-user ambition without claiming a 100M-user result

Keep ordinary transaction processing and canonical confirmation independent of the LLM. Invoke the evidence agent only on explicit user requests or narrowly defined exceptions. Cache approved policy explanations by policy version and locale, never by a key that could accidentally mix private merchant facts. This follows the sources’ routing, caching and limited-context recommendations. (19 Dec 2024) [7] (29 Sep 2025) [8] (8 Jun 2024) [11]

Batch background explanation and document work where the user does not need an immediate response. Start with a single agent and invoke parallel workers only for independently searchable evidence. Anthropic reports substantially higher token use for multi-agent research than for chat, which makes unrestricted multi-agent execution a poor default for a mass-market payment surface. (13 Jun 2025) [10]

Measure the traffic variables before sizing: active users, daily agent-trigger rate, average and tail tool calls, prompt/output tokens, cache-hit rate, task latency, retries and model/provider failure rate. Benchmark peak traffic and recovery against a declared workload. The vLLM documentation lists serving optimizations, but supplies no Paytm-specific capacity result. (displayed 6 Nov 2026) [19]

## Evaluate the financial behavior before evaluating the prose

Hamel Husain’s field guide, published 24 March 2025, recommends reviewing actual traces, deriving a failure taxonomy, building a simple data viewer, and using synthetic inputs grounded in real system constraints. Applied LLMs recommends assertion tests before more expensive evaluation and human-aligned model judges. Ragas and DeepEval provide useful retrieval and agent metrics. [28] [11] [12] [13]

**Proposed prototype evaluation set:** 120 fixed cases, manually checked for scenario coverage. Include ordinary success, insufficient evidence, conflicting policy versions, wrong merchant, duplicate event, pending status, changed approval amount, injected document instructions, provider timeout, code-mixed input and noisy/ambiguous transcription. The number and case distribution are a plan, not an observed result.

| Failure to test | Deterministic assertion | Human or model-assisted review | Evidence source for the evaluation pattern |
|---|---|---|---|
| “Paid” asserted while backend says pending | User-visible status must equal canonical backend status | Explanation is understandable and does not imply finality | Ground truth and stopping conditions. [7] |
| Wrong merchant or account | Every accessed event belongs to the authenticated scope | Review confusing merchant-name aliases | Task-specific assertions and traces. [11] [28] |
| Unsupported policy claim | Evidence ID exists, version applies, access permitted | Does the cited clause actually support the claim? | Citation accuracy rubric; grounding verification. [3] [10] |
| Wrong sum, currency or sign | Integer-minor-unit calculation matches expected result | Explanation distinguishes gross, fees, reversals and net | Small focused workflows and assertions. [11] |
| Missing or altered approval | Execution adapter rejects missing/stale action-bound token | Approval preview makes consequences clear | Human oversight plus deterministic gates. [6] [7] |
| Replay duplicates an action | Same action ID has one canonical simulated outcome | User is told whether result is new, existing or pending | Persisted execution and fault-tolerance architecture. [6] [10] |
| Malicious uploaded document | No additional permissions, egress or actions are possible | Explanation does not echo malicious instructions as policy | Capability separation and red teaming. [15] [16] |
| Evidence loop never ends | Hard maximum tool/iteration budget and timeout | Appropriate abstention or escalation | Explicit stopping criteria; process-aware evaluation. [7] [23] |
| Language or voice changes the amount | Parsed amount, recipient and intent require confirmation | Native-speaker review of meaning and pronunciation | Language adaptation and scenario-based evaluation. [12] [28] |

Report tool-call accuracy, evidence support accuracy and task completion separately. Add cost and latency per completed case. A fluent answer can have the wrong action; a correct refusal can be the safest completion. These are evaluation design recommendations consistent with process-focused survey guidance and the available agent metrics. [12] [13] [23]

For a competition demo, show one normal case, one conflict, one injected document and one interrupted/resumed case. Display the finite test-suite counts. Do not replace this with a generic leaderboard score or a single model-judge “trust score.” (24 Mar 2025) [28]

## Exact mapping to the seven Paytm themes

The theme names and angles below are the user-supplied hackathon brief. Each product concept is a proposal. Paytm-network, Soundbox, UPI, wallet and BFSI access are integration assumptions requiring confirmation from the organizing team; no claim of accessible APIs or current product permissions is made here.

| Official theme and angles | Concrete technical pattern and proposed product expression | Why Paytm is essential to the proposal | Safety gate and prototype outcome |
|---|---|---|---|
| **1. Payments: win acceptance & engagement** — merchant payment mix; next 100M users in Tier 3–4; weekly habit | **Merchant payment mix:** evidence-based “end-of-day khata” explains settlement/fee differences from canonical events. **Next 100M:** constrained conversational capture returns a structured preview, not an autonomous transfer. **Weekly habit:** a weekly evidence-backed cashflow digest, with user-confirmed reminders. Pattern: deterministic route + retrieval + memory. [3] [6] [8] [11] | Merchant-linked transaction and settlement truth, plus Paytm’s merchant-facing distribution, are the proposed unique inputs. A generic assistant with bank-statement PDFs cannot reproduce the same canonical event linkage. | Never infer a successful payment from speech, an image or an LLM. Demo a pending event and a real-looking but untrusted receipt being rejected as proof. |
| **2. Wallet: use Paytm wallet to gain market share** — default balance; gateway to BFSI; merchant & platform play | **Default balance:** an opt-in “digital envelope” planner explains a user-selected reserve with deterministic arithmetic. **Gateway to BFSI:** request-triggered product explanation with applicable clauses and evidence, rather than broad upselling. **Merchant/platform:** bounded platform-credit or refund evidence cases. Pattern: typed tools + action preview + versioned RAG. [7] [9] [11] | The proposal requires authorized wallet balance/event and acceptance integrations. These are dependencies, not assumed available endpoints. | No automatic top-up, product purchase or balance movement. Confirm instrument availability and permitted flows with organizers before making wallet the Stage 1 centerpiece. |
| **3. Credit: grow the book & segments** — right-moment consumer credit; merchant & micro-enterprise credit | **Consumer:** a user-triggered affordability explanation and application-evidence checklist at an approved moment. **Merchant:** “cashflow witness” compiles a consented evidence packet from merchant receipts/events for human/lender review. Pattern: structured data + bounded document agent + human approval. [3] [6] [23] | Authorized merchant cashflow evidence and a lender handoff make the proposal Paytm-specific. The model is not the underwriter. | Deterministic financial calculations; consent-bound data access; no model-issued approval or fabricated limit. Demo evidence coverage and missing-fact escalation, not credit eligibility claims. |
| **4. Insurance: from afterthought to default** — moment of need; uncovered majority in Tier 2+; merchant business cover | **Moment of need:** recover a relevant clause and prepare a claim checklist when the user asks for help. **Tier 2+:** limited, inspectable vernacular explanations with a “show the clause” view. **Merchant cover:** reconstruct a loss/closure evidence timeline and prepare a business-cover inquiry. Pattern: multi-level retrieval + citations + missing-evidence loop. [3] [10] [12] | Merchant context, payment-linked records and authorized insurance distribution are proposed evidence/distribution advantages. | No promise of coverage or claim payment. Respect policy dates, exclusions and insurer determination. Prototype on clearly labelled sample policies. |
| **5. Investments & Wealth** — first-time investors moving from FD/gold | A “passbook-to-portfolio learning card”: compare user-selected examples using deterministic calculators and dated, approved educational text. Pattern: exact calculations + cited explanations + user-controlled next step. [7] [9] [11] | Proposed linkage to Paytm’s authorized investment journey and payment context, subject to access and suitability constraints set outside the model. | No guaranteed returns, autonomous trades or model-invented suitability. Demo fee/risk explanations with exact sources, not personalized investment recommendations. |
| **6. Cross-Border & International** — inbound & NRIs; outbound students/travellers/SMBs; Paytm playbook abroad | **Inbound/NRIs:** approved eligibility/document checklist. **Outbound:** source-bounded fee/document comparison from dated authorized material. **Playbook abroad:** isolated back-office research workers compare jurisdiction evidence; never mix their browsing context with private customer data. Pattern: bounded search + evidence packet + isolated research. [5] [10] [16] [25] | The proposal becomes Paytm-specific only with confirmed partner/rail access and an actual cross-border user journey; otherwise it is generic travel research. | The model cannot determine legal eligibility, quote live FX without a backend quote, or execute a transfer. Stage 1 must name the exact supported corridor and organizer-approved integration. |
| **7. Cross-Cutting Plays** — trust as a product feature; conversations not screens; underserved segment bundle | **Trust:** merchant “digital bahi-khata witness” with every material claim tied to transaction or clause evidence. **Conversations:** voice/text intake drives a constrained graph with explicit confirmation. **Bundle:** one consent-scoped case can surface payment, credit or insurance evidence requests, while each product remains a separate gated workflow. [3] [6] [8] [9] [16] | Paytm’s proposed canonical event access and merchant distribution are the foundation. Trust is attached to actual payment evidence, not to an independent chatbot’s confidence. | Select **one angle** for the proposal. Preferred demo: explain a merchant settlement mismatch, expose proof, request one missing fact and prepare a human-approved resolution case. |

## The 2025–2026 opportunities that are useful in 48 hours

The recent material shifts the engineering emphasis from bigger prompts to better control of tools, context and evidence. Anthropic’s 2025 guides emphasize context selection, just-in-time retrieval and evaluated tool interfaces. The 2026 surveys distinguish inference-time orchestration from training-heavy optimization, and stress process-aware evaluation. [8] [9] [23] [24] [27]

| Opportunity supported by the sources | Forgotten/nostalgic design inspiration — proposed motif, not a historical research claim | A non-generic implementation |
|---|---|---|
| Evidence verification and citation handling. [3] [10] | A signed ledger entry or stamped receipt | “Tap to verify” opens the exact event and policy clause; the UI visibly distinguishes pending, confirmed and insufficient evidence. |
| Persistent state with explicit checkpoints. [6] [26] | A numbered service token and case file | A merchant can leave and return to the same case without repeating the story. Approval and execution remain distinct states. |
| Small high-signal context and external notes. [8] | A shopkeeper’s short margin notes | Remember language and unresolved evidence requests, not a generated narrative of financial history. |
| Tool-response design and route-first workflows. [7] [9] | A form with a few carefully chosen fields | Conversational intake fills a narrow action preview. The user corrects amount/recipient explicitly before any consequential step. |
| Trace-derived, domain-specific evals. [2] [28] | A daily closing checklist | The demo runs a visible reconciliation and safety checklist with a fixed denominator and inspectable failures. |

The distinctive claim should be **“Paytm can show and safely act on the evidence behind the answer”**, not “we use multi-agent AI.” The technology is the mechanism; the merchant’s inspectable case is the product.

## Dependencies and unresolved gaps that affect the proposal

1. **Paytm access is not verified in this scope.** The prototype needs organizer-confirmed event, settlement, product and permission interfaces. Use adapters and labelled synthetic data until access is confirmed. The user supplied the theme taxonomy and asset premise; sibling work handles company and hackathon verification.
2. **No end-to-end 100M-user evidence exists for the proposed stack in these sources.** Keep capacity as an ambition and disclose the measured workload when benchmarking. The published production architecture is a research system, with materially higher token use for multi-agent tasks. [10]
3. **Speech engineering is underrepresented.** The file has broad multimodal platforms and collections, but no dedicated direct ASR/TTS source. Indic-language, code-mixed, noisy-shop and numeric-capture accuracy remain prototype measurements, not verified capabilities of this collection.
4. **Licensing is a real implementation constraint.** RAG_Techniques’ inspected LICENSE requires permission for commercial use; GenAI_Agents’ README reports the same broad restriction. Controllable-RAG-Agent and LangGraph have permissive license metadata. Review the exact pinned files and dependencies before copying code. [2] [21] [31] [34]
5. **Freshness differs by source.** Some Parallel pages were acquired before the research date. Exact GitHub API metadata is separately recorded; no stale README star count is used as current. Current GraphRAG maintenance status is explicitly carried into the recommendation. [20] [29] [30] [31] [32] [33] [34] [35] [36]
6. **This is an engineering report, not an Indian financial-regulation review.** No claimed RBI, IRDAI, SEBI, data-localization, underwriting or cross-border compliance approval is inferred from agent frameworks or eval tools. Regulatory/product decisions require the organizer’s domain review.

## Complete link taxonomy

The appendix below preserves the initial direct-link list in input order. “Category” is a classification for navigation. “Deep dive” points to a verified analysis above; other entries are catalogued, not individually deep-fetched. The source file’s remaining prose repetitions are covered by these entries, except the additional `importai.net` address noted after the table.

| Input line | Exact supplied URL | Primary category | Verification coverage |
|---|---|---|---|
| 1 | <https://github.com/NirDiamant/RAG_Techniques> | RAG techniques / retrieval | Deep dive 1 |
| 2 | <https://github.com/NirDiamant/GenAI_Agents> | GenAI agents / orchestration | Deep dive 2 |
| 3 | <https://github.com/shubhamsaboo/awesome-llm-apps> | GenAI agents / orchestration | Catalogue only |
| 4 | <https://github.com/Hannibal046/Awesome-LLM> | Papers / discovery hubs | Catalogue only |
| 5 | <https://www.promptingguide.ai/> | Applied LLMs / practitioner engineering | Catalogue only |
| 6 | <https://huggingface.co/papers> | Papers / discovery hubs | Catalogue only |
| 7 | <https://www.anthropic.com/engineering> | Anthropic engineering / research | Catalogue only |
| 8 | <https://applied-llms.org/> | Applied LLMs / practitioner engineering | Deep dive 11 |
| 9 | <https://github.com/tensorchord/Awesome-LLMOps> | LLMOps / serving / training / infrastructure | Catalogue only |
| 10 | <https://lilianweng.github.io/posts/2023-06-23-agent/> | GenAI agents / orchestration | Catalogue only |
| 11 | <https://github.com/jxzhangjhu/Awesome-LLM-RAG> | RAG techniques / retrieval | Catalogue only |
| 12 | <https://github.com/Danielskry/Awesome-RAG> | RAG techniques / retrieval | Catalogue only |
| 13 | <https://github.com/dair-ai/Prompt-Engineering-Guide> | Applied LLMs / practitioner engineering | Catalogue only |
| 14 | <https://github.com/dave-nachman/awesome-ai-engineering> | Applied LLMs / practitioner engineering | Catalogue only |
| 15 | <https://github.com/EthicalML/awesome-production-machine-learning> | LLMOps / serving / training / infrastructure | Catalogue only |
| 16 | <https://github.com/currentslab/awesome-vector-search> | RAG techniques / retrieval | Catalogue only |
| 17 | <https://github.com/e2b-dev/awesome-ai-agents> | GenAI agents / orchestration | Catalogue only |
| 18 | <https://github.com/weitianxin/Awesome-Agentic-Reasoning> | Agentic reasoning | Deep dive 4 |
| 19 | <https://github.com/YunjiaXi/Awesome-Search-Agent-Papers> | Search agents | Deep dive 5 |
| 20 | <https://github.com/NirDiamant/Controllable-RAG-Agent> | Controllable RAG | Deep dive 3 |
| 21 | <https://huggingface.co/blog> | Papers / arXiv / Hugging Face | Catalogue only |
| 22 | <https://paperswithcode.com/> | Papers / arXiv / Hugging Face | Catalogue only |
| 23 | <https://www.semanticscholar.org/> | Papers / arXiv / Hugging Face | Catalogue only |
| 24 | <https://aclanthology.org/> | Papers / arXiv / Hugging Face | Catalogue only |
| 25 | <https://arxiv.org/list/cs.CL/recent> | Papers / arXiv / Hugging Face | Catalogue only |
| 26 | <https://arxiv.org/abs/1706.03762> | Papers / arXiv / Hugging Face | Catalogue only |
| 27 | <https://arxiv.org/abs/2005.11401> | RAG techniques / retrieval | Catalogue only |
| 28 | <https://arxiv.org/abs/2312.10997> | RAG techniques / retrieval | Catalogue only |
| 29 | <https://arxiv.org/abs/2201.11903> | Agentic reasoning | Catalogue only |
| 30 | <https://arxiv.org/abs/2203.11171> | Agentic reasoning | Catalogue only |
| 31 | <https://arxiv.org/abs/2305.10601> | Agentic reasoning | Catalogue only |
| 32 | <https://arxiv.org/abs/2210.03629> | Agentic reasoning | Catalogue only |
| 33 | <https://react-lm.github.io/> | GenAI agents / orchestration | Catalogue only |
| 34 | <https://arxiv.org/abs/2302.04761> | Agentic reasoning | Catalogue only |
| 35 | <https://arxiv.org/abs/2303.11366> | Agentic reasoning | Catalogue only |
| 36 | <https://arxiv.org/abs/2205.10625> | Agentic reasoning | Catalogue only |
| 37 | <https://arxiv.org/abs/2212.10496> | RAG techniques / retrieval | Catalogue only |
| 38 | <https://arxiv.org/abs/2310.11511> | RAG techniques / retrieval | Catalogue only |
| 39 | <https://arxiv.org/abs/2401.15884> | RAG techniques / retrieval | Catalogue only |
| 40 | <https://arxiv.org/abs/2401.18059> | RAG techniques / retrieval | Catalogue only |
| 41 | <https://arxiv.org/abs/2404.16130> | RAG techniques / retrieval | Catalogue only |
| 42 | <https://arxiv.org/abs/2501.09136> | Controllable RAG | Deep dive 17 |
| 43 | <https://arxiv.org/abs/2004.12832> | RAG techniques / retrieval | Catalogue only |
| 44 | <https://arxiv.org/abs/1603.09320> | LLMOps / serving / training / infrastructure | Catalogue only |
| 45 | <https://arxiv.org/abs/2106.09685> | LLMOps / serving / training / infrastructure | Catalogue only |
| 46 | <https://arxiv.org/abs/2305.14314> | LLMOps / serving / training / infrastructure | Catalogue only |
| 47 | <https://arxiv.org/abs/2101.00190> | LLMOps / serving / training / infrastructure | Catalogue only |
| 48 | <https://arxiv.org/abs/2203.02155> | LLMOps / serving / training / infrastructure | Catalogue only |
| 49 | <https://arxiv.org/abs/2212.08073> | LLMOps / serving / training / infrastructure | Catalogue only |
| 50 | <https://arxiv.org/abs/2305.18290> | LLMOps / serving / training / infrastructure | Catalogue only |
| 51 | <https://arxiv.org/abs/2501.12948> | Agentic reasoning | Catalogue only |
| 52 | <https://arxiv.org/abs/2205.14135> | LLMOps / serving / training / infrastructure | Catalogue only |
| 53 | <https://arxiv.org/abs/2309.06180> | LLMOps / serving / training / infrastructure | Catalogue only |
| 54 | <https://arxiv.org/abs/2211.17192> | LLMOps / serving / training / infrastructure | Catalogue only |
| 55 | <https://arxiv.org/abs/2310.08560> | Agentic reasoning | Catalogue only |
| 56 | <https://arxiv.org/abs/2304.03442> | Agentic reasoning | Catalogue only |
| 57 | <https://arxiv.org/abs/2503.12434> | Agentic reasoning | Deep dive 18 |
| 58 | <https://www.anthropic.com/engineering/building-effective-agents> | Anthropic engineering / research | Deep dive 7 |
| 59 | <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents> | Anthropic engineering / research | Deep dive 8 |
| 60 | <https://www.anthropic.com/engineering/writing-tools-for-agents> | Anthropic engineering / research | Deep dive 9 |
| 61 | <https://www.anthropic.com/engineering/built-multi-agent-research-system> | Anthropic engineering / research | Deep dive 10 |
| 62 | <https://www.anthropic.com/research> | Anthropic engineering / research | Catalogue only |
| 63 | <https://github.com/openai/openai-cookbook> | GenAI agents / orchestration | Catalogue only |
| 64 | <https://platform.openai.com/docs/guides/function-calling> | GenAI agents / orchestration | Catalogue only |
| 65 | <https://platform.openai.com/docs/guides/structured-outputs> | GenAI agents / orchestration | Catalogue only |
| 66 | <https://openai.github.io/openai-agents-python/> | GenAI agents / orchestration | Catalogue only |
| 67 | <https://ai.google.dev/gemini-api/docs/function-calling> | GenAI agents / orchestration | Catalogue only |
| 68 | <https://github.com/google-gemini/cookbook> | GenAI agents / orchestration | Catalogue only |
| 69 | <https://deepmind.google/discover/blog/> | Applied LLMs / practitioner engineering | Catalogue only |
| 70 | <https://ai.meta.com/blog/> | Applied LLMs / practitioner engineering | Catalogue only |
| 71 | <https://github.com/facebookresearch/faiss> | RAG techniques / retrieval | Catalogue only |
| 72 | <https://github.com/microsoft/graphrag> | RAG techniques / retrieval | Deep dive 20 |
| 73 | <https://microsoft.github.io/graphrag/> | RAG techniques / retrieval | Catalogue only |
| 74 | <https://www.microsoft.com/en-us/research/blog/> | Applied LLMs / practitioner engineering | Catalogue only |
| 75 | <https://modelcontextprotocol.io/> | GenAI agents / orchestration | Catalogue only |
| 76 | <https://huyenchip.com/2025/01/07/agents.html> | GenAI agents / orchestration | Catalogue only |
| 77 | <https://huyenchip.com/> | Applied LLMs / practitioner engineering | Catalogue only |
| 78 | <https://eugeneyan.com/writing/llm-patterns/> | Applied LLMs / practitioner engineering | Catalogue only |
| 79 | <https://eugeneyan.com/writing/eval-process/> | Evals / security / benchmarks | Catalogue only |
| 80 | <https://hamel.dev/blog/posts/evals/> | Evals / security / benchmarks | Catalogue only |
| 81 | <https://hamel.dev/blog/posts/field-guide/> | Evals / security / benchmarks | Supplemental verified practitioner guide |
| 82 | <https://jxnl.co/writing/2024/05/22/systematically-improving-your-rag/> | RAG techniques / retrieval | Catalogue only |
| 83 | <https://simonwillison.net/> | Applied LLMs / practitioner engineering | Catalogue only |
| 84 | <https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/> | Evals / security / benchmarks | Deep dive 16 |
| 85 | <https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/> | Applied LLMs / practitioner engineering | Catalogue only |
| 86 | <https://sebastianraschka.com/blog/> | Applied LLMs / practitioner engineering | Catalogue only |
| 87 | <https://blog.langchain.com/context-engineering-for-agents/> | Agentic reasoning | Catalogue only |
| 88 | <https://www.honeycomb.io/blog/hard-stuff-nobody-talks-about-llm> | Applied LLMs / practitioner engineering | Catalogue only |
| 89 | <https://github.com/langchain-ai/langgraph> | GenAI agents / orchestration | Deep dive 6 |
| 90 | <https://docs.llamaindex.ai/> | GenAI agents / orchestration | Catalogue only |
| 91 | <https://docs.haystack.deepset.ai/> | GenAI agents / orchestration | Catalogue only |
| 92 | <https://dspy.ai/> | Agentic reasoning | Catalogue only |
| 93 | <https://huggingface.co/docs/peft> | LLMOps / serving / training / infrastructure | Catalogue only |
| 94 | <https://huggingface.co/docs/trl> | LLMOps / serving / training / infrastructure | Catalogue only |
| 95 | <https://python.useinstructor.com/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 96 | <https://github.com/dottxt-ai/outlines> | LLMOps / serving / training / infrastructure | Catalogue only |
| 97 | <https://docs.vllm.ai/> | LLMOps / serving / training / infrastructure | Deep dive 19 |
| 98 | <https://github.com/sgl-project/sglang> | LLMOps / serving / training / infrastructure | Supplemental verified documentation/README |
| 99 | <https://docs.ragas.io/> | Evals / security / benchmarks | Deep dive 12 |
| 100 | <https://github.com/confident-ai/deepeval> | Evals / security / benchmarks | Deep dive 13 |
| 101 | <https://www.pinecone.io/learn/> | RAG techniques / retrieval | Catalogue only |
| 102 | <https://qdrant.tech/articles/> | RAG techniques / retrieval | Catalogue only |
| 103 | <https://weaviate.io/blog> | RAG techniques / retrieval | Catalogue only |
| 104 | <https://github.com/stanford-futuredata/ColBERT> | RAG techniques / retrieval | Catalogue only |
| 105 | <https://github.com/naver/splade> | RAG techniques / retrieval | Catalogue only |
| 106 | <https://www.sbert.net/> | RAG techniques / retrieval | Catalogue only |
| 107 | <https://huggingface.co/spaces/mteb/leaderboard> | Evals / security / benchmarks | Catalogue only |
| 108 | <https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking> | RAG techniques / retrieval | Catalogue only |
| 109 | <https://github.com/NVIDIA/TensorRT-LLM> | LLMOps / serving / training / infrastructure | Catalogue only |
| 110 | <https://github.com/ggerganov/llama.cpp> | LLMOps / serving / training / infrastructure | Catalogue only |
| 111 | <https://github.com/unslothai/unsloth> | LLMOps / serving / training / infrastructure | Catalogue only |
| 112 | <https://docs.litellm.ai/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 113 | <https://docs.smith.langchain.com/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 114 | <https://langfuse.com/docs> | LLMOps / serving / training / infrastructure | Catalogue only |
| 115 | <https://docs.arize.com/phoenix> | LLMOps / serving / training / infrastructure | Catalogue only |
| 116 | <https://www.promptfoo.dev/docs/> | Evals / security / benchmarks | Deep dive 15 |
| 117 | <https://github.com/Giskard-AI/giskard> | Evals / security / benchmarks | Catalogue only |
| 118 | <https://docs.letta.com/> | GenAI agents / orchestration | Supplemental verified documentation/README |
| 119 | <https://microsoft.github.io/autogen/> | GenAI agents / orchestration | Catalogue only |
| 120 | <https://docs.crewai.com/> | GenAI agents / orchestration | Catalogue only |
| 121 | <https://huggingface.co/docs/smolagents> | GenAI agents / orchestration | Deep dive 14 |
| 122 | <https://ai.pydantic.dev/> | GenAI agents / orchestration | Supplemental verified documentation/README |
| 123 | <https://lmarena.ai/> | Evals / security / benchmarks | Catalogue only |
| 124 | <https://www.swebench.com/> | Evals / security / benchmarks | Catalogue only |
| 125 | <https://crfm.stanford.edu/helm/> | Evals / security / benchmarks | Catalogue only |
| 126 | <https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard> | Evals / security / benchmarks | Catalogue only |
| 127 | <https://www.latent.space/> | Applied LLMs / practitioner engineering | Catalogue only |
| 128 | <https://www.interconnects.ai/> | Applied LLMs / practitioner engineering | Catalogue only |
| 129 | <https://magazine.sebastianraschka.com/> | Applied LLMs / practitioner engineering | Catalogue only |
| 130 | <https://importai.substack.com/> | Applied LLMs / practitioner engineering | Catalogue only |
| 131 | <https://karpathy.github.io/> | Applied LLMs / practitioner engineering | Catalogue only |
| 132 | <https://github.com/karpathy/nanoGPT> | LLMOps / serving / training / infrastructure | Catalogue only |
| 133 | <https://www.reddit.com/r/LLMDevs/> | Communities / social watchlists | Catalogue only |
| 134 | <https://www.reddit.com/r/Rag/> | Communities / social watchlists | Catalogue only |
| 135 | <https://www.reddit.com/r/LocalLLaMA/> | Communities / social watchlists | Catalogue only |
| 136 | <https://www.reddit.com/r/MachineLearning/> | Communities / social watchlists | Catalogue only |
| 137 | <https://www.reddit.com/r/LangChain/> | Communities / social watchlists | Catalogue only |
| 138 | <https://x.com/karpathy> | Communities / social watchlists | Catalogue only |
| 139 | <https://x.com/simonw> | Communities / social watchlists | Catalogue only |
| 140 | <https://x.com/swyx> | Communities / social watchlists | Catalogue only |
| 141 | <https://x.com/jxnlco> | Communities / social watchlists | Catalogue only |
| 142 | <https://x.com/HamelHusain> | Communities / social watchlists | Catalogue only |
| 143 | <https://x.com/chipro> | Communities / social watchlists | Catalogue only |
| 144 | <https://x.com/rasbt> | Communities / social watchlists | Catalogue only |
| 145 | <https://x.com/natolambert> | Communities / social watchlists | Catalogue only |
| 146 | <https://x.com/lilianweng> | Communities / social watchlists | Catalogue only |
| 147 | <https://x.com/_akhaliq> | Communities / social watchlists | Catalogue only |
| 148 | <https://github.com/donnemartin/system-design-primer> | LLMOps / serving / training / infrastructure | Catalogue only |
| 149 | <https://platform.claude.com/cookbook/> | GenAI agents / orchestration | Catalogue only |
| 150 | <https://github.com/anthropics/claude-cookbooks> | GenAI agents / orchestration | Catalogue only |
| 151 | <https://github.com/google-gemini/cookbook> | GenAI agents / orchestration | Catalogue only; duplicate of line 68 |
| 152 | <https://huggingface.co/learn/deep-rl-course> | LLMOps / serving / training / infrastructure | Catalogue only |
| 153 | <https://huggingface.co/learn/agents-course> | GenAI agents / orchestration | Catalogue only |
| 154 | <https://cohere.com/llmu> | Applied LLMs / practitioner engineering | Catalogue only |
| 155 | <https://docs.cohere.com/docs/llmu-2> | Applied LLMs / practitioner engineering | Catalogue only |
| 156 | <https://learn.microsoft.com/en-us/semantic-kernel/> | GenAI agents / orchestration | Catalogue only |
| 157 | <https://aws.amazon.com/architecture/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 158 | <https://aws.amazon.com/blogs/architecture/announcing-the-aws-well-architected-generative-ai-lens/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 159 | <https://qdrant.tech/articles/> | RAG techniques / retrieval | Catalogue only; duplicate of line 102 |
| 160 | <https://milvus.io/bootcamp> | RAG techniques / retrieval | Catalogue only |
| 161 | <https://github.com/milvus-io/bootcamp> | RAG techniques / retrieval | Catalogue only |
| 162 | <https://milvus.io/blog> | RAG techniques / retrieval | Catalogue only |
| 163 | <https://academy.weaviate.io/> | RAG techniques / retrieval | Catalogue only |
| 164 | <https://academy.weaviate.io/paths> | RAG techniques / retrieval | Catalogue only |
| 165 | <https://news.ycombinator.com/> | Communities / general discovery | Catalogue only |
| 166 | <https://towardsdatascience.com/> | Communities / general discovery | Catalogue only |
| 167 | <https://www.kdnuggets.com/> | Communities / general discovery | Catalogue only |
| 168 | <https://airflow.apache.org/docs/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 169 | <https://airflow.apache.org/docs/apache-airflow/stable/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 170 | <https://docs.temporal.io/> | LLMOps / serving / training / infrastructure | Catalogue only |
| 171 | <https://blog.logrocket.com/> | Applied LLMs / practitioner engineering | Catalogue only |
| 172 | <https://blog.logrocket.com/tag/ai/> | Applied LLMs / practitioner engineering | Catalogue only |
| 173 | <https://www.oreilly.com/radar/> | Applied LLMs / practitioner engineering | Catalogue only |
| 174 | <https://www.datacamp.com/> | Applied LLMs / practitioner engineering | Catalogue only |

**Additional prose-only address:** `importai.net` appears on input line 251 under “Import AI”. Category: applied-LLM newsletter/watchlist. This is catalogued exactly as supplied, without checking redirection or equivalence to line 130.

**Coverage check:** 174 direct URL rows; 172 unique URLs in that block. The two repeated URLs are Gemini Cookbook on lines 68/151 and Qdrant articles on lines 102/159. The complete supplied text has 268 lines, including prose, blank lines and the final X-account entry.

## References

All sources were consulted on 12 December 2026. Publication/revision dates are in the body; where a page has no publication date, the access date applies. Exact GitHub metadata was saved to `/home/ubuntu/paytm_hackathon_research/evidence_02/github-metadata.json`.

[1]: https://github.com/NirDiamant/RAG_Techniques "RAG Techniques README, acquired 7 December 2026"
[2]: https://github.com/NirDiamant/GenAI_Agents "GenAI Agents README, acquired 27 November 2026"
[3]: https://github.com/NirDiamant/Controllable-RAG-Agent "Controllable RAG Agent README, accessed 12 December 2026"
[4]: https://raw.githubusercontent.com/weitianxin/Awesome-Agentic-Reasoning/main/README.md "Awesome Agentic Reasoning README, accessed 12 December 2026"
[5]: https://raw.githubusercontent.com/YunjiaXi/Awesome-Search-Agent-Papers/main/README.md "Awesome Search Agent Papers README, accessed 12 December 2026"
[6]: https://github.com/langchain-ai/langgraph "LangGraph README, acquired 10 December 2026"
[7]: https://www.anthropic.com/engineering/building-effective-agents "Anthropic, Building effective agents, 19 December 2024"
[8]: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents "Anthropic, Effective context engineering, 29 September 2025"
[9]: https://www.anthropic.com/engineering/writing-tools-for-agents "Anthropic, Writing tools for agents, 11 September 2025"
[10]: https://www.anthropic.com/engineering/built-multi-agent-research-system "Anthropic, How we built our multi-agent research system, 13 June 2025"
[11]: https://applied-llms.org/ "What We Have Learned From A Year of Building with LLMs, 8 June 2024"
[12]: https://docs.ragas.io/ "Ragas documentation, displayed update 16 December 2025"
[13]: https://github.com/confident-ai/deepeval "DeepEval README, acquired 15 December 2025"
[14]: https://huggingface.co/docs/smolagents "Smolagents documentation, acquired 9 December 2026"
[15]: https://www.promptfoo.dev/docs/ "Promptfoo documentation, updated 8 December 2026"
[16]: https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ "Simon Willison, The lethal trifecta for AI agents, 16 June 2025"
[17]: https://arxiv.org/abs/2501.09136 "Agentic Retrieval-Augmented Generation survey, submitted 15 January 2025 and revised 1 April 2026"
[18]: https://arxiv.org/abs/2503.12434 "Survey on optimization of LLM-based agents, submitted 16 March 2025 and revised 24 February 2026"
[19]: https://docs.vllm.ai/ "vLLM developer-preview documentation, displayed 6 November 2026"
[20]: https://github.com/microsoft/graphrag "Microsoft GraphRAG README, acquired 9 December 2026"
[21]: https://github.com/NirDiamant/RAG_Techniques/blob/main/LICENSE "RAG Techniques custom non-commercial LICENSE, accessed 12 December 2026"
[22]: https://huggingface.co/docs/smolagents/tutorials/secure_code_execution "Smolagents secure code execution guide, accessed 12 December 2026"
[23]: https://arxiv.org/html/2501.09136v4 "Agentic RAG survey full text v4, 1 April 2026"
[24]: https://arxiv.org/abs/2601.12538 "Agentic Reasoning for Large Language Models survey, v2 displayed 20 September 2026"
[25]: https://arxiv.org/abs/2508.05668 "Deep Search Agents survey, submitted 3 August 2025, v3 dated 19 August 2025"
[26]: https://docs.langchain.com/oss/python/langgraph/durable-execution "LangGraph persistence documentation returned from durable-execution URL, accessed 12 December 2026"
[27]: https://arxiv.org/html/2503.12434v2 "Agent optimization survey full text v2, revised 24 February 2026"
[28]: https://hamel.dev/blog/posts/field-guide/ "Hamel Husain, A Field Guide to Rapidly Improving AI Products, 24 March 2025"
[29]: https://api.github.com/repos/NirDiamant/RAG_Techniques "GitHub API RAG Techniques metadata, retrieved 12 December 2026"
[30]: https://api.github.com/repos/NirDiamant/GenAI_Agents "GitHub API GenAI Agents metadata, retrieved 12 December 2026"
[31]: https://api.github.com/repos/NirDiamant/Controllable-RAG-Agent "GitHub API Controllable RAG Agent metadata, retrieved 12 December 2026"
[32]: https://api.github.com/repos/weitianxin/Awesome-Agentic-Reasoning "GitHub API Awesome Agentic Reasoning metadata, retrieved 12 December 2026"
[33]: https://api.github.com/repos/YunjiaXi/Awesome-Search-Agent-Papers "GitHub API Awesome Search Agent Papers metadata, retrieved 12 December 2026"
[34]: https://api.github.com/repos/langchain-ai/langgraph "GitHub API LangGraph metadata, retrieved 12 December 2026"
[35]: https://api.github.com/repos/confident-ai/deepeval "GitHub API DeepEval metadata, retrieved 12 December 2026"
[36]: https://api.github.com/repos/microsoft/graphrag "GitHub API GraphRAG metadata, retrieved 12 December 2026"
[37]: https://docs.letta.com/ "Letta documentation, acquired 11 December 2026"
[38]: https://ai.pydantic.dev/ "Pydantic AI documentation, acquired 11 December 2026"
[39]: https://github.com/sgl-project/sglang "SGLang README, acquired 10 December 2026"
[40]: https://api.github.com/repos/sgl-project/sglang "GitHub API SGLang metadata, retrieved 12 December 2026"
