import { useCallback, useEffect, useState } from 'react';
import {
  BookMarked,
  Calculator,
  ChevronRight,
  Globe2,
  Home,
  PanelLeft,
  PlayCircle,
  ScanLine,
  ShieldCheck,
  SlidersHorizontal,
  Smartphone,
  Store,
} from 'lucide-react';
import { api } from './api';
import { BahiHome } from './components/BahiHome';
import { BahiLogo } from './components/BahiLogo';
import { CounterfoilView } from './components/CounterfoilView';
import { DisasterReplayView } from './components/DisasterReplayView';
import { IntakeReview } from './components/IntakeReview';
import { JudgeControlDrawer } from './components/JudgeControlDrawer';
import { MobilePreviewView } from './components/MobilePreviewView';
import { PolicyZ3View } from './components/PolicyZ3View';
import { TrustInspector } from './components/TrustInspector';
import { VerificationPortal } from './components/VerificationPortal';
import type { ConsentPurpose, LedgerResponse, MerchantProfile } from './types';

type Tab = 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay' | 'mobile';

const IS_EMBED_MOBILE =
  typeof window !== 'undefined' &&
  new URLSearchParams(window.location.search).get('embed') === 'mobile';

if (IS_EMBED_MOBILE && typeof document !== 'undefined') {
  document.documentElement.classList.add('embed-mobile');
}

const ALL_NAV_ITEMS: Array<{ id: Tab; label: string; sub: string; icon: typeof Home }> = [
  { id: 'home', label: 'Ledger', sub: 'Merchant overview', icon: Home },
  { id: 'intake', label: 'Intake', sub: 'Evidence Studio', icon: ScanLine },
  { id: 'counterfoil', label: 'Counterfoil', sub: 'Evidence Vault', icon: BookMarked },
  { id: 'policy', label: 'Policy Z3', sub: 'Formal Proof Lab', icon: Calculator },
  { id: 'replay', label: 'Replay', sub: 'Disaster Simulator', icon: PlayCircle },
  { id: 'mobile', label: 'Mobile', sub: 'Merchant Phone', icon: Smartphone },
];

const NAV_ITEMS = IS_EMBED_MOBILE
  ? ALL_NAV_ITEMS.filter((item) => item.id !== 'mobile')
  : ALL_NAV_ITEMS;

