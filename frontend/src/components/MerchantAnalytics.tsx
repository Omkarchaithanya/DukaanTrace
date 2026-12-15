import { useMemo, useState } from 'react';
import {
  AlertTriangle,
  Camera,
  CheckCircle2,
  FileCheck2,
  PlayCircle,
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
  const coverPaise = ledger.sum_insured_paise || 1;
  const diffPaise = coverPaise - stockPaise;
  const isOver = stockPaise > coverPaise;
  const rawPct = Math.round((stockPaise / coverPaise) * 100);
  const gaugeAngle = Math.min(180, Math.round((Math.min(130, rawPct) / 130) * 180));

  const sortedAsc = useMemo(
    () => [...ledger.entries].sort((a, b) => a.seq_no - b.seq_no),
    [ledger.entries],
  );

  const filteredAsc = useMemo(
    () =>
      sortedAsc.filter((e) => {
        if (selectedSupplier === 'ALL') return true;
        return (e.supplier_name || 'Other').replace(/\s*\(Demo\)$/, '') === selectedSupplier;
      }),
    [sortedAsc, selectedSupplier],
  );

  // Running stock series for Bar Chart
  const barSeries = useMemo(() => {
    let running = 0;
    return filteredAsc.map((e) => {
      if (e.entry_type === 'REVERSAL') running -= e.amount_paise;
      else if (e.entry_type !== 'ADD_ASSET') running += e.amount_paise;
      return { entry: e, runningPaise: Math.max(0, running) };
    });
  }, [filteredAsc]);

  const maxBarPaise = Math.max(coverPaise, ...barSeries.map((b) => b.runningPaise), 1);

  // Supplier Donut Breakdown
  const supplierSlices = useMemo(() => {
    const map = new Map<string, number>();
    for (const e of sortedAsc) {
      if (e.entry_type === 'REVERSAL' || e.entry_type === 'ADD_ASSET') continue;
      const name = (e.supplier_name || 'Other').replace(/\s*\(Demo\)$/, '');
      map.set(name, (map.get(name) ?? 0) + e.amount_paise);
    }
    const items = Array.from(map.entries())
      .map(([name, paise]) => ({ name, paise }))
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
          ? `Savdhaan! Aapki dukaan mein ${formatInr(stockPaise)} ka maal hai, jo aapki ${formatInr(coverPaise)} ki suraksha seema se ${formatInr(Math.abs(diffPaise))} zyada hai.`
          : `Sab theek hai. Aapki dukaan mein ${formatInr(stockPaise)} ka maal hai, jo ${formatInr(coverPaise)} ki suraksha seema ke andar hai. Abhi ${formatInr(diffPaise)} ki jagah baaki hai.`
        : isOver
          ? `Careful! Your shop has ${formatInr(stockPaise)} in goods, which is ${formatInr(Math.abs(diffPaise))} above your ${formatInr(coverPaise)} cover limit.`
          : `All safe! Your shop has ${formatInr(stockPaise)} in goods, safely inside your ${formatInr(coverPaise)} cover limit with ${formatInr(diffPaise)} free room left.`;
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
      {/* Header + Bilingual Audio Controls (For Non-Readers & Readers Alike) */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#DCE8F2] pb-3.5">
        <div>
          <h2 className="text-base font-extrabold text-[#002970]">
            Shop Analytics &amp; Safety View
          </h2>
          <p className="text-xs text-[#64748B]">
            Visual traffic-light, countable blocks, and interactive charts — tap Listen for voice explanation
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

      {/* Row 1: Traffic-Light Speedometer + Countable 10-Block Pictogram */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Traffic-Light Safety Dial */}
        <div
          className={`rounded-2xl border p-4 lg:col-span-4 flex flex-col items-center justify-between text-center ${
            isOver ? 'border-[#F59E0B]/50 bg-[#FFFBEB]' : 'border-[#10B981]/40 bg-[#ECFDF5]'
          }`}
        >
          <div className="flex items-center gap-1.5 text-xs font-extrabold uppercase tracking-wider">
            {isOver ? (
              <span className="inline-flex items-center gap-1 text-[#B45309]">
                <AlertTriangle className="h-4 w-4" /> Overflow Warning
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 text-[#047857]">
                <CheckCircle2 className="h-4 w-4" /> Shop Safe
              </span>
            )}
          </div>

          <svg viewBox="0 0 140 82" className="my-1 w-44">
            <path
              d="M 16 70 A 54 54 0 0 1 124 70"
              fill="none"
              stroke="#E2E8F0"
              strokeWidth="12"
              strokeLinecap="round"
            />
            <path
              d="M 16 70 A 54 54 0 0 1 124 70"
              fill="none"
              stroke={isOver ? '#D97706' : '#059669'}
              strokeWidth="12"
              strokeLinecap="round"
              strokeDasharray={`${Math.round((gaugeAngle / 180) * 169.6)} 169.6`}
            />
            <text
              x="70"
              y="58"
              textAnchor="middle"
              className="fill-[#002970] text-[18px] font-extrabold"
            >
              {rawPct}%
            </text>
            <text
              x="70"
              y="72"
              textAnchor="middle"
              className="fill-[#475569] text-[8px] font-bold"
            >
              {isOver ? 'ABOVE COVER LIMIT' : 'COVER USED'}
            </text>
          </svg>

          <div className="text-xs font-bold text-[#10233F]">
            {isOver
              ? `${formatInr(Math.abs(diffPaise))} not covered`
              : `${formatInr(diffPaise)} safe room left`}
          </div>
        </div>

        {/* Countable 10-Block Pictogram (Easy for Anyone to Understand Visually) */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-8 flex flex-col justify-between space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Picture View: How Full Is Your Shop Cover?
              </div>
              <div className="text-[11px] text-[#64748B]">
                Each box = 10% of your {formatInr(coverPaise)} cover ({formatInr(Math.round(coverPaise / 10))} per box)
              </div>
            </div>
            <div className="flex items-center gap-3 text-[10px] font-bold">
              <span className="inline-flex items-center gap-1 text-[#007BC4]">
                <span className="h-3 w-3 rounded bg-[#007BC4]" /> Covered Goods
              </span>
              <span className="inline-flex items-center gap-1 text-[#64748B]">
                <span className="h-3 w-3 rounded bg-[#DCE8F2]" /> Free Space
              </span>
              {extraBlocks > 0 && (
                <span className="inline-flex items-center gap-1 text-[#DC2626]">
                  <span className="h-3 w-3 rounded bg-[#DC2626]" /> Uncovered
                </span>
              )}
            </div>
          </div>

          <div className="grid grid-cols-10 gap-1.5 py-2" aria-label="10-block cover fullness meter">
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
              <span className="text-[10px] font-bold text-[#DC2626]">Overflow:</span>
              {Array.from({ length: extraBlocks }).map((_, idx) => (
                <div key={idx} className="h-5 w-8 rounded bg-[#DC2626]" />
              ))}
            </div>
          )}

          {/* 3 Quick Action Buttons */}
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

      {/* Row 2: Analyst Charts — Bill-by-Bill Stock Bar Chart + Interactive Supplier Donut */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Bar Chart */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between">
          <div className="flex items-start justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Bill-by-Bill Stock Growth
              </div>
              <div className="text-[11px] text-[#64748B]">
                Click any bar to open that bill&apos;s receipt
              </div>
            </div>
            {activeBar && (
              <div className="rounded-lg border border-[#BAE6FD] bg-white px-2.5 py-1 text-right">
                <div className="text-[10px] font-bold text-[#007BC4]">
                  #{activeBar.entry.seq_no} · {activeBar.entry.supplier_name}
                </div>
                <div className="tabular-inr text-xs font-extrabold text-[#002970]">
                  {formatInr(activeBar.runningPaise)}
                </div>
              </div>
            )}
          </div>

          <div className="mt-4 flex h-[150px] items-end gap-2.5 border-b border-[#DCE8F2] pb-1">
            {barSeries.map((pt, idx) => {
              const hPct = Math.max(10, Math.round((pt.runningPaise / maxBarPaise) * 100));
              const isHovered = hoverIdx === idx;
              return (
                <button
                  key={pt.entry.entry_id}
                  type="button"
                  onMouseEnter={() => setHoverIdx(idx)}
                  onMouseLeave={() => setHoverIdx(null)}
                  onClick={() => onSelectEntry?.(pt.entry.entry_id)}
                  className="group flex h-full flex-1 flex-col items-center justify-end focus:outline-none"
                >
                  <span className="mb-1 text-[9px] font-bold text-[#002970]">
                    {formatInrCompact(pt.runningPaise)}
                  </span>
                  <div
                    className={`w-full max-w-[42px] rounded-t-lg transition-all ${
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
            })}
          </div>
          <div className="mt-1.5 flex gap-2.5">
            {barSeries.map((pt) => (
              <div
                key={pt.entry.entry_id}
                className="flex-1 truncate text-center text-[10px] font-bold text-[#64748B]"
              >
                #{pt.entry.seq_no}
              </div>
            ))}
          </div>
        </div>

        {/* Supplier Donut Chart */}
        <div className="rounded-2xl border border-[#DCE8F2] bg-[#F8FBFE] p-4 lg:col-span-6 flex flex-col justify-between">
          <div className="flex items-center justify-between gap-2">
            <div>
              <div className="text-xs font-extrabold text-[#002970]">
                Where My Goods Came From
              </div>
              <div className="text-[11px] text-[#64748B]">
                Tap a supplier to filter the bar chart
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

          <div className="mt-3 flex flex-wrap items-center gap-4">
            <svg viewBox="0 0 42 42" className="h-28 w-28 shrink-0">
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
                    setSelectedSupplier((prev) => (prev === seg.name ? 'ALL' : seg.name))
                  }
                />
              ))}
              <text
                x="21"
                y="20"
                textAnchor="middle"
                className="fill-[#002970] text-[4.5px] font-extrabold"
              >
                {formatInrCompact(totalSupplierPaise)}
              </text>
              <text
                x="21"
                y="25"
                textAnchor="middle"
                className="fill-[#64748B] text-[2.8px] font-semibold"
              >
                ALL GOODS
              </text>
            </svg>

            <div className="min-w-0 flex-1 space-y-1.5">
              {supplierSlices.slice(0, 4).map((s) => {
                const active = selectedSupplier === s.name;
                return (
                  <button
                    key={s.name}
                    type="button"
                    onClick={() =>
                      setSelectedSupplier((prev) => (prev === s.name ? 'ALL' : s.name))
                    }
                    className={`flex w-full items-center justify-between gap-2 rounded-xl border px-2.5 py-1.5 text-left text-[11px] transition ${
                      active
                        ? 'border-[#007BC4] bg-[#E8F7FF]'
                        : 'border-[#DCE8F2] bg-white hover:border-[#00BAF2]'
                    }`}
                  >
                    <span className="flex items-center gap-2 min-w-0">
                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-full"
                        style={{ backgroundColor: s.color }}
                      />
                      <span className="truncate font-bold text-[#10233F]">{s.name}</span>
                    </span>
                    <span className="tabular-inr shrink-0 font-extrabold text-[#002970]">
                      {formatInr(s.paise)} ({s.pctRounded}%)
                    </span>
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
