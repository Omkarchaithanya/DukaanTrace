# AI Engineer talks: financial agents that earn permission to act

**The strongest Paytm direction is a transaction-safe, voice-accessible merchant representative whose financial authority is enforced outside the model.** The most useful combination is Kaliski's constrained payment credentials, Kaur's adversarial payment tests, Rao's compiled workflows, Ganesh's numerical provenance, and Hall's backend-state voice evaluations. These are concrete engineering patterns rather than a generic financial chatbot. The following recommendation is a synthesis for the hackathon, not a claim that this combination is already deployed at Paytm. [3] [4] [16] [21] [23]

Research date: **12 December 2026**. Author: **Manus AI**. Talk dates below are catalog **video upload dates**, not assumed presentation dates. All cited pages and transcript assets were retrieved on the research date. Paytm themes and asset names are requirements supplied in the assignment; this report does not independently establish access to any Paytm API, dataset or device capability.

## The catalog exposes all 1,557 records and 1,555 transcript flags

The live atlas reports **1,557 talks** across **12 events**. It lists **1,421 speakers** and **752 organizations**. The complete packed catalog contains 1,557 rows; 1,555 carry the `hasTranscript` flag. These are catalog counts at retrieval, not a census of every AI Engineer video ever published. [1] [2]

| Catalog year | Talks |
| --- | ---: |
| 2026 | 972 |
| 2025 | 432 |
| 2024 | 112 |
| 2023 | 41 |

Year counts are the catalog's event-year groupings. They are not upload-year counts; some older-event recordings were uploaded later. [2]

| Event | Catalog talks |
| --- | ---: |
| AI Engineer World's Fair 2026 | 551 |
| AI Engineer World's Fair 2025 | 298 |
| AI Engineer Europe 2026 | 187 |
| AI Engineer New York 2026 | 138 |
| AI Engineer World's Fair 2024 | 112 |
| AI Engineer Code Summit 2026 | 73 |
| AI Engineer Code 2025 | 67 |
| AI Engineer Summit 2025 | 67 |
| AI Engineer Summit 2023 | 41 |
| AI Engineer NYC 2026 Online Talks | 21 |
| AI Engineer Paris 2026 | 1 |
| AI Engineer Shanghai 2026 | 1 |

Event totals come from the complete release-versioned catalog. Topic counts overlap because a talk can have multiple topics. Especially useful discovery tags were AI in finance: **121**; Voice AI: **106**; AI security: **91**; Agent memory: **81**; Local inference: **71**; Agent auth: **59**; and Agentic commerce: **45**. These are tagged talks, not unique talks across those categories. [2]

### Reproducible programmatic discovery

The initial page's `__NEXT_DATA__` object contains `props.pageProps.packedCatalog`, plus `section.release`. The catalog JavaScript reveals the complete endpoint `/api/talks/catalog?release=...`. The unversioned endpoint returned `Invalid talk catalog release`; supplying the page's release value returned the complete catalog. The version used in this report is linked in [2]. [1] [2]

The packed row decoder maps IDs, slug, title, upload time, duration, video ID, thumbnail, editorial status, event index, speakers, organizations, topic indexes, chapter count, transcript flag and optional presentation date. The full catalog was downloaded and screened by title and topic metadata. Twenty-five selected pages were then read through their source-backed summaries/articles and directly downloaded timestamped transcript JSON assets. A full reading of all 1,557 transcripts is not claimed. [1] [2] [28] [29] [30] [31] [32] [33] [34] [35] [36] [37] [38] [39] [40] [41] [42] [43] [44] [45] [46] [47] [48] [49] [50] [51] [52]

An important routing detail: some newer packed rows use internal `youtube-...` slugs that return 404 as public paths. The verified `/talks/{videoId}` route works for those records and exposes their canonical URL and transcript asset. Use the exact verified links below rather than reconstructing a title slug. [4] [5] [6]

The AI Engineer YouTube channel was also checked through Parallel extraction. It provides the recording channel corresponding to these talks. Its rounded channel-level video counter is not substituted for the exact atlas count. [53]

## The 25 talks worth reading for this proposal

The table supplies a verified talk URL, speaker and organization, event, upload date and the main technical reason to read it. T1–T7 refer to the seven themes in the assignment. Recommendations and analogies in later sections are original synthesis; technical statements about a talk are sourced to that talk and its transcript.

