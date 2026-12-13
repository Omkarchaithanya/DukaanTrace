# Production engineering patterns for a Paytm-native AI proposal

A proof-carrying merchant assistant is the strongest proposal direction from these engineering blogs: an agent may interpret a request, but Paytm-controlled tools should calculate every financial number, enforce every permission, and return a verifiable receipt. This combines Google Cloud’s July 2026 attested-computation pattern with the deterministic action boundaries demonstrated by Nubank, DoorDash, and Figma. The proposed product is **Paytm Bahi-Khata: a digital munim that shows its work**, with the familiar account-book and counterfoil as design motifs. Select **Theme 7 → Trust as a product feature** for Stage 1; treat credit, insurance, and investments as later applications rather than crowding the one-page proposal. This recommendation is an original synthesis, not a claim that Paytm has shipped the system. [1] [2] [3] [4]

**Prepared by Manus AI. Research checked: 12 December 2026.** The entire supplied `top-100-product-company-engineering-blogs.md` was read, including its compact duplicate table, overflow blogs, and closing notes. The report verifies 2025–2026 articles from **18 distinct listed companies**; multiple Meta or AWS blog channels are not counted as extra companies. Robinhood appears in the overflow list. Plaid does not appear in the supplied file. Paytm assets and the seven theme labels below come from the assignment, not an independent assessment of current Paytm products, permissions, or hackathon rules.

## The 18-company evidence map

All linked articles below were opened and read, rather than accepted from search snippets. Dates identify the specific article, not the company's founding date or deployment start date. “Production” distinguishes a deployed system from an experiment, a preview, or a suggested architecture. Company-published outcomes are attributed claims, not independent audits.

| Company in supplied file | Verified article and date | Concrete evidence and system design | Deployment status and lesson for Paytm |
|---|---|---|---|
| **Stripe** | *Meet Stripe’s Knowledge AI Platform*, 30 Jul 2026; payment AI article, 15 May 2025. [5] [6] | Kai reports **83% employee weekly active use** and **1,000+ tools/skills**. Kubernetes runs a per-session sandbox and multi-tenant virtual filesystem. Its payment foundation model turns transactions into embeddings; detection of a difficult card-testing slice rose **59% → 97%**. | Internal agent platform and payment model deployed. Keep customer contexts isolated by task, not just user ACL; optimize payment approval, fraud, and cost together. |
| **Nubank** | *Building Foundation Models into Nubank’s AI Platform*, 11 Jun 2025; *Building AI agents for 131 million customers*, 23 Mar 2026. [7] [2] | Ray-based CPU/GPU pipelines train billion-parameter sequence models. Nubank reports **+1.20% AUC lift** across four benchmark tasks using existing data. Its agent article describes auditing **100% of conversations** and composite deterministic tools. | Foundation models deployed in decision engines. **131 million is the bank’s customer base, not a measured agent-user count.** Data/action infrastructure is more important than a long prompt. |
| **Block / Square** | *Autohealing Moneybot*, 28 Aug 2026. [8] | An orchestrator coordinates **six specialist subagents**. Reproduction starts with **10 runs**, expanding to 20 for rare failures. Block reports **40+ verified fixes** and 100+ failures that no longer reproduce. | Internal repair loop for Cash App’s financial assistant. Agents propose and verify; humans merge and close tickets. A single passing LLM test proves little. |
| **Razorpay** | *Five Years of Kafka at Razorpay’s UPI Switch*, 7 Sep 2026; *Razorpay Oncall Agent*, 29 Apr 2026. [9] [10] | Switch handles **70%+ of Razorpay’s own UPI volume**. Native Kafka clients, domain-level topics, worker pools, and separate NPCI components address connection and workload interference. Oncall uses LangGraph specialists and an evidence timeline. | Switch deployed; Oncall explicitly **shadow mode**. Do not represent planned idempotency/atomicity work as already solved or the Oncall accuracy target as a measured result. |
| **Grab** | *Introducing the SOP-driven LLM agent frameworks*, 25 Apr 2025; user foundation models, 26 Sep 2025. [11] [12] | Account-takeover investigation falls **23 min → 3 min**, with **87% of cases automated**, according to Grab. A DFS planner executes an SOP tree; the LLM worker sees restricted tools. Foundation models combine tabular and ordered interaction tokens. | Operational use cases reported; embedding refresh is daily batch for millions of users. Learned representations are valuable without claiming fully streaming credit underwriting. |
| **Mercado Libre / Mercado Pago** | Agentic IDE/MCP article, 5 May 2025; secure defaults article, 6 Jan 2026. [13] [14] | Three IDEs each built a demo Checkout Pro integration in **under 30 min** using documentation search via MCP. Shared frameworks protect **2,500 frontends**; about **95% of targeted vulnerability reports** are rendered unexploitable. | Integration result is a demo experiment; secure platform controls deployed. Put safety in Paytm’s shared execution tools instead of hoping each agent developer remembers it. |
| **PayPal** | MCP rollout, 4 Apr 2025; Agentic Toolkit, 14 Apr 2025; Delta CV, 14 Feb 2025. [15] [16] [17] | Authenticated local/remote MCP starts with invoicing. Toolkit covers orders, invoices, disputes, shipment tracking, transaction search, and subscriptions. Delta CV measures **40+ products/actions** with matched synthetic controls. | Released developer capabilities; articles disclose no merchant-agent transaction volume or conversion lift. Payment authentication remains a separate explicit step. |
| **Google Cloud** | Agent Executor, 20 May 2026; OKF v0.2, 24 Jul 2026; Ads fraud graph, 20 Nov 2026. [18] [1] [19] | Event log, snapshots, single-writer sessions, resumable connections. Attested computations bind sanctioned code to parameters and validate execution receipts. Ads graph reports **500B+ nodes and 1T edges** with online multi-hop traversal. | Executor **preview**; OKF reference implementations **proofs of concept**; Ads graph production. These are three distinct maturity levels, not one deployed fintech product. |
| **AWS** | *Closing the AI agent trust gap with graduated autonomy*, 26 Aug 2026. [20] | A **50-action rolling window**, four autonomy tiers, independent safety floor, and **5-point hysteresis**. External AgentCore Gateway/Cedar policies enforce deny-by-default tool access. | Reference architecture, not a disclosed production payments study. Adopt its external policy boundary; do not copy unrestricted top-tier permissions into money movement. |
| **Uber** | Agent economics, 27 Aug 2026; MCP Gateway, 1 Oct 2026. [21] [22] | Fixed-model **cost/session fell 52% from its June peak**. A context graph contains **24M nodes / 80M edges**. Gateway separates registry/control plane from protocol-translating data plane, with tool authorization and redaction. | Internal production engineering platform. Judge agents on cost per completed outcome, not low token price or demo fluency. |
| **DoorDash** | Ask DoorDash intelligence, 18 Jun 2026; shared agent platform, 24 Jul 2026. [23] [3] | **2M+ conversations**; third domain launched in **one week**. Shared A2A/ADK platform, scoped MCP tools, domain pinning, session/memory/artifact stores. Early memory-backed grocery sessions show **~24% higher relative checkout conversion**. | Consumer product deployed. Memory outcomes are an early seven-day comparison, not a disclosed long-run randomized result. Domain policy stays in deterministic tool code. |
| **Shopify** | *Under the River*, 28 May 2026; *Gisting*, 19 Aug 2026. [24] [25] | River reports **59,918 sessions / 3,536 merged coauthored PRs** in a recent 30-day period. Durable Postgres sessions outlive harness/sandbox processes. Sidekick GraphQL gisting compresses **~6,000 → 1,500 tokens**. | River deployed, Aquifer rolling out beneath it; gisting reports **14% fewer GPUs** for its production workload configuration. Learned compression requires model access and training, not only API prompting. |
| **Databricks** | *How Databricks Uses AI to Accelerate Incident Investigation*, 24 Aug 2026. [26] | AI SRE serves **150+ teams**, with **2,000+ daily investigations**. It covers 1,500+ Kubernetes clusters across 70+ regions; deterministic health checks precede model synthesis. | Investigation platform deployed. Guided mitigation is future work in this article. Use controlled data APIs and evidence links before adding autonomous remediation. |
| **Netflix** | *A Human-Augmenting Agentic Workflow for Causal Inference*, 8 Jun 2026. [27] | Human principal, actor, critic, vetted statistical notebooks. Evaluation spans **231 estimates / 77 data-generating processes**. One real analysis produced an adjusted effect only **25% of the naive baseline estimate**. | Internal deployment case plus open-source evaluation. Prevent an engagement agent from “proving” its own revenue impact with a confounded regression. |
| **Meta** | Capacity-efficiency agents, 16 Apr 2026. [28] | Shared MCP tools plus expert skills reduce a diagnostic workflow from **~10 h → ~30 min**. The wider capacity program recovered hundreds of MW; AI systems contribute to it. | Production internal platform. Do not attribute the entire program’s power savings to agents. Reusable expert procedures are the transfer-worthy component. |
| **Figma** | *How we secure Figma’s internal systems with agents*, 29 Jul 2026. [4] | Article headline reports **71% lower alert time-to-resolution**; body rounds complex-alert reduction to ~70%. Retrieval/severity handling reduces pages **20%**. Bedrock/Kendra, Tines, Snowflake investigation subagent, distinct memory types. | Team’s initial security response handled by the system, with human review. Draft PR enforcement and author restrictions are code, not prompt reminders. |
| **Vercel** | AI Gateway compute, 6 Nov 2025; credential sprawl, 25 Aug 2026. [29] [30] | Gateway processes billions of tokens/day. Of **16,000 runtime hours**, only **1,200** involved active CPU in its first-month sample. Connect GA reports **100+ connectors**, OIDC runtime identity, short-lived delegated tokens. | Production gateway and GA credential product. Separate network waiting from CPU spend; avoid leaving standing credentials inside paused agent sandboxes. |
| **Coinbase** | *CEEcil: engineering a support “teammate” with human memory*, 28 Aug 2026. [31] | Go service owns routing, Postgres state, tools, posting, kill switches, and budgets. A separate MCP-connected runtime reasons. Deterministic paths answer in **1–2 seconds**; multi-step paths typically take minutes. | One team’s internal operational agent, not consumer support for the whole exchange. Most requests currently use the expensive agent tier; cheap-route dominance is an aspiration. |

