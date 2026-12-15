import { useEffect, useState } from 'react';
import {
  Activity,
  ArrowRight,
  AudioLines,
  BookOpenCheck,
  CheckCheck,
  FileCheck2,
  Layers,
  MessageCircle,
  Pause,
  Play,
  ScanLine,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  WalletCards,
} from 'lucide-react';
import type { ConsentPurpose, LedgerResponse, MerchantProfile } from '../types';
import { barPercent } from '../money';
import {
  SoundboxDeviceIllustration,
} from './Illustrations';
import { ConsentPanel } from './ConsentPanel';
import { MerchantAnalytics } from './MerchantAnalytics';
type Tab = 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay';
interface Props {
  merchant: MerchantProfile;
  ledger: LedgerResponse;
  onNavigate: (tab: Tab) => void;
  onToggleConsent: (purpose: ConsentPurpose, granted: boolean) => void;
  consentBusy?: ConsentPurpose | null;
  onStartWalkthrough?: () => void;
}

export function BahiHome({
  merchant,
  ledger,
  onNavigate,
  onToggleConsent,
  consentBusy = null,
  onStartWalkthrough,
}: Props) {
  const [playing, setPlaying] = useState(false);
  const [loadingAudio, setLoadingAudio] = useState(false);
  const [audioSource, setAudioSource] = useState<'sarvam' | 'browser' | null>(null);
  const [audioError, setAudioError] = useState('');
  const [audioEl, setAudioEl] = useState<HTMLAudioElement | null>(null);
  useEffect(
    () => () => {
      window.speechSynthesis?.cancel();
      audioEl?.pause();
    },
    [audioEl],
  );
  const stock = ledger.total_confirmed_stock_paise;
  const cover = ledger.sum_insured_paise;
  const gap = stock > cover;
  const nudge = gap
    ? 'Namaste! Your stock has crossed the demo cover limit. Review your Bahi on your phone.'
    : 'Namaste! Your daily Bahi closing check is ready. Review your bills on your phone.';
  async function speak() {
    if (playing) {
      window.speechSynthesis?.cancel();
      audioEl?.pause();
      setPlaying(false);
      return;
    }
    if (loadingAudio) return;
    setAudioError('');
    setAudioSource(null);
    setLoadingAudio(true);
    try {
      const res = await fetch('/api/v1/soundbox/tts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ gap }),
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        setAudioEl(audio);
        audio.onended = () => {
          setPlaying(false);
          URL.revokeObjectURL(url);
        };
        audio.onerror = () => {
          setPlaying(false);
          URL.revokeObjectURL(url);
        };
        await audio.play();
        setAudioSource('sarvam');
        setPlaying(true);
        return;
      }
    } catch {
      // Fall back to browser speechSynthesis when offline or key unset
    } finally {
      setLoadingAudio(false);
    }

    if (!window.speechSynthesis) {
      setAudioError('Audio unavailable in this browser. The message is shown below.');
      return;
    }
    const message = new SpeechSynthesisUtterance(nudge);
    message.lang = 'en-IN';
    message.onstart = () => {
      setAudioSource('browser');
      setPlaying(true);
    };
    message.onend = () => setPlaying(false);
    message.onerror = () => {
      setPlaying(false);
      setAudioError('Playback unavailable. The message is shown below.');
    };
    window.speechSynthesis.speak(message);
  }
  const pending = ledger.pending_candidates.length;
  const ratioPct = cover > 0 ? Math.round((stock / cover) * 100) : 0;
  const recentEntries = [...ledger.entries].sort((a, b) => b.seq_no - a.seq_no).slice(0, 4);
  const latest = recentEntries[0];
  return (
    <div className="home-grid">
      <p className="text-xs"><strong>Real:</strong> Bill text, Gemini Vision &amp; OCR, merchant correction, ledger, tamper check and Z3 arithmetic. <strong>Sandbox:</strong> Shop, cover, Soundbox, settlement, wording and broker queue.</p>
      <section className="shop-hero trace-hero monsoon-scene">
        <div className="hero-copy">
          <p className="story-shop">{merchant.display_name.replace(/\s*\(Demo\)$/, '')} · Demo shop</p>
          <h1>What was on your shelves before the flood?</h1>
          <p className="story-detail">
            {ledger.chain.valid
              ? <>The ledger shows <strong>{ledger.total_confirmed_stock_formatted.replace(/\.00$/, '')}</strong> in stock against <strong>{ledger.sum_insured_formatted.replace(/\.00$/, '')}</strong> in demo cover. Trace a bill from the supplier’s invoice to the merchant’s confirmed record.</>
              : 'A record failed verification. Open its counterfoil to see where the evidence changed.'}
          </p>
          <div className="story-actions">
            <button className="story-start" onClick={() => onNavigate(ledger.chain.valid ? 'intake' : 'counterfoil')}>
              {ledger.chain.valid ? 'Review a bill' : 'Inspect the counterfoil'} <ArrowRight size={16}/>
            </button>
            <button className="replay-shortcut" onClick={() => onNavigate('replay')}><Play size={15}/> Rehearse a loss</button>
          </div>
          <button
            className={`consent-chip ${merchant.consent_status === 'granted' ? 'positive' : ''}`}
            title="Show per-purpose data-use permissions"
            onClick={() =>
              document.getElementById('consent-panel')?.scrollIntoView({ behavior: 'smooth', block: 'center' })
            }
          >
            <CheckCheck size={14} /> Intake consent {merchant.consent_status} ·{' '}
            {merchant.consent_purposes.filter((state) => state.granted).length}/
            {merchant.consent_purposes.length} purposes granted
          </button>
        </div>
        {onStartWalkthrough && <button className="scene-tour" onClick={onStartWalkthrough}><Play size={15}/> Start judge walkthrough</button>}
      </section>

      {/* 4-Card Merchant KPI Strip */}
      <section className="grid grid-cols-2 gap-3 lg:grid-cols-4" aria-label="Merchant protection summary">
        <div className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>Confirmed Bahi Stock</span>
            <WalletCards className="h-4 w-4 text-[#007BC4]" />
          </div>
          <div className="tabular-inr mt-1.5 text-xl font-extrabold text-[#002970]">
            {ledger.total_confirmed_stock_formatted}
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            {ledger.entries.length} sealed counterfoils
          </div>
        </div>

        <div className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>Demo Sum Insured</span>
            <ShieldCheck className="h-4 w-4 text-[#059669]" />
          </div>
          <div className="tabular-inr mt-1.5 text-xl font-extrabold text-[#10233F]">
            {ledger.sum_insured_formatted}
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            Ruleset {ledger.policy_version}
          </div>
        </div>

        <div className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>Stock-to-Cover Ratio</span>
            <Activity className={`h-4 w-4 ${gap ? 'text-[#D97706]' : 'text-[#059669]'}`} />
          </div>
          <div className={`tabular-inr mt-1.5 text-xl font-extrabold ${gap ? 'text-[#D97706]' : 'text-[#059669]'}`}>
            {ratioPct}%
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            {gap ? `Exposure: ${ledger.exposure_formatted}` : 'Within demo cover'}
          </div>
        </div>

        <div className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between text-[11px] font-bold text-[#64748B]">
            <span>Action &amp; Integrity</span>
            {ledger.chain.valid ? (
              <ShieldCheck className="h-4 w-4 text-[#059669]" />
            ) : (
              <ShieldAlert className="h-4 w-4 text-[#DC2626]" />
            )}
          </div>
          <div className={`mt-1.5 text-xl font-extrabold ${ledger.chain.valid ? 'text-[#059669]' : 'text-[#DC2626]'}`}>
            {ledger.chain.valid ? 'Verified' : 'Tamper Alert'}
          </div>
          <div className="mt-1 text-[11px] text-[#64748B]">
            {pending > 0 ? `${pending} bill(s) awaiting review` : 'All bills confirmed'}
          </div>
        </div>
      </section>

      <MerchantAnalytics
        ledger={ledger}
        onSelectEntry={() => onNavigate('counterfoil')}
        onNavigate={onNavigate}
      />

      {/* 5-Step Evidence Journey */}
      <section className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs" aria-label="Evidence journey">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-extrabold text-[#002970]">Merchant Evidence Journey</h2>
            <p className="text-[11px] text-[#64748B]">Click any stage to jump straight to that workspace</p>
          </div>
          <span className="rounded-full bg-[#E8F7FF] px-2.5 py-0.5 text-[10px] font-bold text-[#007BC4]">
            END-TO-END TRACEABILITY
          </span>
        </div>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {[
            { step: '1', title: 'Capture Evidence', sub: `${pending} pending`, tab: 'intake' as Tab, icon: ScanLine, done: ledger.entries.length > 0 },
            { step: '2', title: 'Merchant Confirm', sub: 'Human gate', tab: 'intake' as Tab, icon: Sparkles, done: pending === 0 },
            { step: '3', title: 'Cryptographic Seal', sub: `${ledger.entries.length} sealed`, tab: 'counterfoil' as Tab, icon: FileCheck2, done: ledger.chain.valid },
            { step: '4', title: 'Z3 Policy Check', sub: ledger.policy_version, tab: 'policy' as Tab, icon: BookOpenCheck, done: true },
            { step: '5', title: 'Disaster & Dossier', sub: `${ledger.pibpl_queue.length} queued`, tab: 'replay' as Tab, icon: Play, done: ledger.pibpl_queue.length > 0 },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.step}
                type="button"
                onClick={() => onNavigate(item.tab)}
                className="flex items-center justify-between gap-2 rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3 text-left transition hover:border-[#007BC4] hover:bg-[#E8F7FF]"
              >
                <div className="flex items-center gap-2.5 min-w-0">
                  <span className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg text-xs font-bold ${item.done ? 'bg-[#059669] text-white' : 'bg-[#002970] text-white'}`}>
                    {item.step}
                  </span>
                  <div className="min-w-0">
                    <div className="truncate text-xs font-bold text-[#10233F]">{item.title}</div>
                    <div className="truncate text-[10px] text-[#64748B]">{item.sub}</div>
                  </div>
                </div>
                <Icon className="h-4 w-4 shrink-0 text-[#007BC4]" />
              </button>
            );
          })}
        </div>
      </section>
      <div className="home-columns closing-desk">
        <aside className="trace-slip">
          <header><span>Latest counterfoil</span><Layers size={19}/></header>
          {latest ? <>
            <div className="slip-number">Record #{latest.seq_no} · {latest.invoice_date}</div>
            <h2>{latest.supplier_name}</h2>
            <p>{latest.item_summary}</p>
            <strong>{latest.amount_formatted}</strong>
            <div className={ledger.chain.valid ? "slip-stamp verified" : "slip-stamp failed"}><ShieldCheck size={15}/>{ledger.chain.valid ? 'Chain verified' : 'Integrity check failed'}</div>
            <footer><code title={latest.entry_hash}>{latest.entry_hash.slice(0, 16)}…</code>
              <button onClick={() => onNavigate('counterfoil')}>Open vault <ArrowRight size={14}/></button></footer>
          </> : <p>Confirm a bill to create the first counterfoil.</p>}
        </aside>
        <section className="panel coverage">
          <h2>
            <WalletCards />
            Stock against demo cover
          </h2>
          {[
            {
              label: 'Bahi stock',
              value: stock,
              amount: ledger.total_confirmed_stock_formatted,
            },
            {
              label: 'Demo cover',
              value: cover,
              amount: ledger.sum_insured_formatted,
            },
          ].map(({ label, value, amount }) => (
            <div className="bar-line" key={label}>
              <div>
                <span>{label}</span>
                <b>{amount.replace(/\.00$/, '')}</b>
              </div>
              <div className="bar-track">
                <i
                  style={{
                    width: barPercent(value, Math.max(stock, cover)) + '%',
                  }}
                />
              </div>
            </div>
          ))}
          <p className="trace-equipment">Equipment recorded separately · {ledger.total_confirmed_equipment_formatted}</p>
        </section>
        <section className="panel assistant">
          <h2>
            <MessageCircle />
            Next review
          </h2>
          <p>
            {!ledger.chain.valid
              ? 'A record failed verification. Inspect its evidence before preparing a dossier.'
              : pending
                ? `${pending} candidate records are waiting for your confirmation.`
                : gap
                  ? `Your stock is ${ledger.exposure_formatted.replace(/\.00$/, '')} above demo cover. Rehearse a loss to see how the average clause applies.`
                  : 'Your declared stock is within the demo limit.'}
          </p>
          <button
            className="text-action"
            onClick={() =>
              onNavigate(
                !ledger.chain.valid
                  ? 'counterfoil'
                  : pending
                    ? 'intake'
                    : 'policy',
              )
            }
          >
            {!ledger.chain.valid
              ? 'Inspect record'
              : pending
                ? 'Review candidates'
                : 'Review demo cover'}
            <ArrowRight size={15} />
          </button>
        </section>
      </div>
      <section className="rounded-2xl border border-[#DCE8F2] bg-white p-4 shadow-xs" aria-label="Recent confirmed Bahi entries">
        <div className="mb-3 flex items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-extrabold text-[#002970]">Recent Confirmed Bahi Entries</h2>
            <p className="text-[11px] text-[#64748B]">Append-only, hash-sealed merchant stock &amp; reversal records</p>
          </div>
          <button type="button" className="text-action" onClick={() => onNavigate('counterfoil')}>
            View all in Counterfoil Vault <ArrowRight size={14} />
          </button>
        </div>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {recentEntries.map((item) => (
            <button
              key={item.entry_id}
              type="button"
              onClick={() => onNavigate('counterfoil')}
              className="rounded-xl border border-[#DCE8F2] bg-[#F8FBFE] p-3 text-left transition hover:border-[#007BC4] hover:bg-[#E8F7FF]"
            >
              <div className="flex items-center justify-between text-[10px] font-bold text-[#64748B]">
                <span>#{item.seq_no} · {item.entry_type}</span>
                <span>{item.invoice_date}</span>
              </div>
              <div className="mt-1 truncate text-xs font-bold text-[#10233F]">
                {item.supplier_name}
              </div>
              <div className="mt-0.5 truncate text-[11px] text-[#64748B]">
                {item.item_summary}
              </div>
              <div className="tabular-inr mt-1.5 text-sm font-extrabold text-[#002970]">
                {item.amount_formatted}
              </div>
            </button>
          ))}
        </div>
      </section>
      <section className="sound-row">
        <SoundboxDeviceIllustration className="sound-device" />
        <AudioLines className={playing ? 'animate-eq-1' : ''} />
        <div>
          <b>
            Soundbox closing nudge <small>Emulator{audioSource === 'sarvam' ? ' · Sarvam AI' : audioSource === 'browser' ? ' · Browser fallback' : ''}</small>
          </b>
          <p>{audioError || nudge}</p>
        </div>
        <button className="btn secondary" disabled={loadingAudio} onClick={speak}>
          {playing ? <Pause size={14} /> : <Play size={14} />}{' '}
          {loadingAudio ? 'Loading...' : playing ? 'Stop' : 'Play'}
        </button>
        <button
          className="btn primary"
          onClick={() => {
            sessionStorage.setItem('bahi-autoplay', 'monsoon');
            onNavigate('replay');
          }}
        >
          Launch 30s replay <ArrowRight size={14} />
        </button>
      </section>
      <ConsentPanel
        merchant={merchant}
        onChange={onToggleConsent}
        busyPurpose={consentBusy}
      />
    </div>
  );
}
