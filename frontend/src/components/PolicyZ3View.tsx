import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import {
  AlertTriangle, ClipboardList, Layers, Workflow, MessageCircle,
  BookOpen,
  Calculator,
  ChevronDown,
  ChevronUp,
  HelpCircle,
  RefreshCw,
  ShieldCheck,
} from 'lucide-react';
import { parseRupees, barPercent } from '../money';
import { api } from '../api';
import type { PolicyEvalResponse } from '../types';

/** Accept Indian digit grouping ("3,00,000") and stray spaces, then reuse the shared
 *  paise parser so the loss amount is never rounded through floating point. */
function parseLossInput(raw: string): number | null {
  const cleaned = raw.replace(/[\s,]/g, '');
  if (cleaned === '') return null;
  return parseRupees(cleaned);
}

export function PolicyZ3View() {
  const [peril, setPeril] = useState('monsoon_flood');
  const [locationType, setLocationType] = useState('insured_premises');
  const [lossRupees, setLossRupees] = useState('300000');
  const [lossError, setLossError] = useState<string | null>(null);
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState<PolicyEvalResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [errorDetailOpen, setErrorDetailOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [facts,setFacts]=useState('');
  const [expandedNode, setExpandedNode] = useState<number>(3);
  // Every control change bumps the input version and invalidates any solve that
  // is still in flight, so a late response can never overwrite newer facts.
  const [inputVersion, setInputVersion] = useState(0);
  const requestSeq = useRef(0);
  const [dirty, setDirty] = useState(false);

  /** Discard the in-flight solve and any result that no longer matches the controls. */
  function invalidateForInputChange() {
    requestSeq.current += 1;
    setLoading(false);
    setResult(null);
    setError(null);
    setDirty(true);
    setInputVersion((v) => v + 1);
  }

  async function runEval(
    overrides?: {
      peril?: string;
      location_type?: string | null;
      loss_paise?: number | null;
      question?: string;
    },
    version?: number,
  ) {
    let lossVal: number | null;
    if (overrides?.loss_paise !== undefined) {
      lossVal = overrides.loss_paise;
    } else {
      // Validate the typed amount before contacting the solver, so a malformed
      // entry is reported against the field instead of looking like a Z3 failure.
      try {
        lossVal = parseLossInput(lossRupees);
        setLossError(null);
      } catch (e) {
        setLossError(e instanceof Error ? e.message : 'Enter rupees with up to two decimal places.');
        return;
      }
    }
    const seq = ++requestSeq.current;
    const solvedVersion = version ?? inputVersion;
    setLoading(true);
    setError(null);
    setResult(null);
    setDirty(false);
    try {
      const p = overrides?.peril ?? peril;
      const loc = overrides?.location_type !== undefined ? overrides.location_type : locationType;
      const q = overrides?.question ?? question;
      const res = await api.evaluatePolicy({
        peril: p,
        location_type: loc === 'unknown' ? null : loc,
        loss_paise: lossVal,
        question: q || undefined,
      });
      // A newer request (or a control change) superseded this one: drop it.
      if (seq !== requestSeq.current) return;
      setFacts(`${p} · ${loc ?? "unknown"}`);
      setResult(res);
      setInputVersion(solvedVersion);
    } catch (e) {
      if (seq !== requestSeq.current) return;
      setError(e instanceof Error ? e.message : 'Policy solver service unavailable');
    } finally {
      if (seq === requestSeq.current) setLoading(false);
    }
  }

  useEffect(() => {
    void runEval();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const payoutPct =
    result && result.loss_paise && result.loss_paise > 0 && result.hypothetical_payout_paise !== null
      ? barPercent(result.hypothetical_payout_paise, result.loss_paise)
      : 0;

  const primaryRule = {PARTIAL:"BSUS-R10", COVERED:"BSUS-R09", EXCLUDED:"BSUS-R06", ABSTAIN:"BSUS-R08"};
  const citation = result?.citations.find(c => c.clause_id === primaryRule[result.verdict]) ?? result?.citations[0];

  const pipelineNodes = result
    ? [
        {
          title: '1. Typed Facts',
          sub: facts,
          detail: `Stock=${result.stock_formatted}, Sum Insured=${result.sum_insured_formatted}, Loss=${
            result.loss_formatted ?? 'None'
          }`,
        },
        {
          title: '2. Policy Rules',
          sub: `${result.citations.length} BSUS clauses`,
          detail: result.citations.map((c) => `${c.clause_id} (p.${c.page})`).join(', '),
        },
        {
          title: '3. Z3 Solver',
          sub: result.z3_status === 'PROVED' ? 'Counterexample query UNSAT' : result.z3_status === 'UNAVAILABLE' ? 'Service unavailable' : 'Rule decision',
          detail: result.proof_detail || result.formula_text,
        },
        {
          title: '4. Proof Result',
          sub: result.verdict,
          detail:
            result.hypothetical_payout_formatted !== null
              ? `Hypothetical Payout: ${result.hypothetical_payout_formatted} | Haircut: ${result.haircut_formatted}`
              : 'Solver abstained — no payout computed.',
        },
        {
          title: '5. Explanation',
          sub: result.missing_facts.length > 0 ? `${result.missing_facts.length} missing fact(s)` : 'Ready',
          detail: result.calculation_steps.join(' '),
        },
      ]
    : [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-4"
    >
      {/* Scenario Configuration */}
      <section className="rounded-2xl border border-[#DCE8F2] bg-white p-5 shadow-sm">
        <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label className="block text-[11px] font-semibold text-[#64748B]">Hypothetical Peril</label>
            <select
              aria-label="Hypothetical peril" value={peril}
              onChange={(e) => { setPeril(e.target.value); invalidateForInputChange(); }}
              className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-[#F4F8FC] px-3 py-2 text-xs font-medium"
            >
              <option value="monsoon_flood">Monsoon Flood / Waterlogging</option>
              <option value="fire">Fire &amp; Lightning</option>
              <option value="electrical_short_circuit">Electrical Short-Circuit</option>
              <option value="customer_vehicle">Customer Scooter Parked Outside</option>
            </select>
          </div>
          <div>
            <label className="block text-[11px] font-semibold text-[#64748B]">Hypothetical Loss (₹)</label>
            <input
              type="text"
              inputMode="decimal"
              placeholder="e.g. 3,00,000"
              aria-label="Hypothetical loss in rupees"
              aria-invalid={lossError ? true : undefined}
              aria-describedby={lossError ? 'policy-loss-error' : undefined}
              value={lossRupees}
              onChange={(e) => { setLossRupees(e.target.value); setLossError(null); invalidateForInputChange(); }}
              className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-[#F4F8FC] px-3 py-2 font-mono-tabular text-xs font-bold"
            />
            {lossError && (
              <p id="policy-loss-error" role="alert" className="mt-1 text-[11px] font-semibold text-[#DC2626]">
                {lossError}
              </p>
            )}
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          <button
            type="button"
            disabled={loading}
            onClick={() => void runEval()}
            className="bahi-gradient-primary inline-flex min-h-[44px] items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold text-white shadow-sm"
          >
            <Calculator className="h-3.5 w-3.5" />
            {loading ? 'Solving…' : 'Run Z3 Proof'}
          </button>

        </div>
        <details className="mt-3"><summary className="cursor-pointer text-sm">Location and policy questions</summary>
          <div>
            <label className="block text-[11px] font-semibold text-[#64748B]">Stock Location</label>
            <select
              aria-label="Stock location" value={locationType}
              onChange={(e) => { setLocationType(e.target.value); invalidateForInputChange(); }}
              className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-[#F4F8FC] px-3 py-2 text-xs font-medium"
            >
              <option value="insured_premises">Inside Insured Shop / Godown</option>
              <option value="open_footpath">Open Footpath / Roadside</option>
              <option value="unknown">Unknown / Unverified</option>
            </select>
          </div>
        <div className="mt-3">
          <label className="block text-[11px] font-semibold text-[#64748B]">
            Ask a Policy Question (Tests Provable Abstention)
          </label>
          <input
            type="text"
            placeholder="e.g., Is my customer's scooter parked outside covered?"
            aria-label="Policy question" value={question}
            onChange={(e) => { setQuestion(e.target.value); invalidateForInputChange(); }}
            className="mt-1 w-full rounded-lg border border-[#DCE8F2] bg-[#F4F8FC] px-3 py-2 text-xs"
          />
        </div>

          <button
            type="button"
            disabled={loading}
            onClick={() => {
              const q = "Is my customer's scooter parked outside covered?";
              setQuestion(q);
              // The question itself is a new set of facts, so this run owns the
              // next input version and supersedes anything still in flight.
              const nextVersion = inputVersion + 1;
              setInputVersion(nextVersion);
              void runEval({ question: q }, nextVersion);
            }}
            className="inline-flex min-h-[44px] items-center gap-1.5 rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] px-3.5 py-2 text-xs font-bold text-[#002970] hover:bg-[#E8F7FF]"
          >
            <HelpCircle className="h-3.5 w-3.5 text-[#007BC4]" />
            Test Out-of-Scope Abstain
          </button>
        </details>
      </section>

      {/* Facts changed since the last proof: no figure is left on screen. */}
      {dirty && !loading && !error && (
        <section
          role="status"
          aria-live="polite"
          data-stale-facts="true"
          className="rounded-2xl border border-[#D97706]/40 bg-[#FFFBEB] p-4 shadow-sm"
        >
          <div className="flex items-start gap-2.5">
            <AlertTriangle className="mt-0.5 h-5 w-5 text-[#D97706]" />
            <div>
              <h4 className="text-sm font-bold text-[#92400E]">Facts changed — result cleared</h4>
              <p className="text-xs text-[#92400E]">
                The controls no longer match the last proof, so no coverage figure is shown.
                Press <b>Run Z3 Proof</b> to evaluate the current facts.
              </p>
            </div>
          </div>
        </section>
      )}

      {/* Honest Solver Error State */}
      {error && (
        <section role="alert" className="rounded-2xl border border-[#DC2626]/40 bg-[#FEF2F2] p-5 shadow-sm space-y-3">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-start gap-2.5">
              <AlertTriangle className="mt-0.5 h-5 w-5 text-[#DC2626]" />
              <div>
                <h4 className="text-sm font-bold text-[#991B1B]">Proof unavailable</h4>
                <p className="text-xs text-[#7F1D1D]">
                  The Z3 policy solver could not complete this request. No synthetic or guessed coverage outcome is shown.
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => void runEval()}
              className="inline-flex min-h-[36px] items-center gap-1.5 rounded-lg bg-[#DC2626] px-3 py-1.5 text-xs font-bold text-white"
            >
              <RefreshCw className="h-3.5 w-3.5" /> Retry
            </button>
          </div>

          <button
            type="button"
            onClick={() => setErrorDetailOpen((v) => !v)}
            className="inline-flex items-center gap-1 text-xs font-semibold text-[#991B1B] underline"
          >
            {errorDetailOpen ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            Technical details
          </button>
          {errorDetailOpen && (
            <pre className="rounded-lg bg-white p-3 font-mono-tabular text-[11px] text-[#991B1B] overflow-x-auto">
              {error}
            </pre>
          )}
        </section>
      )}

      {/* Horizontal Connected Pipeline + Financial Visualization */}
      {result && !error && (
        <div className="space-y-4">
          <section className="rounded-2xl border border-[#DCE8F2] bg-white p-5 shadow-sm space-y-3">
            <p>Stock: {result.stock_formatted} · Demo cover: {result.sum_insured_formatted} · Hypothetical amount: {result.hypothetical_payout_formatted ?? result.verdict}</p>
            <p>{result.missing_facts.join(" ")}</p>
            {citation && <p>{citation.clause_id} · p.{citation.page} · {citation.section}</p>}
            <details><summary className="cursor-pointer font-semibold">Show proof</summary>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span
                className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 font-mono-tabular text-xs font-bold ${
                  result.verdict === 'COVERED'
                    ? 'bg-[#059669]/10 text-[#059669]'
                    : result.verdict === 'PARTIAL'
                    ? 'bg-[#FEF3C7] text-[#D97706]'
                    : result.verdict === 'EXCLUDED'
                    ? 'bg-[#FEE2E2] text-[#DC2626]'
                    : 'bg-[#E8F7FF] text-[#002970]'
                }`}
              >
                <ShieldCheck className="h-3.5 w-3.5" />
                Z3 VERDICT: {result.verdict}
              </span>
              <span className="font-mono-tabular text-[11px] text-[#64748B]">
                {result.z3_status === 'PROVED'
                  ? 'Invariant proved by counterexample query (UNSAT)'
                  : result.z3_status === 'UNAVAILABLE'
                    ? 'Proof service unavailable — no payout published'
                    : 'Deterministic rule check'} • {result.policy_version}
              </span>
            </div>

            {result.proof_detail && (
              <p className="rounded-lg border border-[#DCE8F2] bg-[#F4F8FC] p-2 text-[11px] text-[#10233F]">
                {result.proof_detail}
              </p>
            )}


            <div className="proof-flow grid grid-cols-1 gap-2 sm:grid-cols-5">
              {pipelineNodes.map((node, i) => { const Icon=[ClipboardList,Layers,Workflow,ShieldCheck,MessageCircle][i]; return (
                <button
                  key={node.title}
                  type="button"
                  onClick={() => setExpandedNode(i)}
                  className={`rounded-xl border p-3 text-left transition ${
                    expandedNode === i
                      ? 'border-[#007BC4] bg-[#E8F7FF]/70 shadow-xs'
                      : 'border-[#DCE8F2] bg-[#F4F8FC] hover:bg-white'
                  }`}
                >
                  <Icon size={18} className="mb-2 text-[#007bc4]"/><div className="text-[11px] font-bold text-[#002970]">{node.title}</div>
                  <div className="mt-0.5 truncate text-[11px] font-medium text-[#64748B]">{node.sub}</div>
                </button>
              )})}
            </div>

            {pipelineNodes[expandedNode] && (
              <div className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-3 text-xs text-[#10233F]">
                <strong className="text-[#002970]">{pipelineNodes[expandedNode].title}:</strong>{' '}
                {pipelineNodes[expandedNode].detail}
              </div>
            )}

            {result.hypothetical_payout_paise !== null && result.loss_paise !== null && result.loss_paise > 0 && (
              <div className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-4 space-y-2">
                <div className="flex justify-between text-xs font-bold">
                  <span className="text-[#10233F]">Hypothetical Loss Breakdown ({result.loss_formatted})</span>
                  <span className="tabular-inr text-[#059669]">{payoutPct}% Eligible</span>
                </div>
                <div className="flex h-3.5 w-full overflow-hidden rounded-full bg-[#DCE8F2]">
                  <div className="bg-[#059669] transition-all" style={{ width: `${payoutPct}%` }} />
                  <div className="bg-[#D97706] transition-all" style={{ width: `${barPercent(result.haircut_paise ?? 0,result.loss_paise)}%` }} />
                </div>
                <div className="flex flex-wrap justify-between gap-2 text-xs font-semibold">
                  <span className="tabular-inr text-[#059669]">
                    ■ Hypothetical Eligible: {result.hypothetical_payout_formatted}
                  </span>
                  <span className="tabular-inr text-[#D97706]">
                    ■ Average Clause Reduction: {result.haircut_formatted}
                  </span>
                </div>
              </div>
            )}

            {result.missing_facts.length > 0 && (
              <div className="rounded-xl border border-[#D97706]/40 bg-[#FFFBEB] p-3.5 text-xs text-[#92400E]">
                <strong>Missing Facts (Abstention):</strong>
                <ul className="mt-1 list-disc pl-4">
                  {result.missing_facts.map((m, i) => (
                    <li key={i}>{m}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
              {result.citations.map((c) => (
                <div key={c.clause_id} className="rounded-xl border border-[#DCE8F2] bg-[#F4F8FC] p-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="inline-flex items-center gap-1 font-mono-tabular font-bold text-[#002970]">
                      <BookOpen className="h-3 w-3 text-[#007BC4]" />
                      {c.clause_id} • p.{c.page}
                    </span>
                    <span className="font-mono-tabular text-[10px] text-[#64748B]">#{c.chunk_hash}</span>
                  </div>
                  <div className="mt-0.5 font-semibold text-[#10233F]">{c.section}</div><small>{c.document_id}</small>
                  <p className="mt-0.5 text-[11px] text-[#64748B]">{c.summary}</p>
                </div>
              ))}
            </div>
            </details>
          </section>
        </div>
      )}
    </motion.div>
  );
}