## Fintech systems worth studying first

### Stripe: learn payment representations, then make constrained decisions

Stripe’s 15 May 2025 article describes a payment foundation model trained on **tens of billions of transactions**. It distills payment attributes into an embedding and uses sequences of embeddings to detect attacks. The reported **59% → 97% detection change** concerns a sophisticated card-testing slice on large users. It is not “97% fraud accuracy” across all payments. [6]

The same article describes a multihead model and decisioning layer that selects 3DS intervention for transactions above an intervention threshold but below the block threshold. Early users saw **over 30% less fraud on eligible transactions**. Authorization Boost reports **3.8% average acceptance-rate improvement**. These results concern different products and populations and must not be added together. [6]

**Paytm adaptation — original proposal:** create a transaction-sequence representation upstream of specific risk and engagement models. Feed a compact, versioned prediction into a deterministic decision service. That service decides whether to allow, step up, defer, or request human confirmation. An LLM may explain the decision using approved evidence; it should not improvise the threshold or charge amount. The architecture is inspired by Stripe’s separation between learned representation and payment decisioning. [6]

Stripe’s July 2026 Kai article offers a second lesson. An employee can legitimately access two customers independently, while the task must never combine their information. Kai therefore treats the **task context as an isolation boundary**, beyond an authorization token’s broad privileges. Its harness uses Kubernetes, per-session sandboxes, and a multi-tenant filesystem. An earlier no-code system accumulated **4,000+ agents**, which became hard to maintain. [5]

**Paytm adaptation — original proposal:** bind each merchant session to a merchant identity, account scope, purpose, and consent record. Do not reuse a shared memory bucket because the same shop owner operates several businesses. Build one governed execution substrate with small domain skills, instead of a separate chatbot for every BFSI product. [5]

### Nubank: use sequence models without discarding bank governance

Nubank’s 22 April 2025 encoding article represents numerical and categorical transaction attributes with special tokens. Amounts are bucketed, temporal fields get their own tokens, and descriptions use normal text tokenization. This reduces token expansion compared with rendering every field as ordinary prose. Its causal-transformer configuration combines NoPE and FlashAttention to extend usable context. The article evaluates four recommender-system benchmark tasks; those measurements are not disclosed loan-default improvements. [32]

The 11 June 2025 platform article keeps existing deployment, governance, labels, and production-data controls in place. It changes sequence preprocessing, heterogeneous compute, and model architecture. Ray separates CPU/GPU work; modelers can reuse core preparation, training, and inference pipelines. Nubank reports **+1.20% AUC lift** across four benchmark tasks without adding new data sources, achieved by representing previously available signals differently. [7]

This is the most useful credit blueprint in the set: **raw sequence → learned user embedding → task model → existing governed decision engine**. It is evidence for production predictive foundation models, not proof of per-transaction streaming credit-limit changes. The article says many decisions run across users monthly. [7]

Nubank’s 23 March 2026 agent article gives a complementary workflow lesson. A card-delivery process originally asked the LLM to chain status lookup, address verification, and reorder. The team replaced it with one composite deterministic tool. The model selects the goal; code executes the fixed procedure. The article describes semantic versioning of prompts, **50–100 high-quality traces** for optimization, and thousands of simulated pre-release conversations. [2]

**Paytm adaptation — original proposal:** use a `prepare_merchant_cashflow_offer` tool, not separate free-form model steps that calculate eligibility, alter limits, generate terms, and disburse. The tool should call an approved risk model and lender policy, return a proposal plus its evidence, and stop at the consent boundary. A hackathon demonstration can use synthetic histories and mock lender rules without claiming a trained bank-scale model. [2] [7]

