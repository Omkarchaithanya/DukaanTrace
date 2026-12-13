# Frontier AI company blogs: architectures Paytm can turn into a moat

**Build a proof-carrying, multilingual merchant action system, with one controlled transaction writer.** The strongest opportunity is to fuse the familiar idea of a spoken shop ledger with context-biased speech recognition, evidence-linked memory, and independent verification. Sarvam’s on-device Indian-language speech stack, Mistral’s semantic turn detection, Cursor’s dynamic context discovery, and Cognition’s single-writer multi-agent pattern provide concrete building blocks. These are documented capabilities, not a speculative general chatbot architecture. [1] [2] [3] [4]

The recommended Stage 1 choice is **Theme 7 — Cross-Cutting Plays; angle: Trust as a product feature**. “Paytm Bolta Bahi: every spoken instruction becomes a verifiable action receipt” is the proposed framing. Payments, credit, insurance, investments, wallet, and cross-border are expansion paths, not seven simultaneous themes in the one-page proposal. This recommendation is this report’s synthesis; it is not an official Paytm product claim.

*Author: Manus AI. Research date: 12 December 2026. Input reviewed in full: `/home/ubuntu/upload/ai-companies-technical-blogs.md`, including all company rows. Fifteen distinct listed companies are covered below. Hugging Face and ElevenLabs appear twice in the input but each counts once. Paytm assets and the seven theme definitions are supplied task context, not independently researched in this scope.*

## Fifteen blogs worth reading before choosing the build

Dates below are the publication dates displayed by the fetched official posts. Technical claims and performance figures are attributed to their publishers. The “Paytm primitive” column is an original design inference, not a claim of existing integration or measured Paytm performance.

| Company from supplied file | Exact official post title and date | Verified architectural signal | Proposed Paytm primitive | Main themes |
|---|---|---|---|---|
| **Sarvam AI** | **Announcing Sarvam Edge** — 14 February 2026 | Unified 74M-parameter multilingual ASR; on-device language identification; compact 24M TTS; inverse text normalization. [1] | Offline spoken-ledger capture on a companion phone, with explicit synchronization to payment truth | 1, 3, 7 |
| **Mistral AI** | **Voxtral Transcribe 3: Under the hood.** — 1 December 2026 | Causal realtime encoder; delay conditioning; semantic VAD head; context bias from terms, prior utterances, and paragraphs. [2] | Ground speech in the merchant’s own catalog and beneficiary names; avoid cutting off corrections | 1, 4, 6, 7 |
| **Cursor / Anysphere** | **Dynamic context discovery** — 6 January 2026 | Tool results, history, and MCP descriptions represented as discoverable files rather than always-present prompt context. [3] | Permission-scoped merchant memory with indexes and retrievable evidence | All seven |
| **Cognition AI** | **Multi-Agents: What's Actually Working** — 22 April 2026 | Single-threaded writes augmented by clean-context reviewers and strong-model consultation. [4] | Independent read-only checks around one authorized transaction executor | 1, 2, 3, 4, 7 |
| **Anthropic** | **How we built our multi-agent research system** — 13 June 2025 | Orchestrator-worker research; isolated contexts; persistent artifacts; checkpoints and resume. [5] | Bounded parallel evidence collection for disputes or cover comparison, never concurrent money-moving agents | 3, 4, 6, 7 |
| **OpenAI** | **Introducing gpt-realtime and Realtime API updates for production voice agents** — 28 August 2025 | Native speech-to-speech in one model; asynchronous function calling; remote MCP, image inputs, and SIP. [6] | Voice channel that can inspect a bill and wait for an authoritative status tool without freezing | 1, 4, 6, 7 |
| **Cohere** | **Command A Reasoning: Enterprise-grade control for AI agents** — 21 August 2025 | One reasoning model with user-controlled thinking-token budgets and private deployment configurations. [7] | Compute budget per action risk rather than the same long reasoning pass for every request | 3, 4, 5, 7 |
| **Contextual AI** | **Introducing the most grounded language model in the world** — 4 March 2025 | Grounded generation favors supplied retrieval over parametric knowledge; inline attribution; `avoid_commentary` control. [8] | Policy answers linked to the exact versioned clause or an explicit inability to answer | 3, 4, 5, 6, 7 |
| **ElevenLabs** | **Introducing Scribe v2 Realtime** — 11 November 2025; **How Scribe v2 Realtime Works** — 4 March 2026 | Streaming partial versus committed transcripts; manual or VAD-based commit; text conditioning for reconnects. [9] [10] | Two-stage voice intent: speculative preview, then confirmed commit | 1, 2, 6, 7 |
| **Cerebras** | **Cerebras launches disaggregated inference** — 17 November 2026 | GPU prefill plus wafer-scale decode; KV-cache transfer over RDMA; separate capacity pools. [11] | Evaluate fast hosted inference for multi-step verification while measuring full workflow latency | 3, 4, 7 |
| **Google DeepMind** | **AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms** — 14 May 2025 | Flash/Pro proposal ensemble; automated evaluation; evolutionary program database. [12] | Offline search for better deterministic merchant-routing or reconciliation rules | 1, 2, 3 |
| **Hugging Face** | **SmolVLM2: Bringing Video Understanding to Every Device** — 20 February 2025 | 2.2B, 500M, and experimental 256M video-language models; Transformers and MLX support; local iPhone demo. [13] | Local evidence-quality checks before uploading a claim photo or shop clip | 3, 4, 7 |
| **Perplexity AI** | **Accelerating Sonar through speculation** — 10 June 2025 | Fine-tuned Llama-1B draft with target verification; shared scheduling/KV allocation; MTP engineering. [14] | Understand the latency-quality tradeoff behind hosted models; keep preview separate from authorized action | 1, 6, 7 |
| **xAI** | **Grok 4 Fast** — 19 September 2025 | Tool-use reinforcement learning; reasoning and non-reasoning use the same weights; selectable endpoints. [15] | Separate fast status answers from deeper evidence tasks using task-level risk controls | 3, 5, 6, 7 |
| **Liquid AI** | **LFM2-Audio: An End-to-End Audio Foundation Model** — 1 October 2025 | 1.5B audio-text model; continuous audio input embeddings and discrete output codes; shared backbone. [16] | Test a local audio-intent front end rather than assuming every interaction needs cloud inference | 1, 2, 7 |

