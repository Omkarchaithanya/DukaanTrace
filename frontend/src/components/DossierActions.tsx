import { useState } from 'react';
import { Download, FolderCheck, Send } from 'lucide-react';
import { api } from '../api';
import type { LedgerResponse } from '../types';

export async function downloadFile(url: string, name: string) {
  const res = await fetch(url, { cache: 'no-store' });
  if (!res.ok)
    throw new Error(
      (await res.json().catch(() => ({}))).detail ||
        `Download failed (HTTP ${res.status}).`,
    );
  const blob = URL.createObjectURL(await res.blob());
  const link = document.createElement('a');
  link.href = blob;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(blob), 1000);
}

interface Props {
  ledger: LedgerResponse;
  scenario?: string;
  ids?: string[];
  onRefresh: () => Promise<void>;
  onError: (msg: string) => void;
  onSuccess: (msg: string) => void;
}
export function DossierActions({
  ledger,
  scenario = 'monsoon_flood',
  ids,
  onRefresh,
  onError,
  onSuccess,
}: Props) {
  const [approved, setApproved] = useState('');
  const [busy, setBusy] = useState(false);
  const revision = JSON.stringify([
    ledger.approval_token,
    ledger.consent_updated_at,
    ids,
    scenario,
  ]);
  const allowed =
    ledger.chain.valid &&
    ledger.consent_status === 'granted' &&
    (ids === undefined || ids.length > 0);
  const checked = allowed && revision === approved;
  async function run(action: 'pdf' | 'json' | 'queue') {
    if (!checked || busy) return;
    setBusy(true);
    const body = {
      approval_token: ledger.approval_token,
      consent_updated_at: ledger.consent_updated_at,
      peril: scenario,
      loss_paise: 30000000,
      location_type: 'insured_premises',
      entry_ids: ids,
    };
    try {
      if (action === 'queue') {
        const receipt = await api.submitPibpl(body);
        onSuccess(`Queued in Mock PIBPL Sandbox · ${receipt.dossier_id}`);
        await onRefresh();
      } else {
        const q = new URLSearchParams({
          approval_token: body.approval_token,
          consent_updated_at: body.consent_updated_at,
          peril: scenario,
          loss_paise: String(body.loss_paise),
          location_type: body.location_type,
        });
        ids?.forEach((id) => q.append('entry_ids', id));
        await downloadFile(
          '/api/v1/dossier/export.' + action + '?' + q,
          'bahi-dossier.' + action,
        );
        onSuccess('Dossier downloaded.');
      }
    } catch (e) {
      setApproved('');
      onError(e instanceof Error ? e.message : 'Dossier unavailable.');
      await onRefresh().catch(() => {});
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="panel dossier no-print">
      <h2>
        <FolderCheck />
        Evidence dossier
      </h2>
      <p>
        {ids?.length ?? ledger.entries.length} counterfoils ·{' '}
        {ledger.policy_version} · Full ledger{' '}
        {ledger.total_confirmed_stock_formatted}
      </p>
      <details>
        <summary>Hash-bound approval token</summary>
        <code>{ledger.approval_token}</code>
      </details>
      <label>
        <input
          type="checkbox"
          checked={checked}
          disabled={!allowed}
          onChange={(e) => setApproved(e.target.checked ? revision : '')}
        />{' '}
        I approve this evidence bundle for export or the local Mock PIBPL
        Sandbox queue.
      </label>
      {!allowed && (
        <p>
          {!ledger.chain.valid
            ? 'Resolve the failed integrity check first.'
            : ledger.consent_status !== 'granted'
              ? 'Merchant consent is required.'
              : 'Select a counterfoil to prepare a dossier.'}
        </p>
      )}
      <div className="action-row">
        <button
          className="btn primary"
          disabled={!checked || busy}
          onClick={() => run('queue')}
        >
          <Send size={15} />
          Send evidence pack to broker desk (sandbox)
        </button>
        {(['pdf', 'json'] as const).map((kind) => (
          <button
            key={kind}
            disabled={!checked || busy}
            className="btn secondary"
            onClick={() => run(kind)}
          >
            <Download size={15} />
            Download {kind.toUpperCase()}
          </button>
        ))}
      </div>
      {ledger.pibpl_queue[0] && (
        <small>
          Latest queued dossier · {ledger.pibpl_queue[0].dossier_id}
        </small>
      )}
    </section>
  );
}