### Grab: SOPs can outperform unrestricted “reasoning” in fraud operations

Grab’s 25 April 2025 framework represents the standard operating procedure as a tree. A deterministic depth-first-search planner traverses it, generates step-specific prompts, and supports backtracking. The LLM worker handles interpretation inside the current step. A user agent manages multilingual interaction and out-of-order input. Available APIs are restricted to reduce hallucinated actions; a state stack enables pause/resume for human intervention. [11]

Grab reports that its Account Takeover Investigations bot reduces investigation time **23 minutes → 3 minutes** and automates **87% of cases**. It separately reports **45% lower average handling time** and **300+ hours saved monthly** for a fraud-investigation use case. Its “99.8% accuracy” and “0 false rate” claims lack a published denominator and evaluation window in this article. Quote them only as company-reported evaluations, never as a universal safety guarantee. [11]

Grab’s September 2025 foundation model joins unordered tabular attributes and ordered clickstream sequences through `key:value` tokens, modality-specific adapters, and distinct attention/position treatment. It combines masked reconstruction with next-action prediction. A hierarchical entity classifier avoids a giant flat output head. Ray CPU workers prepare data while GPU workers process tensors; daily batch inference refreshes embeddings for millions of users. [12]

**Paytm adaptation — original proposal:** separate two systems. A fast risk service supplies velocity counters, graph signals, and transaction representations. An SOP-driven investigator assembles evidence for disputes or suspected merchant fraud. Escalation, account freezes, refunds, and customer communications have separate authorization gates. This preserves the useful relationship between learned signals and controlled workflow execution. [11] [12]

### Razorpay: the async money backbone still determines reliability

Razorpay’s 7 September 2026 article says its UPI Switch powers **more than 70% of its own UPI volume**. Earlier SQS infrastructure handled a **400 TPS peak**; **10,000 TPS** is described as the redesign target, not an established measured result in the extracted text. [9]

The redesign encountered excessive topics/partitions, broker connection imbalance, stale DNS after broker restarts, and abstraction layers that hid necessary Kafka settings. The team moved to a Kafka-native Go client, consolidated related event types into domain topics, and separated NPCI egress components for payment, mandate, and VPA traffic. Slow nonfinancial checks therefore need not consume the same resources as payment flows. [9]

Two unusually important admissions appear in its “What’s next” section: consumer idempotency still needs work, and removing the connector left database writes and Kafka publication as separate operations. Several attractive latency and connection figures in the article are explicitly marked **`[VERIFY]` by the source itself**; this report does not present them as confirmed benchmarks. [9]

The 29 April 2026 Oncall article uses a LangGraph supervisor, two RAG sources for architecture and runbooks, parallel Kubernetes/log/PromQL/AWS specialists, and structured evidence timelines. It says the system is **in shadow mode**. The article’s 30-minute/90-second headline and separate “80% reduction” description use inconsistent baselines; the reported raw times are more useful than the percentage. **80%+ accuracy is a target**, not a validated production outcome. [10]

**Paytm adaptation — original proposal:** keep the AI path off the payment authorization critical path where possible. Consume signed, deduplicated transaction events into a sidecar system. When an agent proposes an action, invoke a transaction-safe service with an idempotency key and authoritative ledger checks. Test failure between database commit and event publish, not only a happy-path chatbot exchange. [9]

### Block: turn every financial hallucination into a replayable regression

Moneybot’s 28 August 2026 article gives a concrete failure: the assistant inferred whether an account was personal or business without a tool result. Block’s synthetic reconstruction makes the error testable without storing verbatim customer conversation in the regression scenario. Dedicated staging accounts and pinned synthetic fixtures make replay safe. [8]

The repair loop runs Reproducer and Diagnoser in parallel, followed by Fixer, Verifier, Publisher, and a bounded Review Addresser. It establishes the failure frequency before editing and checks the candidate with the same number of samples. Fixes run in isolated worktrees and disposable staging environments. Humans retain merging and ticket closure. [8]

Block reports **40+ verified fixes**, plus **100+ reported failures** that no longer reproduce as the application improves. Those are application-specific outcomes, not proof that a generic self-modifying agent can safely update financial policy. [8]

**Paytm adaptation — original proposal:** build a trace-to-eval loop around “agent stated a financial fact without a ledger receipt,” “wrong merchant context,” “stale offer,” and “duplicate refund.” Start with ten replay runs per case as a practical borrowed baseline, but choose an adequate sample size for the intended risk. Never let an autohealing loop silently change underwriting or customer-consent policy. [8]

### PayPal and Mercado Pago: commerce tools are already released; an API wrapper alone is weak novelty

PayPal’s 4 April 2025 engineering post releases invoicing over authenticated local and remote MCP servers. Its 14 April toolkit exposes commerce APIs for orders, invoices, disputes, shipment tracking, transaction search, and subscriptions. The example order flow explicitly includes purchase confirmation and buyer authentication. TypeScript is supported in the dated article; Python is described as upcoming at that time. [15] [16]

Mercado Pago’s 5 May 2025 experiment tests Cursor, Windsurf, and Cline against a demo store. A `search_documentation` tool queries Mercado Pago’s developer-documentation search API. All three environments produce a working Checkout Pro integration in under 30 minutes. The authors also observe agents drifting toward less reliable external sources when documentation search is unsatisfactory. [13]

**Paytm adaptation — original proposal:** do not pitch “we added MCP to Paytm payments” as the invention. Differentiate with merchant-specific evidence, signed computations, local-language confirmations, controlled reversibility, or a distribution surface only Paytm can supply. Use documentation retrieval to improve integration quality, but retain a fixed trusted execution contract. [13] [15] [16]

PayPal’s 14 February 2025 Delta CV article is valuable for proposal economics. It measures first-year incremental profit margin across **40+ products/actions**. Synthetic controls match adopters using 12 months of prior transaction features, with up to ten control users per treated user. The author explicitly warns that product-adoption effects are **not additive** and that short-term lift may decay. [17]

## The 2026 breakthroughs that provide a real technical edge

### Attested computations: prove the number came from the sanctioned calculation

Google Cloud’s **24 July 2026 OKF v0.2** article introduces `Attested Computation`. It specifies a sanctioned computation, declared parameters, an executor, and an attester. In the BigQuery example, the executor returns **job ID, executed SQL, and result**. A deterministic, no-LLM checker compares the executed query with the approved parameter-bound computation and checks the displayed value against the authoritative result. The consumer refuses to display a failed attestation. [1]

This is exactly useful for financial numbers. An agent could otherwise quote a plausible “available balance,” invent a revenue definition, or omit reversals from a cash-flow estimate. The proposed Paytm adaptation should let the model select a computation and fill validated parameters, while code calculates and verifies the amount. Bind the receipt to merchant identity, purpose, data snapshot, calculation version, execution ID, timestamp, and result. Those extra receipt fields are design recommendations, not features claimed by OKF. [1]

