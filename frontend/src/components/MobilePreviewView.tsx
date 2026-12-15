import { useState } from 'react';
import {
  ArrowRight,
  BookMarked,
  Calculator,
  Home,
  PlayCircle,
  ScanLine,
  Smartphone,
} from 'lucide-react';

type PhoneTab = 'home' | 'intake' | 'counterfoil' | 'policy' | 'replay';

const PHONE_TABS: Array<{ id: PhoneTab; label: string; icon: typeof Home }> = [
  { id: 'home', label: 'Open Ledger', icon: Home },
  { id: 'intake', label: 'Open Intake', icon: ScanLine },
  { id: 'counterfoil', label: 'Open Counterfoil', icon: BookMarked },
  { id: 'policy', label: 'Open Policy Z3', icon: Calculator },
  { id: 'replay', label: 'Open Replay', icon: PlayCircle },
];

export function MobilePreviewView() {
  const [phoneTab, setPhoneTab] = useState<PhoneTab>('home');

  return (
    <div className="mx-auto flex max-w-5xl flex-col items-center gap-8 py-4 lg:flex-row lg:items-start lg:justify-center">
      {/* True 390px Phone Frame */}
      <div className="shrink-0 rounded-[40px] border-[8px] border-[#001B44] bg-[#001B44] p-2 shadow-2xl">
        <div className="flex items-center justify-between px-5 pb-1.5 pt-1 text-[11px] font-semibold text-white/90">
          <span>9:41</span>
          <div className="h-3.5 w-20 rounded-full bg-black/70" />
          <span>5G</span>
        </div>
        <div className="overflow-hidden rounded-[28px] bg-[#F4F8FC]">
          <iframe
            key={phoneTab}
            title="DukaanTrace Merchant Mobile Preview"
            src={`/?embed=mobile#${phoneTab}`}
            className="h-[740px] w-[390px] border-0 bg-[#F4F8FC]"
          />
        </div>
      </div>

      {/* Switcher & Explanation Card */}
      <div className="w-full max-w-md rounded-2xl border border-[#DCE8F2] bg-white p-6 shadow-sm">
        <div className="inline-flex items-center gap-2 rounded-full bg-[#E8F7FF] px-3 py-1 text-xs font-bold text-[#007BC4]">
          <Smartphone className="h-3.5 w-3.5" />
          True 390px Mobile Viewport
        </div>
        <h2 className="mt-3 text-xl font-extrabold text-[#10233F]">
          Complete DukaanTrace App on a Merchant&apos;s Phone
        </h2>
        <p className="mt-2 text-sm leading-relaxed text-[#64748B]">
          This phone runs the actual <strong>DukaanTrace</strong> app in a true{' '}
          <code>390px</code> mobile viewport, so every responsive layout, bottom
          navigation bar, OCR upload, counterfoil, Z3 proof, and Sarvam Soundbox
          audio works identically to a real phone — and syncs live with the
          desktop workspace.
        </p>

        <div className="mt-5 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          {PHONE_TABS.map(({ id, label, icon: Icon }) => {
            const active = phoneTab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setPhoneTab(id)}
                className={`flex items-center justify-between rounded-xl border px-3.5 py-2.5 text-left text-xs font-bold transition ${
                  active
                    ? 'border-[#007BC4] bg-[#E8F7FF] text-[#002970]'
                    : 'border-[#DCE8F2] bg-[#F8FBFE] text-[#10233F] hover:border-[#00BAF2]'
                }`}
              >
                <span className="inline-flex items-center gap-2">
                  <Icon className="h-4 w-4 text-[#007BC4]" />
                  {label}
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-[#64748B]" />
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}

