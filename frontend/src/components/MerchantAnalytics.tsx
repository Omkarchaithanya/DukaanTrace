import { useMemo, useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  Camera,
  CheckCircle2,
  FileCheck2,
  IndianRupee,
  PlayCircle,
  ShieldAlert,
  TrendingUp,
  Volume2,
  VolumeX,
} from 'lucide-react';
import type { LedgerResponse } from '../types';

interface Props {
  ledger: LedgerResponse;
  onSelectEntry?: (entryId: string) => void;
  onNavigate?: (tab: 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay') => void;
}

const PALETTE = ['#007BC4', '#059669', '#002970', '#D97706', '#00BAF2', '#6366F1'];

function formatInr(paise: number): string {
  return `₹${(paise / 100).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
}

function formatInrCompact(paise: number): string {
  const rupees = paise / 100;
  if (Math.abs(rupees) >= 100000) return `₹${(rupees / 100000).toFixed(2)}L`;
  if (Math.abs(rupees) >= 1000) return `₹${(rupees / 1000).toFixed(1)}k`;
  return `₹${rupees.toLocaleString('en-IN')}`;
}

export function MerchantAnalytics({ ledger, onSelectEntry, onNavigate }: Props) {
  const [speakingLang, setSpeakingLang] = useState<'en' | 'hi' | null>(null);
  const [selectedSupplier, setSelectedSupplier] = useState<string>('ALL');
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);

  const stockPaise = ledger.total_confirmed_stock_paise;
  const equipFormatted = ledger.total_confirmed_equipment_formatted;
  const coverPaise = ledger.sum_insured_paise || 1;
  const diffPaise = coverPaise - stockPaise;
  const isOver = stockPaise > coverPaise;
  const exposurePaise = Math.max(0, stockPaise - coverPaise);
  const payoutRatioPct = stockPaise > 0 ? Math.min(100, Math.round((coverPaise / stockPaise) * 100)) : 100;
  const rawPct = Math.round((stockPaise / coverPaise) * 100);

  // Interactive What-If Loss Simulator (integer paise, illustrative Average Clause)
  const maxLossPaise = Math.max(10_000_000, stockPaise);
  const defaultLossPaise = Math.min(stockPaise || 10_000_000, 30_000_000);
  const [whatIfLossPaise, setWhatIfLossPaise] = useState<number>(defaultLossPaise);
  const clampedLossPaise = Math.min(whatIfLossPaise, maxLossPaise);
  const estPayoutPaise =
    stockPaise > coverPaise && stockPaise > 0
      ? Math.floor((clampedLossPaise * coverPaise) / stockPaise)
      : Math.min(clampedLossPaise, coverPaise);
  const estHaircutPaise = Math.max(0, clampedLossPaise - estPayoutPaise);
  const payoutSharePct = clampedLossPaise > 0 ? Math.round((estPayoutPaise / clampedLossPaise) * 100) : 100;

  const sortedAsc = useMemo(
    () => [...ledger.entries].sort((a, b) => a.seq_no - b.seq_no),
    [ledger.entries],
  );

  const stockEntriesAsc = useMemo(
    () => sortedAsc.filter((e) => e.entry_type !== 'ADD_ASSET'),
    [sortedAsc],
  );

  const filteredStockAsc = useMemo(
    () =>
      stockEntriesAsc.filter((e) => {
        if (selectedSupplier === 'ALL') return true;
        return (e.supplier_name || 'Other').replace(/\s*\(Demo\)$/, '') === selectedSupplier;
      }),
    [stockEntriesAsc, selectedSupplier],
  );

  // Running stock series for Bar Chart
  const barSeries = useMemo(() => {
    let running = 0;
    return filteredStockAsc.map((e) => {
      if (e.entry_type === 'REVERSAL') running -= e.amount_paise;
      else running += e.amount_paise;
      return { entry: e, runningPaise: Math.max(0, running) };
    });
  }, [filteredStockAsc]);

  const maxBarPaise = Math.max(coverPaise * 1.1, ...barSeries.map((b) => b.runningPaise), 1);
  const coverLinePct = Math.min(96, Math.round((coverPaise / maxBarPaise) * 100));

  // All Confirmed Suppliers & Assets Breakdown (Stock + Equipment)
  const supplierSlices = useMemo(() => {
    const map = new Map<string, { paise: number; kind: 'Stock' | 'Equipment' }>();
    for (const e of sortedAsc) {
      if (e.entry_type === 'REVERSAL') continue;
      const name = (e.supplier_name || 'Other').replace(/\s*\(Demo\)$/, '');
      const kind = e.entry_type === 'ADD_ASSET' ? 'Equipment' : 'Stock';
      const prev = map.get(name);
      map.set(name, { paise: (prev?.paise ?? 0) + e.amount_paise, kind });
    }
    const items = Array.from(map.entries())
      .map(([name, info]) => ({ name, paise: info.paise, kind: info.kind }))
      .sort((a, b) => b.paise - a.paise);
    const total = items.reduce((s, x) => s + x.paise, 0) || 1;
    let cum = 0;
    return items.map((item, idx) => {
      const pct = (item.paise / total) * 100;
      const startPct = cum;
      cum += pct;
      return {
        ...item,
        pctRounded: Math.round(pct),
        pct,
        startPct,
        color: PALETTE[idx % PALETTE.length],
      };
    });
  }, [sortedAsc]);

  const totalSupplierPaise = supplierSlices.reduce((s, x) => s + x.paise, 0) || 1;

  // 10-block visual counter (each block = 10% of cover limit)
  const filledBlocks = Math.min(10, Math.round((stockPaise / coverPaise) * 10));
  const extraBlocks = isOver ? Math.min(4, Math.ceil(((stockPaise - coverPaise) / coverPaise) * 10)) : 0;

  function speak(lang: 'en' | 'hi') {
    if (speakingLang === lang) {
      window.speechSynthesis?.cancel();
      setSpeakingLang(null);
      return;
    }
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const text =
      lang === 'hi'
        ? isOver
          ? `Savdhaan! Aapki dukaan mein ${formatInr(stockPaise)} ka maal hai, jo ${formatInr(coverPaise)} ki suraksha seema se ${formatInr(exposurePaise)} zyada hai. Nuksaan hone par sirf ${payoutRatioPct} pratishat hi cover milega.`
          : `Sab theek hai. Aapki dukaan mein ${formatInr(stockPaise)} ka maal hai, jo ${formatInr(coverPaise)} ki suraksha seema ke andar hai.`
        : isOver
          ? `Attention! Your shop holds ${formatInr(stockPaise)} in confirmed stock, which is ${formatInr(exposurePaise)} above your ${formatInr(coverPaise)} cover limit. Under the demo Average Clause, only ${payoutRatioPct}% of a partial loss is covered.`
          : `All clear! Your ${formatInr(stockPaise)} stock is inside your ${formatInr(coverPaise)} demo cover limit.`;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';
    utter.onstart = () => setSpeakingLang(lang);
    utter.onend = () => setSpeakingLang(null);
    utter.onerror = () => setSpeakingLang(null);
    window.speechSynthesis.speak(utter);
  }

  const activeBar = hoverIdx !== null ? barSeries[hoverIdx] : barSeries.at(-1) ?? null;

  return (
    <section
      className="rounded-2xl border border-[#DCE8F2] bg-white p-5 shadow-xs space-y-5"
      aria-label="Merchant Analytics Dashboard"
    >
      {/* Header + Bilingual Audio Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#DCE8F2] pb-3.5">
        <div>
          <h2 className="text-base font-extrabold text-[#002970]">
            Shop Business &amp; Protection Analyzer
          </h2>
          <p className="text-xs text-[#64748B]">
            Executive summary, what-if loss impact, bill-by-bill cover threshold, and supplier mix
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => speak('hi')}
            className={`inline-flex min-h-[38px] items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-bold transition ${
              speakingLang === 'hi'
                ? 'border-[#DC2626] bg-[#FEF2F2] text-[#DC2626]'
                : 'border-[#007BC4]/40 bg-[#E8F7FF] text-[#002970] hover:bg-[#D6F0FF]'
            }`}
          >
            {speakingLang === 'hi' ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
            {speakingLang === 'hi' ? 'Band Karein' : 'Suniye (Hindi)'}
          </button>
          <button
            type="button"
            onClick={() => speak('en')}
            className={`inline-flex min-h-[38px] items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-bold transition ${
              speakingLang === 'en'
                ? 'border-[#DC2626] bg-[#FEF2F2] text-[#DC2626]'
                : 'border-[#DCE8F2] bg-[#F8FBFE] text-[#002970] hover:bg-[#E8F7FF]'
            }`}
          >
            {speakingLang === 'en' ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
            {speakingLang === 'en' ? 'Stop' : 'Listen (English)'}
          </button>
        </div>
      </div>

      {/* Row 1: 4 Executive KPI Cards */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3.5">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>CONFIRMED STOCK</span>
            <TrendingUp className="h-3.5 w-3.5 text-[#007BC4]" />
          </div>
          <div className="tabular-inr mt-1 text-xl font-extrabold text-[#002970]">
            {formatInr(stockPaise)}
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            {equipFormatted && equipFormatted !== '₹0.00' ? `+ ${equipFormatted} shop equipment` : 'Verified Bahi inventory'}
          </div>
        </div>

        <div className="rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3.5">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>DEMO POLICY COVER</span>
            <IndianRupee className="h-3.5 w-3.5 text-[#059669]" />
          </div>
          <div className="tabular-inr mt-1 text-xl font-extrabold text-[#002970]">
            {formatInr(coverPaise)}
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            {rawPct}% of cover limit used
          </div>
        </div>

        <div
          className={`rounded-xl border p-3.5 ${
            isOver ? 'border-[#DC2626]/40 bg-[#FEF2F2]' : 'border-[#10B981]/40 bg-[#ECFDF5]'
          }`}
        >
          <div className="flex items-center justify-between text-[11px] font-bold">
            <span className={isOver ? 'text-[#991B1B]' : 'text-[#065F46]'}>
              {isOver ? 'UNCOVERED EXPOSURE' : 'SAFE COVER ROOM'}
            </span>
            {isOver ? (
              <ShieldAlert className="h-3.5 w-3.5 text-[#DC2626]" />
            ) : (
              <CheckCircle2 className="h-3.5 w-3.5 text-[#059669]" />
            )}
          </div>
          <div className={`tabular-inr mt-1 text-xl font-extrabold ${isOver ? 'text-[#DC2626]' : 'text-[#059669]'}`}>
            {isOver ? formatInr(exposurePaise) : formatInr(Math.max(0, diffPaise))}
          </div>
          <div className={`mt-1 text-[11px] ${isOver ? 'text-[#991B1B]' : 'text-[#047857]'}`}>
            {isOver ? 'Stock exceeds demo cover' : 'Inside cover limit'}
          </div>
        </div>

        <div
          className={`rounded-xl border p-3.5 ${
            isOver ? 'border-[#F59E0B]/50 bg-[#FFFBEB]' : 'border-[#10B981]/40 bg-[#ECFDF5]'
          }`}
        >
          <div className="flex items-center justify-between text-[11px] font-bold">
            <span className={isOver ? 'text-[#92400E]' : 'text-[#065F46]'}>PAYOUT STRENGTH</span>
            <AlertTriangle className={`h-3.5 w-3.5 ${isOver ? 'text-[#D97706]' : 'text-[#059669]'}`} />
          </div>
          <div className={`tabular-inr mt-1 text-xl font-extrabold ${isOver ? 'text-[#B45309]' : 'text-[#059669]'}`}>
            {payoutRatioPct}% Covered
          </div>
          <div className={`mt-1 text-[11px] ${isOver ? 'text-[#92400E]' : 'text-[#047857]'}`}>
            {isOver ? `${100 - payoutRatioPct}% Average Clause cut` : 'No under-insurance cut'}
          </div>
        </div>
      </div>

      {/* Row 2: Interactive What-If Loss Analyzer + Visual Shop Shelf Meter */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Interactive What-If Simulator */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between space-y-3">
          <div className="flex items-start justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Interactive What-If Loss Analyzer (Illustrative)
              </div>
              <div className="text-[11px] text-[#64748B]">
                Slide to see how under-insurance affects a partial loss payout
              </div>
            </div>
            <span className="rounded-full bg-[#E8F7FF] px-2.5 py-0.5 text-[10px] font-bold text-[#007BC4]">
              {payoutSharePct}% Payout
            </span>
          </div>

          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs font-bold">
              <span className="text-[#475569]">If flood / fire damages stock worth:</span>
              <span className="tabular-inr text-[#002970]">{formatInr(clampedLossPaise)}</span>
            </div>
            <input
              type="range"
              aria-label="Hypothetical stock loss simulator"
              min={5_000_000}
              max={maxLossPaise}
              step={2_500_000}
              value={clampedLossPaise}
              onChange={(e) => setWhatIfLossPaise(Number(e.target.value))}
              className="w-full accent-[#007BC4]"
            />
          </div>

          {/* Stacked Payout vs Haircut Bar */}
          <div className="space-y-1.5">
            <div className="flex h-7 w-full overflow-hidden rounded-lg border border-[#DCE8F2] bg-white">
              <div
                className="flex items-center justify-center bg-[#059669] text-[10px] font-bold text-white transition-all"
                style={{ width: `${payoutSharePct}%` }}
              >
                {payoutSharePct >= 25 ? `Demo Payout ${formatInrCompact(estPayoutPaise)}` : ''}
              </div>
              {estHaircutPaise > 0 && (
                <div
                  className="flex items-center justify-center bg-[#DC2626] text-[10px] font-bold text-white transition-all"
                  style={{ width: `${100 - payoutSharePct}%` }}
                >
                  {100 - payoutSharePct >= 18 ? `Cut ${formatInrCompact(estHaircutPaise)}` : ''}
                </div>
              )}
            </div>
            <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
              <span className="font-semibold text-[#047857]">
                Estimated demo payout: <b className="tabular-inr">{formatInr(estPayoutPaise)}</b>
              </span>
              <span className="font-semibold text-[#DC2626]">
                Uncovered loss: <b className="tabular-inr">{formatInr(estHaircutPaise)}</b>
              </span>
            </div>
          </div>

          <div className="flex items-center justify-between gap-2 border-t border-[#DCE8F2] pt-2.5 text-[11px]">
            <span className="text-[#475569]">
              {isOver
                ? `Top-up gap of ${formatInr(exposurePaise)} removes this haircut.`
                : 'Your cover matches your current stock.'}
            </span>
            <button
              type="button"
              onClick={() => onNavigate?.('policy')}
              className="inline-flex shrink-0 items-center gap-1 font-bold text-[#007BC4] hover:underline"
            >
              Verify in Z3 <ArrowRight className="h-3 w-3" />
            </button>
          </div>
        </div>

        {/* Visual Shop Shelf Meter + Quick Actions */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Shop Shelf Capacity (Each Box = {formatInrCompact(Math.round(coverPaise / 10))})
              </div>
              <div className="text-[11px] text-[#64748B]">
                10 blue boxes = {formatInr(coverPaise)} cover · red boxes = uncovered overflow
              </div>
            </div>
          </div>

          <div className="grid grid-cols-10 gap-1.5 py-1" aria-label="10-block cover fullness meter">
            {Array.from({ length: 10 }).map((_, idx) => {
              const filled = idx < filledBlocks;
              return (
                <div
                  key={idx}
                  className={`h-11 rounded-lg border transition-all ${
                    filled
                      ? isOver
                        ? 'border-[#D97706] bg-gradient-to-t from-[#007BC4] to-[#00BAF2]'
                        : 'border-[#059669]/40 bg-gradient-to-t from-[#007BC4] to-[#059669]'
                      : 'border-[#CBD5E1] bg-white'
                  }`}
                  title={`Box ${idx + 1}: ${filled ? 'Goods inside cover' : 'Free cover room'}`}
                />
              );
            })}
          </div>

          {extraBlocks > 0 && (
            <div className="flex items-center gap-1.5">
              <span className="text-[10px] font-bold text-[#DC2626]">Overflow ({formatInr(exposurePaise)}):</span>
              {Array.from({ length: extraBlocks }).map((_, idx) => (
                <div key={idx} className="h-5 w-8 rounded bg-[#DC2626]" />
              ))}
            </div>
          )}

          <div className="grid grid-cols-1 gap-2 sm:grid-cols-3 pt-1">
            <button
              type="button"
              onClick={() => onNavigate?.('intake')}
              className="flex items-center gap-2 rounded-xl border border-[#DCE8F2] bg-white px-3 py-2 text-left text-xs font-bold text-[#002970] hover:border-[#007BC4] hover:bg-[#E8F7FF]"
            >
              <Camera className="h-4 w-4 shrink-0 text-[#007BC4]" />
              <span>Upload Bill Photo</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate?.('counterfoil')}
              className="flex items-center gap-2 rounded-xl border border-[#DCE8F2] bg-white px-3 py-2 text-left text-xs font-bold text-[#002970] hover:border-[#007BC4] hover:bg-[#E8F7FF]"
            >
              <FileCheck2 className="h-4 w-4 shrink-0 text-[#059669]" />
              <span>{ledger.entries.length} Saved Receipts</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate?.('replay')}
              className="flex items-center gap-2 rounded-xl border border-[#DCE8F2] bg-white px-3 py-2 text-left text-xs font-bold text-[#002970] hover:border-[#007BC4] hover:bg-[#E8F7FF]"
            >
              <PlayCircle className="h-4 w-4 shrink-0 text-[#D97706]" />
              <span>30s Flood Demo</span>
            </button>
          </div>
        </div>
      </div>

      {/* Row 3: Cumulative Stock Growth vs Cover Limit + Supplier & Asset Mix */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Stock Bar Chart with Cover Threshold Line */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between">
          <div className="flex items-start justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Stock Growth vs Cover Limit
              </div>
              <div className="text-[11px] text-[#64748B]">
                Dashed line = {formatInr(coverPaise)} cover · click a bar to inspect receipt
              </div>
            </div>
            {activeBar && (
              <div className="rounded-lg border border-[#BAE6FD] bg-white px-2.5 py-1 text-right">
                <div className="text-[10px] font-bold text-[#007BC4]">
                  #{activeBar.entry.seq_no} · {activeBar.entry.supplier_name}
                </div>
                <div className="tabular-inr text-xs font-extrabold text-[#002970]">
                  Running: {formatInr(activeBar.runningPaise)}
                </div>
              </div>
            )}
          </div>

          <div className="relative mt-5 flex h-[156px] items-end gap-4 border-b border-[#DCE8F2] px-4 pb-1">
            {/* Dashed Cover Limit Reference Line */}
            <div
              className="pointer-events-none absolute left-0 right-0 border-t-2 border-dashed border-[#DC2626]/65"
              style={{ bottom: `${coverLinePct}%` }}
            >
              <span className="absolute -top-4 right-1 rounded bg-[#FEF2F2] px-1.5 py-0.5 text-[9px] font-bold text-[#DC2626]">
                Cover Limit {formatInrCompact(coverPaise)}
              </span>
            </div>

            {barSeries.length === 0 ? (
              <div className="flex h-full w-full items-center justify-center text-xs text-[#64748B]">
                No stock entries match the selected filter.
              </div>
            ) : (
              barSeries.map((pt, idx) => {
                const hPct = Math.max(12, Math.round((pt.runningPaise / maxBarPaise) * 100));
                const isHovered = hoverIdx === idx;
                return (
                  <button
                    key={pt.entry.entry_id}
                    type="button"
                    onMouseEnter={() => setHoverIdx(idx)}
                    onMouseLeave={() => setHoverIdx(null)}
                    onClick={() => onSelectEntry?.(pt.entry.entry_id)}
                    className="group relative z-10 flex h-full flex-1 flex-col items-center justify-end focus:outline-none"
                  >
                    <span className="mb-1 rounded bg-white/90 px-1.5 py-0.5 text-[10px] font-extrabold text-[#002970] shadow-2xs">
                      {formatInrCompact(pt.runningPaise)}
                    </span>
                    <div
                      className={`w-full max-w-[64px] rounded-t-xl transition-all ${
                        pt.runningPaise > coverPaise
                          ? 'bg-gradient-to-t from-[#D97706] to-[#F59E0B]'
                          : isHovered
                            ? 'bg-gradient-to-t from-[#002970] to-[#00BAF2]'
                            : 'bg-gradient-to-t from-[#002970] to-[#007BC4]'
                      }`}
                      style={{ height: `${hPct}%` }}
                    />
                  </button>
                );
              })
            )}
          </div>
          <div className="mt-1.5 flex gap-4 px-4">
            {barSeries.map((pt) => (
              <div
                key={pt.entry.entry_id}
                className="flex-1 truncate text-center text-[10px] font-bold text-[#64748B]"
              >
                #{pt.entry.seq_no} · {(pt.entry.supplier_name || '').split(' ')[0]}
              </div>
            ))}
          </div>
        </div>

        {/* Supplier & Asset Breakdown */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between">
          <div className="flex items-center justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Supplier &amp; Equipment Breakdown
              </div>
              <div className="text-[11px] text-[#64748B]">
                Tap a stock supplier to filter the growth chart
              </div>
            </div>
            {selectedSupplier !== 'ALL' && (
              <button
                type="button"
                onClick={() => setSelectedSupplier('ALL')}
                className="text-action text-[11px]"
              >
                Show all
              </button>
            )}
          </div>

          <div className="mt-3 flex flex-col gap-4 sm:flex-row sm:items-center">
            <svg viewBox="0 0 42 42" className="mx-auto h-32 w-32 shrink-0 sm:mx-0">
              <circle cx="21" cy="21" r="15.915" fill="transparent" stroke="#DCE8F2" strokeWidth="5.5" />
              {supplierSlices.map((seg) => (
                <circle
                  key={seg.name}
                  cx="21"
                  cy="21"
                  r="15.915"
                  fill="transparent"
                  stroke={seg.color}
                  strokeWidth={selectedSupplier === seg.name ? '7' : '5.5'}
                  strokeDasharray={`${seg.pct} ${100 - seg.pct}`}
                  strokeDashoffset={25 - seg.startPct}
                  className="cursor-pointer transition-all"
                  onClick={() =>
                    seg.kind === 'Stock' &&
                    setSelectedSupplier((prev) => (prev === seg.name ? 'ALL' : seg.name))
                  }
                />
              ))}
              <text
                x="21"
                y="20"
                textAnchor="middle"
                className="fill-[#002970] text-[4.4px] font-extrabold"
              >
                {formatInrCompact(totalSupplierPaise)}
              </text>
              <text
                x="21"
                y="25"
                textAnchor="middle"
                className="fill-[#64748B] text-[2.6px] font-semibold"
              >
                TOTAL LEDGER
              </text>
            </svg>

            <div className="min-w-0 flex-1 space-y-2">
              {supplierSlices.slice(0, 5).map((s) => {
                const active = selectedSupplier === s.name;
                return (
                  <button
                    key={s.name}
                    type="button"
                    onClick={() =>
                      s.kind === 'Stock' &&
                      setSelectedSupplier((prev) => (prev === s.name ? 'ALL' : s.name))
                    }
                    className={`w-full rounded-xl border p-2.5 text-left text-[11px] transition ${
                      active
                        ? 'border-[#007BC4] bg-[#E8F7FF]'
                        : 'border-[#DCE8F2] bg-white hover:border-[#00BAF2]'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="flex items-center gap-2 min-w-0">
                        <span
                          className="h-2.5 w-2.5 shrink-0 rounded-full"
                          style={{ backgroundColor: s.color }}
                        />
                        <span className="truncate font-bold text-[#10233F]">{s.name}</span>
                        <span className="rounded bg-[#F1F5F9] px-1.5 py-0.5 text-[9px] font-bold text-[#475569]">
                          {s.kind}
                        </span>
                      </span>
                      <span className="tabular-inr shrink-0 font-extrabold text-[#002970]">
                        {formatInr(s.paise)} ({s.pctRounded}%)
                      </span>
                    </div>
                    <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-[#E2E8F0]">
                      <div
                        className="h-full rounded-full"
                        style={{ width: `${Math.max(4, s.pctRounded)}%`, backgroundColor: s.color }}
                      />
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
