import Link from "next/link";
import {
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Clock3,
} from "lucide-react";

import type { AlarmEvent } from "@/types";
import {
  formatDateTime,
  formatFaultCode,
  getSeverityStyles,
} from "@/lib/utils";

interface RecentAlarmListProps {
  alarms: AlarmEvent[];
}

export function RecentAlarmList({ alarms }: RecentAlarmListProps) {
  return (
    <section className="overflow-hidden rounded-xl border border-slate-200 bg-[#f8f6ef] shadow-sm">
      <div className="flex items-center justify-between border-b border-slate-100 p-5">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            Recent Alarm Activity
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Latest detected fleet faults
          </p>
        </div>

        <Link
          href="/alarms"
          aria-label="View all alarm events"
          className="rounded-lg p-2 text-slate-400 transition-colors hover:bg-yellow-100 hover:text-yellow-800"
        >
          <ArrowRight size={18} />
        </Link>
      </div>

      <div className="divide-y divide-slate-100">
        {alarms.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">
            No recent alarm events.
          </div>
        ) : (
          alarms.map((alarm) => {
            const isCritical = alarm.severity === "CRITICAL";
            const Icon = isCritical ? AlertCircle : AlertTriangle;

            return (
              <div
                key={alarm.eventId}
                className="flex gap-3 p-4 transition-colors hover:bg-slate-50"
              >
                <div
                  className={`mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ${
                    isCritical
                      ? "bg-red-50 text-red-600"
                      : "bg-amber-50 text-amber-600"
                  }`}
                >
                  <Icon size={18} />
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-semibold text-slate-800">
                      {alarm.atmId}
                    </p>

                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ring-1 ring-inset ${getSeverityStyles(alarm.severity)}`}
                    >
                      {alarm.severity}
                    </span>
                  </div>

                  <p className="mt-1 text-sm text-slate-600">
                    {formatFaultCode(alarm.faultCode)}
                  </p>

                  <p className="mt-1 text-xs leading-relaxed text-slate-500">
                    {alarm.message}
                  </p>

                  <div className="mt-2 flex items-center gap-1.5 text-[11px] text-slate-400">
                    <Clock3 size={12} />
                    {formatDateTime(alarm.timestamp)}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}