## What each company actually teaches the build

### 1. Sarvam: Indian speech can be a local transaction-capture layer

In **Announcing Sarvam Edge**, dated **14 February 2026**, Sarvam describes a unified ASR model supporting ten Indian languages with automatic language identification. It reports 74M parameters and approximately 294MB FP16 footprint. The ASR time to first token is below 300ms; the reported real-time factor of approximately 0.12 was measured on Snapdragon 8 Gen 3. Its inverse text normalization handles dates, numbers, currencies, and alphanumeric expressions. These details matter more to a spoken ledger than generic conversation quality. [1]

The same post describes a 24M-parameter TTS model with approximately 60MB footprint, ten Indian languages, and eight multilingual speakers. Its 260ms time to first audio and real-time factor of 0.19 were measured on a Samsung Galaxy S25 Ultra. Translation uses a roughly 150M model with approximately 334MB footprint. These are different workloads and measurements, not one combined round-trip latency. [1]

A second post, **Introducing Saaras V4**, dated **25 September 2026**, gives a cloud-side alternative: an audio encoder feeds a temporal-downsampling adapter and a 3B hybrid state-space language-model decoder. It supports transcribe, translate, verbatim, transliteration, and codemix modes. Sarvam reports streaming time to first token below 150ms. Its keyterm-prompting evaluation explicitly supplies domain entities, making merchant-specific names and goods a more grounded application than unrestricted speech. [17]

**Proposed primitive:** retain both the original utterance reference and a structured draft containing amount, counterparty, due date, and intent. Local recognition can keep working during a connection failure; money movement must still wait for authenticated online rails. A Paytm merchant’s authorized catalog, transaction counterparties, and corrections could become the contextual vocabulary. The moat would be the correction-and-outcome dataset, not ownership of the base speech model.

**Underused detail to exploit:** output-script control and entity preservation. **Evaluating Indian Language ASR**, dated **2 April 2026**, distinguishes ordinary word error rate from semantic equivalence, intent, and entity preservation. It releases `llm_wer` and `llm_intent_entity`. For the prototype, judge amount and recipient preservation separately from conversational fluency. Use exact deterministic checks for critical transaction fields rather than accepting a favorable LLM-judge score as authorization. [18]

### 2. Mistral: context-biased transcription and semantic end-of-turn detection

**Voxtral Transcribe 3: Under the hood.**, dated **1 December 2026**, describes end-to-end training of an audio encoder, MLP adapter, and language-model decoder. The offline encoder is bidirectional. The realtime model instead uses a causal encoder with SwiGLU, RMSNorm, and grouped-query attention. Ada-RMS normalization conditions the model on transcription delay. A separate semantic VAD head reads decoder hidden states and supplies the signal for end-of-turn detection. [2]

The realtime delay is configurable from 80–1200ms, with a separate 2400ms setting. Mistral recommends 480ms as a default tradeoff. The model can use supplied keyphrases, preceding utterances, or free-form paragraphs as context. The realtime model also exposes context-biasing and diarization controls. [2]

Mistral’s context-biasing experiment on Earnings-22 reports keyphrase recall rising from 81.4% to 94.6%. The experiment extracts keyphrases from transcripts and adds distractors. Its previous-utterance experiment supplies gold transcripts of earlier turns. Those evaluation conditions matter: a live Paytm deployment would feed imperfect history and should be tested under that condition. [2]

**Proposed primitive:** build a “merchant vocabulary capsule” containing only permissioned names, products, and recent conversational context. Pair semantic turn detection with a deterministic commit boundary. “Send five hundred … no, fifty” must remain a draft until the corrected amount is repeated back. The voice front end should be optimized for the cost of a wrong entity, not merely minimum first-token latency.

**Forgotten-interface fusion:** use the familiar read-back of a shopkeeper or telephone operator as a designed confirmation protocol. This is a product hypothesis, not a historical adoption claim. The breakthrough is that context-aware streaming can now make the read-back specific to this merchant and this transaction.