OKF is metadata and an execution/checking contract. It does **not execute the calculation itself**. New trust metadata is optional, and the article describes its reference implementations as proofs of concept. A Paytm implementation must enforce rejection itself. Definition freshness and per-run correctness are separate: a stale approved formula can still run exactly as written. [1]

**Forgotten-world design motif — original proposal:** make the receipt resemble a counterfoil: “request / calculation / authorization / completed action.” The merchant should be able to inspect the evidence as easily as the explanation. The nostalgia is a product-design hypothesis, not a researched claim about how every Indian merchant works.

### Hardware attestation is a different trust layer

Google Cloud’s **23 June 2026** Confidential Computing post describes Trusted Execution Environments, attested TLS, and open-source Prompt Encryption SDKs. The client verifies the authorized workload in a confidential environment before sending encrypted prompts. Confidential Space adds independent Intel Trust Authority verification before key release; H100 GPU support is GA in the article, while confidential G4 offerings are preview. [33]

This addresses **where and under what isolation the computation runs**. OKF attestation addresses **whether a run used the approved computation and returned the matching value**. Neither proves the business policy is correct, that input data is truthful, or that lending consent is valid. A proposal can combine both layers, but should not call a SQL receipt “cryptographic proof that the AI is right.” [1] [33]

**Paytm adaptation — original proposal:** use the fixed-computation receipt in the hackathon demo. Present confidential execution as a later deployment option for consented multi-party financial data, not as a claim that a mock UI has implemented confidential computing.

### Durable agent execution: the session survives, the process need not

Google’s **20 May 2026 Agent Executor** article provides event logs and snapshots, single-writer session consistency, reconnect backfill from sequence numbers, trajectory branching, and sandbox isolation. It is available in preview. Agent Substrate’s “hundreds of millions of registered agents” is a design target/capability statement, not a reported measured production load for a payment system. [18]

Shopify’s **28 May 2026 Aquifer** design has the same useful shape: a Postgres-backed append-only session log is canonical; the harness reads it and emits tool intents; the code sandbox is disposable. River is a profile on the shared substrate, not a new platform. A session cell may die and restart elsewhere without losing the thread. [24]

**Paytm adaptation — original proposal:** record `intent_received → evidence_read → quote_created → approval_requested → approved → execution_started → receipt_issued`. Persist state before dispatch. Recovery must check the authoritative action status and idempotency key before retrying. Durable conversational state is not sufficient for exactly-once money movement; couple it to a transaction-safe action service. [9] [18] [24]

### Graduated autonomy: permissions belong outside the prompt

AWS’s **26 August 2026** reference architecture scores reliability over 50 actions and maps it to four tiers. It promotes only after sustained performance, demotes immediately for safety deterioration, and uses hysteresis to avoid rapid tier oscillation. A standalone safety floor prevents a dangerous failure from being averaged away by speed or accuracy scores. [20]

AgentCore Gateway routes MCP calls through Cedar policy enforcement outside the agent process. A satisfied forbid overrides permits. Delegated work receives the **minimum tier along the delegation chain**, preventing a restricted agent from escalating by asking a more powerful subordinate. A single unauthorized tool call in adversarial testing blocks release. [20]

**Paytm adaptation — original proposal:** maintain action-specific authority, not one global “trusted AI” label. Reading a settlement and drafting an invoice can earn different permissions from executing a refund. Keep hard amount ceilings, merchant/customer binding, approval expiry, and explicit user authorization even after a strong track record. Do not borrow AWS’s top-tier “full access/post-hoc audit” example for unrestricted financial transactions. [20]

### Gisting: learned instructions can make a narrow merchant model cheaper

Shopify’s **19 August 2026** gisting implementation compresses Sidekick GraphQL instructions from around 6,000 natural-language tokens to 1,500 learned tokens. It freezes base model weights and learns gist embeddings by distilling teacher/student logits with KL divergence. The embeddings are written into the embedding matrix and registered in the tokenizer. [25]

At **350 requests/minute**, Shopify reports median end-to-end latency **6.8 s → 4.2 s**. Throughput changes **20.2 → 23.4 QPS**; the production configuration uses **14% fewer GPUs**. Gisting and prefix caching are complementary because cached prefixes still affect decode attention and KV reads. [25]

**Paytm adaptation — original proposal:** begin with dynamic skill loading and context pruning, which do not require model-weight access. Consider gisting only for a stable, high-volume narrow workload after evaluating model upgrades and safety-policy changes. It is a deployment optimization, not the main merchant-facing innovation. [3] [25]

## Hyperscale architecture lessons beyond fintech

### DoorDash: shared substrate, small domain agents, narrow tool contracts

DoorDash’s **24 July 2026** platform article reports more than two million conversations after launching Restaurant and Grocery in roughly two months. Reservations takes one week on the shared foundation. A gateway handles authentication and streaming; an orchestrator routes to domain agents over A2A; ADK supplies the harness and shared modules add traces, model access, state, and rollout controls. [3]

The orchestrator pins follow-up turns to the current domain to avoid unnecessary routing cost. Skills load only the relevant instructions. Restaurant instruction tokens fall from roughly **42,000 to 20,000 at the median**; Grocery from **25,000 to 10,000**. These figures exclude conversation history, tool schemas, and tool results, so they are not whole-request token savings. Deterministic MCP code validates every operation and enforces permissions and business rules. [3]

DoorDash’s **18 June 2026** memory article separates durable preferences, live session intent, and explicit conversational facts. It partitions by consumer identity and signal namespace, ranks with recency, and distinguishes transient rejection from durable preference. In its early seven-day production comparison, memory-backed grocery sessions show about **24% higher relative checkout conversion** and **17% larger baskets**. The comparison is a useful design signal, not a transferable causal guarantee for Paytm. [23]

**Paytm adaptation — original proposal:** share session infrastructure and execution policies, but separate payment, insurance, and credit expertise. Persist an explicitly stated “do not offer credit” preference differently from one declined offer. Show merchants what the system remembers and let them correct it. Memory should not become unreviewed underwriting truth. [3] [23]

### Uber: context quality and outcome economics beat token-price optimization

Uber’s **27 August 2026** article reports agent weekly users rising **7×**, while requests rise **9.4×** from February to August. With one model held constant, cost per 1,000 requests falls almost **34% from its peak**, and cost per session falls **52% from its June peak**. The denominator matters: this is unit cost, not a 52% reduction in total company AI spend. [21]

Its cost decomposition is users × sessions/user × turns/session × requests/turn × tokens/request × price/token. It tracks cost per merged PR, review, alert, or cleanup alongside quality signals. Dynamic tool discovery, response projection, and code-mode batching keep polling and bulky intermediate data out of model context. A **24-million-node / 80-million-edge** context graph connects over 30 internal systems. A 38-second versus 20-minute query example is one illustrated comparison, not a representative benchmark. [21]

