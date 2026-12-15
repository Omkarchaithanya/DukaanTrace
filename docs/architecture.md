# Paytm Bahi-Sakshi · Phase 0 architecture for approval

The engineering decision is to keep the local FastAPI/SQLite application, Vite/React client and ReportLab renderer. Isolate one component in a different operating-system security context: the parser that touches untrusted documents. Run all monetary operations in Python integer paise, with Z3 integer constraints for policy evaluation. Keep LangGraph on the trusted side for resumable intake. The [PID](prd.md) defines the product scope and the [delivery plan](../implementation_plan.md) defines the release gates.

## Baseline and target

The checkout already contains a working ledger, SQLite immutability triggers, Merkle verifier, synthetic rule register, upload and settlement paths, PDF/JSON exports, evidence passport and five frontend views. The current Python environment is 3.13. Target 3.12 requires a clean dependency rehearsal. The scanner currently runs within the API process. Durable LangGraph checkpoints, enforced OS separation, reviewed policy wording and witnessed human rule sign-off are pending. Existing tests are evidence only for the behaviors they exercise.

```text
paytm/
  AGENTS.md                         I1–I10
  .env.example
  implementation_plan.md
  docs/{prd,architecture,SKILLS_INVENTORY}.md
  backend/app/
    main.py                         FastAPI, dependencies and lifespan
    config.py                       trusted server settings
    db.py                           database schema and migrations
    money.py                        integer validation, display
    pii_redactor.py                 local redaction
    models/schemas.py               Pydantic v2 wire contracts
    routers/api.py                  session, consent and object scope
    ledger/service.py               sole confirmed-entry writer and verifier
    webhooks/service.py             settlement receipts
    policy_z3/{engine,rules}.py     versioned rules and proof trace
    quarantine/scanner.py           parser logic
    quarantine/worker.py            proposed one-shot restricted process
    perception/adapters.py          fixture, optional OCR and ASR
    agent_graph/workflow.py         proposed graph, interrupts, checkpoints
    dossier/{exporter,provenance}.py
    demo_workspace.py               disposable judge sessions
  backend/tests/                    backend and isolation gates
  frontend/src/{App.tsx,api.ts,types.ts,index.css}
  frontend/src/components/          Bahi, Intake, Counterfoil, Policy, Replay, Passport
  frontend/tests/                   browser interaction and layout gates
  demo_assets/                      proposed synthetic documents and speech samples
  evals/{run_evals.py,latest_report.json}
  data/                             local demo persistence
  DEMO_RUNBOOK.md                   planned offline rehearsal guide
```

## Who can do what?

```mermaid
flowchart LR
  U[Merchant browser] -->|Session and explicit gestures| A[Trusted FastAPI]
  A -->|Purpose check, bounded bytes| Q[Restricted parser OS identity]
  Q -->|Bounded typed candidates or rejection| A
  A --> G[Trusted LangGraph and private checkpoint DB]
  G -->|Pause for correction or confirmation| U
  A -->|Authenticated resume| G
  G -->|Reviewed revision and consent| W[Deterministic writer]
  W --> D[(Merchant-scoped SQLite)]
  D -->|Read-only snapshot| Z[Z3 policy evaluator]
  D -->|Read-only snapshot| E[Manifest and ReportLab]
  Z --> E
  A -->|Approved manifest| E
  E -->|Local submission command| W
  A -->|Optional consented redacted text| V[Provider adapter]
  V -->|Untrusted candidate fields| G
```

The API owns the original bytes and derives the merchant from the session. Check media magic, size (10 MiB), consent and byte digest before scheduling. Bound decoded pixels, pages, CPU time, RAM and IPC output. On Windows launch the parser under a restricted identity/AppContainer, deny the database directory, policy bundle, checkpoint, parent home and network by ACL/capability, inherit only the input/output pipes, and use an empty private working directory with a job limit. Package only parser dependencies for that identity. The worker receives no provider key, path chosen by the browser or callable tools. On unsupported hosts use a labelled fixture/manual adapter until the confinement checks pass.

Pre-scan document structure and post-scan extracted text for suspicious instructions and hidden content. Record a rejection code and evidence digest with no raw prompt in the audit log. Treat every scalar from extraction as untrusted, even on a clean scan. The internal adapter may send redacted text only after explicit inference consent. Raw image or audio with unverified redaction stays local. A quarantine failure terminates intake. This design holds even when the scanner misses something, because issuing a ledger command requires a separate authenticated merchant action.

## Storage contract