### 3. Cursor: files and indexes are better memory than endless chat history

**Dynamic context discovery**, dated **6 January 2026**, details five mechanisms: write long tool outputs to files; preserve chat history as a searchable file after summarization; discover skills dynamically; load MCP descriptions only when needed; and treat terminal history as files. Cursor reports a 46.9% reduction in total agent tokens in an A/B test restricted to runs that called an MCP tool, with high variance depending on installed MCPs. [3]

The architecture avoids truncating potentially important results. The model receives a file reference and can inspect the tail, search, or read more. MCP tools are grouped by server in directories, allowing the agent to discover a coherent tool family without loading every schema upfront. [3]

**Proposed primitive:** a merchant “bahi index,” backed by structured records rather than literal unprotected files. Show the model a short directory of available evidence: today’s settlements, supplier invoices, disputes, policy versions, and consented preferences. Fetch only the relevant rows or page ranges through an access-controlled service. Store precise references to the original evidence so a summary never becomes the only record.

**Why it can become Paytm-specific:** the contextual objects should correspond to payment events, reconciliation statuses, merchant actions, and consent. A generic assistant can summarize an invoice; it cannot authoritatively tie the invoice to a payment outcome without the relevant rails and permissioned event history. This is a proposed competitive mechanism based on the supplied Paytm asset context.

### 4. Cognition: use multiple minds but one writer

**Don’t Build Multi-Agents**, dated **12 June 2025**, argues that actions embed implicit decisions. Parallel agents can therefore produce inconsistent work even if they receive the same initial instructions. Cognition recommends preserving full relevant traces and describes a specialized history-compression model as one way to extend a linear agent. [19]

The update **Multi-Agents: What's Actually Working**, dated **22 April 2026**, narrows the practical pattern: several agents can contribute intelligence while writes remain single-threaded. A reviewer starts with clean context and reconstructs what it needs from the artifact. A primary agent filters the review using the broader task context. The post also reports that an earlier weak-primary/strong-advisor combination failed to close the quality gap; the primary struggled to know when to ask for help and what to ask. [4]

**Proposed primitive:** a single transaction executor consumes typed action proposals. Independent read-only checks inspect recipient binding, amount, source freshness, policy constraints, and user confirmation. They return findings, not permission to move money. The executor applies deterministic rules and the established authorization flow. Reviews should be evaluated for correlated misses; adding agents alone is not proof of safety.

**Non-obvious lesson:** do not let a cheap edge model decide, without rules, whether a transaction deserves stronger verification. Route high-impact action types and unknown recipients through mandatory checks. The 2026 post’s failed asymmetric-advisor experiment is directly relevant to this design choice. [4]

### 5. Anthropic: parallelize evidence gathering and keep durable execution

**How we built our multi-agent research system**, dated **13 June 2025**, describes a lead agent that plans, launches specialized parallel subagents, synthesizes findings, and passes the result to a citation agent. Subagents preserve detailed exploration in separate contexts and can persist artifacts while returning lightweight references. Production controls include checkpoints, resume, retries, tracing, and deployment methods that do not disrupt running tasks. [5]

Anthropic reports a 90.2% improvement over single-agent Opus 4 on its internal research evaluation. It also reports that multi-agent systems used approximately fifteen times the tokens of ordinary chats in its data. These are specific internal results, not a prediction of Paytm gains. The post explicitly identifies shared-context tasks and tightly dependent work as poorer fits for parallel agents. [5]

**Introducing advanced tool use on the Claude Developer Platform**, dated **24 November 2025**, adds deferred tool loading, programmatic tool calling, and tool-use examples. With programmatic calling, generated code orchestrates calls and filters results before they enter model context. The documented controls include `defer_loading`, `allowed_callers`, and `input_examples`. Anthropic recommends these selectively: small tool catalogs may not justify a search step. [20]

**Proposed primitive:** a dispute-evidence compiler. Independent read-only workers retrieve transaction state, relevant policy clauses, and user-supplied documents. A code layer joins records by transaction identifier and produces an evidence packet. One workflow owns the final state transition. Budget and deadline limits should be explicit, with resumable checkpoints rather than repeated end-to-end retries.

### 6. OpenAI: native voice can stay conversational during tool waits

**Introducing gpt-realtime and Realtime API updates for production voice agents**, dated **28 August 2025**, describes a single speech-to-speech model rather than an ASR–LLM–TTS chain. The API supports remote MCP, image inputs, and SIP. Asynchronous function calling lets the session continue while a long-running call is pending. Images are discrete additions to the conversation, not an implied live camera feed. [6]

OpenAI reports 66.5% on its audio conversion of ComplexFuncBench. That evaluation result is a useful warning against treating function calling as perfectly reliable. The post’s safety section also requires developers to make AI interaction clear to users unless already obvious. [6]

**Proposed primitive:** a user can photograph a bill and ask a spoken question while an authenticated status tool checks the transaction. The agent says the check is pending and returns the authoritative result when ready. The model should never infer “paid” from a screenshot, a fluent response, or the start of an asynchronous call.

**Moat test:** if the demo still works unchanged after replacing Paytm with a spreadsheet, the rails are not doing enough. The visible success should be a verified transaction state and an auditable next action, not impressive small talk.