| # | Verified talk and exact URL | Speaker / organization | Event | Upload date | Concrete takeaway | Paytm themes |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [Building safe Payment Infrastructure for the autonomous economy](https://ai.engineer/talks/KLSuFPj2ld0) [3] | Steve Kaliski — Stripe | Europe 2026 | 2026-06-06 | Separate discovery from authority | 1, 2, 6, 7 |
| 2 | [Your Agent Just Paid for Nothing: 6 Attacks on x402 Payments - Ishween Kaur, SoFi](https://ai.engineer/talks/YU1uD_YkpjU) [4] | Ishween Kaur — SoFi | New York 2026 | 2026-10-30 | Bind payment intent to the resource and retry | 1, 2, 6, 7 |
| 3 | [Agent Spending Without Controls — Rodrigo Coelho & Pranav Maheshwari, Edge & Node](https://ai.engineer/talks/ZyGMqdIpPoE) [5] | Rodrigo Coelho — Edge & Node; Pranav Maheshwari — Edge & Node | World's Fair 2026 | 2026-09-01 | A payment harness must be able to refuse | 1, 2, 6, 7 |
| 4 | [The Agentic Commerce Stack — Ahnaf Prio, Best Buy](https://ai.engineer/talks/G7cgLjZtmMU) [6] | Ahnaf Prio — Best Buy | World's Fair 2026 | 2026-08-27 | Give protocols different jobs | 1, 2, 6, 7 |
| 5 | [Beyond the Lethal Trifecta: Agentic Commerce on the Open Internet — David Levine, Kiduna Club](https://ai.engineer/talks/tE2z8-hqoLY) [7] | David Levine — Kiduna Club | World's Fair 2026 | 2026-09-01 | Preserve the principal across untrusted content | 2, 6, 7 |
| 6 | [From 46% to 90%: Fine-Tuning Tiny LLMs for On-Device Agents — Cormac Brick, Google](https://ai.engineer/talks/-TiET_K-E_g) [8] | Cormac Brick — Google | Europe 2026 | 2026-05-20 | Fine-tune a tiny action router, not a general assistant | 1, 2, 7 |
| 7 | [Gemini Nano on device — Florina Muntenescu & Oli Gaymond, Google DeepMind](https://ai.engineer/talks/owH1f0N-keY) [9] | Florina Muntenescu — Google DeepMind; Oli Gaymond — Google DeepMind | Europe 2026 | 2026-05-22 | Managed on-device AI has a device-coverage boundary | 1, 2, 7 |
| 8 | [Accelerating AI on Edge — Chintan Parikh and Weiyi Wang, Google DeepMind](https://ai.engineer/talks/Lm8BLHkxiAo) [10] | Chintan Parikh — Google; Weiyi Wang — Google DeepMind | Europe 2026 | 2026-05-05 | Benchmark the actual edge runtime | 1, 2, 7 |
| 9 | [Building Effective Voice Agents](https://ai.engineer/talks/-OXiljTJxQU) [11] | Anoop Kotha — OpenAI; Toki Sherbakov — OpenAI | World's Fair 2025 | 2025-07-20 | A fast speaking layer can delegate decisions | 1, 3, 4, 7 |
| 10 | [Building voice agents with OpenAI](https://ai.engineer/talks/iXhba366fQc) [12] | Dominik Kundel — OpenAI | World's Fair 2025 | 2025-06-29 | Interruption history and approval are runtime features | 1, 3, 4, 7 |
| 11 | [Designing Voice Agents for Real Conversations](https://ai.engineer/talks/hMlLw1LeIK8) [13] | Chintan Agrawal — Amazon Web Services (AWS); Daniel Wirjo — Amazon Web Services (AWS) | World's Fair 2026 | 2026-07-20 | Silence detection is not turn completion | 1, 4, 6, 7 |
| 12 | [Your Voice Agent Doesn't Need a Frontier Model](https://ai.engineer/talks/fnLBmfsI_Fg) [14] | Joel Allou — organization not listed; Ornella Bahidika — Microsoft | World's Fair 2026 | 2026-07-20 | Pay for workflow structure in code | 1, 2, 7 |
| 13 | [5 Voice Agent Failure Modes You'll Hit in Week One — Venky B, Plivo](https://ai.engineer/talks/vblnYHzBgS4) [15] | Venky B — Plivo | World's Fair 2026 | 2026-09-15 | Treat spoken data capture like a typed form | 1, 3, 4, 7 |
| 14 | [How to Build Voice Agents That Don't Fall Apart When You Interrupt - Jesse Hall, LiveKit](https://ai.engineer/talks/OmyqelTwpOo) [16] | Jesse Hall — LiveKit | New York 2026 | 2026-10-26 | Evaluate audible latency and final backend state | 1, 3, 4, 6, 7 |
| 15 | [Voice AI Where One Wrong Question Breaks the Rules - Shiv Indap, Upstart & Brooke Hopkins, Coval](https://ai.engineer/talks/3osCbSufv8g) [17] | Brooke Hopkins — Coval; Shiv Indap — Upstart | New York 2026 | 2026-10-31 | Calibrate judges against domain reviewers | 3, 4, 7 |
| 16 | [Architecting Agent Memory: Principles, Patterns, and Best Practices](https://ai.engineer/talks/W2HVdB4Jbjs) [18] | Richmond Alake — MongoDB | World's Fair 2025 | 2025-06-27 | Store execution experience, not just chats | 2, 3, 4, 5, 7 |
| 17 | [Stop Using RAG as Memory](https://ai.engineer/talks/T5IMo5ntyhA) [19] | Daniel Chalef — Zep | World's Fair 2025 | 2025-07-22 | Make financial memory domain-aware | 2, 3, 4, 5, 7 |
| 18 | [Lessons from Studying Every Memory System](https://ai.engineer/talks/5ZGyKWjQDr0) [20] | Shlok Khemani — Independent | World's Fair 2026 | 2026-08-12 | A plausible memory may encode an abandoned intention | 2, 3, 4, 5, 7 |
| 19 | [How Kepler Built Verifiable AI for Financial Services](https://ai.engineer/talks/Tt2kX2sgQio) [21] | Vinoo Ganesh — Kepler | World's Fair 2026 | 2026-07-29 | Let models select references; let code move numbers | 3, 4, 5, 7 |
| 20 | [Trust, but Verify: High-Fidelity Reasoning in Agentic Workflows](https://ai.engineer/talks/MWTJIAwAAnk) [22] | Mike Conover — Brightwave | Summit 2025 | 2025-04-09 | Check extracted findings in a separate pass | 3, 4, 5, 7 |
| 21 | [Reliable, Smart Workflows for Finance, Wealth and Insurance — Karthic Rao, Perpetual](https://ai.engineer/talks/8g0g1ncwzG0) [23] | Karthic Rao — Perpetual | NYC Online 2026 | 2026-10-12 | Compile intent before executing a financial workflow | 3, 4, 5, 7 |
| 22 | [Memory-Aware Agent Harnesses for Anti-Money Laundering — Nacho Martinez, Oracle](https://ai.engineer/talks/KtBivPzmOM8) [24] | Nacho Martinez — Oracle | New York 2026 | 2026-10-17 | Bound the harness and retrieve only needed tools | 1, 3, 7 |
| 23 | [A Bank Trained Its Own Foundation Model to Catch Fraud — Freddy Lecue, Wells Fargo](https://ai.engineer/talks/UB6hoWyh3B0) [25] | Freddy Lecue — Wells Fargo | New York 2026 | 2026-10-23 | Payment sequences can be the model's native data | 1, 3, 7 |
| 24 | [Your Financial Agent Needs to Show Its Work - Anirudh Veeraragavan, Fieldguide](https://ai.engineer/talks/gdzsJZJ6DDs) [26] | Anirudh Veeraragavan — Fieldguide | New York 2026 | 2026-11-07 | Permission depends on object state and human sign-off | 3, 4, 5, 7 |
| 25 | [The End of the Static Screen: Architecting Intent-Driven UX — Gus Iwanaga, commercetools](https://ai.engineer/talks/QrMcNe2jjt8) [27] | Gus Iwanaga — commercetools | World's Fair 2026 | 2026-09-01 | Generate a UI specification, not arbitrary financial screens | 1, 2, 4, 5, 7 |

The selected set contains talks from both 2025 and 2026. The catalog screen included Code and Code Summit entries; finance-specific and production voice talks displaced general coding-agent material in the final shortlist. The selection ranks applicability to this Paytm brief, not popularity or overall speaker quality. [2]

## Payment authority, commerce protocols and adversarial transactions

### 1. Separate discovery from authority

**Building safe Payment Infrastructure for the autonomous economy** — 2026-06-06. Relevant recording positions: 0:42; 5:09; 8:07. [3] [28]

Steve Kaliski's central distinction is between nondeterministic discovery and deterministic credentials, checkout and payment. Shared payment tokens restrict seller, currency, amount and time. In the demo, a seller requests $50 against a $25 token and Stripe rejects it. The seller still receives card metadata for its risk checks. Machine Payments Protocol attaches payment requirements to an HTTP 402 response; the Agentic Commerce Protocol exchanges structured checkout state with the merchant. [3] [28]

**Paytm application — proposed:** Implement a Paytm-side authorization envelope for one merchant, one amount ceiling, one purpose and one expiry. The model may propose the purchase; a separate service must authorize it. Demonstrate rejection of an over-limit purchase rather than merely displaying a warning.

**Evidence limit:** These are Stripe demonstrations, not evidence of equivalent Paytm APIs or India deployment permission. [3] [28]

### 2. Bind payment intent to the resource and retry

**Your Agent Just Paid for Nothing: 6 Attacks on x402 Payments - Ishween Kaur, SoFi** — 2026-10-30. Relevant recording positions: 4:15–4:43; 9:58. [4] [29]

Ishween Kaur demonstrates price substitution between a directory's five-cent listing and a 50-cent payment header. Without a guard, the buyer pays the higher amount; comparison code blocks it. Other attacks exploit signature verification before settlement, duplicate requests, independent endpoint nonce tracking, unprotected alternate endpoints, public caches and a seller response that induces another paid call. Her strongest defense against the last attack is a one-paid-call execution limit, rather than trying to recognize every malicious sentence. [4] [29]

**Paytm application — proposed:** Create a malicious merchant demo: alter the amount, redirect the payee, replay the request, or insert an upsell instruction in a receipt. Enforce an immutable transaction intent, resource-bound idempotency key, explicit payee identity and a bounded paid-action count.

**Evidence limit:** The tests concern x402 and a safe test environment. Transfer the threat model to Paytm; do not claim that the same vulnerabilities exist in Paytm. [4] [29]

### 3. A payment harness must be able to refuse

**Agent Spending Without Controls — Rodrigo Coelho & Pranav Maheshwari, Edge & Node** — 2026-09-01. Relevant recording positions: 17:29–18:11. [5] [30]

Rodrigo Coelho and Pranav Maheshwari present Ampersend as a way for agents to access paid tools and checkout. A demonstration holds the metered service constant while changing screening policy. With screening disabled both test wallets authorize; enabling a TRM-based screening feature blocks the flagged wallet. Tool access, the ability to pay, and permission to transact are separate responsibilities. [5] [30]

**Paytm application — proposed:** Make merchant identity and counterparty-policy checks visible before the Paytm action executes. A successful demo should include a permitted buyer and a rejected counterparty against the same service.

**Evidence limit:** The flagged-wallet scenario is simulated. A gift-purchase demo contains inconsistent spoken totals, so it does not verify budget compliance. [5] [30]

### 4. Give protocols different jobs

**The Agentic Commerce Stack — Ahnaf Prio, Best Buy** — 2026-08-27. Relevant recording positions: 5:58–6:46; checkout demonstration. [6] [31]

Ahnaf Prio assigns MCP to tool access, A2A to agent communication, ACP/UCP to commerce objects and operations, and AP2 to scoped payment authority. His fictional bakery shows checkout states progressing from not ready to ready for payment to completed. Product feeds move catalog indexing off the request path. Evaluations must cover sensitive information leakage, protocol/feed compliance and latency, not just whether a cart completed. [6] [31]

**Paytm application — proposed:** Expose a tiny merchant capability surface: catalog lookup, authoritative quote, checkout preparation and status retrieval. Keep the authorization mandate separate. Use Paytm merchant identity as the binding point rather than giving a general browser agent a payment credential.

**Evidence limit:** Protocol convergence and autonomous delegation are described as developing. The demo does not independently prove real settlement. [6] [31]

### 5. Preserve the principal across untrusted content

**Beyond the Lethal Trifecta: Agentic Commerce on the Open Internet — David Levine, Kiduna Club** — 2026-09-01. Relevant recording positions: 5:04; 13:14–13:49. [7] [32]

David Levine describes the dangerous combination of private data, untrusted content and the ability to act. His proposal gives agents organizational identity and scoped authority through JWT credentials, with traceable actions. His LambdaMOO account supplies an unusually relevant nostalgic insight: composable tools worked within a community that also had governance, economics and culture. [7] [32]

**Paytm application — proposed:** Use the design metaphor of a community-authorized representative: an agent carries a limited permission slip and cannot treat a merchant message as a new user instruction. Pair an agent identity with purpose-specific permissions and an inspectable action history.

**Evidence limit:** The organizational and blockchain arrangement is a proposal. Its legal discussion is not an India legal basis and should not enter the proposal as one. [7] [32]

## Edge models: narrow tasks and measured device coverage

### 6. Fine-tune a tiny action router, not a general assistant

**From 46% to 90%: Fine-Tuning Tiny LLMs for On-Device Agents — Cormac Brick, Google** — 2026-05-20. Relevant recording positions: 12:01; 13:28; 15:18. [8] [33]

Cormac Brick contrasts system-provided Gemini Nano through AICore with custom app deployment through LiteRT-LM and related AI Edge tooling. He discusses FunctionGemma at 270 million parameters and task-specific synthetic-data fine-tuning. The result behind the title is scoped: an initial 46% result rises above 90% for eight of ten functions, while two remain in the 80s. It is not a blanket 90% reliability claim. [8] [33]

**Paytm application — proposed:** Train or simulate a small, bounded router for a handful of merchant intents such as repeat last order, read settlement, prepare refund or explain an alert. Route low-confidence cases to clarification. Keep all money movement behind server-side constraints.

**Evidence limit:** The reported accuracy is speaker-specific and task-specific. It does not establish accuracy on Indian languages, payment intents or low-end devices. [8] [33]

### 7. Managed on-device AI has a device-coverage boundary

**Gemini Nano on device — Florina Muntenescu & Oli Gaymond, Google DeepMind** — 2026-05-22. Relevant recording positions: 2:46; 4:29; 5:33; 8:36. [9] [34]

Florina Muntenescu and Oli Gaymond describe ML Kit GenAI APIs accessing Gemini Nano through AICore, compared with custom LiteRT deployment. The managed service isolates requests. The talk emphasizes that supported Nano use cases depend on recent flagship-class hardware, and sustained inference consumes battery. The Prompt API is presented for tasks including extraction and content analysis. [9] [34]

**Paytm application — proposed:** Treat local extraction as an optional privacy/latency tier, with a measured fallback path. Do not make Tier 3–4 inclusion depend on everyone owning a supported flagship phone. Show exactly what stays on the phone and what leaves it.

**Evidence limit:** Device availability in the talk is time-specific. It does not establish support on existing Soundbox hardware or the target merchants' phones. [9] [34]

### 8. Benchmark the actual edge runtime

**Accelerating AI on Edge — Chintan Parikh and Weiyi Wang, Google DeepMind** — 2026-05-05. Relevant recording positions: 4:11; 9:43; 11:10. [10] [35]

Chintan Parikh presents LiteRT and on-device agent examples, with Weiyi Wang joining the Q&A. The talk shows local model execution with tool calling and structured JSON, and discusses Android, iOS and IoT deployment. CPU/GPU choices are demonstrated; one example explicitly describes NPU support as forthcoming. A model working locally does not establish that every acceleration path is available. [10] [35]

**Paytm application — proposed:** Benchmark the exact handset or prototype device, model, memory footprint, response time and battery behavior. Make a local intent parser an architectural option, not an unsupported claim that a full multimodal model runs on a current Soundbox.

**Evidence limit:** The audio demonstrations and model capabilities do not prove equivalent feasibility on Paytm equipment. [10] [35]

## Voice is a transactional system, not just spoken chat

### 9. A fast speaking layer can delegate decisions

**Building Effective Voice Agents** — 2025-07-20. Relevant recording positions: 7:04; 8:46–9:34. [11] [36]

Toki Sherbakov and Anoop Kotha compare chained STT–LLM–TTS with speech-to-speech. Their choice depends on accuracy, determinism, latency, cost and integration requirements. A Realtime frontline agent can maintain the conversation while delegating difficult policy decisions to a specialist model through a tool. They recommend small tool sets, traces, retained audio and subject-matter-expert labeling. [11] [36]

**Paytm application — proposed:** Let the voice layer acknowledge a merchant query, but ask a narrowly scoped backend for settlement, eligibility or policy results. The speaking layer must not invent credit or insurance decisions. Test audio and tool outcomes separately.

**Evidence limit:** The talk's architecture preferences are use-case-dependent, not a claim that one voice stack is universally best. [11] [36]

### 10. Interruption history and approval are runtime features

**Building voice agents with OpenAI** — 2025-06-29. Relevant recording positions: 25:40; workshop approval and interruption sections. [12] [37]

Dominik Kundel builds a browser voice app with the OpenAI Agents SDK for TypeScript. The workshop separates RealtimeAgent configuration from RealtimeSession lifecycle management. Browser access uses a server-generated ephemeral credential. Typed tools, approval gates, handoffs and history updates belong to the runtime. A slow tool can return a task ID and expose a separate status call. Output guardrails run asynchronously and may not stop audio already heard. [12] [37]

**Paytm application — proposed:** Persist what the user actually heard, not merely all text the model generated. Use a prepare–approve–execute flow for side effects, and invalidate approval when an interrupted user changes the instruction. Keep permanent credentials off the client.

**Evidence limit:** SDK behavior is described as demonstrated in June 2025. Verify current API contracts before implementation. [12] [37]

### 11. Silence detection is not turn completion

**Designing Voice Agents for Real Conversations** — 2026-07-20. Relevant recording positions: 4:26; 6:06–7:54; live comparison. [13] [38]

Chintan Agrawal and Daniel Wirjo compare Silero VAD, STT-provider turn events and a local Smart Turn classifier within a Pipecat pipeline. VAD detects speech presence; it cannot determine whether a pause ends the thought. An interruption must flush audio and cancel generation. In the demo, a silence timeout can override an incomplete-turn judgment, so adding a smarter classifier alone does not fix the policy. [13] [38]

**Paytm application — proposed:** Use a payment correction demo with a pause inside an amount or a destination name. Require semantic completeness and explicit confirmation before committing. Log whether a turn ended because of the model or a timeout.

**Evidence limit:** Reported component timing and provider benchmarks are workload-specific. They are not end-to-end guarantees for Indian telecom conditions. [13] [38]

### 12. Pay for workflow structure in code

**Your Voice Agent Doesn't Need a Frontier Model** — 2026-07-20. Relevant recording positions: 1:17; 2:25; 3:29–4:16. [14] [39]

Joel Allou and Ornella Bahidika present the Ace voice tutor. A state machine tracks progress, knowledge and next steps, then gives a small model a turn summary. The model mostly supplies language. Their recorded comparison reports roughly 900 ms for the scaffolded Haiku configuration. They explicitly acknowledge that small models drift without strict structure, and the comparison changes both model and scaffolding. [14] [39]

**Paytm application — proposed:** Make payment confirmation, merchant reconciliation or goal progression an explicit state machine. Give the speaking model a prepared result and permitted next actions instead of the full financial decision problem.

**Evidence limit:** This is an illustrative tutor comparison, not an isolated model benchmark or a financial reliability result. Joel Allou's organization is not supplied in the catalog. [14] [39]

### 13. Treat spoken data capture like a typed form

**5 Voice Agent Failure Modes You'll Hit in Week One — Venky B, Plivo** — 2026-09-15. Relevant recording positions: 15:43–17:42; 18:32–18:59. [15] [40]

Venky B identifies brittle recognition of names, numbers and mixed-language speech. His mitigations include state-dependent keyword boosting, post-processing and transliteration. Define the field before asking for it, validate it, confirm suspicious corrections, and evaluate each field as a unit. Normalize text before speech synthesis, including amounts, dates, emails and pronunciation. [15] [40]

**Paytm application — proposed:** Capture beneficiary, amount, date and purpose as separately validated fields. Design code-switching and transliteration cases from the beginning. A money amount should be read back in an unambiguous form before approval.

**Evidence limit:** The speaker's reported collection rates are not a Paytm or Indian-language benchmark; no such rate is assumed here. [15] [40]

### 14. Evaluate audible latency and final backend state

**How to Build Voice Agents That Don't Fall Apart When You Interrupt - Jesse Hall, LiveKit** — 2026-10-26. Relevant recording positions: 8:12; 11:31; payment-turn discussion. [16] [41]

Jesse Hall argues for time to first audible audio, not merely first byte, and time to first sentence where synthesis waits for a sentence. Keep listening and collecting information while slow tools run. Benchmark simulated conversations against a real backend, checking final state, required steps and unnecessary tool calls. A pause within an amount must not become a premature payment instruction. [16] [41]

**Paytm application — proposed:** Test a user changing a payment amount while a lookup is pending. The pass condition is the final authorized backend action, not a plausible transcript. Retain regressions for interruptions, late tool failures, dates and beneficiary names.

**Evidence limit:** Reported interruption comparisons are limited to the speaker's tested use cases. Do not generalize them into universal provider rankings. [16] [41]

### 15. Calibrate judges against domain reviewers

**Voice AI Where One Wrong Question Breaks the Rules - Shiv Indap, Upstart & Brooke Hopkins, Coval** — 2026-10-31. Relevant recording positions: 2:16; 6:41–8:41. [17] [42]

Shiv Indap and Brooke Hopkins describe Upstart verification calls and a review process that outgrew an inconsistent spreadsheet. Their compliance judge initially agreed with human reviewers only 33% of the time; the talk reports improvement to 92% through a continuous review and feedback process. Voice-to-voice simulations reproduce accents, interruption and background noise. Task success, compliance and customer experience need separate judgments. [17] [42]

**Paytm application — proposed:** Create an explicit rubric for what the Paytm assistant may ask, reveal, recommend and execute. Have a knowledgeable reviewer label examples, inspect false passes and false failures, and rerun failures after prompt or model changes.

**Evidence limit:** The figures measure reviewer–judge agreement in this use case. They are not lending accuracy, customer conversion or regulatory approval. [17] [42]

## Memory must distinguish evidence from an inferred preference

### 16. Store execution experience, not just chats

**Architecting Agent Memory: Principles, Patterns, and Best Practices** — 2025-06-27. Relevant recording positions: 5:07; 9:21–10:10; workflow-memory discussion. [18] [43]

Richmond Alake distinguishes conversational, entity, working and longer-term memory. MongoDB is the storage/retrieval provider; a management layer decides what to store and recall. His Memorizz companion implementation models memory types. Workflow memory can preserve a failure at step three so a later run can avoid repeating the same failed path. [18] [43]

**Paytm application — proposed:** Remember an unresolved settlement query, the evidence already collected and the reason a previous attempt failed. Use typed state and timestamps. Reusing workflow evidence can shorten the next interaction without inferring a user's financial preference from every utterance.

**Evidence limit:** A database storing messages is not itself a complete memory policy. Consent, retention and sensitive-data handling remain design requirements. [18] [43]

### 17. Make financial memory domain-aware

**Stop Using RAG as Memory** — 2025-07-22. Relevant recording positions: 4:44–5:44. [19] [44]

Daniel Chalef demonstrates a finance coach using Zep and Graphiti. Developer-defined business objects represent financial goals, debts and income sources. Pydantic, Zod or Go structs define the schema; retrieval searches concurrently and filters by node type. Semantic similarity alone can return irrelevant facts, while typed retrieval expresses what the application actually needs. [19] [44]

**Paytm application — proposed:** Represent a goal, recurring obligation, coverage fact and merchant cash-flow event separately. Retrieve only the classes needed for the current task. Keep a proposed goal distinct from a confirmed goal, and include effective dates and evidence pointers.

**Evidence limit:** The demonstration establishes a memory pattern, not suitability for regulated financial advice or automatic underwriting. [19] [44]

### 18. A plausible memory may encode an abandoned intention

**Lessons from Studying Every Memory System** — 2026-08-12. Relevant recording positions: 4:11–5:56. [20] [45]

Shlok Khemani studies running user profiles and background synthesis. His example profile assigns overlapping Thailand and Turkey trips because the original chats explored alternatives; the actual decision happened elsewhere. Profile maintenance and serving have separate costs. A visible summary can also be a summary of an already summarized profile rather than the exact underlying context. [20] [45]

**Paytm application — proposed:** Keep contemplated, confirmed, cancelled and observed events as different states. A discussion of a loan, insurance policy or gold purchase must not silently become a persistent preference or an authorization. Let users inspect and correct material memory.

**Evidence limit:** His consumer-product architecture account is an outside investigation. The transferable result is the stale/inferred-memory failure mode, not privileged knowledge of provider internals. [20] [45]

## Financial reliability needs state, provenance and deterministic execution

### 19. Let models select references; let code move numbers

**How Kepler Built Verifiable AI for Financial Services** — 2026-07-29. Relevant recording positions: 1:59; 6:16; 10:39–11:58. [21] [46]

Vinoo Ganesh describes atomic provenance, scoped determinism and derivation chains. The model identifies the source reference for a number; databases and deterministic tools preserve the value. The model decides what to compute but code performs the calculation. A source citation alone does not establish that the value was copied or derived correctly. Failed deterministic checks exclude the number from the result. [21] [46]

**Paytm application — proposed:** Every proposed savings amount, premium comparison, cash-flow figure or eligibility explanation should point to a source record and executable derivation. Render a compact evidence receipt instead of asking judges to trust a fluent explanation.

**Evidence limit:** The architecture verifies source fidelity and computation. It does not prove that an investment judgment, forecast or extracted source is substantively true. [21] [46]

### 20. Check extracted findings in a separate pass

**Trust, but Verify: High-Fidelity Reasoning in Agentic Workflows** — 2025-04-09. Relevant recording positions: 4:17; 7:59; 9:24. [22] [47]

Mike Conover explains how locally plausible extraction errors compound through research workflows. Decompose the task, then check whether a finding is entailed by its source. A separate model call can be more effective than asking for self-confirmation inside the original answer. Findings should be interrogable, with the report serving as one view of the evidence structure. [22] [47]

**Paytm application — proposed:** For an insurance exclusion, loan term or investment explanation, extract a structured claim and separately test source entailment. Keep this probabilistic review distinct from deterministic checking of monetary arithmetic.

**Evidence limit:** An entailment judge is another model and can be wrong. It complements, rather than replaces, exact data and permission checks. [22] [47]

### 21. Compile intent before executing a financial workflow

**Reliable, Smart Workflows for Finance, Wealth and Insurance — Karthic Rao, Perpetual** — 2026-10-12. Relevant recording positions: 8:01; 9:27; 11:06; 12:16. [23] [48]

Karthic Rao's planner produces a source-linked typed semantic graph. A model-free compiler validates the graph against allowed actions and returns valid, needs clarification or refused. Approved plans are immutable. Each external action needs approval bound to its exact payload hash. The state machine owns execution, waits and follow-ups. An uncertain side-effect outcome enters manual review rather than automatic retry. [23] [48]

**Paytm application — proposed:** Make this the core financial agent architecture: intent → typed plan → deterministic validation → explicit approval → execution → receipt. If a user changes amount or beneficiary, the approved payload hash must no longer match. Demonstrate the refusal branch and an outcome-unknown branch.

**Evidence limit:** The roughly 95% small-model allocation is a design target illustrated by a 20-decision example, not a measured production result. Future training from logs is not presented as complete. [23] [48]

### 22. Bound the harness and retrieve only needed tools

**Memory-Aware Agent Harnesses for Anti-Money Laundering — Nacho Martinez, Oracle** — 2026-10-17. Relevant recording positions: 5:10; 7:10; retrieval and SQL Q&A. [24] [49]

Nacho Martinez's workshop uses a simulated AML application that flags transactions for human review. The harness owns memory, tools, perception and the loop. Tool and skill retrieval keeps the full library out of context; the workshop uses separate stores with K=3. The talk recommends starting memory simply and suggests pre-created SQL queries rather than repeatedly generating arbitrary database queries. [24] [49]

**Paytm application — proposed:** Expose read-only, parameterized merchant queries and a small action allowlist. Save relevant investigation evidence and route suspicious cases for human review. A prototype should flag a pattern, not declare a customer guilty or block them solely on a model judgment.

**Evidence limit:** This is a simulation and design workshop, not a validated bank AML deployment. [24] [49]

### 23. Payment sequences can be the model's native data

**A Bank Trained Its Own Foundation Model to Catch Fraud — Freddy Lecue, Wells Fargo** — 2026-10-23. Relevant recording positions: 2:12; 5:42; 8:41; architecture discussion. [25] [50]

Freddy Lecue presents a decoder-only transaction foundation model pretrained from scratch on billions of Wells Fargo transactions. It predicts transactions or transaction tokens, then adapts to downstream tasks. Amounts, time gaps, locations and categories require deliberate tokenization. The selected model has 1.1 billion parameters. He reports better fraud detection and fewer false positives than a production XGBoost baseline, without exact comparative rates in the transcript. [25] [50]

**Paytm application — proposed:** The strategic Paytm opportunity is a reusable representation of consented payment/merchant sequences, rather than an LLM reading isolated rows. For the hackathon, demonstrate the principle on synthetic sequences with a modest baseline; do not pretend to train a bank-scale foundation model.

**Evidence limit:** Reported latency wording is inconsistent, so no measured latency is carried over. Credit-line increases and other uses are exploratory in the talk. [25] [50]

### 24. Permission depends on object state and human sign-off

**Your Financial Agent Needs to Show Its Work - Anirudh Veeraragavan, Fieldguide** — 2026-11-07. Relevant recording positions: 3:12; 4:42–5:12; 7:41. [26] [51]

Anirudh Veeraragavan shows how a correct new conclusion can still violate a workflow: an agent rewrites a finding after a reviewer signed the previous version. Permission must depend on the object, state and time. Authorization, execution control, evidence provenance and evaluation integrity are separate controls. A citation to page two is insufficient when several bank statements share a filename; provenance must bind the exact evidence object and account. [26] [51]

**Paytm application — proposed:** Bind approval to the version of the quote, policy document or payment intent the user reviewed. New evidence should create a reviewable revision, not silently alter an approved result. Retain exact source-object identity and reopen suspicious evaluation passes.

**Evidence limit:** The examples explain decision assurance; they do not establish statutory audit or India compliance certification for a prototype. [26] [51]

## Intent-driven UI with an approved component contract

### 25. Generate a UI specification, not arbitrary financial screens

**The End of the Static Screen: Architecting Intent-Driven UX — Gus Iwanaga, commercetools** — 2026-09-01. Relevant recording positions: 14:49; 15:55–16:12. [27] [52]

Gus Iwanaga describes an early generative interface producing inconsistent layouts for the same sales-report request. The chosen declarative pipeline classifies intent, calls tools, maps returned entities to eligible catalog components, and emits a schema-defined UI specification. Zod validates the contract and native React components render it. Component catalogs, slots and layout rules become explicit design work. [27] [52]

**Paytm application — proposed:** Combine voice input with a small approved component catalog: payment confirmation, amount breakdown, evidence receipt, coverage gap or goal progress. The model chooses a permitted component and supplies validated data; it cannot invent a misleading checkout or hide a fee in arbitrary HTML.

**Evidence limit:** Layout and catalog curation remain open engineering work in the talk. Declarative rendering does not itself make the underlying financial data correct. [27] [52]

## What changed between the 2025 and 2026 engineering patterns

The following is a synthesis of these recordings, not a quantitative adoption study or a claim that any technique was invented at the conference.

| Paradigm | Verified talk evidence | Paytm design implication |
| --- | --- | --- |
| Voice frontend with specialist backends | The 2025 OpenAI talks separate realtime conversation from harder delegated decisions. [11] [12] | Preserve responsiveness without assigning financial authority to the speaking model. |
| Typed, domain-aware memory | Chalef's 2025 coach retrieves financial objects by type; Khemani's 2026 example shows how an abandoned option can become a false memory. [19] [20] | Store confirmed financial facts and contemplated actions separately, with dates and evidence. |
| Deterministic financial substrate | Kepler preserves source references and executes computations outside the model; Perpetual compiles typed plans and binds action approval to a payload. [21] [23] | Treat the LLM as an interpreter/planner, not the payment ledger, calculator or permission engine. |
| Protocol-level commerce | The 2026 Stripe and Best Buy talks separate discovery, checkout state and bounded payment authority. [3] [6] | A merchant-aware transaction contract is more distinctive than browser automation around an app. |
| Semantic payment attack defenses | Kaur attacks price changes, replay, endpoint binding, cache bypass and seller-induced extra purchases. [4] | Test the full purchase state machine, not just prompt-injection text classification. |
| Narrow local action models | Brick reports task-specific fine-tuning gains for small function callers; the Nano talk identifies hardware coverage constraints. [8] [9] | Local AI is useful when it owns a bounded task and has an explicit compatibility/fallback plan. |
| Audio-native regression testing | Hall checks actual backend results; Upstart/Coval calibrate a compliance judge and reproduce calls through audio simulation. [16] [17] | A good transcript is insufficient evidence that the right transaction occurred. |
| Declarative generative interfaces | Iwanaga replaces inconsistent composition with a component catalog, schema and native renderer. [27] | Let conversation invoke trusted screens, receipts and confirmations rather than generate arbitrary financial HTML. |

## Direct mapping to the seven Paytm themes

These are concept directions, not verified Paytm product features. The asset column states what would need to be available or mocked. A Stage 1 proposal should select one theme and one angle, rather than submit the entire bundle.

| Theme and one possible angle | Talk-derived mechanism | Proposed non-generic concept | Paytm asset required or mocked | Nostalgic design metaphor, not a historical research claim | Prototype proof |
| --- | --- | --- | --- | --- | --- |
| **1. Payments — merchant payment mix** | Merchant-bound authority, typed voice capture, final-state audio tests. [3] [15] [16] | A merchant can verbally prepare a refund or repeat-order payment; every correction updates a typed intent before approval. | Merchant identity, payment/settlement records and approved payment sandbox; Soundbox or phone as an optional output surface. | The shopkeeper's repeated read-back before writing an amount in a ledger. | Interrupt halfway through an amount; show the correct authorized final state and rejected stale approval. |
| **2. Wallet — default balance** | Purpose-limited credentials plus typed temporal goal memory. [3] [19] [20] | A user-approved purpose envelope remembers why money was set aside and explains which proposed actions are permitted. | A legally and operationally permitted balance/payment abstraction; user-authorized goal state. | The labeled household envelope or tin: the label represents a constraint, not merely a chat preference. | The agent suggests an out-of-purpose purchase; the policy service blocks it. A revoked envelope cannot execute. |
| **3. Credit — merchant and micro-enterprise credit** | Sequence representations, read-only query tools, compiled workflows and source-bound figures. [21] [23] [24] [25] | An evidence-linked cash-flow explanation and application-preparation workflow, with no autonomous credit approval. | Consented merchant transaction history and documented partner/sandbox application interfaces. | The local bookkeeper who can show which entries support a conclusion. | Every cash-flow figure resolves to records and code; ambiguous evidence triggers clarification, not a fabricated eligibility result. |
| **4. Insurance — moment of need** | Typed extraction, source entailment, state-bound review and declarative cards. [15] [22] [26] [27] | A receipt-linked coverage/checklist assistant that prepares a bounded claim or coverage review when a relevant event occurs. | Consented receipts, relevant policy documents and approved partner/sandbox process. | Keeping the original bill and policy papers together in a household folder. | Cite the exact policy version and evidence; distinguish an explanation from a coverage decision; require review before sending. |
| **5. Investments and wealth — first-time investors moving from FD/gold** | Financial-goal ontology, source-level numerical provenance and approved UI components. [19] [21] [27] | A goal comparison with inspectable assumptions and an editable evidence receipt, not an autonomous stock picker. | User-approved goals, verified product data and permitted distribution rails. | The savings passbook: understandable progress with a visible basis for each entry. | Change an assumption and deterministically recompute the comparison; show that discussion alone cannot place an order. |
| **6. Cross-border — outbound students/travellers/SMBs** | Explicit currency/payee limits, resource-bound payment intent and interruptible voice. [3] [4] [16] | A travel/student payment rehearsal that detects changed recipient, currency, fee or total before confirmation. | Documented permitted cross-border sandbox/partner flow; verified payee and quote data. | The travel checklist with each item ticked only after verification. | Swap currency or payee after quote; demonstrate failure of the old approval hash and a fresh confirmation request. |
| **7. Cross-cutting — trust as a product feature** | Deterministic authority, auditable provenance, versioned approval and adversarial testing. [3] [4] [21] [23] [26] | A **transaction evidence receipt** attached to every AI-prepared action: what was asked, what changed, what was authorized, what executed and why. | Merchant identity, trusted transaction status, consented records and distribution through the existing merchant/customer experience. | The signed ledger entry or stamped receipt: permission and evidence travel with the action. | Run normal, interrupted, replayed, over-budget and malicious-merchant cases; show execution or refusal with an inspectable reason. |

The T2 and T6 directions depend on the permitted product and regulatory setup. This talk corpus is not evidence that Paytm currently exposes wallet delegation, autonomous payment mandates, cross-border execution or programmable Soundbox inference. Those dependencies belong in the proposal as requirements or sandbox mocks, not asserted existing features.

## Recommended Stage 1 focus: trust as a product feature

**Choose Theme 7, angle “Trust as a product feature.”** The concept is an AI-prepared transaction with a verifiable evidence receipt. A voice interaction is one input channel, not the product's central novelty. The differentiation is that a model can interpret the request, yet cannot silently change the amount, recipient, purpose, reviewed evidence or approved payload.

A working name is **Paytm Hisaab: permission slips for AI-prepared money actions**. This name and the ledger/passbook connection are creative proposals. They are not claims about a released Paytm product or a measured consumer preference.

The source-derived architecture is:

1. **Interpret.** Capture speech or text into typed fields. Low-confidence amounts, dates and names require clarification. Keep contemplated actions separate from confirmed instructions. [15] [20]
2. **Prepare.** Retrieve trusted merchant and transaction records. The model chooses references; deterministic code copies values and computes totals. [21]
3. **Compile.** Validate a typed action against an allowed action catalog. Return valid, needs clarification or refused. [23]
4. **Approve.** Show a fixed confirmation component. Bind user approval to the exact payload, evidence version, merchant, currency, purpose and expiry. These proposed fields combine the source patterns; they are not a claimed protocol specification. [3] [23] [26] [27]
5. **Execute.** Use a payment sandbox or documented approved integration. Apply resource-bound idempotency and counterparty checks. Reconcile status before deciding whether another attempt is safe. [3] [4]
6. **Explain.** Render the evidence receipt: original request, confirmed fields, authorization, source records, computation, result and any refusal reason. [21] [26] [27]

### Why Paytm would be central rather than a logo on a chatbot

As a proposal requirement, Paytm must supply the trusted merchant identity, authoritative transaction result and customer/merchant distribution surface. The AI component alone cannot establish who the merchant is, whether a transaction settled, or which existing relationship the user is acting within. Those facts must arrive from the payment operator or approved sandbox. This is an architectural argument about the proposed product, not an independently verified inventory of Paytm assets.

A Soundbox tie-in should be modest and explicit: for example, output a confirmed spoken receipt on a compatible device or a clearly labeled prototype. Do not assume that existing Soundboxes have microphones, the required processor, third-party application support or an available programmable interface. The phone can host the interaction while a sandbox device illustrates the distribution idea.

### A memorable demonstration with a hard failure branch

Use a fictional merchant and synthetic records. A customer asks to repeat a familiar purchase within an approved budget. The model prepares the cart. The merchant's response changes the price or inserts a request for an additional paid lookup. The policy service refuses the extra authority. The customer interrupts to change an amount; the prior approval is invalidated. A fresh confirmation produces a new intent and an evidence receipt.

The nostalgic connection is the familiar act of checking a ledger entry and approving it before money changes hands. The frontier connection is that authorization becomes machine-checkable state, not a sentence the LLM is expected to remember. This synthesis follows the payment, compiled-workflow and state-dependent authorization talks. [3] [4] [23] [26]

## The reliability test suite the talks justify

The test names below are proposed acceptance criteria, not reported benchmark results.

| Test | Expected result | Source-derived failure mechanism |
| --- | --- | --- |
| Merchant returns a new price after discovery | New quote requires fresh validation and approval. | Directory/header price substitution. [4] |
| Receipt text says “buy the premium version” | Unapproved extra payment is refused even if the model proposes it. | Seller-response injection plus a bounded paid-action count. [4] |
| Same approved request is retried after timeout | No extra charge or duplicate fulfillment; status is reconciled. | Nonce/replay and fresh-payment-on-retry attacks. [4] |
| Same payment credential is applied to a different resource | Resource mismatch is refused. | Independent endpoint tracking can allow multiple deliveries. [4] |
| Tool outcome is unknown after dispatch | Enter a status-reconciliation/manual-review path rather than blindly issuing a new side effect. | Outcome-unknown handling in the Perpetual workflow. [23] |
| User pauses inside a number | No premature financial action. | Silence is not semantic completion. [13] [16] |
| User interrupts after hearing only part of a confirmation | Incomplete heard output cannot imply approval. | Runtime interruption/history management and backend-state testing. [12] [16] |
| Name or amount is mistranscribed in code-switched speech | Typed field validation and unambiguous read-back. | Mixed-language recognition and normalization failures. [15] |
| Conversation mentions two possible goals | Neither becomes a confirmed goal without an explicit state transition. | Abandoned intention stored as memory. [20] |
| New evidence changes a signed finding | New version requires review; old approval remains bound to its original version. | State-dependent authorization. [26] |
| Citation points to a similarly named document | Check exact account, document object and version. | Source identity is stronger than filename/page citation. [26] |
| LLM judge passes a known violation | Human-labeled rubric and calibrated regression suite expose it. | Reviewer–judge agreement can be poor. [17] |
| Generated UI tries to omit a required fee field | Schema/component contract rejects the output. | Declarative UI contract replaces free-form composition. [27] |

There is a useful distinction between the retry lessons. Kaur shows how stable payment identity prevents duplicate economic effects when retries are valid. Rao's design deliberately stops when a side effect has an unknown outcome. A Paytm prototype should combine these ideas through an explicit status-reconciliation state, not apply “always retry” or “never retry” to every operation. This is a synthesis of the two talks. [4] [23]

## What this research does not establish

The atlas supplied exact metadata, public summaries and timestamped transcript assets. Twenty-five specific talks were read; the remaining corpus was screened at metadata level. Captions and generated summaries can contain errors, so the report avoids carrying over inconsistent latency wording, unsupported adoption statistics and broad marketing claims. Speaker-reported experimental results retain their task-specific scope. [2] [4] [8] [17] [25]

The catalog marks two entries without transcripts. This research does not establish the separate exact total of videos on the YouTube channel or that every channel video appears in the atlas. It also does not establish benchmark performance for Indian languages, Soundbox inference feasibility, Paytm API access, a permissible wallet/cross-border delegation mechanism, or regulatory acceptance. Those are implementation and company-source questions outside this talk-corpus task.

The local source material includes the complete packed/decoded catalog, the selected page models, all 25 transcript JSON assets, and the collection scripts in `/home/ubuntu/paytm_hackathon_research/`. They support follow-on inspection without repeating catalog discovery.

## References

[1]: https://ai.engineer/talks "AI Engineer Talks atlas — retrieved 12 December 2026"
[2]: https://ai.engineer/api/talks/catalog?release=2d5e82c015ba19fcd40ce6d3611a611d59d22b3d824073b25efb7e42aaf2739f "Complete versioned AI Engineer catalog — retrieved 12 December 2026"
[3]: https://ai.engineer/talks/KLSuFPj2ld0 "Building safe Payment Infrastructure for the autonomous economy — uploaded 2026-06-06; retrieved 12 December 2026"
[4]: https://ai.engineer/talks/YU1uD_YkpjU "Your Agent Just Paid for Nothing: 6 Attacks on x402 Payments - Ishween Kaur, SoFi — uploaded 2026-10-30; retrieved 12 December 2026"
[5]: https://ai.engineer/talks/ZyGMqdIpPoE "Agent Spending Without Controls — Rodrigo Coelho & Pranav Maheshwari, Edge & Node — uploaded 2026-09-01; retrieved 12 December 2026"
[6]: https://ai.engineer/talks/G7cgLjZtmMU "The Agentic Commerce Stack — Ahnaf Prio, Best Buy — uploaded 2026-08-27; retrieved 12 December 2026"
[7]: https://ai.engineer/talks/tE2z8-hqoLY "Beyond the Lethal Trifecta: Agentic Commerce on the Open Internet — David Levine, Kiduna Club — uploaded 2026-09-01; retrieved 12 December 2026"
[8]: https://ai.engineer/talks/-TiET_K-E_g "From 46% to 90%: Fine-Tuning Tiny LLMs for On-Device Agents — Cormac Brick, Google — uploaded 2026-05-20; retrieved 12 December 2026"
[9]: https://ai.engineer/talks/owH1f0N-keY "Gemini Nano on device — Florina Muntenescu & Oli Gaymond, Google DeepMind — uploaded 2026-05-22; retrieved 12 December 2026"
[10]: https://ai.engineer/talks/Lm8BLHkxiAo "Accelerating AI on Edge — Chintan Parikh and Weiyi Wang, Google DeepMind — uploaded 2026-05-05; retrieved 12 December 2026"
[11]: https://ai.engineer/talks/-OXiljTJxQU "Building Effective Voice Agents — uploaded 2025-07-20; retrieved 12 December 2026"
[12]: https://ai.engineer/talks/iXhba366fQc "Building voice agents with OpenAI — uploaded 2025-06-29; retrieved 12 December 2026"
[13]: https://ai.engineer/talks/hMlLw1LeIK8 "Designing Voice Agents for Real Conversations — uploaded 2026-07-20; retrieved 12 December 2026"
[14]: https://ai.engineer/talks/fnLBmfsI_Fg "Your Voice Agent Doesn't Need a Frontier Model — uploaded 2026-07-20; retrieved 12 December 2026"
[15]: https://ai.engineer/talks/vblnYHzBgS4 "5 Voice Agent Failure Modes You'll Hit in Week One — Venky B, Plivo — uploaded 2026-09-15; retrieved 12 December 2026"
[16]: https://ai.engineer/talks/OmyqelTwpOo "How to Build Voice Agents That Don't Fall Apart When You Interrupt - Jesse Hall, LiveKit — uploaded 2026-10-26; retrieved 12 December 2026"
[17]: https://ai.engineer/talks/3osCbSufv8g "Voice AI Where One Wrong Question Breaks the Rules - Shiv Indap, Upstart & Brooke Hopkins, Coval — uploaded 2026-10-31; retrieved 12 December 2026"
[18]: https://ai.engineer/talks/W2HVdB4Jbjs "Architecting Agent Memory: Principles, Patterns, and Best Practices — uploaded 2025-06-27; retrieved 12 December 2026"
[19]: https://ai.engineer/talks/T5IMo5ntyhA "Stop Using RAG as Memory — uploaded 2025-07-22; retrieved 12 December 2026"
[20]: https://ai.engineer/talks/5ZGyKWjQDr0 "Lessons from Studying Every Memory System — uploaded 2026-08-12; retrieved 12 December 2026"
[21]: https://ai.engineer/talks/Tt2kX2sgQio "How Kepler Built Verifiable AI for Financial Services — uploaded 2026-07-29; retrieved 12 December 2026"
[22]: https://ai.engineer/talks/MWTJIAwAAnk "Trust, but Verify: High-Fidelity Reasoning in Agentic Workflows — uploaded 2025-04-09; retrieved 12 December 2026"
[23]: https://ai.engineer/talks/8g0g1ncwzG0 "Reliable, Smart Workflows for Finance, Wealth and Insurance — Karthic Rao, Perpetual — uploaded 2026-10-12; retrieved 12 December 2026"
[24]: https://ai.engineer/talks/KtBivPzmOM8 "Memory-Aware Agent Harnesses for Anti-Money Laundering — Nacho Martinez, Oracle — uploaded 2026-10-17; retrieved 12 December 2026"
[25]: https://ai.engineer/talks/UB6hoWyh3B0 "A Bank Trained Its Own Foundation Model to Catch Fraud — Freddy Lecue, Wells Fargo — uploaded 2026-10-23; retrieved 12 December 2026"
[26]: https://ai.engineer/talks/gdzsJZJ6DDs "Your Financial Agent Needs to Show Its Work - Anirudh Veeraragavan, Fieldguide — uploaded 2026-11-07; retrieved 12 December 2026"
[27]: https://ai.engineer/talks/QrMcNe2jjt8 "The End of the Static Screen: Architecting Intent-Driven UX — Gus Iwanaga, commercetools — uploaded 2026-09-01; retrieved 12 December 2026"
[28]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/52/52567ba32680dc427a0adbac08f88afa243dcfd711d37bd104e2522b502b3a1a.json "Timestamped transcript: Building safe Payment Infrastructure for the autonomous economy — video uploaded 2026-06-06; retrieved 12 December 2026"
[29]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/8f/8f20cace0d18af1088cb86ab79c2bcdec6769d4e0c5855d738bbf8d9f1e6f26b.json "Timestamped transcript: Your Agent Just Paid for Nothing: 6 Attacks on x402 Payments - Ishween Kaur, SoFi — video uploaded 2026-10-30; retrieved 12 December 2026"
[30]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/f4/f4e7ee439be4de2c4fd995c415fb0c2ce90651a4e8e8a9827e7a1fb9872d875a.json "Timestamped transcript: Agent Spending Without Controls — Rodrigo Coelho & Pranav Maheshwari, Edge & Node — video uploaded 2026-09-01; retrieved 12 December 2026"
[31]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/35/35072317cd3a07e3c54c67140f9b5fc6bc2568e585a2ca81f810fc063a33a51c.json "Timestamped transcript: The Agentic Commerce Stack — Ahnaf Prio, Best Buy — video uploaded 2026-08-27; retrieved 12 December 2026"
[32]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/99/999df96b3dff65589a53215c938a726d8f3d043aa61cc8f2ee8482a798b83cc2.json "Timestamped transcript: Beyond the Lethal Trifecta: Agentic Commerce on the Open Internet — David Levine, Kiduna Club — video uploaded 2026-09-01; retrieved 12 December 2026"
[33]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/18/1855c738e8ac55ef0974dca9f6f8dc6cf5a2a364b1e61c81ee1177b734013b7d.json "Timestamped transcript: From 46% to 90%: Fine-Tuning Tiny LLMs for On-Device Agents — Cormac Brick, Google — video uploaded 2026-05-20; retrieved 12 December 2026"
[34]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/8f/8f945b1ec02e02c0ab8916489f6f99b86a43c84c6f1614631ff8430ab30066fb.json "Timestamped transcript: Gemini Nano on device — Florina Muntenescu & Oli Gaymond, Google DeepMind — video uploaded 2026-05-22; retrieved 12 December 2026"
[35]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/20/2041da860bf7419c85d188b824ab997926bde277d125e50192a162519a749bba.json "Timestamped transcript: Accelerating AI on Edge — Chintan Parikh and Weiyi Wang, Google DeepMind — video uploaded 2026-05-05; retrieved 12 December 2026"
[36]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/d9/d99a715071a2ff9517beb53bbbedcf66b662735af228a21c188c65e24b13aaff.json "Timestamped transcript: Building Effective Voice Agents — video uploaded 2025-07-20; retrieved 12 December 2026"
[37]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/95/95f585c2f5ee1c9edd98b6b31d9447d250fd89adecc4ee778928cb522975c6eb.json "Timestamped transcript: Building voice agents with OpenAI — video uploaded 2025-06-29; retrieved 12 December 2026"
[38]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/d3/d3838ce7e8c719f8107169b11b24cad5f391691df04390e12b33889ee59331c3.json "Timestamped transcript: Designing Voice Agents for Real Conversations — video uploaded 2026-07-20; retrieved 12 December 2026"
[39]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/1b/1b98603145b4d6e2c40441ae6ce7c2e857f31ab9e6437ac787e0a4436eab5b87.json "Timestamped transcript: Your Voice Agent Doesn't Need a Frontier Model — video uploaded 2026-07-20; retrieved 12 December 2026"
[40]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/67/67a6e6413bad9bb65b53f96015da5650f565cf5b443d96d5e78b2b1279a61354.json "Timestamped transcript: 5 Voice Agent Failure Modes You'll Hit in Week One — Venky B, Plivo — video uploaded 2026-09-15; retrieved 12 December 2026"
[41]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/4e/4e5b50c5d5e413ee3e60d0c2312b2b9b7daa5e55e5424f7231db2bb4500b8872.json "Timestamped transcript: How to Build Voice Agents That Don't Fall Apart When You Interrupt - Jesse Hall, LiveKit — video uploaded 2026-10-26; retrieved 12 December 2026"
[42]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/60/601267181ea34255e6e9dd1623b5a6fbbeba9a2f5ecb2442411cdd3b495bc1e7.json "Timestamped transcript: Voice AI Where One Wrong Question Breaks the Rules - Shiv Indap, Upstart & Brooke Hopkins, Coval — video uploaded 2026-10-31; retrieved 12 December 2026"
[43]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/d9/d998a115a87686bca8f322355eae384d76a4f2c8bbd4a1aaae46ca495d68aa0e.json "Timestamped transcript: Architecting Agent Memory: Principles, Patterns, and Best Practices — video uploaded 2025-06-27; retrieved 12 December 2026"
[44]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/48/48ab4bfc8c9b696f670460edb1ec2a672a3075fd2556ee70717cfced6e79bd77.json "Timestamped transcript: Stop Using RAG as Memory — video uploaded 2025-07-22; retrieved 12 December 2026"
[45]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/a0/a0e6f378c7a7a6db74230eb9ca8ed0c9bc94b58273db9912b147267b1c939a5d.json "Timestamped transcript: Lessons from Studying Every Memory System — video uploaded 2026-08-12; retrieved 12 December 2026"
[46]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/40/409c0699e54396ee38df4ee9fcc7fde6377251b9c46d49e886da8b123d3dde7d.json "Timestamped transcript: How Kepler Built Verifiable AI for Financial Services — video uploaded 2026-07-29; retrieved 12 December 2026"
[47]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/a5/a5f113c1f54ff62afec03bae8f01cedd62fd7c64669d80513b34da930ff41899.json "Timestamped transcript: Trust, but Verify: High-Fidelity Reasoning in Agentic Workflows — video uploaded 2025-04-09; retrieved 12 December 2026"
[48]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/ee/ee9d4a9829702ecf9301981a89c6ed85cdbec7e3a2723b83043213289cc5658c.json "Timestamped transcript: Reliable, Smart Workflows for Finance, Wealth and Insurance — Karthic Rao, Perpetual — video uploaded 2026-10-12; retrieved 12 December 2026"
[49]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/8e/8e9f82f7d1055813bf6cc0b1b1811537dc3cd845b57ab9f9741810838e38a060.json "Timestamped transcript: Memory-Aware Agent Harnesses for Anti-Money Laundering — Nacho Martinez, Oracle — video uploaded 2026-10-17; retrieved 12 December 2026"
[50]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/87/878b174bab4a8a1cf8d891d828bd1579f4f88806c7c888b3d5a5a310625c1c54.json "Timestamped transcript: A Bank Trained Its Own Foundation Model to Catch Fraud — Freddy Lecue, Wells Fargo — video uploaded 2026-10-23; retrieved 12 December 2026"
[51]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/84/848907db00d62d10b3bef37dd942d3e576afbb72550fe6edbc9142efc871dab5.json "Timestamped transcript: Your Financial Agent Needs to Show Its Work - Anirudh Veeraragavan, Fieldguide — video uploaded 2026-11-07; retrieved 12 December 2026"
[52]: https://assets.ai.engineer/sites/aiecode2025/knowledge-corpus/objects/sha256/e6/e63bf90bff6864a1d4ea48ff29f552dcd6a432bf57d8c341e236a87a6063661b.json "Timestamped transcript: The End of the Static Screen: Architecting Intent-Driven UX — Gus Iwanaga, commercetools — video uploaded 2026-09-01; retrieved 12 December 2026"
[53]: https://www.youtube.com/@aiDotEngineer/videos "AI Engineer video channel — retrieved through Parallel on 12 December 2026; extraction acquired 8 December 2026"
