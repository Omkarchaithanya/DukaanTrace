import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import {
  AlertOctagon,
  ArrowLeft,
  ArrowRight,
  Calculator,
  CheckCircle2,
  Droplets,
  FileCheck2,
  Pause,
  Play,
  ShieldCheck,
  Zap,
} from 'lucide-react';
import { DossierActions } from './DossierActions';
import { api } from '../api';
import type { LedgerResponse, PolicyEvalResponse } from '../types';
import { KiranaStorefrontIllustration } from './Illustrations';

interface Props {
  ledger: LedgerResponse;
  onRefresh: () => Promise<void>;
  onError: (msg: string) => void;
  onSuccess: (msg: string) => void;
}

const STEPS = [
  { label: 'Incident', sub: 'Peril & loss' },
  { label: 'Clause', sub: 'Demo rules' },
  { label: 'Proof', sub: 'Bahi chain' },
  { label: 'Math', sub: 'Z3 arithmetic' },
  { label: 'Outcome', sub: 'Next action' },
];

const LOSS_PRESETS = [
  { label: '₹1.5L', paise: 15_000_000 },
  { label: '₹3.0L', paise: 30_000_000 },
  { label: '₹4.5L', paise: 45_000_000 },
];

export function DisasterReplayView({ ledger, onRefresh, onError, onSuccess }: Props) {
  const [step, setStep] = useState(0);
  const [scenario, setScenario] = useState<'monsoon_flood' | 'electrical_short_circuit'>('monsoon_flood');
  const [lossPaise, setLossPaise] = useState<number>(30_000_000);
  const [evalRes, setEvalRes] = useState<PolicyEvalResponse | null>(null);
  const [problem, setProblem] = useState('');
  const [retry, setRetry] = useState(0);
  const [playing, setPlaying] = useState(() => sessionStorage.getItem('bahi-autoplay') === 'monsoon');

  useEffect(() => {
    sessionStorage.removeItem('bahi-autoplay');
  }, []);

  useEffect(() => {
    if (!playing) return;
    const timer = window.setTimeout(() => {
      if (step === 4) setPlaying(false);
      else setStep(step + 1);
    }, 6000);
    return () => window.clearTimeout(timer);
  }, [playing, step]);

  useEffect(() => {
    let current = true;
    setEvalRes(null);
    setProblem('');
    void api
      .evaluatePolicy({
        peril: scenario,
        loss_paise: lossPaise,
        location_type: 'insured_premises',
      })
      .then((result) => {
        if (current) setEvalRes(result);
      })
      .catch((e) => {
        if (current) setProblem(e instanceof Error ? e.message : 'Replay proof unavailable');
      });
    return () => {
      current = false;
    };
  }, [scenario, lossPaise, ledger.chain.merkle_root, retry]);

  const stockPaise = ledger.total_confirmed_stock_paise || 1;
  const lossRatioPct = Math.min(100, Math.round((lossPaise / stockPaise) * 100));
  const payoutPaise = evalRes?.hypothetical_payout_paise ?? 0;
  const haircutPaise = Math.max(0, lossPaise - payoutPaise);
  const payoutPct = lossPaise > 0 ? Math.round((payoutPaise / lossPaise) * 100) : 0;
  const isFlood = scenario === 'monsoon_flood';

  return (
    <div className="space-y-5">
      {/* Interactive Disaster Simulator Card */}
      <section className="rounded-2xl border border-[#DCE8F2] bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#DCE8F2] pb-4">
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-[#002970]">
                Rehearsal scenario
              </h3>
              <span className="rounded-full bg-[#E8F7FF] px-2.5 py-0.5 text-[10px] font-bold text-[#007BC4]">
                HYPOTHETICAL · Z3 LIVE
              </span>
            </div>
            <p className="mt-0.5 text-xs text-[#64748B]">
              Walk through a hypothetical loss with your actual Bahi ledger and deterministic Z3 policy proof.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5 rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-1">
            <button
              type="button"
              onClick={() => setScenario('monsoon_flood')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                isFlood
                  ? 'bahi-gradient-primary text-white shadow-xs'
                  : 'text-[#64748B] hover:text-[#10233F]'
              }`}
            >
              <Droplets className="h-3.5 w-3.5" />
              Monsoon Waterlogging
            </button>
            <button
              type="button"
              onClick={() => setScenario('electrical_short_circuit')}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                !isFlood
                  ? 'bahi-gradient-primary text-white shadow-xs'
                  : 'text-[#64748B] hover:text-[#10233F]'
              }`}
            >
              <Zap className="h-3.5 w-3.5" />
              Electrical Short-Circuit
            </button>
          </div>
        </div>

        {/* Storefront Stage + Interactive Storyboard */}
        <div className="mt-5 grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
          {/* Left: Interactive Storefront Stage */}
          <div className="space-y-3 lg:col-span-5">
            <div
              data-incident={scenario}
              className="incident-scene relative overflow-hidden rounded-2xl border border-[#DCE8F2] p-4 shadow-inner"
            >
              <div className="relative z-10 flex items-center justify-between gap-2 text-[10px] font-bold">
                <span className="rounded-full bg-white/90 px-2.5 py-1 text-[#002970] shadow-xs">
                  {isFlood ? 'MONSOON FLOOD SIM' : 'ELECTRICAL ARC SIM'}
                </span>
                <span className="rounded-full bg-[#001B44]/85 px-2.5 py-1 text-white">
                  Act {step + 1} / {STEPS.length} · {STEPS[step].label}
                </span>
              </div>

              <div className="relative z-10 my-3 flex justify-center">
                <KiranaStorefrontIllustration
                  mode={isFlood ? 'flood' : 'electrical'}
                  className="w-full max-w-[260px]"
                />
              </div>

              {/* Subtle animated severity water/alert band */}
              {isFlood ? (
                <motion.div
                  aria-hidden="true"
                  initial={false}
                  animate={{ height: `${Math.min(44, 14 + Math.round(lossRatioPct * 0.3))}%` }}
                  transition={{ duration: 0.4 }}
                  className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-[#007BC4]/35 via-[#00BAF2]/20 to-transparent"
                />
              ) : (
                <motion.div
                  aria-hidden="true"
                  animate={{ opacity: [0.15, 0.35, 0.15] }}
                  transition={{ duration: 2.2, repeat: Infinity }}
                  className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#D97706]/25 via-transparent to-transparent"
                />
              )}

              <div className="relative z-10 grid grid-cols-2 gap-2 rounded-xl border border-white/60 bg-white/90 p-2.5 text-[11px] backdrop-blur-xs">
                <div>
                  <span className="block text-[10px] text-[#64748B]">Confirmed Stock</span>
                  <strong className="tabular-inr text-[#002970]">
                    {ledger.total_confirmed_stock_formatted}
                  </strong>
                </div>
                <div>
                  <span className="block text-[10px] text-[#64748B]">Simulated Loss</span>
                  <strong className="tabular-inr text-[#DC2626]">
                    ₹{(lossPaise / 100).toLocaleString('en-IN')}
                  </strong>
                </div>
              </div>
            </div>

            {/* Live Hypothetical Loss Controls */}
            <div className="rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3.5 space-y-2.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-[#002970]">Adjust hypothetical loss</span>
                <span className="font-mono-tabular font-bold text-[#007BC4]">
                  ₹{(lossPaise / 100).toLocaleString('en-IN')} ({lossRatioPct}% of stock)
                </span>
              </div>
              <input
                type="range"
                aria-label="Hypothetical loss amount"
                min={5_000_000}
                max={Math.max(50_000_000, stockPaise)}
                step={2_500_000}
                value={lossPaise}
                onChange={(e) => setLossPaise(Number(e.target.value))}
                className="w-full accent-[#007BC4]"
              />
              <div className="flex flex-wrap gap-1.5">
                {LOSS_PRESETS.map((p) => (
                  <button
                    key={p.label}
                    type="button"
                    onClick={() => setLossPaise(p.paise)}
                    className={`rounded-lg border px-2.5 py-1 text-[11px] font-bold transition ${
                      lossPaise === p.paise
                        ? 'border-[#007BC4] bg-[#E8F7FF] text-[#002970]'
                        : 'border-[#DCE8F2] bg-white text-[#64748B] hover:border-[#00BAF2]'
                    }`}
                  >
                    {p.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Right: 30s Rehearsal & 5-Stage Storyboard */}
          <div className="space-y-4 lg:col-span-7">
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3">
              <button
                type="button"
                className="btn secondary"
                onClick={() => {
                  if (!playing) setStep(0);
                  setPlaying(!playing);
                }}
              >
                {playing ? <Pause size={14} /> : <Play size={14} />}
                {playing ? 'Pause rehearsal' : 'Play 30s rehearsal'}
              </button>
              <div className="flex-1 min-w-[160px]">
                <div className="mb-1 flex justify-between text-[10px] font-bold text-[#64748B]">
                  <span>{playing ? 'Auto-playing 6s per act…' : 'Manual or auto step-through'}</span>
                  <span>{Math.round(((step + 1) / STEPS.length) * 100)}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-[#DCE8F2]">
                  <div
                    className="bahi-gradient-primary h-full transition-all duration-300"
                    style={{ width: `${((step + 1) / STEPS.length) * 100}%` }}
                  />
                </div>
              </div>
            </div>

            {problem && (
              <p role="alert" className="rounded-xl border border-[#DC2626]/40 bg-[#FEF2F2] p-3 text-xs text-[#991B1B]">
                Proof unavailable · {problem}{' '}
                <button className="text-action" onClick={() => setRetry((n) => n + 1)}>
                  Retry
                </button>
              </p>
            )}

            {/* 5-Stage Horizontal Timeline */}
            <div className="replay-timeline grid grid-cols-5 gap-1.5">
              {STEPS.map((item, i) => (
                <button
                  key={item.label}
                  type="button"
                  onClick={() => setStep(i)}
                  aria-current={i === step ? 'step' : undefined}
                  className={`rounded-xl border px-2 py-2 text-center transition ${
                    i === step
                      ? 'bahi-gradient-primary border-transparent text-white shadow-sm'
                      : i < step
                        ? 'border-[#059669]/30 bg-[#ECFDF5] text-[#059669]'
                        : 'border-[#DCE8F2] bg-[#F4F8FC] text-[#64748B] hover:border-[#00BAF2]'
                  }`}
                >
                  <div className="font-mono-tabular text-[10px] font-bold">0{i + 1}</div>
                  <div className="truncate text-[11px] font-bold">{item.label}</div>
                  <div className="hidden truncate text-[9px] opacity-80 sm:block">{item.sub}</div>
                </button>
              ))}
            </div>

            <AnimatePresence mode="wait">
              <motion.div
                key={`${step}-${scenario}-${lossPaise}`}
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.18 }}
                className="min-h-[210px] rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 text-xs"
              >
                {step === 0 && (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-[#002970]">Step 1: Hypothetical Incident</span>
                      <span className="rounded-full bg-white px-2.5 py-0.5 text-[10px] font-bold text-[#64748B] border border-[#DCE8F2]">
                        Stock-only scenario
                      </span>
                    </div>
                    <p className="text-[#10233F]">
                      {isFlood
                        ? 'Hypothetical monsoon waterlogging impacts ground-floor kirana & dry-fruit inventory.'
                        : 'Hypothetical electrical short-circuit damages insured ground-floor shop stock.'}
                    </p>
                    {!isFlood && (
                      <p className="rounded-xl border border-[#D97706]/40 bg-[#FFFBEB] p-2.5 text-[11px] text-[#92400E]">
                        Demo rule BSUS-R04 values shop stock only. Counter equipment is not a
                        valued class in BSUS-DEMO-2026.2, so no equipment amount enters this
                        illustration.
                      </p>
                    )}
                    <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-3">
                      <div className="rounded-xl border border-[#DCE8F2] bg-white p-3">
                        <div className="text-[10px] text-[#64748B]">Hypothetical Loss</div>
                        <div className="tabular-inr mt-0.5 text-sm font-bold text-[#DC2626]">
                          {evalRes?.loss_formatted ?? `₹${(lossPaise / 100).toLocaleString('en-IN')}`}
                        </div>
                      </div>
                      <div className="rounded-xl border border-[#DCE8F2] bg-white p-3">
                        <div className="text-[10px] text-[#64748B]">Confirmed Bahi Stock</div>
                        <div className="tabular-inr mt-0.5 text-sm font-bold text-[#002970]">
                          {ledger.total_confirmed_stock_formatted}
                        </div>
                      </div>
                      <div className="rounded-xl border border-[#DCE8F2] bg-white p-3">
                        <div className="text-[10px] text-[#64748B]">Demo Sum Insured</div>
                        <div className="tabular-inr mt-0.5 text-sm font-bold text-[#007BC4]">
                          {evalRes?.sum_insured_formatted ?? '₹5,00,000.00'}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {step === 1 && (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-[#002970]">
                        Step 2: Demo Policy Clauses ({evalRes?.policy_version ?? ledger.policy_version})
                      </span>
                      <span className="rounded-full bg-[#E8F7FF] px-2.5 py-0.5 text-[10px] font-bold text-[#007BC4]">
                        ILLUSTRATIVE ONLY
                      </span>
                    </div>
                    {evalRes ? (
                      <ul className="space-y-2">
                        {evalRes.citations.slice(0, 3).map((c) => (
                          <li key={c.clause_id} className="rounded-xl border border-[#DCE8F2] bg-white p-3">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono-tabular font-bold text-[#007BC4]">
                                {c.clause_id} · Page {c.page}
                              </span>
                              <span className="text-[10px] font-semibold text-[#64748B]">
                                {c.section}
                              </span>
                            </div>
                            <p className="mt-1 text-[#10233F]">{c.summary}</p>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <div className="rounded-xl border border-dashed border-[#DCE8F2] bg-white p-4 text-[#64748B]">
                        Evaluating demo policy clauses with Z3…
                      </div>
                    )}
                  </div>
                )}

                {step === 2 && (
                  <div className="space-y-3">
                    <div className="font-bold text-[#002970]">
                      Step 3: Cryptographic Evidence Readiness
                    </div>
                    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                      <div className="rounded-xl border border-[#007BC4]/30 bg-white p-3.5">
                        <div className="flex items-center gap-1.5 font-bold text-[#002970]">
                          <FileCheck2 className="h-4 w-4 text-[#007BC4]" /> Required Incident Evidence
                        </div>
                        <ul className="mt-2 space-y-1.5 text-[11px] text-[#334155]">
                          <li className="flex items-center gap-1.5">
                            <CheckCircle2 className="h-3.5 w-3.5 text-[#059669]" />
                            Supplier GST bills & SHA-256 digests
                          </li>
                          <li className="flex items-center gap-1.5">
                            <CheckCircle2 className="h-3.5 w-3.5 text-[#059669]" />
                            Human-confirmed Bahi stock total
                          </li>
                          <li className="flex items-center gap-1.5">
                            <AlertOctagon className="h-3.5 w-3.5 text-[#D97706]" />
                            Physical damage photos & survey (post-loss)
                          </li>
                        </ul>
                      </div>
                      <div className="rounded-xl border border-[#059669]/30 bg-[#ECFDF5] p-3.5">
                        <div className="flex items-center gap-1.5 font-bold text-[#065F46]">
                          <ShieldCheck className="h-4 w-4" /> Live Ledger Verification
                        </div>
                        <ul className="mt-2 space-y-1 text-[11px] text-[#065F46]">
                          <li>Sealed entries: <strong>{ledger.entries.length}</strong></li>
                          <li>Chain status: <strong>{ledger.chain.valid ? 'VERIFIED' : 'TAMPERED'}</strong></li>
                          <li>Merkle head: <code>{ledger.chain.merkle_root.slice(0, 14)}…</code></li>
                        </ul>
                      </div>
                    </div>
                  </div>
                )}

                {step === 3 && (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="flex items-center gap-1.5 font-bold text-[#002970]">
                        <Calculator className="h-4 w-4 text-[#007BC4]" />
                        Step 4: Z3 Average Clause Math
                      </span>
                      <span className="font-mono-tabular text-[11px] font-bold text-[#007BC4]">
                        {payoutPct}% eligible ratio
                      </span>
                    </div>
                    {evalRes ? (
                      <>
                        <div className="rounded-xl border border-[#DCE8F2] bg-white p-3 space-y-2">
                          <div className="h-3 overflow-hidden rounded-full bg-[#FEF3C7] flex">
                            <div
                              className="bg-[#059669] h-full transition-all duration-300"
                              style={{ width: `${payoutPct}%` }}
                              title="Hypothetical Eligible"
                            />
                          </div>
                          <div className="flex justify-between text-[11px] font-semibold">
                            <span className="text-[#059669]">
                              Eligible: {evalRes.hypothetical_payout_formatted ?? '—'}
                            </span>
                            <span className="text-[#D97706]">
                              Haircut: ₹{(haircutPaise / 100).toLocaleString('en-IN')}
                            </span>
                          </div>
                        </div>
                        <p className="rounded-lg bg-white border border-[#DCE8F2] px-3 py-2 font-mono-tabular font-semibold text-[#002970]">
                          {evalRes.formula_text}
                        </p>
                        <ul className="list-disc space-y-1 pl-4 text-[#10233F]">
                          {evalRes.calculation_steps.map((s, idx) => (
                            <li key={idx}>{s}</li>
                          ))}
                        </ul>
                      </>
                    ) : (
                      <div className="rounded-xl border border-dashed border-[#DCE8F2] bg-white p-4 text-[#64748B]">
                        Computing deterministic Z3 arithmetic…
                      </div>
                    )}
                  </div>
                )}

                {step === 4 && (
                  <div className="space-y-3">
                    <div className="font-bold text-[#002970]">
                      Step 5: Hypothetical Outcome & Next Safe Action
                    </div>
                    {evalRes ? (
                      <>
                        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                          <div className="rounded-xl border border-[#059669]/30 bg-[#ECFDF5] p-3">
                            <div className="text-[10px] font-bold text-[#059669]">
                              Hypothetical Eligible (Demo Rules)
                            </div>
                            <div className="tabular-inr mt-0.5 text-lg font-extrabold text-[#059669]">
                              {evalRes.hypothetical_payout_formatted ?? 'Abstained'}
                            </div>
                          </div>
                          <div className="rounded-xl border border-[#D97706]/30 bg-[#FFFBEB] p-3">
                            <div className="text-[10px] font-bold text-[#D97706]">
                              Average Clause Haircut
                            </div>
                            <div className="tabular-inr mt-0.5 text-lg font-extrabold text-[#D97706]">
                              {evalRes.haircut_formatted ?? 'Unavailable'}
                            </div>
                          </div>
                        </div>
                        <p className="rounded-xl border border-[#DCE8F2] bg-white p-2.5 text-[11px] font-medium text-[#64748B]">
                          {evalRes.disclaimer}
                        </p>
                      </>
                    ) : (
                      <div className="rounded-xl border border-dashed border-[#DCE8F2] bg-white p-4 text-[#64748B]">
                        Loading hypothetical outcome…
                      </div>
                    )}
                  </div>
                )}
              </motion.div>
            </AnimatePresence>

            <div className="flex items-center justify-between">
              <button
                type="button"
                disabled={step === 0}
                onClick={() => setStep((s) => Math.max(0, s - 1))}
                className="inline-flex min-h-[40px] items-center gap-1 rounded-xl border border-[#DCE8F2] bg-white px-3.5 py-2 text-xs font-bold text-[#10233F] disabled:opacity-40"
              >
                <ArrowLeft className="h-3.5 w-3.5" /> Back
              </button>
              <button
                type="button"
                onClick={() => setStep((s) => (s < STEPS.length - 1 ? s + 1 : 0))}
                className="bahi-gradient-primary inline-flex min-h-[40px] items-center gap-1 rounded-xl px-4 py-2 text-xs font-bold text-white"
              >
                {step < STEPS.length - 1 ? (
                  <>
                    Next Step <ArrowRight className="h-3.5 w-3.5" />
                  </>
                ) : (
                  <>
                    <Play className="h-3.5 w-3.5" /> Replay Again
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </section>

      {step === 4 && (
        <DossierActions
          ledger={ledger}
          scenario={scenario}
          onError={onError}
          onSuccess={onSuccess}
          onRefresh={onRefresh}
        />
      )}
    </div>
  );
}
