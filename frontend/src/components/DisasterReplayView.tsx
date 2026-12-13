import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import {
  AlertOctagon,
  ArrowLeft,
  ArrowRight,
  Play,
  ShieldCheck,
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

const STEPS = ['Incident', 'Clause', 'Proof', 'Math', 'Outcome'];

export function DisasterReplayView({ ledger, onRefresh, onError, onSuccess }: Props) {
  const [step, setStep] = useState(0);
  const [scenario, setScenario] = useState<'monsoon_flood' | 'electrical_short_circuit'>('monsoon_flood');
  const [evalRes, setEvalRes] = useState<PolicyEvalResponse | null>(null);
  const [problem,setProblem]=useState('');
  const [retry,setRetry]=useState(0);
  const [playing,setPlaying]=useState(()=>sessionStorage.getItem('bahi-autoplay')==='monsoon');
  useEffect(()=>{sessionStorage.removeItem('bahi-autoplay')},[]);
  useEffect(()=>{
    if (!playing) return;
    const timer=window.setTimeout(()=>{if(step===4)setPlaying(false);else setStep(step+1)},6000);
    return ()=>window.clearTimeout(timer);
  },[playing,step]);
  useEffect(() => {
    let current=true;
    setEvalRes(null); setProblem('');
    void api
      .evaluatePolicy({
        peril: scenario,
        loss_paise: 30_000_000,
        location_type: 'insured_premises',
      })
      .then(result=>{if(current)setEvalRes(result)})
      .catch(e=>{if(current)setProblem(e instanceof Error?e.message:'Replay proof unavailable')});
    return ()=>{current=false};
  }, [scenario, ledger.approval_token, retry]);

  return (
    <div className="space-y-5">
      {/* Interactive Disaster Simulator Card */}
      <section className="rounded-2xl border border-[#DCE8F2] bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-[#002970]">
              Rehearsal scenario
            </h3>
            <p className="text-xs text-[#64748B]">
              Walk through a hypothetical loss with your actual Bahi ledger and Z3 policy proof.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5 rounded-xl bg-[#F4F8FC] p-1 border border-[#DCE8F2]">
            <button
              type="button"
              onClick={() => setScenario('monsoon_flood')}
              className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                scenario === 'monsoon_flood'
                  ? 'bahi-gradient-primary text-white shadow-xs'
                  : 'text-[#64748B] hover:text-[#10233F]'
              }`}
            >
              Monsoon Waterlogging
            </button>
            <button
              type="button"
              onClick={() => setScenario('electrical_short_circuit')}
              className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                scenario === 'electrical_short_circuit'
                  ? 'bahi-gradient-primary text-white shadow-xs'
                  : 'text-[#64748B] hover:text-[#10233F]'
              }`}
            >
              Electrical Short-Circuit
            </button>
          </div>
        </div>

        {/* Storefront Illustration + Storyboard */}
        <div className="mt-5 grid grid-cols-1 items-center gap-5 lg:grid-cols-12">
          <div data-incident={scenario} className="incident-scene flex flex-col items-center justify-center rounded-2xl border border-[#DCE8F2] p-4 lg:col-span-5">
            <KiranaStorefrontIllustration
              mode={scenario === 'monsoon_flood' ? 'flood' : 'electrical'}
              className="w-full max-w-[260px]"
            />
            <span className="mt-2 rounded-full bg-white px-3 py-1 text-[10px] font-bold text-[#002970] border border-[#DCE8F2]">
              {scenario === 'monsoon_flood' ? 'Hypothetical Monsoon Waterlogging' : 'Hypothetical Electrical Warning'}
            </span>
          </div>

          <div className="space-y-4 lg:col-span-7">
            <button className="btn secondary" onClick={()=>{if(!playing)setStep(0);setPlaying(!playing)}}><Play size={14}/>{playing?'Pause rehearsal':'Play 30s rehearsal'}</button>
            {problem && <p role="alert">Proof unavailable · {problem} <button className="text-action" onClick={()=>setRetry(n=>n+1)}>Retry</button></p>}
            {/* 5-Stage Horizontal Timeline */}
            <div className="replay-timeline grid grid-cols-5 gap-1.5">
              {STEPS.map((label, i) => (
                <button
                  key={label}
                  type="button"
                  onClick={() => setStep(i)}
                  aria-current={i === step ? 'step' : undefined}
                  className={`rounded-xl border px-2 py-2 text-center text-xs font-bold transition ${
                    i === step
                      ? 'bahi-gradient-primary border-transparent text-white shadow-sm'
                      : i < step
                      ? 'border-[#059669]/30 bg-[#ECFDF5] text-[#059669]'
                      : 'border-[#DCE8F2] bg-[#F4F8FC] text-[#64748B]'
                  }`}
                >
                  <div className="font-mono-tabular text-[10px]">{i + 1}</div>
                  <div className="truncate text-[11px]">{label}</div>
                </button>
              ))}
            </div>

            <AnimatePresence mode="wait">
              <motion.div
                key={`${step}-${scenario}`}
                initial={{ opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.18 }}
                className="min-h-[150px] rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-4 text-xs"
              >
                {step === 0 && (
                  <div className="space-y-2">
                    <div className="font-bold text-[#002970]">Step 1: Hypothetical Incident</div>
                    <p className="text-[#10233F]">
                      {scenario === 'monsoon_flood'
                        ? 'Hypothetical monsoon waterlogging loss impacts ground-floor stock.'
                        : 'Hypothetical electrical short-circuit damages stock & counter equipment.'}
                    </p>
                    <div className="grid grid-cols-2 gap-2 pt-1">
                      <div className="rounded-lg border border-[#DCE8F2] bg-white p-2.5">
                        <div className="text-[10px] text-[#64748B]">Hypothetical Loss</div>
                        <div className="tabular-inr font-bold text-[#10233F]">{evalRes?.loss_formatted ?? 'Awaiting evaluation'}</div>
                      </div>
                      <div className="rounded-lg border border-[#DCE8F2] bg-white p-2.5">
                        <div className="text-[10px] text-[#64748B]">Current Bahi Ledger</div>
                        <div className="tabular-inr font-bold text-[#002970]">
                          {ledger.total_confirmed_stock_formatted}
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {step === 1 && evalRes && (
                  <div className="space-y-2">
                    <div className="font-bold text-[#002970]">
                      Step 2: Reviewed Demo Clause Check ({evalRes.policy_version})
                    </div>
                    <ul className="space-y-1.5">
                      {evalRes.citations.slice(0, 3).map((c) => (
                        <li key={c.clause_id} className="rounded-lg border border-[#DCE8F2] bg-white p-2">
                          <span className="font-mono-tabular font-bold text-[#007BC4]">
                            {c.clause_id} (p.{c.page})
                          </span>
                          <span className="ml-1.5 text-[#10233F]">{c.summary}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {step === 2 && (
                  <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                    <div className="rounded-xl border border-[#DC2626]/30 bg-[#FEF2F2] p-3">
                      <div className="flex items-center gap-1.5 font-bold text-[#DC2626]">
                        <AlertOctagon className="h-4 w-4" /> Incident evidence needed
                      </div>
                      <ul className="mt-1.5 list-disc pl-4 text-[11px] text-[#7F1D1D]">
                        <li>Supplier document and source digest</li>
                        <li>Merchant confirmation and location facts</li>
                      </ul>
                    </div>
                    <div className="rounded-xl border border-[#059669]/30 bg-[#ECFDF5] p-3">
                      <div className="flex items-center gap-1.5 font-bold text-[#059669]">
                        <ShieldCheck className="h-4 w-4" /> Ledger verification
                      </div>
                      <ul className="mt-1.5 list-disc pl-4 text-[11px] text-[#065F46]">
                        <li>{ledger.entries.length} ledger records</li>
                        <li>Chain: {ledger.chain.valid ? 'VERIFIED' : 'TAMPERED'}</li>
                      </ul>
                    </div>
                  </div>
                )}

                {step === 3 && evalRes && (
                  <div className="space-y-2">
                    <div className="font-bold text-[#002970]">Step 4: Z3 Average Clause Math</div>
                    <p className="font-mono-tabular font-semibold text-[#007BC4]">{evalRes.formula_text}</p>
                    <ul className="list-disc space-y-1 pl-4 text-[#10233F]">
                      {evalRes.calculation_steps.map((s, idx) => (
                        <li key={idx}>{s}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {step === 4 && evalRes && (
                  <div className="space-y-2">
                    <div className="font-bold text-[#002970]">Step 5: Hypothetical Outcome</div>
                    <div className="grid grid-cols-2 gap-2.5">
                      <div className="rounded-lg border border-[#059669]/30 bg-[#ECFDF5] p-2.5">
                        <div className="text-[10px] font-bold text-[#059669]">Hypothetical Eligible</div>
                        <div className="tabular-inr text-base font-bold text-[#059669]">
                          {evalRes.hypothetical_payout_formatted ?? 'Abstained'}
                        </div>
                      </div>
                      <div className="rounded-lg border border-[#D97706]/30 bg-[#FFFBEB] p-2.5">
                        <div className="text-[10px] font-bold text-[#D97706]">Average Clause Haircut</div>
                        <div className="tabular-inr text-base font-bold text-[#D97706]">
                          {evalRes.haircut_formatted ?? 'Unavailable'}
                        </div>
                      </div>
                    </div>
                    <p className="text-[11px] font-medium text-[#64748B]">{evalRes.disclaimer}</p>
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

      {step===4 && <DossierActions ledger={ledger} scenario={scenario} onError={onError} onSuccess={onSuccess} onRefresh={onRefresh}/>}
    </div>
  );
}