Proposed clean-database SQLite DDL below. The five named relations have separate purposes. A receipt proves a delivery, a ledger row proves a confirmation, and a counterfoil binds the row to the chain. Use one writer connection per transaction, a bounded busy timeout, foreign keys on every connection and a read transaction for each coherent export. All confirmed entries carry positive INR minor units. A reversal subtracts from the referenced class. A correction replaces the *remaining* declared value of its linked item in the projection and consumes that revision. The writer rejects a second conflicting correction, a reversal above remaining value, a forward/cross-merchant link or an aggregate exceeding the wire limit.

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE merchants(
 merchant_id TEXT PRIMARY KEY, display_name TEXT NOT NULL,
 sum_insured_paise INTEGER NOT NULL CHECK(sum_insured_paise BETWEEN 0 AND 9007199254740991)
) STRICT;
CREATE TABLE consent_records(
 merchant_id TEXT NOT NULL REFERENCES merchants, revision INTEGER NOT NULL CHECK(revision>0),
 purpose TEXT NOT NULL CHECK(purpose IN('intake','external_inference','export','queue')),
 granted INTEGER NOT NULL CHECK(granted IN(0,1)), actor TEXT NOT NULL,
 notice_version TEXT NOT NULL, occurred_at TEXT NOT NULL,
 PRIMARY KEY(merchant_id,revision)
) STRICT;
CREATE TABLE evidence_assets(
 merchant_id TEXT NOT NULL REFERENCES merchants, evidence_id TEXT NOT NULL,
 safe_name TEXT NOT NULL, media_type TEXT NOT NULL, byte_size INTEGER NOT NULL CHECK(byte_size>=0),
 digest TEXT NOT NULL CHECK(length(digest)=64), source TEXT NOT NULL, received_at TEXT NOT NULL,
 PRIMARY KEY(merchant_id,evidence_id)
) STRICT;
CREATE INDEX evidence_content ON evidence_assets(merchant_id,digest);
CREATE TABLE source_documents(
 merchant_id TEXT NOT NULL, evidence_id TEXT NOT NULL, original_bytes BLOB NOT NULL,
 PRIMARY KEY(merchant_id,evidence_id),
 FOREIGN KEY(merchant_id,evidence_id) REFERENCES evidence_assets
) STRICT;
CREATE TABLE candidates(
 merchant_id TEXT NOT NULL, candidate_id TEXT NOT NULL, evidence_id TEXT NOT NULL,
 revision INTEGER NOT NULL CHECK(revision>=1), thread_id TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN('pending','abstained','confirmed','rejected')),
 fields_json TEXT NOT NULL CHECK(json_valid(fields_json)),
 provenance_json TEXT NOT NULL CHECK(json_valid(provenance_json)),
 PRIMARY KEY(merchant_id,candidate_id),
 FOREIGN KEY(merchant_id,evidence_id) REFERENCES evidence_assets
) STRICT;
CREATE TABLE upload_receipts(
 merchant_id TEXT NOT NULL REFERENCES merchants, idempotency_key TEXT NOT NULL,
 payload_hash TEXT NOT NULL CHECK(length(payload_hash)=64), receipt_json TEXT NOT NULL,
 PRIMARY KEY(merchant_id,idempotency_key)
) STRICT;
CREATE TABLE settlement_webhooks(
 merchant_id TEXT NOT NULL REFERENCES merchants, event_id TEXT NOT NULL, utr TEXT NOT NULL,
 amount_paise INTEGER NOT NULL CHECK(amount_paise BETWEEN 1 AND 9007199254740991),
 currency TEXT NOT NULL CHECK(currency='INR'), status TEXT NOT NULL CHECK(status IN('PENDING','SETTLED')),
 idempotency_key TEXT NOT NULL, payload_hash TEXT NOT NULL CHECK(length(payload_hash)=64),
 receipt_json TEXT NOT NULL, received_at TEXT NOT NULL,
 PRIMARY KEY(merchant_id,event_id), UNIQUE(merchant_id,idempotency_key)
) STRICT;
CREATE TABLE bahi_entries(
 merchant_id TEXT NOT NULL REFERENCES merchants, entry_id TEXT NOT NULL,
 seq_no INTEGER NOT NULL CHECK(seq_no>0), candidate_id TEXT NOT NULL, revision INTEGER NOT NULL,
 entry_type TEXT NOT NULL CHECK(entry_type IN('ADD_STOCK','ADD_ASSET','REVERSAL','CORRECTION')),
 item_class TEXT NOT NULL CHECK(item_class IN('stock','equipment')),
 amount_paise INTEGER NOT NULL CHECK(amount_paise BETWEEN 1 AND 9007199254740991),
 currency TEXT NOT NULL CHECK(currency='INR'), fields_json TEXT NOT NULL CHECK(json_valid(fields_json)),
 prior_entry_hash TEXT, evidence_id TEXT NOT NULL, evidence_digest TEXT NOT NULL CHECK(length(evidence_digest)=64),
 settlement_utr TEXT, consent_revision INTEGER NOT NULL, consent_ts TEXT NOT NULL,
 confirmed_by TEXT NOT NULL, prev_hash TEXT NOT NULL CHECK(length(prev_hash)=64),
 payload_digest TEXT NOT NULL CHECK(length(payload_digest)=64), entry_hash TEXT NOT NULL CHECK(length(entry_hash)=64),
 CHECK((entry_type IN('REVERSAL','CORRECTION'))=(prior_entry_hash IS NOT NULL)),
 PRIMARY KEY(merchant_id,entry_id), UNIQUE(merchant_id,entry_hash),
 UNIQUE(merchant_id,seq_no), UNIQUE(merchant_id,candidate_id),
 FOREIGN KEY(merchant_id,candidate_id) REFERENCES candidates,
 FOREIGN KEY(merchant_id,evidence_id) REFERENCES evidence_assets,
 FOREIGN KEY(merchant_id,prior_entry_hash) REFERENCES bahi_entries(merchant_id,entry_hash),
 FOREIGN KEY(merchant_id,consent_revision) REFERENCES consent_records
) STRICT;
CREATE TABLE merkle_counterfoils(
 merchant_id TEXT NOT NULL, entry_id TEXT NOT NULL, merkle_root TEXT NOT NULL CHECK(length(merkle_root)=64),
 seal_version TEXT NOT NULL, PRIMARY KEY(merchant_id,entry_id),
 FOREIGN KEY(merchant_id,entry_id) REFERENCES bahi_entries
) STRICT;
CREATE TABLE approvals(
 merchant_id TEXT NOT NULL, approval_id TEXT NOT NULL, purpose TEXT NOT NULL CHECK(purpose IN('export','queue')),
 consent_revision INTEGER NOT NULL, policy_version TEXT NOT NULL, merkle_root TEXT NOT NULL,
 total_declared_stock_paise INTEGER NOT NULL CHECK(total_declared_stock_paise>=0),
 approval_token TEXT NOT NULL CHECK(length(approval_token)=64), manifest_hash TEXT NOT NULL,
 manifest_json TEXT NOT NULL CHECK(json_valid(manifest_json)), actor TEXT NOT NULL,
 session_binding TEXT NOT NULL, approved_at TEXT NOT NULL, expires_at TEXT NOT NULL,
 PRIMARY KEY(merchant_id,approval_id),
 FOREIGN KEY(merchant_id,consent_revision) REFERENCES consent_records
) STRICT;
CREATE TABLE broker_dossier_queue(
 merchant_id TEXT NOT NULL, dossier_id TEXT NOT NULL, approval_id TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status='MOCK_QUEUED'), queued_at TEXT NOT NULL,
 PRIMARY KEY(merchant_id,dossier_id), UNIQUE(merchant_id,approval_id),
 FOREIGN KEY(merchant_id,approval_id) REFERENCES approvals
) STRICT;
CREATE TABLE workflow_events(
 merchant_id TEXT NOT NULL REFERENCES merchants, thread_id TEXT NOT NULL,
 event_no INTEGER NOT NULL, event_json TEXT NOT NULL CHECK(json_valid(event_json)),
 PRIMARY KEY(merchant_id,thread_id,event_no)
) STRICT;
CREATE TABLE audit_events(
 audit_id TEXT PRIMARY KEY, merchant_id TEXT NOT NULL REFERENCES merchants, actor TEXT NOT NULL,
 action TEXT NOT NULL, entity_id TEXT NOT NULL, outcome TEXT NOT NULL,
 correlation_id TEXT NOT NULL, occurred_at TEXT NOT NULL
) STRICT;
CREATE TRIGGER bahi_entries_no_update BEFORE UPDATE ON bahi_entries
BEGIN SELECT RAISE(ABORT,'append-only bahi_entries'); END;
CREATE TRIGGER bahi_entries_no_delete BEFORE DELETE ON bahi_entries
BEGIN SELECT RAISE(ABORT,'append-only bahi_entries'); END;
CREATE TRIGGER merkle_counterfoils_no_update BEFORE UPDATE ON merkle_counterfoils
BEGIN SELECT RAISE(ABORT,'append-only merkle_counterfoils'); END;
CREATE TRIGGER merkle_counterfoils_no_delete BEFORE DELETE ON merkle_counterfoils
BEGIN SELECT RAISE(ABORT,'append-only merkle_counterfoils'); END;
CREATE TRIGGER consent_records_no_update BEFORE UPDATE ON consent_records
BEGIN SELECT RAISE(ABORT,'append-only consent_records'); END;
CREATE TRIGGER consent_records_no_delete BEFORE DELETE ON consent_records
BEGIN SELECT RAISE(ABORT,'append-only consent_records'); END;
CREATE TRIGGER settlement_webhooks_no_update BEFORE UPDATE ON settlement_webhooks
BEGIN SELECT RAISE(ABORT,'append-only settlement_webhooks'); END;
CREATE TRIGGER settlement_webhooks_no_delete BEFORE DELETE ON settlement_webhooks
BEGIN SELECT RAISE(ABORT,'append-only settlement_webhooks'); END;
CREATE TRIGGER approvals_no_update BEFORE UPDATE ON approvals
BEGIN SELECT RAISE(ABORT,'append-only approvals'); END;
CREATE TRIGGER approvals_no_delete BEFORE DELETE ON approvals
BEGIN SELECT RAISE(ABORT,'append-only approvals'); END;
CREATE TRIGGER broker_dossier_queue_no_update BEFORE UPDATE ON broker_dossier_queue
BEGIN SELECT RAISE(ABORT,'append-only broker_dossier_queue'); END;
CREATE TRIGGER broker_dossier_queue_no_delete BEFORE DELETE ON broker_dossier_queue
BEGIN SELECT RAISE(ABORT,'append-only broker_dossier_queue'); END;
CREATE TRIGGER audit_events_no_update BEFORE UPDATE ON audit_events
BEGIN SELECT RAISE(ABORT,'append-only audit_events'); END;
CREATE TRIGGER audit_events_no_delete BEFORE DELETE ON audit_events
BEGIN SELECT RAISE(ABORT,'append-only audit_events'); END;
CREATE TRIGGER upload_receipts_no_update BEFORE UPDATE ON upload_receipts
BEGIN SELECT RAISE(ABORT,'append-only upload_receipts'); END;
CREATE TRIGGER upload_receipts_no_delete BEFORE DELETE ON upload_receipts
BEGIN SELECT RAISE(ABORT,'append-only upload_receipts'); END;
CREATE TRIGGER workflow_events_no_update BEFORE UPDATE ON workflow_events
BEGIN SELECT RAISE(ABORT,'append-only workflow_events'); END;
CREATE TRIGGER workflow_events_no_delete BEFORE DELETE ON workflow_events
BEGIN SELECT RAISE(ABORT,'append-only workflow_events'); END;
```

**Migration and verification.** Keep historical v1 records and verifiers. Snapshot the old DB, verify it, record its head, and rehearse import in a separate file before switching. Map legacy settlement_events to settlement_webhooks and embedded roots to counterfoils. Carry the original bytes and v1 canonical payload unchanged. Historic manual entries can lack evidence, candidate and granular consent. Retain them in a read-only v1 archive with an explicit provenance gap, and display a separately versioned chain for new records. Never invent consent or silently reseal history. Old approvals cannot authorize the new schema. Roll back by switching the database pointer before accepting new writes. After new writes, preserve both histories and reconcile them explicitly.

**Seal format.** v1 uses UTF-8, lowercase SHA-256 hex, canonical JSON with sorted keys, compact separators and literal Unicode. Its payload covers merchant_id, entry_type, amount_paise, currency, supplier_name, item_summary, invoice_date and prior_entry_hash (empty string for absent). Genesis is 64 zeros. Hash the UTF-8 fields prev_hash, payload_digest, evidence_digest, settlement_utr (or empty) and consent_ts joined by a literal vertical bar. Merkle leaves are the ordered entry hashes. Pair adjacent lowercase hex strings, duplicate the final leaf at odd widths and hash each concatenation until one remains. A single leaf is its own root.

The proposed v2 uses the same chain and Merkle functions. Its canonical payload covers **all** bahi_entries columns except the three computed hashes, with fields_json embedded as a parsed object, absent values as JSON null, canonical UTC timestamp and a constant seal_version. The writer constructs the object from validated persisted fields. Original evidence digest is SHA-256 of received bytes. Manual evidence is a labelled canonical merchant statement with its own bytes. Verify sequence, prior links, recomputed payload, original bytes and every root in sequence order. Distinguish retained evidence unavailable from digest mismatch. Compare to the previously exported head to detect suffix truncation. A local administrator who rewrites the entire store and every local anchor can defeat purely local verification.

For a digit-tamper demo, build an isolated SQLite verification copy with one altered amount and the original hashes while populating it, activate immutability triggers, and run the normal verifier on that copy. Record expected and observed hash, first failing entry and category (payload/evidence/link/root). A digest alone cannot identify the changed scalar without an independent original. The control never modifies a confirmed record in the merchant database.

## REST and SSE contract for implementation

Base path `/api/v1`. This is the proposed contract. Existing v1 clients need a coordinated frontend migration for required digests and authenticated approval. The strict contracts below cover the five acts. Maintain the existing counterfoil routes and response shapes during migration. All reads and writes use the same scoped HttpOnly session, same-origin requests and object authorization. State-changing browser requests require a validated Origin and CSRF token. Reject foreign object IDs as 404. Session absence is 401, missing consent 403, stale revision/digest conflict 409, oversized input 413, unsupported media 415, invalid fields 422 and unavailable worker/solver 503. An indeterminate solver never becomes a successful proof.

Pydantic v2 definitions below extend the existing response models in `backend/app/models/schemas.py`. Dates in JSON are ISO dates, timestamps UTC with offset. Returned IDs are opaque strings. `extra="forbid"` applies to every input. Confidence scores are dimensionless. Monetary JSON integers fit the exact integer range of the TypeScript UI; formatting uses the server's Indian grouping.

```python
from datetime import date, datetime
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from backend.app.models.schemas import BahiEntryOut, ChainVerifyResponse, ClauseCitation, PolicyEvalResponse, SettlementWebhookResponse