### 7. Cohere: allocate reasoning time by risk

**Command A Reasoning: Enterprise-grade control for AI agents**, dated **21 August 2025**, describes a configurable thinking-token budget within one model. The post reports a private deployment configuration on a single H100 or A100 at 128K context; latency-oriented multi-GPU configurations extend context to 256K. It also describes hierarchical research agents that consolidate verified subreports. [7]

**Proposed primitive:** define a policy-managed compute budget. A status lookup can use a fast path. A contradictory fee explanation or insurance exclusion check gets a larger evidence-and-reasoning budget. The policy decides the minimum checks; the model can request more work within a cap. The benefit is controllability, not an assumption that longer thought guarantees correctness.

**Hackathon practicality:** use a hosted endpoint or mock the compute-budget policy while preserving the decision trace. Buying dedicated GPUs is not the proposed hackathon deliverable. Private deployment remains a production option that requires its own economics and access review.

### 8. Contextual AI: citations must be attached to the generated answer

**Introducing the most grounded language model in the world**, dated **4 March 2025**, describes generation that prioritizes retrieved source data over pretraining knowledge. It provides inline attributions during generation. The post defines the desired behavior as answering from relevant supplied documents or declining when they do not support an answer. Its `avoid_commentary` setting suppresses conversational additions that may lack grounding. [8]

**Proposed primitive:** a “why this fee / why this cover” receipt. The answer includes the exact source version, clause reference, relevant input facts, and validity time. Where a policy document and a live tool conflict, return the conflict for review rather than letting the model invent a resolution. An inline citation is an inspectable provenance signal; the proposed system must still check that the cited passage entails the claim.

This applies to merchant cover, consumer credit explanations, investment education, and cross-border fee comparisons. Product eligibility and actual execution remain with authoritative services. Those are proposed workflow boundaries, not claims that Contextual AI supplies financial authorization.

### 9. ElevenLabs: partial transcripts are previews, committed transcripts are a separate object

**Introducing Scribe v2 Realtime**, dated **11 November 2025**, advertises under-150ms streaming transcription and lists next-word prediction, automatic language detection, text conditioning, VAD, and manual commit. Its architecture-level feature list is more useful here than the marketing phrase “negative latency”: prediction must not be confused with a confirmed user instruction. [9]

**How Scribe v2 Realtime Works**, published **4 March 2026** and updated **16 November 2026**, explains the distinction. Partial transcripts arrive over WebSocket while the person speaks. Committed transcripts finalize a segment using either manual control or VAD. A partial phrase may change once later words supply context. The guide also recommends server-generated single-use tokens for client streaming instead of exposing an API key. [10]

**Proposed primitive:** display a grey spoken-ledger preview while speech arrives. Only a committed segment can create a structured proposal. Even that proposal cannot authorize a debit; the user must confirm the bound recipient and amount through the designated authorization path. Preserve reconnect context but make duplicate action prevention independent of transcript continuity.

### 10. Cerebras: separate prompt processing from generation

**Cerebras launches disaggregated inference**, dated **17 November 2026**, describes a production architecture where AMD Instinct GPUs perform prefill and Cerebras CS-3 systems perform decode. A routing framework manages pools and health. KV Portal transfers intermediate state, including KV caches, over RDMA. Partners can use the whole stack or a decode-only SDK. [11]

Cerebras reports five times throughput per megawatt relative to its CS-3-only baseline, with no loss of generation speed. The comparison is tied to its shared GPT-OSS-120B endpoint and a 14 November measurement. It is a throughput-and-power result, not a claim of a fivefold improvement in complete user-facing response latency. [11]

**Proposed primitive:** use fast inference to make several bounded verification steps fit inside a useful interaction. Benchmark speech capture, prefill, tool latency, reviewer latency, confirmation, and final status separately. An API’s tokens per second says little about a slow payment-status backend. For the hackathon, treat this as a provider-selection lesson rather than an infrastructure build.

### 11. DeepMind: use AI to propose rules and deterministic evaluators to reject bad ones

**AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms**, dated **14 May 2025**, combines Gemini Flash for breadth, Gemini Pro for deeper proposals, automated program evaluation, and an evolutionary database of promising candidates. The key property is an objective evaluator that runs and scores proposed programs. [12]

**Proposed primitive:** an offline merchant optimization workbench. Generate candidate reconciliation heuristics or notification schedules and evaluate them against a synthetic event simulator with explicit objectives and constraints. Keep the winner human-readable and deploy it through a reviewed configuration. Do not evolve and immediately execute personalized credit decisions on real users.

**Non-obvious fusion:** the nightly balancing of a merchant’s book becomes a verifiable optimization task. The demo can show a rule failing duplicate-event and missing-settlement tests, then an improved rule passing. This demonstrates reasoning grounded in outcomes rather than an AI-generated recommendation paragraph.

### 12. Hugging Face: small visual models can triage evidence locally

**SmolVLM2: Bringing Video Understanding to Every Device**, dated **20 February 2025**, releases 2.2B, 500M, and 256M variants, with Transformers and MLX support. The post demonstrates a local iPhone application using the 500M model. The 256M version is described as experimental, so it is a candidate for specialized testing rather than an assumed production extractor. [13]