Uber’s **1 October 2026** gateway article describes 800+ MCP servers and 5,000+ tools. IDL-backed APIs and native servers enter a registry **disabled by default**, requiring service-owner review. The proxy translates MCP to existing protocols, applies tool-level authorization, and redacts sensitive responses. The August article uses a different 1,000+ server count/scope; the two counts should not be turned into a growth or decline claim. [21] [22]

**Paytm adaptation — original proposal:** instrument cost per correctly reconciled merchant day, safely completed dispute, or completed authenticated transaction. Reuse existing APIs behind a governed gateway. Automatic discovery must not mean automatic exposure, particularly for account changes or money movement. [21] [22]

### Databricks and Meta: preserve experts’ procedures as reusable skills

Databricks’ **24 August 2026** AI SRE platform assembles platform health, service signals, and team runbooks in parallel. Controlled observability/deployment/alert APIs handle authentication, normalization, rate limits, and bursts. Deterministic checks run before open-ended reasoning. Every conclusion links to raw evidence. It supports **150+ teams and 2,000+ investigations daily**, while guided mitigation remains a future extension. [26]

Meta’s **16 April 2026** platform splits expert knowledge into skills and standard data access into MCP tools. The same tools support defensive regression investigation and proactive efficiency opportunities. Agents produce candidate fixes for review. A workflow compresses roughly ten hours of investigation into thirty minutes. The hundreds-of-megawatts outcome belongs to the wider Capacity Efficiency Program, to which the AI systems contribute. [28]

**Paytm adaptation — original proposal:** encode experienced merchant-support and risk-operations procedures as versioned skills attached to authoritative tools. Use shared operational context before buying a larger model. Evaluate whether a new agent can gather the right evidence without stressing the payment-monitoring infrastructure. [26] [28]

### Figma and Coinbase: memory needs types, limits, and an owner

Figma’s **29 July 2026** security agent distinguishes **case memory** for precedent, **steering memory** for behavioral rules, database-backed state, and **procedural memory** for how to query inconsistent schemas. Saving every case as a global behavioral rule caused unwanted behavior. A lightweight intent router sends work to narrowly scoped specialist agents; a separate investigation agent queries Snowflake. [4]

Figma enforces draft PR creation in deterministic workflow code because a prompt instruction was unreliable. It restricts agents from modifying PRs they did not author. Its headline reports 71% lower alert time-to-resolution, while the body rounds the complex-alert figure to around 70%; retrieval/severity handling reduces pages 20%. [4]

Coinbase’s **28 August 2026** CEEcil separates a deterministic Go service from a reasoning runtime over MCP. Postgres stores durable state. Opt-in channel observations produce short-lived memories, nightly consolidation keeps durable summaries, and retrieval occurs on demand instead of injecting all memory into every prompt. Kill switches, per-thread budgets, deduplication, and human merge gates constrain behavior. [31]

CEEcil’s small corpus uses versioned Markdown and text search instead of a vector database. Its cheap paths answer in one or two seconds, but most current traffic still reaches the full runtime. That candor matters: a tiered design only saves money if the measured traffic mix supports it. [31]

**Paytm adaptation — original proposal:** keep merchant preferences, payment evidence, approved policy, unresolved disputes, and model inferences in separate stores or clearly typed records. Do not let a conversational “memory” overwrite a bank balance or account status. Start with simple structured retrieval for small approved policy corpora. [4] [31]

### Vercel: temporary authority and I/O-aware economics

Vercel’s **25 August 2026** Connect GA post replaces standing app credentials with runtime token requests authenticated through deployment OIDC identity. Tokens can act as the app or a named consenting user. Scope granularity depends on the downstream provider; per-environment attachments, RBAC, audit logs, and revocation make access inspectable. The article reports more than 100 connectors. [30]

Its **6 November 2025** AI Gateway post describes billions of tokens processed daily. A first-month sample has 16,000 runtime hours but only 1,200 hours of CPU work. Fluid reuses instances concurrently while other invocations wait on model providers. Regional Redis handles quota and usage state, while local caches reduce hot-path lookups. Provider failover and telemetry expose routing, latency, and cost. [29]

**Paytm adaptation — original proposal:** mint purpose-scoped, short-lived capabilities for an agent action instead of leaving a bank or merchant credential in its runtime. Preserve the distinction between authorization to call a service and consent to perform a financial action. Choose infrastructure based on active CPU, memory, and provider waiting, not wall-clock duration alone. [29] [30]

### Netflix: agents can manufacture a persuasive but biased business case

Netflix’s **8 June 2026** workflow puts a human principal above an actor-critic loop and vetted notebooks. It checks covariate balance, overlap, placebo outcomes, and sensitivity to confounding. In one internal study, an apparently defensible one-shot analysis produces an effect estimate four times the adjusted estimate; early-adopter bias and poor overlap explain the gap. The adjusted result applies to the overlapping population, not all users. [27]

On public competition data, the workflow produces 231 estimates from 77 processes and classifies 192 as satisfactory. A separate small ten-dataset comparison recovers ground truth in nine with scaffolding. These synthetic evaluations do not establish universal causal competence. Versioned plans, executed notebooks, and critic reports make the process auditable. [27]

**Paytm adaptation — original proposal:** a weekly-habit or credit-offer system should not claim success because exposed users transact more. Predefine a randomized pilot where feasible; otherwise document matched cohorts, overlap, and uncertainty. Measure incremental retained use and margin alongside complaints and financial harm. PayPal’s Delta CV work supplies a complementary warning against adding cross-sell lifts together. [17] [27]

## Production fraud graphs: a concrete architecture, not a GraphRAG slogan

Google Cloud’s **20 November 2026** article describes Google Ads’ operational fraud/abuse graph. It ingests batch and real-time signals through pub/sub streams. Existing Spanner relational tables become property graphs, avoiding a separate synchronization pipeline. ISO GQL traverses accounts, billing information, and related entities to surface coordinated abuse. [19]

The article reports a live graph with **500 billion-plus nodes and one trillion edges**. Multi-hop work previously taking an hour in offline batch processing moves to sub-second or single-digit millisecond queries depending on the workload. This is a system-level capability report, not a guaranteed latency for every graph traversal. [19]

**Paytm adaptation — original proposal:** make an account–merchant–device–payment-instrument graph where those signals are lawful and available. A graph feature service returns a risk signal plus a bounded evidence path; a deterministic policy decides whether to step up or escalate. An investigation agent can explain authorized evidence, but it does not independently block everyone connected to a suspicious node. Shared devices and genuine households require careful evaluation before graph proximity becomes an enforcement rule. [19]

A recent PayPal corporate article provides a useful maturity distinction. Its page displays **3 December 2026**, although the URL contains 7 December. It says **FounDALI** already operates across all PayPal accounts and supplies real-time fraud/risk intelligence. Its Graph Foundation Model is at a first version and **still being brought into production**. The article publishes no numerical detection lift. This corroborates sequence-plus-graph model direction, but it is supplementary corporate material rather than one of the engineering-blog count requirements. [34]