class Wire(BaseModel):
    model_config = ConfigDict(extra="forbid")

Money = Annotated[StrictInt, Field(ge=0, le=9007199254740991)]
PositiveMoney = Annotated[StrictInt, Field(gt=0, le=9007199254740991)]
Hash = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Key = Annotated[str, Field(min_length=4, max_length=128)]
Purpose = Literal["intake","external_inference","export","queue"]

class Consent(Wire):
    purpose: Purpose
    granted: bool
    notice_version: str

class ConsentReceipt(Consent):
    revision: int
    occurred_at: datetime

class Draft(Wire):
    entry_type: Literal["ADD_STOCK","ADD_ASSET","REVERSAL","CORRECTION"]
    item_class: Literal["stock","equipment"] | None = None
    amount_paise: PositiveMoney | None = None
    currency: Literal["INR"] = "INR"
    supplier_name: str | None = None
    item_summary: str | None = None
    invoice_date: date | None = None
    gstin: str | None = None
    prior_entry_hash: Hash | None = None
    settlement_utr: str | None = None

class Review(Wire):
    candidate_id: str
    revision: int
    fields: Draft
    missing_facts: list[str]
    confidence: dict[str, Annotated[float, Field(ge=0, le=1)]]
    question: str | None
    state: Literal["pending","abstained","confirmed","rejected"]

