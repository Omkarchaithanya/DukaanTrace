import { useState } from 'react';
import { Check, ChevronDown, ChevronUp, Copy, ShieldCheck } from 'lucide-react';
import type { LedgerResponse } from '../types';

export function TrustInspector({ ledger }: { ledger: LedgerResponse }) {
  const [expanded, setExpanded] = useState(false);
  const [copied, setCopied] = useState(false);

  async function copyMerkle() {
    try { await navigator.clipboard.writeText(ledger.chain.merkle_root); } catch { return; }
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  }

  return (
    <div className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-sm">
      <button
        type="button"
        onClick={() => setExpanded((v) => !v)}
        className="flex w-full items-center justify-between text-left"
      >
        <span className="flex items-center gap-2 text-xs font-bold text-[#002970]">
          <ShieldCheck className="h-4 w-4 text-[#007BC4]" />
          Trust &amp; Invariant Inspector
        </span>
        {expanded ? (
          <ChevronUp className="h-4 w-4 text-[#64748B]" />
        ) : (
          <ChevronDown className="h-4 w-4 text-[#64748B]" />
        )}
      </button>

      {expanded && (
        <div className="mt-3 space-y-2 text-xs">
          <div className="flex justify-between border-b border-[#DCE8F2]/60 pb-1.5">
            <span className="text-[#64748B]">Money Spine</span>
            <span className="font-semibold text-[#10233F]">Integer Paise (INR)</span>
          </div>
          <div className="flex justify-between border-b border-[#DCE8F2]/60 pb-1.5">
            <span className="text-[#64748B]">Ledger Triggers</span>
            <span className={ledger.append_only_triggers ? "ok" : "bad"}>{ledger.append_only_triggers ? "Append-only" : "Trigger check failed"}</span>
          </div>
          <div className="flex justify-between border-b border-[#DCE8F2]/60 pb-1.5">
            <span className="text-[#64748B]">Chain Integrity</span>
            <span className={`font-bold ${ledger.chain.valid ? 'text-[#059669]' : 'text-[#DC2626]'}`}>
              {ledger.chain.valid ? 'VERIFIED' : 'TAMPERED'}
            </span>
          </div>
          <div className="flex justify-between border-b border-[#DCE8F2]/60 pb-1.5">
            <span className="text-[#64748B]">Policy Solver</span>
            <span className="font-semibold text-[#002970]">Z3 SMT · {ledger.policy_version}</span>
          </div>
          <div className="flex justify-between pb-1">
            <span className="text-[#64748B]">Live Integrations</span>
            <span className="font-semibold text-[#D97706]">Sandbox Only</span>
          </div>

          <div className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-2.5">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-bold uppercase text-[#64748B]">Active Merkle Head</span>
              <button
                type="button"
                onClick={copyMerkle}
                className="inline-flex items-center gap-1 text-[10px] font-semibold text-[#007BC4] hover:underline"
              >
                {copied ? <Check className="h-3 w-3 text-[#059669]" /> : <Copy className="h-3 w-3" />}
                {copied ? 'Copied' : 'Copy'}
              </button>
            </div>
            <p className="mt-1 font-mono-tabular text-[10px] text-[#10233F] break-all">
              {ledger.chain.merkle_root}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