## An adoptable Paytm architecture

The following is an original design assembled from the cited patterns. It assumes access only to Paytm assets explicitly named in the assignment; current APIs, permissible use, and hardware capabilities need validation before deployment.

```text
Merchant request / transaction event
              |
Identity + merchant scope + consent + purpose
              |
Small intent classifier / event rule
       _______|____________________
      |                            |
Deterministic read path      Bounded domain agent
      |                     approved skills + scoped memory
      |                            |
      +------> Policy/action gateway <------ human approval
                       |
            Composite financial tool
       approved calculation / risk policy / ledger read
                       |
      parameter-bound execution + idempotency key
                       |
           Receipt + deterministic attester
                       |
         Authorized action / explanation / audit
                       |
           Trace -> replay eval -> release gate
```

| Layer | Proposed implementation contract | Verified precedent and date |
|---|---|---|
| Identity and scope | Bind actor, merchant, account, purpose, and tenant before retrieval; reject cross-context joins. | Stripe task-context isolation, 30 Jul 2026. [5] |
| Fast path | Execute balance/status lookup without open-ended agent reasoning; escalate only when needed. | Coinbase routing ladder, 28 Aug 2026. [31] |
| Workflow | Use versioned SOP/state machine; LLM interprets requests inside bounded steps. | Grab SOP tree, 25 Apr 2025; Nubank composite tools, 23 Mar 2026. [11] [2] |
| Memory | Separate verified policy, raw evidence, inferred preferences, case precedent, and workflow state. | Figma memory types, 29 Jul 2026; DoorDash memory, 18 Jun 2026. [4] [23] |
| Model signals | Serve transaction embeddings and risk/forecast outputs as versioned features, not prose truths. | Nubank sequence platform, 11 Jun 2025; Stripe payments model, 15 May 2025. [7] [6] |
| Durable execution | Persist intents and state transitions; recover after disconnect; check action status before retry. | Google Executor, 20 May 2026; Shopify Aquifer, 28 May 2026. [18] [24] |
| Tool gateway | Deny by default, enforce parameters/amount/identity outside model; temporary capability for each action. | AWS graduated autonomy, 26 Aug 2026; Vercel credentials, 25 Aug 2026. [20] [30] |
| Financial receipt | Model selects approved computation and validated parameters; deterministic code returns authoritative result and verifies it before display. | Google OKF v0.2, 24 Jul 2026. [1] |
| Money backbone | Idempotent action service, atomic state transitions, bounded retries, and a durable audit; AI is not the ledger. | Razorpay’s failure modes and unfinished guarantees, 7 Sep 2026. [9] |
| Release gate | Replay known failures with repeated runs, check tool trajectories, block unauthorized behavior, require human review of policy changes. | Block autohealing, 28 Aug 2026; AWS gate, 26 Aug 2026. [8] [20] |
| Economics | Track cost per safe completed task, success rate, escalation, harmful action, and actual retained use. | Uber outcome economics, 27 Aug 2026; Netflix causal audit, 8 Jun 2026. [21] [27] |

## Mapping the evidence to all seven hackathon themes

The table maps the supplied official labels to **proposed** implementations. It does not assert that a cited company implemented the corresponding Paytm use case. Each row is an alternative Stage 1 direction, not a suggestion to submit seven themes together.

| Supplied theme and strongest angle | Proposed Paytm-native idea | Paytm asset that must remain essential | Engineering transfer | What the demo should prove |
|---|---|---|---|---|
| **1. Payments → Merchant payment mix / Weekly habit** | **Dukaan close-of-day counterfoil:** reconcile completed payments, pending settlements, reversals, and merchant corrections into a daily evidence-backed close. Offer one justified acceptance improvement, rather than a dashboard full of advice. | Merchant transaction and settlement records; familiar payment-confirmation distribution, with a simulated Soundbox output if device access is unavailable. | Stripe payment tradeoffs, Razorpay async events, OKF receipts. [6] [9] [1] | A repeated event cannot double count; pending is not settled; displayed totals equal the approved calculation. |
| **2. Wallet → Default balance / Merchant & platform play** | **Digital envelope planner:** reserve user-approved amounts for known upcoming purposes; explain the reserve with receipts rather than recommending an opaque default balance. | Wallet/payment rails if currently permitted and exposed; merchant acceptance loop. | DoorDash durable preference memory, PayPal authenticated commerce tools, external policy. [23] [16] [20] | Consent is specific and revocable; simulated funds do not move from inferred intent; the user can inspect and change each envelope. |
| **3. Credit → Merchant & micro-enterprise credit** | **Bahi-based working-capital evidence pack:** represent transaction sequences and prepare a bounded, explainable cash-flow offer when a merchant asks for stock-financing help. | Merchant transaction history and a valid lending-partner workflow, not a public-data LLM. | Nubank sequence challengers, Grab long/short-term representations, approved composite tools. [7] [12] [2] | No future-data leakage; benchmark against a simple cash-flow baseline; offer and acceptance remain separate states. |
| **4. Insurance → Merchant business cover / Moment of need** | **Claims-ready counterfoil:** prepare a documented claim or coverage comparison at an explicitly reported incident; label exclusions and missing evidence. | Consented merchant transaction evidence and an authorized insurance distribution/claims path. | Grab SOPs, Figma precedent versus policy memory, attested calculations. [11] [4] [1] | No fabricated coverage or eligibility; quote is retrieved from a versioned policy source; human confirmation precedes submission. |
| **5. Investments & Wealth → First-time investors moving from FD/gold** | **Goal envelope with an audit trail:** a user states a savings goal; the system explains a permitted product comparison with dated inputs and locked computations. | Consented payment history plus approved wealth rails and disclosures; do not substitute speculative “AI alpha.” | OKF approved computations, Netflix inspectable analysis, PayPal nonadditive cross-sell economics. [1] [27] [17] | The same inputs reproduce the same comparison; no guaranteed return; suitability/authorization are independently enforced. |
| **6. Cross-border → Outbound students/travellers/SMBs** | **Remittance document folder:** reconstruct an invoice-to-payment evidence trail and present an approved, time-bounded fee/FX comparison for explicit acceptance. | Payment records, merchant or platform integration, and a permitted cross-border partner. | PayPal invoices/orders, Mercado Pago integration context, durable executor checkpoints. [15] [16] [13] [18] | Stale quote expires; fees are authoritative; retry does not duplicate payment; required documents are not hallucinated. |
| **7. Cross-cutting → Trust as a product feature** | **Paytm Bahi-Khata / proof-carrying munim:** every account-specific claim cites a ledger receipt; every irreversible action has a separate authorization record. | Paytm merchant identity, payment/settlement source of truth, and merchant distribution. A generic model cannot replace this evidence/action layer. | OKF attestation + Nubank composite tools + AWS external permissions + Block replay evals. [1] [2] [20] [8] | Tampered result is rejected, unauthorized call is blocked, duplicate event is harmless, and the merchant can understand the receipt. |

