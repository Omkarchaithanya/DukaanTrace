import { useEffect, useState } from 'react';
import { ArrowLeft, CheckCircle2, HelpCircle, Lock, RotateCcw, ShieldAlert } from 'lucide-react';
import { api } from '../api';
import { BahiLogo } from './BahiLogo';

interface Props {
  entryId: string;
  onBack: () => void;
}

export function VerificationPortal({ entryId, onBack }: Props) {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState<Awaited<ReturnType<typeof api.verifyCounterfoil>> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    void api
      .verifyCounterfoil(entryId)
      .then(setData)
      .catch((e) => setError(e instanceof Error ? e.message : 'Verification service unavailable'))
      .finally(() => setLoading(false));
  }, [entryId]);

  return (
    <div className="min-h-screen bg-[#F4F8FC] px-4 py-8">
      <div className="mx-auto max-w-lg space-y-4">
        <div className="flex items-center justify-between">
          <BahiLogo variant="full" />
          <span className="rounded-full border border-[#DCE8F2] bg-white px-2.5 py-1 text-[10px] font-bold text-[#002970]">
            QR VERIFICATION PORTAL
          </span>
        </div>

        <div className="rounded-2xl border border-[#DCE8F2] bg-white p-6 shadow-md">
          {loading ? (
            <div className="py-8 text-center text-sm text-[#64748B]">
              Verifying counterfoil <span className="font-mono-tabular">{entryId}</span> against ledger chain…
            </div>
          ) : error ? (
            <div className="space-y-2 text-center">
              <ShieldAlert className="mx-auto h-10 w-10 text-[#DC2626]" />
              <h1 className="text-lg font-bold text-[#10233F]">{error.startsWith('HTTP 403')?'Access restricted':error.startsWith('HTTP 404')?'Record not found':'Verification unavailable'}</h1>
              <p className="text-xs text-[#64748B]">{error}</p><button className="btn secondary" onClick={()=>location.reload()}>Retry verification</button>
            </div>
          ) : data ? (
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                {data.status === 'VERIFIED' && <CheckCircle2 className="h-9 w-9 text-[#059669]" />}
                {data.status === 'INTEGRITY_FAILED' && <ShieldAlert className="h-9 w-9 text-[#DC2626]" />}
                {data.status === 'NOT_FOUND' && <HelpCircle className="h-9 w-9 text-[#64748B]" />}
                {data.status === 'REVERSED' && <RotateCcw className="h-9 w-9 text-[#D97706]" />}
                {data.status === 'CONSENT_REVOKED' && <Lock className="h-9 w-9 text-[#D97706]" />}
                <div>
                  <div className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                    Counterfoil Status
                  </div>
                  <h1 className="text-xl font-bold text-[#10233F]">{data.status==='CONSENT_REVOKED'?'Access restricted':data.status.replaceAll('_', ' ')}</h1>
                </div>
              </div>

              <p className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-3 text-xs text-[#10233F]">
                {data.reason}
              </p>

              <div className="grid grid-cols-2 gap-2.5 text-xs">
                <div className="rounded-xl border border-[#DCE8F2] p-2.5">
                  <div className="text-[10px] font-bold uppercase text-[#64748B]">Counterfoil ID</div>
                  <div className="mt-0.5 font-mono-tabular font-semibold">{data.entry_id}</div>
                </div>
                <div className="rounded-xl border border-[#DCE8F2] p-2.5">
                  <div className="text-[10px] font-bold uppercase text-[#64748B]">Sequence / Type</div>
                  <div className="mt-0.5 font-mono-tabular font-semibold">
                    {data.seq_no ? `#${data.seq_no} • ${data.entry_type}` : '—'}
                  </div>
                </div>
                {data.entry_hash_prefix && (
                  <div className="rounded-xl border border-[#DCE8F2] p-2.5">
                    <div className="text-[10px] font-bold uppercase text-[#64748B]">Entry Hash (Prefix)</div>
                    <div className="mt-0.5 font-mono-tabular font-semibold">{data.entry_hash_prefix}…</div>
                  </div>
                )}
                {data.merkle_root_prefix && (
                  <div className="rounded-xl border border-[#DCE8F2] p-2.5">
                    <div className="text-[10px] font-bold uppercase text-[#64748B]">Merkle Root (Prefix)</div>
                    <div className="mt-0.5 font-mono-tabular font-semibold">{data.merkle_root_prefix}…</div>
                  </div>
                )}
              </div>

              <p className="rounded-lg bg-[#E8F7FF] px-3 py-2 text-[11px] font-medium text-[#002970]">
                {data.disclaimer} Minimal public disclosure enforced—raw invoices and PII are never exposed via QR.
              </p>
            </div>
          ) : null}

          {['localhost','127.0.0.1','[::1]'].includes(location.hostname) && <button
            type="button"
            onClick={onBack}
            className="mt-5 inline-flex min-h-[44px] w-full items-center justify-center gap-2 rounded-xl bg-[#002970] px-4 py-2 text-xs font-bold text-white hover:bg-[#001B44]"
          >
            <ArrowLeft className="h-4 w-4" />
            Open local merchant workspace
          </button>}
        </div>
      </div>
    </div>
  );
}
