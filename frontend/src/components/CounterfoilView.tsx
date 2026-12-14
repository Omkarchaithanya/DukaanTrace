import { useEffect, useRef, useState } from 'react';
import {
  BookOpenCheck,
  Check,
  Copy,
  Download,
  FileSearch,
  Fingerprint,
  FolderPlus,
  GitBranch,
  Link2,
  Maximize2,
  Printer,
  Search,
  Share2,
  ShieldAlert,
  ShieldCheck,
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
}
export function CounterfoilView({
  ledger,
  merchant,
  onRefresh,
  onError,
  onSuccess,
}: Props) {
  const [search, setSearch] = useState('');
  const [id, setId] = useState('');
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
  }, [selectedId, allowed, ledger.approval_token, merchant.consent_updated_at]);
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
    [
      'Original evidence',
      provenance?.source?.safe_filename ??
        (entry.evidence_id
          ? 'Source metadata unavailable'
          : 'Manual or seeded entry'),
    ],
    [
      'Document digest',
      entry.evidence_digest +
        (entry.evidence_id ? '' : ' (generated manual-entry digest)'),
    ],
    [
      'Extracted candidate',
      provenance?.candidate_id ?? 'No identifiable candidate retained',
    ],
    ['Merchant confirmation', entry.confirmed_by + ' · ' + entry.created_at],
    ['Entry hash', entry.entry_hash],
    ['Previous hash link', entry.prev_hash],
    ['Merkle root at seal', entry.merkle_root],
  ];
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
          </div>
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
        <section className="panel">
          <h2>
            <GitBranch />
            Evidence DNA
          </h2>
          <div className="dna">
            {lineage.map(([k, v], i) => (
              <details key={k} className={affected && i === 4 ? 'failed' : ''}>
                <summary>{k}</summary>
                <code>{v}</code>
              </details>
            ))}
          </div>
          {affected && (
            <div role="alert" className="failure">
              <b>The stored record no longer matches its seal.</b>
              <p>Expected digest</p>
              <code>{chain.expected_hash}</code>
              <p>Observed digest</p>
              <code>{chain.observed_hash}</code>
            </div>
          )}
          {related.map((e) => (
            <button
              className="text-action"
              key={e.entry_id}
              onClick={() => setId(e.entry_id)}
            >
              Linked record #{e.seq_no} · {e.entry_type}
            </button>
          ))}
        </section>
        <section className="panel">
          <h2>
            <BookOpenCheck />
            Source to record
          </h2>
          {issue && <p role="alert">{issue}</p>}
          <p>
            {provenance?.source?.safe_filename ??
              (entry.evidence_id
                ? 'Source details unavailable.'
                : 'This record was created without an original supplier document.')}
          </p>
          <button
            className="btn secondary"
            disabled={!provenance?.document_available || !allowed}
            onClick={() => setMode('source')}
          >
            <FileSearch size={15} />
            Preview original evidence
          </button>
          {provenance?.source_digest_matches === false && (
            <p className="bad">Original file digest mismatch.</p>
          )}
          {provenance?.extracted ? (
            Object.entries(provenance.extracted).map(([key, value]) => (
              <details
                key={key}
                name="comparison-field"
                onToggle={(e) => {
                  if (e.currentTarget.open) setField(key);
                  else setField((f) => (f === key ? '' : f));
                }}
              >
                <summary>{key.replaceAll('_', ' ')}</summary>
                <p>Extracted · {String(value ?? 'Unresolved')}</p>
                <p>
                  Confirmed ·{' '}
                  {String(entry[key as keyof typeof entry] ?? 'Unresolved')}
                </p>
                <p>
                  Source · {provenance.source?.safe_filename} (document level)
                </p>
                <p>
                  {provenance.missing_fields.includes(key)
                    ? 'Flagged during extraction'
                    : value === entry[key as keyof typeof entry]
                      ? 'Value matches confirmation'
                      : 'Changed at confirmation'}
                </p>
              </details>
            ))
          ) : (
            <p>No field-level extraction is available for this record.</p>
          )}
          {field && allowed && provenance?.document_available && (
            <OriginalEvidence
              url={base + '/source'}
              name={provenance.source!.safe_filename}
            />
          )}
          <p>
            {provenance?.settlement
              ? 'Matched payment event · ' + provenance.settlement.event_id
              : 'No matched settlement event.'}
          </p>
        </section>
      </div>
      <DossierActions
        ledger={ledger}
        ids={selected}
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