### Why Theme 7 is the strongest first proposal

The novelty is the **proof-carrying financial action**, not a new chat surface. Google’s attested-computation contract gives a precise mechanism for locking financial calculations. Nubank and DoorDash show how deterministic action APIs reduce unreliable tool chaining. Block supplies a way to keep previously observed financial hallucinations from returning. [1] [2] [3] [8]

The proposed familiar element is the **munim’s account book with a counterfoil**. Use it as an interaction design motif: the merchant asks, the system shows the entry, the merchant approves, and a receipt records what happened. Test whether users actually understand and value that motif; no ethnographic claim is required to make the prototype distinctive.

Paytm is essential only if it supplies the authoritative merchant/payment context and controlled action rails. A demo that uses only public financial advice and an LLM API fails that test. Conversely, a mock Paytm adapter can honestly demonstrate the contract with synthetic records while showing exactly where a real Paytm integration would plug in.

### Proposed one-page payload and demo contract

**Problem statement — proposed:** financial assistants can sound confident while quoting a stale total, mixing merchant contexts, or initiating a repeated action. The pitch should make one failure visible rather than claiming to solve all fraud or all financial inclusion.

**Solution statement — proposed:** “Paytm Bahi-Khata lets a merchant ask about the business in their own words, but every financial number comes from an approved calculation and every action carries a receipt.” Its source-backed mechanism is parameter-bound computation, independent verification, and controlled tool execution. [1] [2] [20]

**Minimal demonstration — proposed:** show a synthetic merchant’s daily close, identify a pending settlement, prepare a permitted follow-up action, and ask for explicit approval. Then replay the same webhook, tamper with the displayed amount, and attempt to switch merchant IDs. The duplicate must be harmless, the tampered amount must fail attestation, and the cross-merchant request must be denied. The demonstration needs no unverified Soundbox microphone capability; a phone or web voice input can be separate from simulated audio output.

**Proposed evaluation sheet, not achieved results:** report exact totals on seeded fixtures, blocked unauthorized tool calls, duplicate-action count, user-confirmation completion, median/p95 latency, cost per completed safe task, and how often a human needs to take over. Make all prototype numbers empirical. Separate offline replay quality from any later real-user business impact. The evaluation approach borrows Block’s repeated replay, AWS’s unauthorized-call gate, and Uber’s outcome-denominated economics. [8] [20] [21]

## What works in high-volume finance, and what the sources warn against

| Practice | Verified lesson | Practical consequence for a Paytm proposal |
|---|---|---|
| **Deterministic tools over model-written business logic** | Nubank replaces a brittle three-tool chain with one composite tool; DoorDash validates every MCP call in code. [2], 23 Mar 2026; [3], 24 Jul 2026. | The LLM selects intent. It cannot alter eligibility logic, refund arithmetic, account scope, or payment state transitions. |
| **Evidence before eloquence** | Databricks links diagnoses to logs/metrics/deploys; Moneybot’s bug was a plausible account-specific claim without tool evidence. [26], 24 Aug 2026; [8], 28 Aug 2026. | Every balance, settlement, or offer claim must be grounded in an authorized result with freshness metadata. |
| **Reversible autonomy first** | Block keeps merges and ticket closure human; Figma prefers read-heavy investigations and draft fixes. [8], 28 Aug 2026; [4], 29 Jul 2026. | Begin with preparation, reconciliation, and suggestions. Explicit approval remains necessary for consequential writes. |
| **Safety is not an average** | AWS makes safety an independent floor and enforces policy externally. [20], 26 Aug 2026. | A fast, helpful agent cannot earn permission to violate consent because its overall score is high. |
| **Memory is a typed data product** | Figma’s precedent/policy conflation caused unwanted behavior; DoorDash distinguishes ephemeral intent from durable preference. [4], 29 Jul 2026; [23], 18 Jun 2026. | Keep ledger facts, policy, inference, and merchant statements separate. Provide correction and deletion paths. |
| **Payment guarantees cannot be borrowed from an agent framework** | Razorpay explicitly lists unfinished idempotency and DB/Kafka atomicity after its messaging redesign. [9], 7 Sep 2026. | Do not claim exactly-once payment execution because a workflow has durable chat history. |
| **Context and reuse before customization** | Stripe’s earlier thousands of microagents became hard to maintain; Uber controls context and tool discovery; Meta shares tools across skills. [5], 30 Jul 2026; [21], 27 Aug 2026; [28], 16 Apr 2026. | One governed substrate plus narrow domain skills is a stronger design than many independent bots. |
| **Outcome metrics, not leaderboard accuracy** | Uber measures completed-task cost; Netflix shows a polished causal analysis can overstate effects; PayPal warns cross-sell effects do not add. [21], 27 Aug 2026; [27], 8 Jun 2026; [17], 14 Feb 2025. | Evaluate safe completion, real engagement increment, margin, and complaints—not merely response ratings or raw transaction growth. |
| **Status discipline prevents hype** | Google Executor is preview, OKF examples are PoCs, Razorpay Oncall is shadow mode, and PayPal’s graph model is not yet production in its December article. [18] [1] [10] [34] | Label prototype, experiment, pilot, and production clearly. Do not convert intended scale into measured adoption. |

## Remaining scope and evidence gaps

**Robinhood:** the supplied overflow URL resolves to a live Robinhood newsroom rather than an accessible engineering-article index when opened on 12 December 2026. It is not counted among the 18 verified engineering-blog companies. Plaid is absent from the supplied list, so it was not added to scope. [35]

**Production credit and voice:** the strongest primary evidence here concerns deployed sequence models, risk systems, commerce agents, support/investigation workflows, and internal agent platforms. Nubank’s platform article discusses monthly decisions, and Grab’s embedding article describes daily batch refreshes. This report therefore does not claim that these sources establish real-time loan underwriting from every incoming transaction. It also does not establish a measured multilingual merchant-voice production system on Paytm Soundbox hardware. [7] [12]

**Published metrics:** PayPal’s MCP/toolkit posts and Google’s OKF examples publish features and architecture rather than adoption or financial-impact metrics. Grab’s headline accuracy lacks a disclosed denominator. Several Razorpay figures are explicitly unverified in the original article. These gaps cannot be filled by copying unrelated customer-base or infrastructure-scale figures. [15] [16] [1] [11] [9]

**Paytm implementation permissions:** current wallet availability, lending/insurance authorizations, live merchant APIs, consent requirements, and Soundbox capabilities are outside this file-specific scope. The proposal designs above depend on validation by the hackathon/company research stream. They are not claims of legal permission or existing Paytm functionality.

## References