**Proposed primitive:** check whether a merchant’s evidence image contains the right document, is obviously incomplete, or needs recapture before upload. A shop-inventory clip could produce a draft checklist for a business-cover intake flow. Do not turn a small visual model’s interpretation into proof of ownership, claim validity, or a verified amount without separate checks.

**Differentiation:** use vision to reduce the user’s evidence-collection work. A generic chatbot answering “how do I claim?” is less distinctive than a guided capture that returns an evidence manifest tied to the relevant transaction or policy workflow.

### 13. Perplexity: speculative decoding verifies tokens, not real-world truth

**Accelerating Sonar through speculation**, dated **10 June 2025**, gives unusually useful production detail. Perplexity accelerates Sonar using a Llama-1B draft fine-tuned on the target’s dataset. Draft tokens are verified by the target; accepted prefixes can be emitted together. Draft and target share batch scheduling and KV-page allocation rather than running as loosely coupled servers. [14]

The post also explains why an attractive algorithm can fail in production. Custom attention masks for EAGLE-style trees slowed attention enough that Perplexity had not deployed full tree exploration at publication. It concentrated on linear/MTP-like prediction. Its MTP-head training reintroduced RMS normalization for convergence on longer-prompt data. [14]

**Proposed primitive:** choose low-latency model serving based on actual workload measurements. At the application layer, a preview/verify design is only an analogy: a larger model agreeing with a smaller one is not authoritative proof of a beneficiary or balance. Final verification must call the source of truth.

### 14. xAI: unified reasoning modes and tool-trained behavior are distinct from financial reliability

**Grok 4 Fast**, dated **19 September 2025**, describes end-to-end tool-use reinforcement learning and one set of weights serving reasoning and non-reasoning behavior. The release exposes separate API model identifiers for the two modes, with a 2M-token context window. [15]

**Proposed primitive:** a capability-and-budget router for mixed tasks. Simple explanations get a fast mode; multi-source questions get an evidence workflow. Financial values come from tools, not the model’s memory. Search-trained behavior can support cross-border information discovery, but current fees, eligibility, and executable quotes must be retrieved from the chosen authoritative source at request time.

**Selection judgment:** this is less immediately differentiated than merchant-specific speech conditioning or evidence receipts. Keep xAI as an architectural reference or replaceable engine, not the pitch’s hero.

### 15. Liquid AI: native audio and local tool-using models are becoming separate viable layers

**LFM2-Audio: An End-to-End Audio Foundation Model**, dated **1 October 2025**, describes a 1.5B model extending a 1.2B language backbone. Input audio remains continuous embeddings: roughly 80ms waveform segments are projected into the shared space. Output uses discrete audio codes and can decode up to eight audio tokens per step. The asymmetry avoids discrete input tokenization while retaining next-token output generation. [16]

Liquid reports average first-audible-output latency below 100ms after a four-second input waveform. The fetched text does not specify the hardware for that measurement, so it should not be used as a phone or Soundbox latency promise. [16]

The follow-up **LFM2.5-2.6B: Deploy Agents Everywhere**, dated **4 August 2026**, describes SFT, specialist teacher training, multi-domain on-policy distillation, and agentic RL through actual harnesses. It reports 220 tokens/s on an M5 Max and 113 on Ryzen AI Max+ 395, under 2.5GB memory, plus 30 tokens/s on a phone. The fetched post now carries a newer-generation migration notice. These are hardware-specific results and a historical model, not the default recommendation for a new deployment. [21]

**Proposed primitive:** use a local model for intent drafting, private categorization, and bounded tool planning. Keep authoritative state and authorization elsewhere. Test Indian languages explicitly; the architecture post alone does not establish the language coverage or accuracy required for a Bengaluru-to-Tier-4 product.

## Six architecture choices that matter more than the model brand

### Separate perception, proposal, authorization, and outcome

The speech sources show why capture is not a single immutable event: partial transcripts can change, context can alter entity recognition, and end-of-turn detection trades off speed against premature cutoffs. [2] [10] The proposed state machine is:

```text
User-triggered capture
  -> partial preview
  -> committed utterance
  -> typed action proposal with source references
  -> deterministic field validation + read-back
  -> explicit authorization using the designated financial flow
  -> single execution attempt identified by an idempotency key
  -> authoritative status reconciliation
  -> action receipt, correction path, or escalation
```

This is a proposed application design. No cited speech model supplies these financial guarantees. The read-back should bind the exact recipient, amount, action type, and expiry. A change in any bound field invalidates the previous confirmation.

### Store evidence pointers and structured entities, not an ever-growing prompt

Cursor provides the dynamic file/index pattern. [3] Sarvam’s **How we built the knowledge fabric for enterprise agents**, dated **26 October 2026**, adds a two-layer design: a navigable knowledge tree and a domain ontology. The tree retains document structure and source-page citations. The ontology permits filtering, joins, and aggregation over typed entities. Constantly changing data is queried at runtime rather than copied into a stale compiled corpus. [22]