class Intake(Wire):
    thread_id: str
    evidence_id: str
    payload_hash: Hash
    replayed: bool

class Case(Wire):
    thread_id: str
    status: Literal["received","processing","review","blocked","complete","failed"]
    candidates: list[Review]

class Transcript(Wire):
    locale: Literal["hi-IN","kn-IN","en-IN"]
    transcript: str
    source: Literal["sample","merchant_transcript","local_asr"]

class Revision(Wire):
    candidate_id: str
    revision: int
    fields: Draft

class Confirm(Wire):
    candidate_id: str
    revision: int
    confirm: Literal[True]

class Settlement(Wire):
    utr: Annotated[str, Field(min_length=6,max_length=64)]
    amount_paise: PositiveMoney
    currency: Literal["INR"]
    status: Literal["SETTLED","PENDING"]
    idempotency_key: Key
    payload_hash: Hash

class Scenario(Wire):
    peril: str | None = None
    location_type: str | None = None
    asset_owner: str | None = None
    item_class: str | None = None
    loss_paise: Money | None = None
    question: str | None = None

class Proof(PolicyEvalResponse):
    status: Literal["COVERED","PARTIAL","EXCLUDED","ABSTAIN"]
    snapshot_root: Hash
    reason_code: str

class Selection(Wire):
    purpose: Literal["queue","export"]
    entry_ids: list[str]
    scenario: Scenario

