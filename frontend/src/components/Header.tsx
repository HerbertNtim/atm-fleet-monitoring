"use client";

import { Menu, Radio, ChevronDown } from "lucide-react";

interface AppHeaderProps {
  onMenuClick: () => void;
}

export function AppHeader({ onMenuClick }: AppHeaderProps) {
  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-800 bg-[#171717]/95 px-4 backdrop-blur-sm sm:px-6 lg:px-8">
      <div className="flex items-center gap-4">
        <button
          type="button"
          aria-label="Open navigation menu"
          className="rounded-lg p-2 text-slate-300 transition-colors hover:bg-slate-800 lg:hidden"
          onClick={onMenuClick}
        >
          <Menu size={22} />
        </button>

        <div>
          <p className="text-sm font-semibold text-slate-100">
            Fleet Monitoring
          </p>
          <p className="hidden text-xs text-slate-400 sm:block">
            Monitor your ATM infrastructure
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3 sm:gap-5">
        {/* Environment indicator */}
        <div className="flex items-center gap-2 rounded-full border border-yellow-400/40 bg-yellow-400/10 px-3 py-2">
          <Radio size={15} className="text-yellow-400" />

          <span className="hidden text-xs font-medium text-yellow-300 sm:inline">
            Simulation Mode
          </span>

          <span className="h-2 w-2 rounded-full bg-emerald-500 sm:hidden" />
        </div>

        {/* User placeholder */}
        <button
          type="button"
          className="flex items-center gap-2 rounded-lg p-1.5 transition-colors hover:bg-slate-800"
          aria-label="User menu placeholder"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-800 text-sm font-semibold text-white">
            A
          </div>

          <div className="hidden text-left sm:block">
            <p className="text-xs font-semibold text-slate-100">
              Administrator
            </p>
            <p className="text-[11px] text-slate-400">
              Demo account
            </p>
          </div>

          <ChevronDown size={15} className="hidden text-slate-500 sm:block" />
        </button>
      </div>
    </header>
  );
}