For Paytm, the proposed schema should distinguish an utterance, an invoice, a payment intent, a confirmed transaction, a settlement event, and a policy clause. Links need lineage and timestamps. The model must not collapse all six into “the customer paid.” A personal preference can persist with consent; a balance should be re-read from its source of truth.

### Parallelize questions; serialize financial writes

Anthropic’s research architecture supports breadth-first evidence gathering. Cognition’s updated production account supports reviewers and advisors around a single writer. [4] [5] Combine the two only where it helps: a read-only worker checks a clause, another checks an invoice, and one state machine decides whether all prerequisites are met. Never build a dramatic “swarm” in which credit, wallet, and payments agents independently mutate shared balances.

### Give code the arithmetic and set operations

Anthropic’s programmatic-tool-calling example keeps intermediate rows outside model context and computes aggregates in code. [20] Sarvam’s ontology design filters and joins structured data rather than asking an agent to discover every match through search. [22] Apply that distinction to daily totals, fee comparison, duplicate detection, and reconciliation. Let the model translate intent into a typed query; deterministic code computes the result.

### Use risk-managed compute escalation

Cohere exposes thinking-token budgets, while xAI exposes unified weights with different reasoning behavior. [7] [15] Cognition shows that weak-primary escalation can fail because the weak model does not recognize its limits. [4] The proposed router should therefore require checks based on action type and missing evidence, not just a confidence number or the model’s request to think longer.

### Evaluate the financial entity, not just the sentence

Sarvam’s evaluation separates intent and entity preservation from ordinary word-error scoring. [18] Mistral’s realtime work separates false cutoff rate from latency. [2] The prototype should report both user experience and action correctness. A fluent sentence with the wrong recipient is a failed test. A slower request that safely asks for clarification is a successful recovery, provided the latency remains usable.

## Explicit mapping to all seven official themes

The theme names and angles below come from the supplied hackathon context. Every row is an original application hypothesis using the verified primitives above. It is not a claim that the capability is already deployed by Paytm.

| Official theme and candidate angle | Concrete build concept | Frontier primitive and source date | Supplied Paytm asset made central | Forgotten-interface design hypothesis | Demo and success test |
|---|---|---|---|---|---|
| **1. Payments — win acceptance & engagement; Merchant payment mix** | A spoken end-of-day reconciliation book separates expected, received, refunded, and pending amounts | Sarvam Edge, 14 Feb 2026; structured programmatic tool processing, Anthropic, 24 Nov 2025. [1] [20] | Authoritative merchant payment events and reconciliation tools, not imported screenshots | Closing the day’s bahi with an audible read-back | Insert duplicate and delayed events; show correct totals and explicit pending status |
| **2. Wallet — gain market share; Default balance** | A user-controlled named spending envelope with a spoken explanation of what is reserved and available | Committed-transcript boundary, ElevenLabs, 4 Mar 2026; compute budgets, Cohere, 21 Aug 2025. [10] [7] | Wallet state and authorized balance operations, subject to current product availability | Labelled household envelopes | A correction during speech cannot reserve the wrong amount; no automatic sweep without authorization |
| **3. Credit — grow the book & segments; Merchant & micro-enterprise credit** | An evidence packet that explains a supplier-payment cash-flow gap and prepares an application draft | Dynamic context discovery, Cursor, 6 Jan 2026; ontology plus live data, Sarvam, 26 Oct 2026. [3] [22] | Consented transaction and settlement history plus the actual partner application workflow | The merchant explaining the week’s book to a relationship manager | Cite every cash-flow input, distinguish pending from settled, and expose missing evidence; no invented approval |
| **4. Insurance — from afterthought to default; Merchant business cover** | Guided evidence capture followed by a source-linked explanation of applicable cover and exclusions | Local small VLM, Hugging Face, 20 Feb 2025; grounded attribution, Contextual AI, 4 Mar 2025. [13] [8] | Merchant distribution and a permissioned policy/claims workflow | An inventory register and stamped claim acknowledgment | Reject incomplete evidence; identify exact policy version and clause; never promise payout |
| **5. Investments & Wealth — First-time investors moving from FD/gold** | A provenance-first decision worksheet translates a user’s spoken goal into comparable, dated product facts | Source-grounded generation, Contextual AI, 4 Mar 2025; reasoning budgets, Cohere, 21 Aug 2025. [8] [7] | Actual product facts, disclosures, consent, and executable investment flow | A passbook-style explanation of contributions and liquidity | Explain assumptions and risk with linked facts; no personalized return guarantee or autonomous purchase |
| **6. Cross-Border & International — Outbound students-travellers-SMBs** | A multilingual quote explainer reads a bill, obtains live quote components, and confirms the exact total | Native voice + image + asynchronous tools, OpenAI, 28 Aug 2025; context-biased ASR, Mistral, 1 Dec 2026. [6] [2] | Authorized quote/payment or partner rails and verified merchant context | A money-changer’s written rate slip with a spoken read-back | Quote expiry, fees, currency, and beneficiary are explicit; expired quotes require fresh confirmation |
| **7. Cross-Cutting Plays — Trust as a product feature** | A proof-carrying action receipt for every user-confirmed financial instruction | Single-writer reviewers, Cognition, 22 Apr 2026; deferred tool loading, Anthropic, 24 Nov 2025. [4] [20] | Cross-product event truth, consent, and controlled execution tools | A stamped receipt that explains both instruction and outcome | Replay malicious documents, mismatched names, timeouts, and retries; no unauthorized or duplicated write |