[1]: https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals "Google Cloud — Open Knowledge format v0.2 tackles agentic trust — 24 July 2026"
[2]: https://building.nubank.com/building-ai-agents-for-131-million-customers "Nubank — Building AI agents for 131 million customers — 23 March 2026; live site redirects to building.nu.com"
[3]: https://careersatdoordash.com/blog/building-ask-doordash-part-four-a-platform-for-building_and_evolving_agents/ "DoorDash — Building Ask DoorDash Part 4: A Platform for Building and Evolving Agents — 24 July 2026"
[4]: https://www.figma.com/blog/how-we-secure-figmas-internal-systems-with-agents/ "Figma — How we secure Figma’s internal systems with agents — 29 July 2026"
[5]: https://stripe.dev/blog/meet-stripes-knowledge-ai-platform "Stripe engineering — Meet Stripe’s Knowledge AI Platform — 30 July 2026"
[6]: https://stripe.com/blog/using-ai-optimize-payments-performance-payments-intelligence-suite "Stripe — Using AI to optimize payments performance with the Payments Intelligence Suite — 15 May 2025"
[7]: https://building.nubank.com/foundation-models-ai-nubank-transformation "Nubank — Building Foundation Models into Nubank’s AI Platform — 11 June 2025"
[8]: https://engineering.block.xyz/blog/autohealing-moneybot "Block engineering — Autohealing Moneybot — 28 August 2026"
[9]: https://engineering.razorpay.com/tryst-with-kafka-2f5cef766c45 "Razorpay engineering — Five Years of Kafka at Razorpay’s UPI Switch — 7 September 2026"
[10]: https://engineering.razorpay.com/razorpay-oncall-agent-from-30-minute-investigations-to-90-second-ai-analysis-5be7bcc461a4 "Razorpay engineering — Razorpay Oncall Agent: From 30-Minute Investigations to 90-Second AI Analysis — page date 29 April 2026"
[11]: https://engineering.grab.com/introducing-the-sop-drive-llm-agent-framework "Grab engineering — Introducing the SOP-driven LLM agent frameworks — 25 April 2025"
[12]: https://engineering.grab.com/user-foundation-models-for-grab "Grab engineering — User foundation models for Grab — 26 September 2025"
[13]: https://medium.com/mercadolibre-tech/agentic-ides-and-model-context-protocol-applied-to-mercado-pago-fa47429894a9 "Mercado Libre technology — Agentic IDEs and Model Context Protocol applied to Mercado Pago — 5 May 2025"
[14]: https://medium.com/mercadolibre-tech/security-at-scale-preventing-thousands-of-vulnerabilities-without-developer-friction-b991d049c543 "Mercado Libre technology — Security at scale: Preventing thousands of vulnerabilities without developer friction — 6 January 2026"
[15]: https://medium.com/paypal-tech/paypal-begins-rollout-of-mcp-servers-to-accelerate-agentic-commerce-ad560a1315ec "PayPal Technology Blog — PayPal Begins Rollout of MCP Servers to Accelerate Agentic Commerce — 4 April 2025"
[16]: https://medium.com/paypal-tech/the-following-is-a-repost-from-the-paypal-developer-blog-a6d90e2b0f39 "PayPal Technology Blog — PayPal Releases Agentic Toolkit to Accelerate Commerce — 14 April 2025"
[17]: https://medium.com/paypal-tech/estimating-incremental-lift-in-customer-value-delta-cv-using-synthetic-control-522be5e3da3a "PayPal Technology Blog — Estimating Incremental Lift in Customer Value using Synthetic Control — 14 February 2025"
[18]: https://cloud.google.com/blog/products/ai-machine-learning/agent-executor-googles-distributed-agent-runtime "Google Cloud — Introducing Agent Executor, Google’s distributed Agent Runtime — 20 May 2026"
[19]: https://cloud.google.com/blog/products/databases/how-spanner-graph-detects-google-ads-fraud-and-abuse "Google Cloud — How Spanner Graph detects ads fraud and abuse at Google at multi-billion node scale — 20 November 2026"
[20]: https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/ "AWS Architecture Blog — Closing the AI agent trust gap with graduated autonomy — 26 August 2026"
[21]: https://www.uber.com/us/en/blog/efficient-software-factory/ "Uber engineering — Running a Software Factory Efficiently at Uber Scale — 27 August 2026"
[22]: https://www.uber.com/us/en/blog/designing-mcp-gateway/ "Uber engineering — Designing MCP Gateway Uber’s MCP Management Platform — 1 October 2026"
[23]: https://careersatdoordash.com/blog/building-ask-doordash-part-two-intelligence/ "DoorDash — Building Ask DoorDash Part 2: Intelligence — 18 June 2026"
[24]: https://shopify.engineering/under-the-river "Shopify engineering — Under the River — 28 May 2026"
[25]: https://shopify.engineering/gisting "Shopify engineering — Gisting: Compressing LLM Agent context to increase throughput and reduce cost — 19 August 2026"
[26]: https://www.databricks.com/blog/how-databricks-uses-ai-accelerate-incident-investigation "Databricks engineering — How Databricks Uses AI to Accelerate Incident Investigation — 24 August 2026"
[27]: https://netflixtechblog.com/a-human-augmenting-agentic-workflow-for-causal-inference-4623f0a9c5af "Netflix TechBlog — A Human-Augmenting Agentic Workflow for Causal Inference — 8 June 2026"
[28]: https://engineering.fb.com/2026/04/16/developer-tools/capacity-efficiency-at-meta-how-unified-ai-agents-optimize-performance-at-hyperscale/ "Meta engineering — Capacity Efficiency at Meta: How Unified AI Agents Optimize Performance at Hyperscale — 16 April 2026"
[29]: https://vercel.com/blog/how-ai-gateway-runs-on-fluid-compute "Vercel engineering — How AI Gateway runs on Fluid compute — 6 November 2025"
[30]: https://vercel.com/blog/the-end-of-credential-sprawl-for-agents "Vercel — The end of credential sprawl for agents — 25 August 2026"
[31]: https://www.coinbase.com/blog/ceecil-engineering-a-support-teammate-with-human-memory "Coinbase engineering — CEEcil: engineering a support teammate with human memory — 28 August 2026"
[32]: https://building.nubank.com/defining-an-interface-between-transaction-data-and-foundation-models "Nubank — Defining an Interface Between Transaction Data and Foundation Models — 22 April 2025"
[33]: https://cloud.google.com/blog/products/identity-security/verifiable-trust-in-the-ai-era-whats-new-in-confidential-computing "Google Cloud — Verifiable, private AI: Google Cloud expands Confidential Computing frontiers — 23 June 2026"
[34]: https://newsroom.paypal-corp.com/2026-12-07-At-NVIDIA-GTC-PayPal-Highlights-AI-Innovation-to-Fight-Fraud "PayPal corporate newsroom — At NVIDIA GTC, PayPal Highlights AI Innovation to Fight Fraud — displayed date 3 December 2026; URL date 7 December 2026"
[35]: https://robinhood.engineering/ "Supplied Robinhood engineering URL — resolved to Robinhood newsroom when opened 12 December 2026"
