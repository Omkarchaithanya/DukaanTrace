import { useEffect, useRef, useState } from 'react';
import { Activity, RotateCcw, ShieldAlert, SlidersHorizontal, X } from 'lucide-react';
import { api } from '../api';

type Tab = 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay' | 'mobile';

interface Props {
  open: boolean;
  onClose: () => void;
  onNavigate: (tab: Tab) => void;
  onReset: () => Promise<void>;
  onTamper: () => Promise<void>;
}

export function JudgeControlDrawer({ open, onClose, onNavigate, onReset, onTamper }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [error, setError] = useState('');
  const [events, setEvents] = useState<
    Array<{
      audit_id: string;
      actor_type: string;
      action: string;
      entity_ref: string;
      outcome: string;
      metadata_json: string;
      created_at: string;
    }>
  >([]);

  useEffect(() => {
    if (!open) return;
    dialog.current?.showModal();
    let current = true; setError('');
    void api
      .getAuditEvents(15)
      .then(res => { if (current) setEvents(res.events) })
      .catch(e => { if (current) setError(e.message) });
    return () => { current = false };
  }, [open]);

  if (!open) return null;

  return (
    <dialog ref={dialog} className="judge-drawer" onCancel={onClose} aria-label="Judge controls">
      <aside
        aria-label="Judge Controls Drawer"
        className="flex h-full w-full max-w-md flex-col border-l border-[#DCE8F2] bg-white shadow-2xl"
      >
        <div className="flex items-center justify-between border-b border-[#DCE8F2] px-5 py-4">
          <div className="flex items-center gap-2">
            <SlidersHorizontal className="h-4 w-4 text-[#007BC4]" />
            <h2 className="text-sm font-bold text-[#002970]">Judge Technical Demo Controls</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-[#64748B] hover:bg-[#F4F8FC]"
            aria-label="Close Judge Controls"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="flex-1 space-y-5 overflow-y-auto p-5 text-xs">
          {/* Quick Reset & Tamper */}
          <div className="space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
              Demo State Controls
            </div>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => { onClose(); void onReset() }}
                className="inline-flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl bg-[#002970] px-3 py-2 font-semibold text-white hover:bg-[#001B44]"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                Open clean demo
              </button>
              <button
                type="button"
                onClick={() => { onClose(); void onTamper() }}
                className="inline-flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl border border-[#DC2626]/40 bg-[#FEF2F2] px-3 py-2 font-semibold text-[#DC2626] hover:bg-[#FEE2E2]"
              >
                <ShieldAlert className="h-3.5 w-3.5" />
                Tamper 1 Digit
              </button>
            </div>
          </div>

          {/* 5-Act Navigation */}
          <div className="space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
              Capability Walkthrough
            </div>
            <div className="space-y-1.5">
              {[
                { tab: 'intake' as Tab, label: 'Act 1: AI Extraction, Abstention & Prompt-Injection Defense' },
                { tab: 'counterfoil' as Tab, label: 'Act 2: Digital Evidence Passport, QR & Tamper Detection' },
                { tab: 'policy' as Tab, label: 'Act 3: Formal Z3 SMT Proofs & Out-of-Scope Abstention' },
                { tab: 'replay' as Tab, label: 'Act 4–5: Disaster Replay, Hash-Bound Consent & Dossier' },
              ].map((item) => (
                <button
                  key={item.tab}
                  type="button"
                  onClick={() => {
                    onNavigate(item.tab);
                    onClose();
                  }}
                  className="flex min-h-[44px] w-full items-center justify-between rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] px-3.5 py-2 text-left font-medium text-[#10233F] hover:border-[#007BC4] hover:bg-[#E8F7FF]"
                >
                  <span>{item.label}</span>
                  <span className="text-[#007BC4]">→</span>
                </button>
              ))}
            </div>
          </div>

          {/* Hackathon Ground Rules Summary */}
          <details className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-3">
            <summary className="cursor-pointer text-[11px] font-bold uppercase tracking-wider text-[#002970]">
              Hackathon Ground Rules (Theme 4)
            </summary>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-snug text-[#10233F]">
              <li>
                <strong>1. AI-Removal Test:</strong> Unfamiliar bill OCR + grounded extraction (no-AI baseline 88.9% on 9 held-out bills; optional Grok via <code className="font-mono-tabular">XAI_API_KEY</code>).
              </li>
              <li>
                <strong>2. Size of Prize:</strong> 16.4M Paytm subscription merchants (Q2 FY27) → 1.64M illustrative segment (10% assumption) → 16.4k–49.2k 12–24m capture (1%–3% assumption).
              </li>
              <li>
                <strong>3. Right to Win:</strong> Soundbox closing loop + settlement surge signals + 51.8k field staff + PIBPL broking route (integrations simulated in demo).
              </li>
              <li>
                <strong>4. Regulatory Realism:</strong> IRDAI distribution only via PIBPL (no AI underwriting); DPDP 4-purpose consent + PII redaction enforced live.
              </li>
              <li>
                <strong>5. Smallest Test (30–60d):</strong> 50 vs 50 Bengaluru cluster pilot; <strong>1 metric:</strong> 7-day reviewer-accepted dossier completeness (Target ≥70%, Kill &lt;50%).
              </li>
            </ul>
          </details>

          {/* Real Backend Audit Event Trace */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-[#64748B]">
                <Activity className="h-3.5 w-3.5 text-[#007BC4]" />
                Real Backend Audit Trace
              </span>
              <span className="font-mono-tabular text-[10px] text-[#64748B]">SQLite audit_events</span>
            </div>
            <div className="space-y-1.5">
              {error || events.length === 0 ? (
                <p className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-3 text-[#64748B]">
                  {error || "No audit events recorded yet."}
                </p>
              ) : (
                events.map((ev) => (
                  <div
                    key={ev.audit_id}
                    className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-2.5 font-mono-tabular text-[10px]"
                  >
                    <div className="flex items-center justify-between font-bold text-[#002970]">
                      <span>{ev.action}</span>
                      <span className={ev.outcome === "blocked" ? "bad" : "text-[#075d76]"}>{ev.outcome}</span>
                    </div>
                    <div className="mt-0.5 text-[#64748B]">
                      {ev.actor_type} • {ev.entity_ref}
                    </div>
                    <div className="mt-0.5 text-[9px] text-[#64748B]">{ev.created_at}</div>
                    {ev.metadata_json && ev.metadata_json !== '{}' && <details><summary>Event details</summary><pre className="whitespace-pre-wrap break-all">{ev.metadata_json}</pre></details>}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </aside>
    </dialog>
  );
}
