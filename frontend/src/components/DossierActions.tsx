import { useEffect, useState } from 'react';
import {
  CheckCircle2,
  Clock,
  Download,
  FolderCheck,
  RefreshCw,
  Send,
  ShieldCheck,
} from 'lucide-react';
import { api } from '../api';
import type { DossierPreview, LedgerResponse } from '../types';

export async function downloadFile(url: string, name: string) {
  const res = await fetch(url, { cache: 'no-store' });
  if (!res.ok)
    throw new Error(
      (await res.json().catch(() => ({}))).detail ||
        `Download failed (HTTP ${res.status}).`,
    );
  saveBlob(await res.blob(), name);
}

function saveBlob(blob: Blob, name: string) {
  const objectUrl = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = objectUrl;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
}

interface Props {
  ledger: LedgerResponse;
  scenario?: string;
  ids?: string[];
  onSelectAll?: () => void;
  onClearSelection?: () => void;
  onRefresh: () => Promise<void>;
  onError: (msg: string) => void;
  onSuccess: (msg: string) => void;
}
export function DossierActions({
  ledger,
  scenario = 'monsoon_flood',
  ids,
  onSelectAll,
  onClearSelection,
  onRefresh,
  onError,
  onSuccess,
}: Props) {
  const [preview, setPreview] = useState<DossierPreview | null>(null);
  const [acknowledged, setAcknowledged] = useState(false);
  const [busy, setBusy] = useState(false);
  const scope = JSON.stringify([
    ledger.chain.merkle_root,
    ledger.consent_updated_at,
    ids,
    scenario,
  ]);
  const allowed =
    ledger.chain.valid &&
    ledger.consent_purposes.export &&
    (ids === undefined || ids.length > 0);
  const queueAllowed = allowed && ledger.consent_purposes.queue;

  useEffect(() => {
    setPreview(null);
    setAcknowledged(false);
  }, [scope]);

  const selection = {
    purpose: 'export' as const,
    peril: scenario,
    loss_paise: 30000000,
    location_type: 'insured_premises',
    entry_ids: ids,
  };

  async function review() {
    if (!allowed || busy) return;
    setBusy(true);
    setAcknowledged(false);
    try {
      setPreview(await api.previewDossier(selection));
      onSuccess('Snapshot prepared. Review the bound values, then approve.');
    } catch (e) {
      setPreview(null);
      onError(e instanceof Error ? e.message : 'Could not prepare the dossier snapshot.');
      await onRefresh().catch(() => {});
    } finally {
      setBusy(false);
    }
  }

  async function approveAndRun(action: 'pdf' | 'json' | 'queue') {
    if (!preview || !acknowledged || busy) return;
    setBusy(true);
    try {
      const purpose = action === 'queue' ? 'queue' : 'export';
      const permit = await api.approveDossier({
        ...selection,
        purpose,
        observed_manifest_hash: preview.manifest_hash,
        confirm: true,
      });
      if (action === 'queue') {
        const receipt = await api.submitPibpl(permit.permit_id);
        onSuccess(
          `${receipt.replayed ? 'Already queued' : 'Queued'} in Mock PIBPL Sandbox · ${receipt.dossier_id}`,
        );
        await onRefresh();
      } else {
        saveBlob(
          await api.exportDossier({ permit_id: permit.permit_id, format: action }),
          'bahi-dossier.' + action,
        );
        onSuccess(`Approved snapshot exported as ${action.toUpperCase()}.`);
      }
      setPreview(null);
      setAcknowledged(false);
    } catch (e) {
      setPreview(null);
      setAcknowledged(false);
      onError(e instanceof Error ? e.message : 'Dossier unavailable.');
      await onRefresh().catch(() => {});
    } finally {
      setBusy(false);
    }
  }

  const step = !preview ? 1 : !acknowledged ? 2 : 3;
  const counterfoilCount = ids?.length ?? ledger.entries.length;

  return (
    <section className="panel dossier no-print">
      <div className="dossier-header">
        <div>
          <h2>
            <FolderCheck />
            Evidence dossier
          </h2>
          <p className="vault-panel-sub">
            Hash-bound, expiring merchant permit required before any export or mock broker queue submission
          </p>
        </div>
        <span className="dna-pill info">DEMO — NOT AN INSURANCE DECISION</span>
      </div>

      <div className="dossier-metrics">
        <div className="dossier-metric">
          <small>Selected counterfoils</small>
          <strong>
            {counterfoilCount} / {ledger.entries.length}
          </strong>
          {ids && ids.length === 0 && onSelectAll && ledger.entries.length > 0 && (
            <button type="button" className="text-action" onClick={onSelectAll}>
              Include all {ledger.entries.length}
            </button>
          )}
          {ids && ids.length > 0 && onClearSelection && (
            <button type="button" className="text-action" onClick={onClearSelection}>
              Clear selection
            </button>
          )}
        </div>
        <div className="dossier-metric">
          <small>Policy rule set</small>
          <strong>{ledger.policy_version}</strong>
          <span>Synthetic demo rules</span>
        </div>
        <div className="dossier-metric">
          <small>Full ledger stock</small>
          <strong>{ledger.total_confirmed_stock_formatted}</strong>
          <span>Integer-paise verified</span>
        </div>
      </div>

      <div className="dossier-steps" aria-label="Dossier approval workflow">
        <div className={'dossier-step ' + (step >= 1 ? 'active' : '') + (step > 1 ? ' done' : '')}>
          <span>1</span>
          <div>
            <b>Prepare snapshot</b>
            <small>Bind Merkle root & selection</small>
          </div>
        </div>
        <div className={'dossier-step ' + (step >= 2 ? 'active' : '') + (step > 2 ? ' done' : '')}>
          <span>2</span>
          <div>
            <b>Merchant approval</b>
            <small>Explicit hash-bound gesture</small>
          </div>
        </div>
        <div className={'dossier-step ' + (step === 3 ? 'active' : '')}>
          <span>3</span>
          <div>
            <b>Export / Queue</b>
            <small>PDF, JSON or Mock PIBPL</small>
          </div>
        </div>
      </div>

      {!allowed && (
        <div className="dossier-blocked">
          <p>
            {!ledger.chain.valid
              ? 'Resolve the failed integrity check first before preparing a dossier.'
              : !ledger.consent_purposes.export
                ? 'Dossier export consent is not granted. Grant it on the home page.'
                : 'Select one or more counterfoils above (or click "Include all") to prepare a dossier snapshot.'}
          </p>
          {ids &&
            ids.length === 0 &&
            ledger.chain.valid &&
            ledger.consent_purposes.export &&
            onSelectAll &&
            ledger.entries.length > 0 && (
              <button type="button" className="btn secondary" onClick={onSelectAll}>
                Include all {ledger.entries.length} counterfoils
              </button>
            )}
        </div>
      )}

      {allowed && !preview && (
        <div className="dossier-ready-bar">
          <p>
            Ready to freeze <strong>{counterfoilCount}</strong>{' '}
            {counterfoilCount === 1 ? 'counterfoil' : 'counterfoils'} into a verifiable manifest snapshot.
          </p>
          <button className="btn primary" disabled={busy} onClick={review}>
            <RefreshCw size={15} />
            Review exact snapshot
          </button>
        </div>
      )}

      {preview && (
        <div className="dossier-snapshot" aria-live="polite">
          <div className="dossier-snapshot-head">
            <span className="dna-pill ok">
              <ShieldCheck size={13} /> Snapshot Prepared
            </span>
            <span className="dna-pill info">
              <Clock size={12} /> 10-min session-bound permit
            </span>
          </div>
          <dl>
            <div>
              <dt>Snapshot digest</dt>
              <dd>
                <code>{preview.manifest_hash.slice(0, 18)}…</code>
              </dd>
            </div>
            <div>
              <dt>Merkle root</dt>
              <dd>
                <code>{preview.manifest.merkle_root.slice(0, 18)}…</code>
              </dd>
            </div>
            <div>
              <dt>Counterfoils</dt>
              <dd>{preview.manifest.entry_ids.length} sealed entries</dd>
            </div>
            <div>
              <dt>Stock / Sum insured (paise)</dt>
              <dd>
                {preview.manifest.stock_paise.toLocaleString('en-IN')} /{' '}
                {preview.manifest.sum_insured_paise.toLocaleString('en-IN')}
              </dd>
            </div>
            <div>
              <dt>Scenario</dt>
              <dd>
                {preview.manifest.peril} · loss{' '}
                {preview.manifest.loss_paise?.toLocaleString('en-IN') ?? '—'} paise ·{' '}
                {preview.manifest.location_type}
              </dd>
            </div>
            <div>
              <dt>Consent revision & Policy</dt>
              <dd>
                Rev {preview.manifest.consent_revision} · {preview.manifest.policy_version}
              </dd>
            </div>
          </dl>

          <label className={'dossier-consent-box ' + (acknowledged ? 'checked' : '')}>
            <input
              type="checkbox"
              checked={acknowledged}
              disabled={busy}
              onChange={(e) => setAcknowledged(e.target.checked)}
            />
            <span>
              I approve exactly this snapshot. Any later ledger, selection, or consent change immediately invalidates the permit.
            </span>
          </label>

          <div className="action-row">
            <button
              className="btn primary"
              disabled={!acknowledged || busy || !queueAllowed}
              title={queueAllowed ? undefined : 'Broker queue consent is not granted.'}
              onClick={() => approveAndRun('queue')}
            >
              <Send size={15} />
              Queue in broker sandbox
            </button>
            {(['pdf', 'json'] as const).map((kind) => (
              <button
                key={kind}
                disabled={!acknowledged || busy}
                className="btn secondary"
                onClick={() => approveAndRun(kind)}
              >
                <Download size={15} />
                Download {kind.toUpperCase()}
              </button>
            ))}
            <button className="text-action" disabled={busy} onClick={review}>
              Refresh snapshot
            </button>
          </div>
        </div>
      )}

      {ledger.pibpl_queue[0] && (
        <div className="dossier-receipt">
          <CheckCircle2 size={15} />
          <span>
            Latest queued dossier · <code>{ledger.pibpl_queue[0].dossier_id}</code> (Mock PIBPL Sandbox)
          </span>
        </div>
      )}
    </section>
  );
}
