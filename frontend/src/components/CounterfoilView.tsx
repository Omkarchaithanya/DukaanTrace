import { useEffect, useRef, useState } from 'react';
import {
  BookOpenCheck,
  Check,
  CheckCircle2,
  Copy,
  Download,
  Edit3,
  FileSearch,
  FileText,
  Fingerprint,
  FolderPlus,
  GitBranch,
  Link2,
  Lock,
  Maximize2,
  Printer,
  Search,
  Share2,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Trash2,
  UserCheck,
  X,
} from 'lucide-react';
import { api } from '../api';
import type { LedgerResponse, MerchantProfile, Provenance } from '../types';
import { OriginalEvidence } from './OriginalEvidence';
import { Passport } from './Passport';
import { DossierActions, downloadFile } from './DossierActions';

interface Props {
  ledger: LedgerResponse;
  merchant: MerchantProfile;
  onRefresh: () => Promise<void>;
  onError: (msg: string) => void;
  onSuccess: (msg: string) => void;
  initialEntryId?: string | null;
}
export function CounterfoilView({
  ledger,
  merchant,
  onRefresh,
  onError,
  onSuccess,
  initialEntryId,
}: Props) {
  const [search, setSearch] = useState('');
  const [id, setId] = useState(initialEntryId ?? '');
  const [ids, setIds] = useState<string[]>([]);
  const [mode, setMode] = useState<'certificate' | 'source' | null>(null);
  const [busy, setBusy] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const entry =
    ledger.entries.find((e) => e.entry_id === id) ??
    ledger.entries.find(
      (e) => e.entry_id === ledger.chain.corrupted_entry_id,
    ) ??
    ledger.entries.at(-1);
  const [provenance, setProvenance] = useState<Provenance | null>(null);
  const [issue, setIssue] = useState('');
  const [field, setField] = useState('');
  const [openDna, setOpenDna] = useState<Record<number, boolean>>({});
  const [expandAllDna, setExpandAllDna] = useState(false);
  const [openDiffField, setOpenDiffField] = useState<string | null>(null);
  const [adjustMode, setAdjustMode] = useState<'CORRECTION' | 'REVERSAL' | null>(null);
  const [adjustRupees, setAdjustRupees] = useState('');
  const [adjustNote, setAdjustNote] = useState('');
  const selectedId = entry?.entry_id;
  const allowed = merchant.consent_status === 'granted';
  useEffect(() => {
    let live = true;
    setProvenance(null);
    setIssue('');
    setField('');
    if (allowed && selectedId)
      api
        .passport(selectedId)
        .then((p) => {
          if (live) setProvenance(p.provenance);
        })
        .catch((e) => {
          if (live) setIssue(e.message);
        });
    return () => {
      live = false;
    };
  }, [selectedId, allowed, ledger.chain.merkle_root, merchant.consent_updated_at]);
  useEffect(() => {
    if (mode) dialog.current?.showModal();
    else dialog.current?.close();
  }, [mode]);
  if (!entry)
    return (
      <section className="panel">
        Confirm a ledger entry to create its first passport.
      </section>
    );
  const chain = ledger.chain;
  const affected = chain.corrupted_entry_id === entry.entry_id;
  const related = ledger.entries.filter(
    (e) =>
      e.prior_entry_hash === entry.entry_hash ||
      e.entry_hash === entry.prior_entry_hash,
  );
  const crossed =
    entry.entry_type === 'REVERSAL' ||
    ledger.entries.some((e) => e.prior_entry_hash === entry.entry_hash);
  const status = !chain.valid
    ? affected
      ? 'Integrity failed'
      : 'Chain unverified'
    : crossed
      ? 'Cross-out recorded'
      : 'Sealed in Bahi';
  const url = new URL(
    '/counterfoil/' + encodeURIComponent(entry.entry_id) + '/verify',
    ledger.verification_origin || location.origin,
  );
  url.searchParams.set('lab', ledger.verification_scope ?? 'ledger');
  const base = '/api/v1/counterfoil/' + encodeURIComponent(entry.entry_id);
  const rows = ledger.entries.filter((e) =>
    [
      e.entry_id,
      e.supplier_name,
      e.item_summary,
      e.entry_type,
      e.settlement_utr,
      String(e.seq_no),
    ]
      .join(' ')
      .toLowerCase()
      .includes(search.toLowerCase()),
  );
  const passport = (
    <Passport
      entry={entry}
      merchant={merchant}
      url={url.href}
      status={status}
    />
  );
  const selected = ids.filter((key) =>
    ledger.entries.some((e) => e.entry_id === key),
  );
  async function act(fn: () => Promise<void>) {
    setBusy(true);
    try {
      await fn();
    } catch (e) {
      onError(e instanceof Error ? e.message : 'Action unavailable');
    } finally {
      setBusy(false);
    }
  }
  const verify = async () => {
    const result = await api.verifyChain();
    await onRefresh();
    (result.valid ? onSuccess : onError)(result.reason);
  };
  async function copy(value: string, label: string) {
    if (!navigator.clipboard?.writeText) {
      onError(
        'Clipboard access is unavailable on this address because it is not a secure context. Open the demo at http://localhost or over HTTPS, or select the hash and copy it manually.'
      );
      return;
    }
    try {
      await navigator.clipboard.writeText(value);
      onSuccess(label + ' copied.');
    } catch {
      onError('Clipboard permission was denied. Select the hash and copy it manually.');
    }
  }
  const hashes = [
    ['Entry hash', entry.entry_hash],
    ['Previous hash', entry.prev_hash],
    ['Evidence digest', entry.evidence_digest],
    ['Merkle root at seal', entry.merkle_root],
  ];
  const lineage = [
    {
      label: 'Original evidence',
      value:
        provenance?.source?.safe_filename ??
        (entry.evidence_id
          ? 'Source metadata unavailable'
          : 'Manual or seeded entry'),
      preview:
        provenance?.source?.safe_filename ??
        (entry.evidence_id ? 'Metadata missing' : 'No file attached'),
      badge: provenance?.source ? 'File-backed' : entry.evidence_id ? 'Unavailable' : 'Seeded / Manual',
      tone: provenance?.source ? 'ok' : 'muted',
      note: 'Original supplier invoice or photo stored separately from derived fields.',
      icon: FileText,
    },
    {
      label: 'Document digest',
      value:
        entry.evidence_digest +
        (entry.evidence_id ? '' : ' (generated manual-entry digest)'),
      preview: entry.evidence_digest.slice(0, 14) + '…',
      badge: entry.evidence_id ? 'SHA-256' : 'Generated',
      tone: entry.evidence_id ? 'info' : 'muted',
      note: 'Cryptographic fingerprint of the evidence bytes to detect file substitution.',
      icon: Fingerprint,
    },
    {
      label: 'Extracted candidate',
      value: provenance?.candidate_id ?? 'No identifiable candidate retained',
      preview: provenance?.candidate_id
        ? provenance.candidate_id.slice(0, 14) + '…'
        : 'Direct entry',
      badge: provenance?.candidate_id ? 'AI / OCR' : 'No OCR',
      tone: provenance?.candidate_id ? 'info' : 'muted',
      note: 'Untrusted extraction proposal reviewed before any ledger write.',
      icon: Sparkles,
    },
    {
      label: 'Merchant confirmation',
      value: entry.confirmed_by + ' · ' + entry.created_at,
      preview: entry.confirmed_by,
      badge: 'Human confirmed',
      tone: 'ok',
      note: 'Explicit human approval required before sealing into the append-only Bahi.',
      icon: UserCheck,
    },
    {
      label: 'Entry hash',
      value: entry.entry_hash,
      preview: entry.entry_hash.slice(0, 14) + '…',
      badge: affected ? 'Tamper detected' : 'Sealed',
      tone: affected ? 'bad' : 'ok',
      note: 'SHA-256 seal binding previous hash, payload, evidence digest, UTR, and timestamp.',
      icon: Lock,
    },
    {
      label: 'Previous hash link',
      value: entry.prev_hash,
      preview: entry.prev_hash.slice(0, 14) + '…',
      badge: 'Chained',
      tone: 'info',
      note: 'Links this record to its predecessor so history cannot be silently rewritten.',
      icon: Link2,
    },
    {
      label: 'Merkle root at seal',
      value: entry.merkle_root,
      preview: entry.merkle_root.slice(0, 14) + '…',
      badge: 'Anchored',
      tone: 'info',
      note: 'Ledger-wide Merkle tree root computed when this counterfoil was sealed.',
      icon: ShieldCheck,
    },
  ] as const;
  return (
    <div className="vault">
      <div className="vault-grid">
        <aside className="panel vault-list no-print">
          <h2>
            <GitBranch />
            Evidence chain
          </h2>
          <p>
            {ledger.entries.length} entries ·{' '}
            {ledger.total_confirmed_stock_formatted}
          </p>
          <label className="chain-search">
            <Search size={14} />
            <input
              aria-label="Search evidence chain"
              placeholder="Search evidence"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          {rows.map((e) => (
            <button
              className={
                'chain-record ' +
                (entry.entry_id === e.entry_id ? 'selected' : '')
              }
              key={e.entry_id}
              onClick={() => setId(e.entry_id)}
            >
              <span>
                #{e.seq_no} · {e.entry_type}
              </span>
              <b>{e.supplier_name}</b>
              <strong>{e.amount_formatted}</strong>
              <small>
                {chain.valid
                  ? 'Chain verified'
                  : e.entry_id === chain.corrupted_entry_id
                    ? 'Integrity failed'
                    : 'Unverified'}{' '}
                · {e.entry_hash.slice(0, 8)}
              </small>
            </button>
          ))}
          {!rows.length && <p>No matching entries.</p>}
        </aside>
        <div className="cert-column">
          {passport}
          <div className="action-row no-print">
            {(['pdf', 'json'] as const).map((k) => (
              <button
                key={k}
                className={'btn ' + (k === 'pdf' ? 'primary' : 'secondary')}
                disabled={busy || !allowed}
                onClick={() =>
                  act(() =>
                    downloadFile(
                      base + '/export.' + k,
                      entry.entry_id + '.' + k,
                    ),
                  )
                }
              >
                <Download size={14} />
                {k === 'pdf' ? 'Download PDF' : 'Export JSON'}
              </button>
            ))}
            <button
              className="btn secondary"
              onClick={() => setMode('certificate')}
            >
              <Maximize2 size={14} />
              Full-screen
            </button>
            <button
              className="btn secondary"
              disabled={!allowed}
              onClick={() =>
                act(async () => {
                  await api.passport(entry.entry_id);
                  window.print();
                })
              }
            >
              <Printer size={14} />
              Print
            </button>
            <button
              className="btn secondary"
              onClick={() => act(() => copy(entry.entry_hash, 'Entry hash'))}
            >
              <Copy size={14} />
              Copy hash
            </button>
            <button
              className="btn secondary"
              onClick={() => act(() => copy(url.href, 'Verification link'))}
            >
              <Link2 size={14} />
              Copy link
            </button>
            <button
              className="btn secondary"
              onClick={() =>
                act(async () => {
                  if (navigator.share)
                    await navigator.share({
                      title: 'Verify counterfoil',
                      url: url.href,
                    });
                  else await copy(url.href, 'Share link');
                })
              }
            >
              <Share2 size={14} />
              Share
            </button>
            <button
              className="btn secondary"
              disabled={!allowed}
              onClick={() =>
                setIds(
                  selected.includes(entry.entry_id)
                    ? selected.filter((k) => k !== entry.entry_id)
                    : [...selected, entry.entry_id],
                )
              }
            >
              {selected.includes(entry.entry_id) ? (
                <Check size={14} />
              ) : (
                <FolderPlus size={14} />
              )}{' '}
              {selected.includes(entry.entry_id)
                ? 'Remove from dossier'
                : 'Add to dossier'}
            </button>
            {entry.entry_type !== 'REVERSAL' && (
              <>
                <button
                  className="btn secondary"
                  disabled={!allowed || busy}
                  onClick={() => {
                    setAdjustMode((m) => (m === 'CORRECTION' ? null : 'CORRECTION'));
                    setAdjustRupees((entry.amount_paise / 100).toFixed(2));
                    setAdjustNote(`Corrected amount for #${entry.seq_no}`);
                  }}
                >
                  <Edit3 size={14} />
                  Edit amount
                </button>
                <button
                  className="btn secondary"
                  disabled={!allowed || busy}
                  onClick={() => {
                    setAdjustMode((m) => (m === 'REVERSAL' ? null : 'REVERSAL'));
                    setAdjustRupees((entry.amount_paise / 100).toFixed(2));
                    setAdjustNote(`Crossed out #${entry.seq_no} (${entry.supplier_name})`);
                  }}
                >
                  <Trash2 size={14} />
                  Remove (Reverse)
                </button>
              </>
            )}
          </div>
          {adjustMode && (
            <div className="mt-3 rounded-xl border border-[#BAE6FD] bg-[#F8FBFE] p-3 text-xs space-y-2">
              <div className="flex items-center justify-between">
                <strong className="text-[#002970]">
                  {adjustMode === 'CORRECTION'
                    ? `Append Correction for #${entry.seq_no} (original row stays sealed)`
                    : `Append Cross-out Reversal for #${entry.seq_no} (removes from stock)`}
                </strong>
                <button type="button" className="text-action" onClick={() => setAdjustMode(null)}>
                  Cancel
                </button>
              </div>
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <label className="block">
                  <span className="text-[11px] font-semibold text-[#64748B]">
                    {adjustMode === 'CORRECTION' ? 'New corrected amount (₹)' : 'Amount to reverse (₹)'}
                  </span>
                  <input
                    type="number"
                    step="0.01"
                    min="0.01"
                    value={adjustRupees}
                    onChange={(e) => setAdjustRupees(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-white px-2.5 py-1.5 text-xs"
                  />
                </label>
                <label className="block">
                  <span className="text-[11px] font-semibold text-[#64748B]">Reason / Note</span>
                  <input
                    type="text"
                    value={adjustNote}
                    onChange={(e) => setAdjustNote(e.target.value)}
                    className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-white px-2.5 py-1.5 text-xs"
                  />
                </label>
              </div>
              <button
                type="button"
                disabled={busy}
                className="btn primary"
                onClick={() =>
                  act(async () => {
                    const paise = Math.round(Number(adjustRupees) * 100);
                    if (!Number.isFinite(paise) || paise <= 0) {
                      throw new Error('Enter a valid positive rupee amount.');
                    }
                    const created = await api.createManualEntry({
                      entry_type: adjustMode,
                      amount_paise: paise,
                      currency: entry.currency,
                      supplier_name: entry.supplier_name,
                      item_summary: adjustNote.trim() || `${adjustMode} of #${entry.seq_no}`,
                      invoice_date: entry.invoice_date,
                      prior_entry_hash: entry.entry_hash,
                    });
                    setAdjustMode(null);
                    setId(created.entry_id);
                    await onRefresh();
                    onSuccess(
                      adjustMode === 'CORRECTION'
                        ? `Appended correction #${created.seq_no}.`
                        : `Crossed out #${entry.seq_no} via reversal #${created.seq_no}.`,
                    );
                  })
                }
              >
                {adjustMode === 'CORRECTION' ? 'Save Correction Entry' : 'Confirm Cross-out Reversal'}
              </button>
            </div>
          )}
        </div>
        <aside className="panel inspect no-print">
          <h2>
            <Fingerprint />
            Verification
          </h2>
          <strong className={chain.valid ? 'ok' : 'bad'}>
            {chain.valid ? <ShieldCheck /> : <ShieldAlert />}
            {chain.valid ? 'Chain verified' : 'Integrity failed'}
          </strong>
          <p>{chain.reason}</p>
          <button
            className="btn primary"
            disabled={busy}
            onClick={() => act(verify)}
          >
            Verify chain
          </button>
          <button
            className="btn secondary"
            disabled={busy || !chain.valid}
            onClick={() =>
              act(async () => {
                const r = await api.demoTamper();
                setId(r.entry_id);
                await verify();
              })
            }
          >
            Simulate 1-digit tamper
          </button>
          {ledger.verification_scope && (
            <button
              className="btn secondary"
              disabled={busy}
              onClick={() =>
                act(async () => {
                  await api.demoReset();
                  await onRefresh();
                  onSuccess('Opened a clean sandbox.');
                })
              }
            >
              Reset demo sandbox
            </button>
          )}
          <details>
            <summary>Provenance inspector</summary>
            {hashes.map(([k, v]) => (
              <p key={k}>
                {k}
                <code>{v}</code>
              </p>
            ))}
            <p>
              Active Merkle head<code>{chain.merkle_root}</code>
            </p>
            <p>Confirmed by {entry.confirmed_by}</p>
            <p>
              {provenance?.settlement?.status || 'No matching settlement event'}
            </p>
          </details>
        </aside>
      </div>
      <div className="vault-details no-print">
        <section className="panel dna-panel">
          <div className="vault-panel-head">
            <div>
              <h2>
                <GitBranch />
                Evidence DNA
              </h2>
              <p className="vault-panel-sub">
                7-link cryptographic lineage from source evidence to Merkle seal
              </p>
            </div>
            <div className="vault-panel-tools">
              <span
                className={
                  'dna-pill ' +
                  (affected
                    ? 'bad'
                    : entry.evidence_id
                      ? 'ok'
                      : 'info')
                }
              >
                {affected
                  ? 'Seal Broken'
                  : entry.evidence_id
                    ? '7/7 File-Backed'
                    : 'Manual / Seeded'}
              </span>
              <button
                type="button"
                className="text-action"
                onClick={() => {
                  const next = !expandAllDna;
                  setExpandAllDna(next);
                  setOpenDna(
                    next
                      ? Object.fromEntries(lineage.map((_, idx) => [idx, true]))
                      : {},
                  );
                }}
              >
                {expandAllDna ? 'Collapse all' : 'Expand all'}
              </button>
            </div>
          </div>
          <div className="dna">
            {lineage.map((node, i) => {
              const Icon = node.icon;
              const isFailed = affected && i === 4;
              const isOpen = Boolean(openDna[i] || isFailed);
              return (
                <div
                  key={node.label}
                  className={
                    'dna-node ' +
                    (isOpen ? 'open ' : '') +
                    (isFailed ? 'failed' : '')
                  }
                >
                  <button
                    type="button"
                    className="dna-trigger"
                    aria-expanded={isOpen}
                    onClick={() =>
                      setOpenDna((prev) => ({ ...prev, [i]: !prev[i] }))
                    }
                  >
                    <span className="dna-step-left">
                      <Icon size={14} className="dna-step-icon" />
                      <span className="dna-step-title">{node.label}</span>
                    </span>
                    <span className="dna-step-right">
                      <code className="dna-preview">{node.preview}</code>
                      <span className={'dna-pill ' + node.tone}>
                        {node.badge}
                      </span>
                    </span>
                  </button>
                  {isOpen && (
                    <div className="dna-body">
                      <p className="dna-note">{node.note}</p>
                      <div className="dna-code-row">
                        <code>{node.value}</code>
                        <button
                          type="button"
                          className="dna-copy-btn"
                          onClick={() => copy(node.value, node.label)}
                          title={`Copy ${node.label}`}
                        >
                          <Copy size={13} />
                          Copy
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          {affected && (
            <div role="alert" className="failure">
              <b>The stored record no longer matches its seal.</b>
              <div className="failure-diff">
                <div>
                  <p>Expected digest</p>
                  <code>{chain.expected_hash}</code>
                </div>
                <div>
                  <p>Observed digest</p>
                  <code>{chain.observed_hash}</code>
                </div>
              </div>
            </div>
          )}
          {related.length > 0 && (
            <div className="dna-related">
              {related.map((e) => (
                <button
                  className="text-action"
                  key={e.entry_id}
                  onClick={() => setId(e.entry_id)}
                >
                  Linked record #{e.seq_no} · {e.entry_type}
                </button>
              ))}
            </div>
          )}
        </section>
        <section className="panel source-panel">
          <div className="vault-panel-head">
            <div>
              <h2>
                <BookOpenCheck />
                Source to record
              </h2>
              <p className="vault-panel-sub">
                Trace confirmed Bahi values back to supplier bill and settlement
              </p>
            </div>
            <span
              className={
                'dna-pill ' +
                (provenance?.document_available
                  ? provenance?.source_digest_matches === false
                    ? 'bad'
                    : 'ok'
                  : 'muted')
              }
            >
              {provenance?.document_available
                ? provenance?.source_digest_matches === false
                  ? 'Digest Mismatch'
                  : 'Document-Backed'
                : 'No File Attached'}
            </span>
          </div>

          {issue && <p role="alert">{issue}</p>}

          <div className="source-slot">
            <div className="source-slot-head">
              <span className="source-slot-label">1. Original Supplier Evidence</span>
              {provenance?.source_digest_matches === true && (
                <span className="dna-pill ok">
                  <CheckCircle2 size={12} /> Digest Verified
                </span>
              )}
              {provenance?.source_digest_matches === false && (
                <span className="dna-pill bad">Digest Mismatch</span>
              )}
            </div>
            <div className="source-file-card">
              <div className="source-file-meta">
                <FileText size={18} className="source-file-icon" />
                <div>
                  <strong>
                    {provenance?.source?.safe_filename ??
                      (entry.evidence_id
                        ? 'Source details unavailable'
                        : 'Manual or seeded opening record')}
                  </strong>
                  <span>
                    {provenance?.source
                      ? `${provenance.source.media_type} · ${provenance.source.source_label}`
                      : entry.evidence_id
                        ? 'Original file metadata could not be loaded.'
                        : 'Select an uploaded bill (e.g. #4) or upload in Intake to inspect source bytes.'}
                  </span>
                </div>
              </div>
              <button
                className="btn secondary"
                disabled={!provenance?.document_available || !allowed}
                onClick={() => setMode('source')}
              >
                <FileSearch size={15} />
                Preview original evidence
              </button>
            </div>
          </div>

          <div className="source-slot">
            <div className="source-slot-head">
              <span className="source-slot-label">2. AI Extraction vs. Confirmed Record</span>
              <span className="dna-pill info">
                {provenance?.extracted ? 'OCR / AI Reviewed' : 'Direct Entry'}
              </span>
            </div>
            {provenance?.extracted ? (
              <div className="source-diff-list">
                {Object.entries(provenance.extracted).map(([key, value]) => {
                  const confirmedVal = entry[key as keyof typeof entry];
                  const flagged = provenance.missing_fields.includes(key);
                  const matched = value === confirmedVal;
                  const isOpen = openDiffField === key;
                  const activeField = field === key;
                  return (
                    <div
                      key={key}
                      className={
                        'source-diff-row ' +
                        (isOpen ? 'open ' : '') +
                        (activeField ? 'active' : '')
                      }
                    >
                      <button
                        type="button"
                        className="source-diff-trigger"
                        aria-expanded={isOpen}
                        onClick={() =>
                          setOpenDiffField((prev) => (prev === key ? null : key))
                        }
                      >
                        <b>{key.replaceAll('_', ' ')}</b>
                        <span className="source-diff-summary-right">
                          <span className="source-diff-confirmed-val">
                            {String(confirmedVal ?? 'Unresolved')}
                          </span>
                          <span
                            className={
                              'dna-pill ' +
                              (flagged ? 'bad' : matched ? 'ok' : 'info')
                            }
                          >
                            {flagged
                              ? 'Flagged'
                              : matched
                                ? 'Matched'
                                : 'Edited'}
                          </span>
                        </span>
                      </button>
                      {isOpen && (
                        <div className="source-diff-body">
                          <div className="source-diff-vals">
                            <div>
                              <small>AI Proposed</small>
                              <span>{String(value ?? 'Unresolved')}</span>
                            </div>
                            <div>
                              <small>Merchant Confirmed</small>
                              <span>{String(confirmedVal ?? 'Unresolved')}</span>
                            </div>
                          </div>
                          {provenance?.document_available && allowed && (
                            <button
                              type="button"
                              className="text-action"
                              onClick={() =>
                                setField((f) => (f === key ? '' : key))
                              }
                            >
                              {activeField
                                ? 'Hide document preview'
                                : 'Inspect in original bill'}
                            </button>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="source-empty-box">
                No field-level extraction is available for this record (seeded or manual entry).
              </div>
            )}
            {field && allowed && provenance?.document_available && (
              <OriginalEvidence
                url={base + '/source'}
                name={provenance.source!.safe_filename}
              />
            )}
          </div>

          <div className="source-slot">
            <div className="source-slot-head">
              <span className="source-slot-label">3. Paytm Settlement Link (Sandbox)</span>
              <span
                className={
                  'dna-pill ' + (provenance?.settlement ? 'ok' : 'muted')
                }
              >
                {provenance?.settlement ? 'UTR Matched' : 'Unlinked'}
              </span>
            </div>
            {provenance?.settlement ? (
              <div className="source-settlement-card">
                <div>
                  <strong>Event · {provenance.settlement.event_id}</strong>
                  <span>
                    UTR: <code>{entry.settlement_utr || '—'}</code> ·{' '}
                    {provenance.settlement.status}
                  </span>
                </div>
                <small className="source-disclaimer">
                  Payment reference proves settlement event only — not physical ownership or delivery.
                </small>
              </div>
            ) : (
              <div className="source-empty-box">
                No matched settlement event. Link a simulated Paytm UTR in Intake to attach payment provenance.
              </div>
            )}
          </div>
        </section>
      </div>
      <DossierActions
        ledger={ledger}
        ids={selected}
        onSelectAll={() => setIds(ledger.entries.map((e) => e.entry_id))}
        onClearSelection={() => setIds([])}
        onRefresh={onRefresh}
        onError={onError}
        onSuccess={onSuccess}
      />
      <dialog
        ref={dialog}
        onCancel={() => setMode(null)}
        onClose={() => setMode(null)}
        aria-label={
          mode === 'source' ? 'Original evidence' : 'Certificate preview'
        }
      >
        <div className="modal-tools">
          <b>
            {mode === 'source' ? 'Original evidence' : 'Certificate preview'}
          </b>
          <button onClick={() => setMode(null)} aria-label="Close preview">
            <X size={18} />
          </button>
        </div>
        {mode === 'certificate' && passport}
        {mode === 'source' && allowed && (
          <OriginalEvidence
            url={base + '/source'}
            name={provenance?.source?.safe_filename ?? 'Original evidence'}
          />
        )}
      </dialog>
    </div>
  );
}
