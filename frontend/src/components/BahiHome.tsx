import { useEffect, useState } from 'react';
import {
  ArrowRight,
  AudioLines,
  CheckCheck,
  Layers,
  MessageCircle,
  Pause,
  Play,
  ShieldCheck,
  WalletCards,
} from 'lucide-react';
import type { LedgerResponse, MerchantProfile } from '../types';
import { barPercent } from '../money';
import {
  SoundboxDeviceIllustration,
} from './Illustrations';
type Tab = 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay';
interface Props {
  merchant: MerchantProfile;
  ledger: LedgerResponse;
  onNavigate: (tab: Tab) => void;
  onToggleConsent: () => void;
  onStartWalkthrough?: () => void;
}

export function BahiHome({
  merchant,
  ledger,
  onNavigate,
  onToggleConsent,
  onStartWalkthrough,
}: Props) {
  const [playing, setPlaying] = useState(false);
  const [audioError, setAudioError] = useState('');
  useEffect(
    () => () => {
      window.speechSynthesis?.cancel();
    },
    [],
  );
  const stock = ledger.total_confirmed_stock_paise;
  const cover = ledger.sum_insured_paise;
  const gap = stock > cover;
  const nudge = gap
    ? 'Namaste! Your stock has crossed the demo cover limit. Review your Bahi on your phone.'
    : 'Namaste! Your daily Bahi closing check is ready. Review your bills on your phone.';
  function speak() {
    if (!window.speechSynthesis) {
      setAudioError(
        'Audio unavailable in this browser. The message is shown below.',
      );
      return;
    }
    if (playing) {
      window.speechSynthesis.cancel();
      setPlaying(false);
      return;
    }
    const message = new SpeechSynthesisUtterance(nudge);
    message.lang = 'en-IN';
    message.onstart = () => setPlaying(true);
    message.onend = () => setPlaying(false);
    message.onerror = () => {
      setPlaying(false);
      setAudioError('Playback unavailable. The message is shown below.');
    };
    setAudioError('');
    window.speechSynthesis.speak(message);
  }
  const pending = ledger.pending_candidates.length;
  const latest = ledger.entries.reduce<LedgerResponse['entries'][number] | undefined>(
    (head, entry) => !head || entry.seq_no > head.seq_no ? entry : head, undefined);
  return (
    <div className="home-grid">
      <p className="text-xs"><strong>Real:</strong> Bill text, merchant correction, ledger, tamper check and Z3 arithmetic. <strong>Sandbox:</strong> Shop, cover, Soundbox, settlement, wording and broker queue.</p>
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
            title="Change merchant consent"
            onClick={onToggleConsent}
          >
            <CheckCheck size={14} /> DPDP consent {merchant.consent_status}
          </button>
        </div>
        {onStartWalkthrough && <button className="scene-tour" onClick={onStartWalkthrough}><Play size={15}/> Start judge walkthrough</button>}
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
      <section className="sound-row">
        <SoundboxDeviceIllustration className="sound-device" />
        <AudioLines className={playing ? 'animate-eq-1' : ''} />
        <div>
          <b>
            Soundbox closing nudge <small>Emulator</small>
          </b>
          <p>{audioError || nudge}</p>
        </div>
        <button className="btn secondary" onClick={speak}>
          {playing ? <Pause size={14} /> : <Play size={14} />}{' '}
          {playing ? 'Stop' : 'Play'}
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
    </div>
  );
}
