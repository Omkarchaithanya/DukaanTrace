import { QRCodeSVG } from 'qrcode.react';
import { BadgeCheck, ExternalLink } from 'lucide-react';
import type { BahiEntry, MerchantProfile } from '../types';
import { BahiLogo } from './BahiLogo';

export function Passport({
  entry,
  merchant,
  status,
  url,
}: {
  entry: BahiEntry;
  merchant: MerchantProfile;
  status: string;
  url: string;
}) {
  const facts = [
    ['Invoice date', entry.invoice_date],
    ['Entry type', entry.entry_type],
    ['Confirmed by', entry.confirmed_by],
    ['Confirmation time', entry.created_at],
    ['Settlement reference', entry.settlement_utr || 'None linked'],
    ['Merchant ID', merchant.merchant_id],
  ];
  return (
    <article className="passport">
      <div className="passport-head">
        <BahiLogo variant="compact" />
        <span className="passport-serial">
          COUNTERFOIL / {String(entry.seq_no).padStart(4, '0')}
        </span>
      </div>
      <div className="passport-title">
        <span className="section-kicker">Merchant evidence record</span>
        <h2>Digital Evidence Passport</h2>
        <small>{entry.entry_id}</small>
      </div>
      <div className="passport-body">
        <div>
          <span className="field-label">Supplier</span>
          <h3>{entry.supplier_name}</h3>
          <p>{entry.item_summary}</p>
          <span className="field-label">Merchant-confirmed amount</span>
          <strong className="cert-amount">{entry.amount_formatted}</strong>
          <p>Declared by {merchant.display_name}</p>
        </div>
        <a className="qr-block" href={url}>
          <QRCodeSVG
            value={url}
            size={94}
            marginSize={4}
            level="M"
            fgColor="#002970"
          />
          <span>
            Verify record <ExternalLink size={11} />
          </span>
        </a>
      </div>
      <dl className="cert-facts">
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <div className="cert-bottom">
        <span
          className={
            'seal ' + (status === 'Sealed in Bahi' ? 'sealed' : 'unsealed')
          }
        >
          <BadgeCheck size={17} />
          {status}
        </span>
        <small>Local demo record</small>
      </div>
      <details className="cert-hashes">
        <summary>Cryptographic details</summary>
        {[
          ['Evidence digest', entry.evidence_digest],
          ['Previous hash', entry.prev_hash],
          ['Entry hash', entry.entry_hash],
          ['Merkle root at seal', entry.merkle_root],
        ].map(([k, v]) => (
          <p key={k}>
            <b>{k}</b>
            <code>{v}</code>
          </p>
        ))}
      </details>
      <p className="legal">
        Tamper-evident demo record. A payment reference does not establish
        ownership. No legal digital signature or insurance decision.
      </p>
    </article>
  );
}