## Highest-value capabilities other teams may overlook

“Overlooked” is a prioritization judgment here, not a measured market-adoption statistic. The opportunities are ranked by their fit to the supplied hackathon constraints and the specificity of the verified implementation detail.

| Priority | Capability | Why it is more useful than a generic chatbot | Proposed moat-building artifact | Evidence |
|---|---|---|---|---|
| **1** | Merchant-conditioned ASR, including prior utterances and exact vocabulary | Recognizes the right names, products, and corrections before an action is proposed | Consented entity vocabulary plus a correction-to-outcome evaluation set | Mistral, 1 Dec 2026; Sarvam, 25 Sep 2026. [2] [17] |
| **2** | Explicit partial/committed transcript lifecycle | Makes speculative speech visible without letting it create a final action | Versioned intent records with field-level correction and read-back | ElevenLabs, 4 Mar 2026. [10] |
| **3** | Small on-device Indian speech, not a full cloud assistant | Local capture and normalization can survive connectivity loss without claiming offline settlement | A phone-side capture buffer that later reconciles against online truth | Sarvam, 14 Feb 2026. [1] |
| **4** | A knowledge tree plus domain ontology | Supports complete filters and joins rather than only “similar passages” | Typed merchant evidence graph with clause and transaction lineage | Sarvam, 26 Oct 2026. [22] |
| **5** | Clean-context reviewers around one writer | Permits additional intelligence without conflicting mutations | Replayable proposal–review–authorization–outcome traces | Cognition, 22 Apr 2026. [4] |
| **6** | Tool descriptions and evidence loaded only when needed | Keeps the system focused as product integrations grow | Permission-scoped tool registry and stable evidence references | Cursor, 6 Jan 2026; Anthropic, 24 Nov 2025. [3] [20] |
| **7** | Semantic end-of-turn detection | Handles pauses and unfinished corrections more deliberately than silence-only triggers | An evaluation set of local-language hesitations, corrections, and interruptions | Mistral, 1 Dec 2026. [2] |
| **8** | AI-proposed rules scored by a deterministic simulator | Demonstrates measurable improvement instead of plausible advice | Reviewed reconciliation/routing heuristics with a regression suite | DeepMind, 14 May 2025. [12] |

## Recommended one-theme proposal and working demonstration

### Theme 7, Trust as a product feature: “Paytm Bolta Bahi”

**Proposed promise:** “Speak naturally. Paytm shows what it heard, checks the evidence, asks for the right confirmation, and proves what actually happened.” The nostalgic element is the spoken daily ledger and stamped receipt. This is a design concept, not a sourced claim about user behavior.

The narrow demonstration should cover one merchant, a small synthetic payment ledger, a supplier invoice, and a few named counterparties. A companion-phone microphone captures the utterance. The model extracts a draft and reads back the exact fields. Independent read-only checks validate the evidence and recipient binding. One executor performs a simulated authorized write. A receipt shows instruction, confirmation, evidence, tool outcome, and current status.

Use a simulated Soundbox audio endpoint if no official integration is available. Do not imply that existing Soundbox hardware has a microphone, sufficient memory, model support, or an authorized development interface. Keep the local model on a measured companion device until the actual hardware contract is known.

The demo’s decisive moment should be a correction and a failure recovery. The merchant starts with one amount and changes it before finishing. The final proposal contains only the corrected value. Then a status timeout occurs: the assistant says the result is pending, reconciles using the same operation identifier, and does not submit a second debit. Those are proposed acceptance tests, not demonstrated capabilities of any cited vendor.

### The smallest credible architecture

| Layer | Prototype responsibility | Useful source pattern | Boundary to enforce |
|---|---|---|---|
| User-triggered audio capture | Capture short, consented utterances and provide a stop control | Sarvam local speech and ElevenLabs transcript lifecycle. [1] [10] | No ambient recording assumption |
| Perception | ASR with counterparty/product vocabulary; retain preview versus committed text | Mistral context bias and semantic turn detection. [2] | ASR output is not authorization |
| Evidence service | Return allowed transaction rows, invoice fragments, and policy versions with references | Cursor discovery; Sarvam tree and ontology. [3] [22] | Enforce access controls outside prompts |
| Planner | Produce a typed action proposal and list missing fields | Liquid compact agent training and Cohere budgets. [21] [7] | No direct money-moving capability |
| Verification | Independent read-only findings plus deterministic field validation | Cognition one-writer architecture. [4] | Review agreement is not consent |
| Execution | One state machine, explicit confirmation, idempotency, and reconciliation | Durable agent execution pattern from Anthropic. [5] | Authenticated financial service remains authoritative |
| Receipt | Show source-linked explanation and live outcome separately | Contextual grounded attribution. [8] | Never label an unknown outcome as success |

### Proposed evaluation, not invented performance targets