export function App() {
  const initialTab = () => NAV_ITEMS.find(n => n.id === location.hash.slice(1))?.id ?? 'home';
  const [tab, selectTab] = useState<Tab>(initialTab);
  function setTab(next: Tab) { location.hash = next; selectTab(next); window.scrollTo(0, 0); }
  useEffect(() => {
    const sync = () => selectTab(initialTab());
    window.addEventListener('hashchange', sync);
    return () => window.removeEventListener('hashchange', sync);
  }, []);
  const [merchant, setMerchant] = useState<MerchantProfile | null>(null);
  const [ledger, setLedger] = useState<LedgerResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [toast, setToast] = useState<{ kind: 'ok' | 'err'; msg: string } | null>(null);
  const [judgeDrawerOpen, setJudgeDrawerOpen] = useState(false);
  const [walkthrough, setWalkthrough] = useState(false);
  const [consentBusy, setConsentBusy] = useState<ConsentPurpose | null>(null);
  const [focusEntryId, setFocusEntryId] = useState<string | null>(null);

  // Check if user opened a QR verification route: /counterfoil/<id>/verify
  const [verifyEntryId] = useState<string | null>(() => {
    const m = window.location.pathname.match(/^\/counterfoil\/([^/]+)\/verify\/?$/);
    return m ? m[1] : null;
  });

  const showSuccess = useCallback((msg: string) => setToast({ kind: 'ok', msg }), []);
  const showError = useCallback((msg: string) => setToast({ kind: 'err', msg }), []);

  const refresh = useCallback(async () => {
    const [m, l] = await Promise.all([api.getMerchant(), api.getLedger()]);
    setMerchant(m);
    setLedger(l);
  }, []);

  useEffect(() => {
    if (verifyEntryId) return;
    refresh()
      .catch((e) => showError(e instanceof Error ? e.message : 'Failed to load demo state'))
      .finally(() => setLoading(false));
  }, [refresh, showError, verifyEntryId]);

  useEffect(() => {
    if (verifyEntryId) return;
    const sync = () => { if (document.visibilityState === 'visible') void refresh().catch(() => { }) };
    window.addEventListener('focus', sync);
    const channel = typeof BroadcastChannel === 'function' ? new BroadcastChannel('bahi-ledger') : null;
    if (channel) channel.onmessage = sync;
    return () => { window.removeEventListener('focus', sync); channel?.close() };
  }, [refresh, verifyEntryId]);
  if (verifyEntryId) {
    return (
      <VerificationPortal
        entryId={verifyEntryId}
        onBack={() => { window.location.assign('/'); }}
      />
    );
  }

  async function handleToggleConsent(purpose: ConsentPurpose, granted: boolean) {
    if (!merchant) return;
    setConsentBusy(purpose);
    try {
      const next = granted ? 'granted' : 'revoked';
      await api.updateConsent(next, purpose);
      await refresh();
      showSuccess(
        `Consent for ${purpose.replace('_', ' ')} is now ${next}.`,
      );
    } catch (e) {
      showError(e instanceof Error ? e.message : 'Consent update failed');
    } finally {
      setConsentBusy(null);
    }
  }

  async function handleReset() {
    try {
      await api.demoReset();
      await refresh();
      showSuccess('Opened a clean, isolated demo shop.');
    } catch (e) {
      showError(e instanceof Error ? e.message : 'Reset failed');
    }
  }

  async function handleTamper() {
    try {
      const res = await api.demoTamper();
      await refresh();
      setTab('counterfoil');
      showError(`Inspect the isolated tamper test for ${res.entry_id}.`);
    } catch (e) {
      showError(e instanceof Error ? e.message : 'Tamper simulation failed');
    }
  }

  const stage = NAV_ITEMS.findIndex((n) => n.id === tab);
  const activeNav = NAV_ITEMS[stage];
  const prompts = [
    'Compare the shop’s recorded stock with its demo cover.',
    'Upload a bill and compare the extracted fields with the original.',
    'Inspect the sealed record and check its chain.',
    'Change a loss amount and inspect the rule behind the result.',
    'Replay the incident and prepare the evidence dossier.',
  ];

  return (
    <div className="app-frame">
      {!IS_EMBED_MOBILE && (
        <aside className="rail no-print">
          <BahiLogo />

          <nav aria-label="Workspace Navigation">{NAV_ITEMS.map(({ id, label, sub, icon: Icon }) =>
            <button key={id} aria-current={tab === id ? 'page' : undefined} onClick={() => setTab(id)}>
              <Icon size={19} /><span><b>{label}</b><small>{sub}</small></span>{tab === id && <ChevronRight size={14} />}
            </button>)}</nav>
          <div className="rail-foot"><ShieldCheck size={18} /><div><b>Local sandbox</b><small>Hackathon prototype</small></div></div>
        </aside>
      )}
      <div className="workspace">
        <header className="topbar no-print">
          <div className="breadcrumb"><PanelLeft size={17} /><span>Workspace</span><ChevronRight size={14} /><b>{activeNav.label}</b></div>
          <div className="mobile-brand"><BahiLogo variant="compact" /></div>
          <div className="top-actions"><span className="demo-tag">DEMO — NOT AN INSURANCE DECISION</span>
            <button className="btn secondary" onClick={() => setJudgeDrawerOpen(true)}><SlidersHorizontal size={16} />Judge Controls</button>
          </div>
        </header>
        <main className="page-stack" data-workspace={tab}>
          {walkthrough && <section className="judge-guide no-print" aria-label="Judge walkthrough">
            <div aria-live="polite"><small>Judge walkthrough · Act {stage + 1} of {NAV_ITEMS.length}</small><p>{prompts[stage]}</p></div>
            <div className="guide-controls">{stage < NAV_ITEMS.length - 1 && <button onClick={() => setTab(NAV_ITEMS[stage + 1].id)}>Next act <ChevronRight size={15} /></button>}
              <button onClick={() => setWalkthrough(false)}>Exit walkthrough</button></div>
            <div className="guide-track" aria-hidden="true"><i style={{ transform: `scaleX(${(stage + 1) / NAV_ITEMS.length})` }} /></div>
          </section>}
          {tab !== 'home' && <div className="page-heading no-print"><div><div className="section-kicker">{activeNav.label} workspace</div>
            <h1>{{ home: 'Merchant overview', intake: 'Invoice review desk', counterfoil: 'Counterfoil vault', policy: 'Policy proof lab', replay: 'Disaster replay', mobile: 'Merchant phone preview' }[tab]}</h1>
            <p>{{ home: 'Your stock, demo cover and evidence in one place.', intake: 'Compare the source with the fields below. Only your confirmation changes the ledger.', counterfoil: 'Inspect a merchant-confirmed record and trace its evidence.', policy: 'Test a hypothetical loss against the synthetic policy rules.', replay: 'Rehearse a shop incident with your own ledger and policy facts.', mobile: 'Live 390px merchant mobile preview — uploads and confirmations sync directly to the ledger.' }[tab]}</p></div>
            {merchant && <span className="profile-pill"><Store size={16} />{merchant.display_name.split(' Kirana')[0]}<Globe2 size={14} /> {merchant.locale}</span>}
          </div>}
          {ledger?.verification_scope && <div className="sandbox-banner no-print"><span>Isolated demo workspace</span><button className="text-action" onClick={async () => { try { await api.leaveDemo(); await refresh(); setToast(null) } catch (e) { showError(e instanceof Error ? e.message : 'Return to merchant ledger failed') } }}>Return to merchant ledger</button></div>}
          {toast && (
            <div
              role={toast.kind === 'err' ? 'alert' : 'status'}
              aria-live={toast.kind === 'err' ? 'assertive' : 'polite'}
              aria-atomic="true"
              data-toast-kind={toast.kind}
              className={`no-print flex items-center justify-between rounded-xl border px-4 py-2.5 text-xs font-semibold shadow-xs ${toast.kind === 'ok'
                ? 'border-[#059669]/30 bg-[#ECFDF5] text-[#059669]'
                : 'border-[#DC2626]/30 bg-[#FEF2F2] text-[#DC2626]'
                }`}
            >
              <span className="min-w-0 [overflow-wrap:anywhere]">{toast.msg}</span>
              <button type="button" onClick={() => setToast(null)} className="ml-3 font-bold underline">
                Dismiss
              </button>
            </div>
          )}

          {loading ? (
            <div className="skeleton rounded-2xl border border-[#DCE8F2] bg-white p-10 text-center text-sm text-[#64748B]">
              Loading DukaanTrace…
            </div>
          ) : !merchant || !ledger ? (
            <div className="rounded-2xl border border-[#DC2626]/40 bg-[#FEF2F2] p-8 text-center space-y-3">
              <h2 className="text-lg font-bold text-[#991B1B]">Backend API Unreachable</h2>
              <p className="text-xs text-[#7F1D1D]">
                Ensure FastAPI is running on port 8008 (`uvicorn backend.app.main:app --port 8008`).
              </p>
              <button
                type="button"
                onClick={() => {
                  setLoading(true);
                  setToast(null);
                  refresh()
                    .catch((e) => showError(e instanceof Error ? e.message : 'Failed to load demo state'))
                    .finally(() => setLoading(false));
                }}
                className="rounded-xl bg-[#002970] px-4 py-2 text-xs font-bold text-white"
              >
                Retry Connection
              </button>
            </div>
          ) : (
            <>
              {tab === 'home' && (
                <BahiHome
                  merchant={merchant}
                  ledger={ledger}
                  onNavigate={setTab}
                  onToggleConsent={(purpose, granted) => void handleToggleConsent(purpose, granted)}
                  consentBusy={consentBusy}
                  onStartWalkthrough={walkthrough ? undefined : () => setWalkthrough(true)}
                />
              )}
              {tab === 'intake' && (
                <IntakeReview
                  ledger={ledger}
                  onRefresh={refresh}
                  onError={showError}
                  onSuccess={showSuccess}
                  onOpenCounterfoil={(entryId) => {
                    setFocusEntryId(entryId);
                    setTab('counterfoil');
                  }}
                />
              )}
              {tab === 'counterfoil' && (
                <CounterfoilView
                  merchant={merchant}
                  ledger={ledger}
                  onRefresh={refresh}
                  onError={showError}
                  onSuccess={showSuccess}
                  initialEntryId={focusEntryId}
                />
              )}
              {tab === 'policy' && <PolicyZ3View />}
              {tab === 'replay' && (
                <DisasterReplayView
                  ledger={ledger}
                  onRefresh={refresh}
                  onError={showError}
                  onSuccess={showSuccess}
                />
              )}
              {tab === 'mobile' && !IS_EMBED_MOBILE && <MobilePreviewView />}
            </>
          )}
          {ledger && <div className="no-print"><TrustInspector ledger={ledger} /></div>}
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile Navigation"
        className="no-print fixed bottom-0 left-0 right-0 z-30 border-t border-[#DCE8F2] bg-white/95 backdrop-blur lg:hidden"
      >
        <div className="grid grid-cols-5">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = tab === id;
            return (
              <button
                key={id}
                type="button"
                aria-current={active ? 'page' : undefined}
                onClick={() => setTab(id)}
                className={`flex min-h-[56px] flex-col items-center justify-center py-2 text-[11px] font-bold ${active ? 'text-[#007BC4]' : 'text-[#64748B]'
                  }`}
              >
                <Icon className="h-4 w-4" />
                <span className="mt-0.5">{label}</span>
              </button>
            );
          })}
        </div>
      </nav>

      {/* Judge Controls Right Drawer */}
      <JudgeControlDrawer
        open={judgeDrawerOpen}
        onClose={() => setJudgeDrawerOpen(false)}
        onNavigate={setTab}
        onReset={handleReset}
        onTamper={handleTamper}
      />
    </div>
  );
}

export default App;