class Preview(Wire):
    selection: Selection
    manifest_hash: Hash
    approval_token: Hash
    snapshot_root: Hash
    policy_version: str
    total_declared_stock_paise: Money
    consent_revision: int
    proof: Proof

class Approve(Wire):
    selection: Selection
    manifest_hash: Hash
    approval_token: Hash
    consent_revision: int
    confirm: Literal[True]

class Permit(Wire):
    approval_id: str
    approval_token: Hash

class QueueReceipt(Wire):
    dossier_id: str
    status: Literal["MOCK_QUEUED"]
    replayed: bool

class Progress(Wire):
    event_no: int
    thread_id: str
    status: Literal["received","processing","review","blocked","complete","failed"]
    candidate_id: str | None
    revision: int | None
    reason_code: str | None
```

| Method and route | Input → success |
|---|---|
| POST /merchant/consent | Consent → 200 ConsentReceipt. Append latest purpose decision in server scope. |
| POST /evidence/upload | multipart file, idempotency_key: Key, payload_hash: Hash → 202 Intake or 200 original receipt with replayed=true. Hash exact file bytes. |
| POST /evidence/voice | Transcript with Idempotency-Key and X-Payload-Hash headers → 202 Intake or 200 replay. For audio use the upload route with a supported audio media type and local transcription. |
| GET /intake/{thread_id} | → 200 Case, including both candidates in a purchase-and-return transcript. |
| POST /intake/{thread_id}/clarify | Revision → 200 Case. Increment expected revision, revalidate material fields and stop for confirmation. |
| POST /evidence/confirm | Confirm → 200 BahiEntryOut. Repeated confirmation of the same committed revision returns the same entry. |
| GET /intake/{thread_id}/events | Last-Event-ID optional → 200 text/event-stream; event type progress, id decimal event_no, data one JSON Progress per event. |
| POST /webhooks/paytm-settlement | Settlement → 200 SettlementWebhookResponse. Receipt preserves event_id and amount. |
| GET /ledger/verify | → 200 ChainVerifyResponse even when integrity fails. |
| POST /demo/tamper-digit | Empty body, scoped disposable demo session → 200 ChainVerifyResponse for the corrupted copy. |
| POST /policy/evaluate | Scenario → 200 Proof including minimal missing_facts and null payout on ABSTAIN; status equals verdict. |
| POST /dossier/preview | Selection → 200 Preview. Show the evidence, scope, version and exact figures before approval. |
| POST /dossier/approve | Approve → 201 Permit after a fresh session-bound merchant gesture and snapshot comparison. |
| POST /dossier/export.pdf and /dossier/export.json | Permit → 200 application/pdf or application/json attachment, private/no-store. |
| POST /dossier/submit-pibpl | Permit → 200 QueueReceipt. Unique approved submission. |

Legacy GET export must enforce the same approval record and purpose; migrate token-bearing query strings to POST bodies. Existing Bahi, ledger, audit and passport read APIs retain their current models. For an exact duplicate preserve the original business receipt and change only the replay flag. Hash canonical JSON for transcript and settlement, excluding idempotency_key, payload_hash and transport headers. Validate supplied hashes before lookup. Return 422 on mismatch with received bytes, 409 on existing key with a different valid digest. New key with the same document digest opens duplicate review and cannot automatically add stock again. Settlement transitions for one UTR affect its payment-event history only.

Persist intake and a received event atomically; a recovery loop can pick up stranded jobs. SSE reconnect resumes strictly after Last-Event-ID, filtered by merchant and thread, with a heartbeat comment every 15 seconds. Send 409 for an invalid/ahead cursor or 410 for expired history; client fetches Case again. Events carry no raw evidence. Send a final blocked, failed or complete event before closing the stream.

## Durable intake and human confirmation

```text
START → quarantine_scan ─reject→ blocked + audit → END
             ↓ pass
         extract_evidence → reconcile_utr_and_dedupe → confidence_gate
                                                           ├─ uncertain → interrupt(clarify)
                                                           │              → revalidate ↺
                                                           └─ ready → interrupt(confirm)
                                                                       ├─ decline → END
                                                                       └─ accept → deterministic_commit → END