Report the measured distribution of capture-to-draft and confirmation-to-status latency on the actual test device and network. Separate model time from tool time. Show entity correctness for amounts, names, currency, and dates. Include a distinct false-cutoff test, because Mistral’s work makes that tradeoff explicit. [2] Use ordinary speech error metrics alongside entity and intent preservation, following Sarvam’s layered evaluation idea. [18]

Test duplicate speech segments, reconnection, recipient ambiguity, mid-utterance correction, expired evidence, injected instructions inside documents, stale quotes, tool timeouts, and retried requests. The required invariant is no write without the correct bound authorization. Another invariant is no double write on retry. These are application requirements chosen for the proposal; vendor benchmarks do not establish them.

## Gaps that change implementation choices

The supplied task context does not establish access to Paytm production APIs, a Soundbox SDK, microphone capability, device memory, or partner sandboxes. The proposed architecture therefore uses a companion device and simulated rails until official access is confirmed. Wallet, credit, investment, insurance, and international execution availability require a separate current product and eligibility review; this report does not make claims about their present legal or commercial availability.

Sarvam’s edge announcement documents measured models but does not establish unrestricted self-service download and licensing for this team. Liquid’s audio post omits the hardware behind its quoted first-audio latency. The cited LFM2.5 agent post now displays a migration notice. Check availability and terms before committing to a runtime; the architectural lessons do not depend on retaining those exact checkpoints. [1] [16] [21]

The evidence does not quantify how many competing hackathon teams will adopt these capabilities. The “highest-value” ranking is a technical selection judgment. No vendor-reported benchmark has been reproduced here, and no Paytm-level accuracy, latency, cost saving, or business uplift is claimed.

## References

All URLs below were opened through Firecrawl, Parallel, or built-in fetch during this task. Dates are post publication dates; fetched pages can contain later updates.

[1]: https://www.sarvam.ai/blogs/sarvam-edge "Sarvam AI — Announcing Sarvam Edge — 14 February 2026"
[2]: https://mistral.ai/news/voxtral-transcribe-3-tech-deep-dive/ "Mistral AI — Voxtral Transcribe 3: Under the hood. — 1 December 2026"
[3]: https://cursor.com/blog/dynamic-context-discovery "Cursor — Dynamic context discovery — 6 January 2026"
[4]: https://cognition.ai/blog/multi-agents-working "Cognition — Multi-Agents: What's Actually Working — 22 April 2026"
[5]: https://www.anthropic.com/research/multi-agent-research-system "Anthropic — How we built our multi-agent research system — 13 June 2025"
[6]: https://openai.com/index/introducing-gpt-realtime/ "OpenAI — Introducing gpt-realtime and Realtime API updates for production voice agents — 28 August 2025"
[7]: https://cohere.com/blog/command-a-reasoning "Cohere — Command A Reasoning: Enterprise-grade control for AI agents — 21 August 2025"
[8]: https://contextual.ai/blog/introducing-grounded-language-model "Contextual AI — Introducing the most grounded language model in the world — 4 March 2025"
[9]: https://elevenlabs.io/blog/introducing-scribe-v2-realtime "ElevenLabs — Introducing Scribe v2 Realtime — 11 November 2025"
[10]: https://elevenlabs.io/blog/how-scribe-v2-realtime-works "ElevenLabs — How Scribe v2 Realtime Works — 4 March 2026; updated 16 November 2026"
[11]: https://www.cerebras.ai/blog/cerebras-launches-disaggregated-inference "Cerebras — Cerebras launches disaggregated inference — 17 November 2026"
[12]: https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/ "Google DeepMind — AlphaEvolve: A Gemini-powered coding agent for designing advanced algorithms — 14 May 2025"
[13]: https://huggingface.co/blog/smolvlm2 "Hugging Face — SmolVLM2: Bringing Video Understanding to Every Device — 20 February 2025"
[14]: https://www.perplexity.ai/hub/blog/accelerating-sonar-through-speculation "Perplexity Research — Accelerating Sonar through speculation — 10 June 2025"
[15]: https://x.ai/news/grok-4-fast "xAI — Grok 4 Fast — 19 September 2025"
[16]: https://www.liquid.ai/blog/lfm2-audio-an-end-to-end-audio-foundation-model "Liquid AI — LFM2-Audio: An End-to-End Audio Foundation Model — 1 October 2025"
[17]: https://www.sarvam.ai/blogs/introducing-saaras-v4 "Sarvam AI — Introducing Saaras V4 — 25 September 2026"
[18]: https://www.sarvam.ai/blogs/evaluating-indian-language-asr "Sarvam AI — Evaluating Indian Language ASR — 2 April 2026"
[19]: https://cognition.ai/blog/dont-build-multi-agents "Cognition — Don’t Build Multi-Agents — 12 June 2025"
[20]: https://www.anthropic.com/engineering/advanced-tool-use "Anthropic — Introducing advanced tool use on the Claude Developer Platform — 24 November 2025"
[21]: https://www.liquid.ai/blog/lfm2-5-2-6b "Liquid AI — LFM2.5-2.6B: Deploy Agents Everywhere — 4 August 2026"
[22]: https://sarvam.ai/blogs/knowledge-fabric-enterprise-agents/ "Sarvam AI — How we built the knowledge fabric for enterprise agents — 26 October 2026"
