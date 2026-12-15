import { ShieldCheck, ShieldOff } from 'lucide-react';
import type { ConsentPurpose, MerchantProfile } from '../types';

interface Props {
  merchant: MerchantProfile;
  onChange: (purpose: ConsentPurpose, granted: boolean) => void;
  busyPurpose: ConsentPurpose | null;
}

const DETAIL: Record<ConsentPurpose, string> = {
  intake: 'Read uploaded bills and confirm Bahi ledger entries.',
  external_inference:
    'Send redacted invoice text to a third-party model. Off by default; the local reader runs instead.',
  export: 'Export an approved evidence dossier for this merchant.',
  queue: 'Submit an approved dossier to the mock PIBPL broker queue.',
};

export function ConsentPanel({ merchant, onChange, busyPurpose }: Props) {
  return (
    <section className="panel consent-panel" id="consent-panel" aria-labelledby="consent-heading">
      <h2 id="consent-heading">
        <ShieldCheck />
        Data-use permissions
      </h2>
      <p className="text-xs">
        Demo DPDP consent is tracked per purpose. Every decision is appended to a
        revision history; nothing is edited in place. Revoking a purpose also
        invalidates any open dossier approval that depended on it.
      </p>
      <ul className="consent-list">
        {merchant.consent_purposes.map((state) => (
          <li key={state.purpose}>
            <div>
              <b>{state.label}</b>
              <p>{DETAIL[state.purpose]}</p>
              <small>
                Revision {state.revision}
                {state.updated_at ? ` · ${new Date(state.updated_at).toLocaleString()}` : ''}
              </small>
            </div>
            <div className="consent-controls">
              <span className={`consent-state ${state.granted ? 'positive' : 'negative'}`}>
                {state.granted ? <ShieldCheck size={13} /> : <ShieldOff size={13} />}
                {state.granted ? 'Granted' : 'Not granted'}
              </span>
              <button
                type="button"
                className="btn secondary"
                aria-pressed={state.granted}
                disabled={busyPurpose === state.purpose}
                onClick={() => onChange(state.purpose, !state.granted)}
              >
                {busyPurpose === state.purpose
                  ? 'Saving…'
                  : state.granted
                    ? `Revoke ${state.purpose.replace('_', ' ')}`
                    : `Grant ${state.purpose.replace('_', ' ')}`}
              </button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
