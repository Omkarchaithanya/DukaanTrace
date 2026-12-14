import type {
  BahiEntry,
  Provenance,
  ChainVerifyResponse,
  LedgerResponse,
  MerchantProfile,
  PendingCandidate,
  PolicyEvalResponse,
} from './types';

async function sha256Hex(data: BufferSource): Promise<string> {
  // `crypto.subtle` only exists in a secure context. A phone opening the demo over a
  // plain-HTTP LAN address would otherwise fail with an opaque TypeError.
  if (!globalThis.crypto?.subtle) {
    throw new Error(
      'Browser SHA-256 is unavailable on this address because it is not a secure context. Open the demo at http://localhost or over HTTPS, then retry.'
    );
  }
  const bytes = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
  return Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
}

async function apiJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }));
    throw new Error(`HTTP ${res.status} · ${typeof err.detail === 'string' ? err.detail : 'Request could not be completed'}`);
  }
  if(init?.method==='POST' && !url.endsWith('/policy/evaluate') && typeof BroadcastChannel==='function') {
    const updates=new BroadcastChannel('bahi-ledger');updates.postMessage('refresh');updates.close();
  }
  return res.json() as Promise<T>;
}

export const api = {
  getMerchant: () => apiJson<MerchantProfile>('/api/v1/merchant'),
  updateConsent: (consent_status: 'granted' | 'revoked') =>
    apiJson<MerchantProfile>('/api/v1/merchant/consent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ consent_status }),
    }),
  getLedger: () => apiJson<LedgerResponse>('/api/v1/ledger'),
  verifyChain: () => apiJson<ChainVerifyResponse>('/api/v1/ledger/verify'),
  uploadEvidence: async (file: File, imageTranscript = '') => {
    const digest = await sha256Hex(await file.arrayBuffer());
    const fd = new FormData();
    fd.append('file', file);
    if (imageTranscript) fd.append('image_transcript', imageTranscript);
    fd.append('idempotency_key', digest);
    fd.append('payload_hash', digest);
    return apiJson<PendingCandidate>('/api/v1/evidence/upload', {
      method: 'POST',
      body: fd,
    });
  },
  ingestVoice: (transcript: string, locale: string) =>
    apiJson<{ evidence_id: string; drafts: PendingCandidate[] }>('/api/v1/evidence/voice', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ transcript, locale }),
    }),
  confirmCandidate: (payload: {
    candidate_id: string;
    amount_paise: number;
    currency: string;
    supplier_name: string;
    item_summary: string;
    invoice_date: string;
    entry_type: string;
    settlement_utr?: string | null;
    prior_entry_hash?: string | null;
  }) =>
    apiJson<BahiEntry>('/api/v1/evidence/confirm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  createManualEntry: (payload: {
    amount_paise: number;
    currency: string;
    supplier_name: string;
    item_summary: string;
    invoice_date: string;
    entry_type: string;
    settlement_utr?: string | null;
    prior_entry_hash?: string | null;
  }) =>
    apiJson<BahiEntry>('/api/v1/ledger/manual', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  sendSettlementWebhook: async (payload: {
    merchant_id: string;
    utr: string;
    amount_paise: number;
    currency: string;
    status: 'SETTLED' | 'PENDING';
    idempotency_key: string;
  }) => {
    const canonical = JSON.stringify({ amount_paise: payload.amount_paise, currency: payload.currency, merchant_id: payload.merchant_id, status: payload.status, utr: payload.utr.trim() }).replace(/[\u007f-\uffff]/g, ch => "\\u" + ch.charCodeAt(0).toString(16).padStart(4, "0"));
    const payload_hash = await sha256Hex(new TextEncoder().encode(canonical));
    return apiJson<{
      event_id: string;
      utr: string;
      amount_formatted: string;
      replayed: boolean;
      disclaimer: string;
    }>('/api/v1/webhooks/paytm-settlement', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...payload, payload_hash }),
    });
  },
  evaluatePolicy: (payload: {
    peril: string;
    loss_paise: number | null;
    location_type: string | null;
    asset_owner?: string;
    question?: string;
  }) =>
    apiJson<PolicyEvalResponse>('/api/v1/policy/evaluate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  submitPibpl: (payload: {
    approval_token: string;
    consent_updated_at: string;
    entry_ids?: string[];
    peril: string;
    loss_paise: number;
    location_type: string;
  }) =>
    apiJson<{ dossier_id: string; status: string; disclaimer: string }>('/api/v1/dossier/submit-pibpl', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  leaveDemo: () => apiJson('/api/v1/demo/leave', {method:'POST'}),
  demoReset: () => apiJson<{ status: string }>('/api/v1/demo/reset', { method: 'POST' }),
  demoTamper: () => apiJson<{ status: string; entry_id: string }>('/api/v1/demo/tamper-digit', { method: 'POST' }),
  passport: (id: string) => apiJson<{provenance: Provenance}>(`/api/v1/counterfoil/${encodeURIComponent(id)}/export.json`),
  verifyCounterfoil: (entryId: string) =>
    apiJson<{
      status: 'VERIFIED' | 'INTEGRITY_FAILED' | 'NOT_FOUND' | 'REVERSED' | 'CONSENT_REVOKED';
      entry_id: string;
      seq_no?: number;
      entry_type?: string;
      entry_hash_prefix?: string;
      merkle_root_prefix?: string;
      corrupted_entry_id?: string | null;
      reason: string;
      disclaimer: string;
    }>(`/api/v1/counterfoil/${encodeURIComponent(entryId)}/verify${window.location.search}`),
  getAuditEvents: (limit = 20) =>
    apiJson<{
      events: Array<{
        audit_id: string;
        actor_type: string;
        action: string;
        entity_ref: string;
        outcome: string;
        metadata_json: string;
        created_at: string;
      }>;
    }>(`/api/v1/audit?limit=${limit}`),
};