```

Store sanitized state in a SQLite LangGraph checkpointer. State includes scoped thread, evidence ID/digest, candidates with per-field origin, revision, duplicate match, unresolved questions and action receipt. Use a stable scoped thread_id and Command(resume=...) after rechecking ownership. No raw attachments or credentials go into checkpoints. Confidence below the proposed 0.90 threshold on amount, date, item or applicable GSTIN, missing material fields, ambiguous linked reversal or a duplicate enters clarification. A corrected field records merchant provenance. Allow an explicit “not applicable” GSTIN only where the document type permits. A successful clarification never implies permission to append. A declined confirmation marks the candidate rejected.

Treat a candidate revision, a confirmed Bahi entry, a settlement receipt and an approved dossier as distinct records with separate owners. The graph owns a candidate until the merchant accepts it. The ledger owns the sealed entry thereafter. A payment reference can link them without conveying inventory ownership.

On resume, LangGraph can re-enter a node. Keep side effects out of interrupt nodes. Use BEGIN IMMEDIATE to recheck consent and candidate revision, resolve remaining reversible amount, append entry, counterfoil, receipt and audit, mark confirmed, and commit. A crash before commit rolls everything back. A crash after commit replays the unique candidate receipt. Publish the committed workflow transition in that transaction; replay it to repair checkpoints on restart. A client cannot submit a raw commit command, select a merchant or override a root. [LangGraph interrupt and replay semantics](https://docs.langchain.com/oss/python/langgraph/interrupts)

## Z3 rule and source register

The following is the existing **synthetic** register with proposed executable predicates. Its document_id is `IRDAI-BSUS-DEMO-WORDING-2026`, policy_version `BSUS-DEMO-2026.2`. The identifier is historical and conveys no regulatory endorsement. Page/section refer to synthetic chunks. Hash is the first 16 lowercase hex digits of SHA-256 over the UTF-8 string document_id|policy_version|clause_id|chunk_text. Preserve this format for older passports. Use full SHA-256 plus PDF edition and reviewer attestation for any new published-wording register.

| Clause ID | Demo page | Demo section | Chunk hash | Proposed check |
|---|---:|---|---|---|
| BSUS-R01 | 1 | Sec 1.1 — Enterprise Eligibility | 6cc22a6d2adf32dd | Check enterprise inception value at one location; version the corrected five-crore threshold. Unknown inception value in a reviewed scenario -> ABSTAIN. |
| BSUS-R02 | 3 | Sec 2.1(a) — Fire & Lightning | 13d1f0c7a6f34814 | Map confirmed fire/lightning to the named synthetic peril. |
| BSUS-R03 | 3 | Sec 2.1(b) — Storm, Flood & Inundation | 1b186f35052a2a95 | Map confirmed flood/inundation at the declared premises. |
| BSUS-R04 | 4 | Sec 2.1(c) — Electrical Short-Circuit / Impact | 07eb9918101e0101 | Clarify the damaged object and whether fire spread. Equipment-only short-circuit is outside this illustrative stock scenario. |
| BSUS-R05 | 6 | Sec 3.1 — Insured Premises Requirement | f5d1f8b4f9b07a58 | Require confirmed premises and insured item class. |
| BSUS-R06 | 7 | Sec 4.2 — Open-Yard / Footpath Exclusion | d3e557b9b30b3c23 | Explicit open-footpath storage -> EXCLUDED only in the synthetic rule set. |
| BSUS-R07 | 8 | Sec 4.5 — Third-Party & Customer Property Exclusion | f101864678c7789f | Known customer vehicle -> ABSTAIN(out_of_scope), missing_facts=[]. |
| BSUS-R08 | 9 | Sec 5.1 — Insufficient Facts Abstention | 7059bad9d1313a78 | Unknown material facts -> ABSTAIN with only unresolved field names. |
| BSUS-R09 | 11 | Sec 6.1 — Full Sum Insured (No Haircut) | 5ac07629cdf17e62 | V>0 and S>=V -> A=min(L,V). |
| BSUS-R10 | 12 | Sec 6.2 — Under-Insurance Average Clause | 0bcbaf081007ff63 | V>0 and S<V -> A=(min(L,V)*S) div V. |
| BSUS-R11 | 12 | Sec 6.3 — Payout Upper-Bound Invariant | e3c5830512f5f7b3 | Prove 0<=A<=min(L,S) for validated nonnegative inputs. |
| BSUS-R12 | 14 | Sec 7.1 — Pre-Loss Evidence Completeness | d0b3cc5f7514294f | List evidence gaps separately; evidence readiness contributes zero to the monetary result. |

**Review disposition.** These twelve checks have a technical specification. Human approval is outstanding. The first eleven combine synthetic scope, fact gates and mathematical constraints. R12 is an evidence-readiness check. Preserve the historical catalogue and publish behavior changes under a new demo version with new chunks. R01 currently stores 500,000,000 paise (₹50 lakh) while its comment says ₹5 crore. The intended ₹5 crore cap requires **5,000,000,000 paise**. Add boundary cases at that amount and one paise above. The source register must identify whether the value is at commencement and aggregated across asset classes at that location.

The published New India BSUS wording, UIN IRDAN190RP0011V02202021, applies underinsurance per item, waives it up to 15% and excepts Specific Contents. For that edition a proposed waiver comparison is `100*S >= 85*V`, with the applicable insured item, valuation, schedule and excess independently established. The synthetic R10 uses a proportional reduction whenever S<V. The two differ at S=85, V=100. The insurer also distinguishes damage to the electrical apparatus from other damage. The reviewer must check the actual causal chain. Pending a reviewed edition and schedule, the real-wording path returns ABSTAIN. [New India policy wording, Clause F, p. 13](https://www.newindia.co.in/assets/docs/know-more/fire/new-india-bharat-sookshma-udyam-suraksha-policy/Policy%20wordings.pdf#page=13) · [New India prospectus, exclusions, p. 9](https://www.newindia.co.in/assets/docs/know-more/fire/new-india-bharat-sookshma-udyam-suraksha-policy/Prospectus.pdf#page=9)

To activate a reviewed version, retain exact edition bytes, UIN, file SHA-256, effective range, printed page and PDF index, section, exact chunk boundaries and full chunk SHA-256. A human reviewer signs off the mapping, assumptions, schedule fields, exceptions, deductible and tests. Store the reviewer identity, UTC time and reviewed register digest. Fail closed on a missing source, digest mismatch or changed edition. The 12 synthetic page numbers cannot serve as insurer citations.

**Proof obligation.** V is confirmed value at risk for the chosen class, S its sum insured and L hypothetical loss, all in paise, V>0. Set C=min(V,L). For synthetic R10, V=100000000, S=50000000 and L=30000000 produce C=30000000, A=15000000 and C−A=15000000. Use Python integers and Z3 Int division with nonnegative operands. Never round a displayed ratio into the calculation. First check the constraints satisfiable, then add A≠15000000 for this example and require UNSAT. Prove bounds separately by checking for a counterexample without assuming the bounds under test. A solver timeout or unknown returns ABSTAIN. For a known out-of-scope object return reason_code=out_of_scope, missing_facts=[] and null amounts; for missing premises alone return missing_facts=["location_type"]. Formally, when feasible completions produce different outcomes, abstain until the distinguishing material facts are supplied. Test both completions of the indoors/footpath case.

## Dossier, consent and replay

Derive the four-field approval token as SHA-256 over UTF-8 merchant_id|policy_version|merkle_root|total_declared_stock_paise (decimal integer). Validate the four inputs server-side and restrict separator-bearing identifiers. The token is public and reproducible. Authorization comes from a server-recorded gesture for a scoped session, purpose, consent revision, expiry and immutable manifest hash. Inside one transaction verify the chain, current consent, root, sum, version, selected entries and scenario before export or queue insertion. If any value changed, return 409 and require a new preview. Failing integrity blocks the action. Queue duplicates replay the original receipt. Revocation takes effect on the next access.

Build preview metadata using the persisted timestamps of its selected snapshot, so a fresh reconstruction of unchanged inputs produces the same manifest hash. The server binds each permit to the current session identifier through a keyed session binding and verifies it on every use. A later grant after revocation has a new revision and cannot revive a prior permit.

Render PDF and JSON from one immutable, sorted manifest including original digests, entry and root hashes, UTR payment references, confirmation facts, policy trace and unresolved items. Fix generated_at to the stored preview snapshot; pin fonts, PDF metadata and ReportLab invariant mode. The PDF embeds the canonical manifest digest; JSON carries that digest outside the hashed manifest. The verification portal recomputes it and checks the local chain. Use “tamper-evident local demo record” on both. A cryptographic signature would additionally require a trusted configured signer and verifiable signature metadata.

Drive both replay scenarios from a genuinely evaluated snapshot. Separate an incomplete evidence list from the hypothetical amount. A ₹3 lakh full-insurance illustration requires an explicitly different insured limit and a new scenario, with a visible assumption change. Changing evidence quality alone leaves identical financial inputs and the same arithmetic. All unresolved scenarios can still display questions and evidence gaps.

**Environment and dependencies.** The offline target needs no provider credentials. Existing optional setting names are `BAHI_DB_PATH`, `BAHI_VERIFICATION_ORIGIN`, `GEMINI_API_KEY` and `SARVAM_API_KEY`. Planned LangGraph and its SQLite checkpointer require compatible pinned packages in the 3.12 rehearsal. Keep provider secrets out of the browser, parser, checkpointer, logs and exported dossier. The designated rule reviewer, retention period, Python 3.12 rehearsal and host isolation remain open delivery decisions. See the [walkthrough and invariant checks](../implementation_plan.md).
