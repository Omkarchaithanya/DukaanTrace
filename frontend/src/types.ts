export type ConsentPurpose =
  | 'intake'
  | 'external_inference'
  | 'export'
  | 'queue';

export interface ConsentPurposeState {
  purpose: ConsentPurpose;
  label: string;
  granted: boolean;
  revision: number;
  updated_at: string | null;
}

export interface MerchantProfile {
  merchant_id: string;
  display_name: string;
  locale: string;
  sum_insured_paise: number;
  sum_insured_formatted: string;
  premises_type: string;
  consent_status: 'granted' | 'revoked' | 'absent';
  consent_purpose: string;
  consent_version: string;
  consent_updated_at: string;
  consent_purposes: ConsentPurposeState[];
}

export interface BahiEntry {
  entry_id: string;
  seq_no: number;
  merchant_id: string;
  entry_type: 'ADD_STOCK' | 'ADD_ASSET' | 'REVERSAL' | 'CORRECTION';
  amount_paise: number;
  amount_formatted: string;
  currency: string;
  supplier_name: string;
  item_summary: string;
  invoice_date: string;
  evidence_id: string | null;
  evidence_digest: string;
  prior_entry_hash: string | null;
  settlement_utr: string | null;
  consent_timestamp: string;
  payload_digest: string;
  prev_hash: string;
  entry_hash: string;
  merkle_root: string;
  confirmed_by: string;
  created_at: string;
}

export interface ChainVerifyResponse {
  valid: boolean;
  expected_hash?: string;
  observed_hash?: string;
  total_entries: number;
  merkle_root: string;
  corrupted_entry_id: string | null;
  reason: string;
  label: string;
}

export interface FieldProvenance {
  field: 'amount_paise' | 'supplier_name' | 'item_summary' | 'invoice_date' | string;
  value: string | null;
  confidence: number;
  source: 'document' | 'model_quote' | 'demo_fixture' | 'missing';
  quote: string | null;
}

export interface PendingCandidate {
  read_method?: string | null;
  read_text?: string | null;
  candidate_id: string;
  evidence_id: string;
  safe_filename: string;
  content_digest: string;
  quarantine_status: string;
  review_state: 'pending' | 'abstained' | 'confirmed' | 'rejected';
  candidate: {
    entry_type: 'ADD_STOCK' | 'ADD_ASSET' | 'REVERSAL' | 'CORRECTION';
    amount_paise: number | null;
    currency: string;
    supplier_name: string | null;
    item_summary: string | null;
    invoice_date: string | null;
    settlement_utr: string | null;
    prior_entry_hash: string | null;
  };
  confidence_map: Record<string, number>;
  missing_fields: string[];
  clarifying_question: string | null;
  duplicate_of_evidence_id: string | null;
  field_provenance?: FieldProvenance[];
  model_assisted?: boolean;
  replayed?: boolean;
}

export interface SettlementEvent {
  event_id: string;
  utr: string;
  amount_paise: number;
  amount_formatted: string;
  status: string;
  idempotency_key: string;
  source_label: string;
  created_at: string;
}

export interface LedgerResponse {
  policy_version: string;
  consent_status: MerchantProfile['consent_status'];
  consent_updated_at: string;
  consent_purposes: Record<ConsentPurpose, boolean>;
  append_only_triggers: boolean;
  verification_origin: string | null;
  verification_scope: string | null;
  exposure_formatted: string;
  ratio_percent: number | null;
  merchant_id: string;
  total_confirmed_equipment_formatted: string;
  total_confirmed_stock_paise: number;
  total_confirmed_stock_formatted: string;
  sum_insured_paise: number;
  sum_insured_formatted: string;
  chain: ChainVerifyResponse;
  entries: BahiEntry[];
  pending_candidates: PendingCandidate[];
  settlements: SettlementEvent[];
  pibpl_queue: Array<{
    dossier_id: string;
    status: string;
    total_stock_paise: number;
    created_at: string;
  }>;
}

export interface ClauseCitation {
  clause_id: string;
  document_id: string;
  policy_version: string;
  page: number;
  section: string;
  chunk_hash: string;
  status: string;
  summary: string;
}

export interface PolicyEvalResponse {
  verdict: 'COVERED' | 'PARTIAL' | 'EXCLUDED' | 'ABSTAIN';
  policy_version: string;
  rule_status_label: string;
  stock_paise: number;
  stock_formatted: string;
  sum_insured_paise: number;
  sum_insured_formatted: string;
  loss_paise: number | null;
  loss_formatted: string | null;
  hypothetical_payout_paise: number | null;
  hypothetical_payout_formatted: string | null;
  haircut_paise: number | null;
  haircut_formatted: string | null;
  formula_text: string;
  calculation_steps: string[];
  missing_facts: string[];
  citations: ClauseCitation[];
  z3_proven: boolean;
  z3_status?: 'PROVED' | 'NOT_APPLICABLE' | 'UNAVAILABLE';
  proof_detail?: string;
  disclaimer: string;
}

export interface DossierManifest {
  merchant_id: string;
  purpose: 'export' | 'queue';
  policy_version: string;
  merkle_root: string;
  chain_valid: boolean;
  stock_paise: number;
  sum_insured_paise: number;
  consent_revision: number;
  consent_updated_at: string;
  entry_ids: string[];
  entry_hashes: string[];
  peril: string;
  loss_paise: number | null;
  location_type: string;
  manifest_hash: string;
}

export interface DossierPreview {
  manifest: DossierManifest;
  manifest_hash: string;
}

export interface DossierPermit {
  permit_id: string;
  manifest_hash: string;
  purpose: 'export' | 'queue';
  issued_at: string;
  expires_at: string;
  manifest: DossierManifest;
}

export interface Provenance {
  source: {safe_filename: string; created_at: string; media_type: string; source_label: string} | null;
  candidate_id: string | null;
  extracted: PendingCandidate['candidate'] | null;
  missing_fields: string[];
  source_digest_matches: boolean | null;
  document_available: boolean;
  settlement: {event_id: string; status: string; utr: string} | null;
}
