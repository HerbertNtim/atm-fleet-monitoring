import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
} from "lucide-react";

import type { FaultCode } from "@/types";
import { formatFaultCode } from "@/lib/utils";

const faultDescriptions: Record<FaultCode, string> = {
  HIGH_TEMPERATURE:
    "Temperature has exceeded the configured demonstration threshold of 43°C.",
  LOW_CASH:
    "Cash level is at or below the configured demonstration threshold of 12%.",
  NETWORK_DISCONNECTED:
    "The ATM has lost its network connection.",
  HARDWARE_FAULT:
    "A hardware fault has been detected by the simulated monitoring system.",
  SENSOR_READING_INVALID:
    "A sensor has returned an invalid or unavailable reading.",
};

const criticalFaults: FaultCode[] = [
  "NETWORK_DISCONNECTED",
  "HARDWARE_FAULT",
];

interface AtmFaultListProps {
  faults: FaultCode[];
}

export function AtmFaultList({ faults }: AtmFaultListProps) {
  return (
    <section className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
      <div className="mb-5">
        <h2 className="text-base font-semibold text-slate-900">
          Detected Faults
        </h2>
        <p className="mt-1 text-xs text-slate-500">
          Fault conditions reported by the monitoring system
        </p>
      </div>

      {faults.length === 0 ? (
        <div className="flex items-center gap-3 rounded-lg bg-emerald-50 p-4">
          <CheckCircle2 className="text-emerald-600" size={21} />
          <div>
            <p className="text-sm font-semibold text-emerald-800">
              No detected faults
            </p>
            <p className="mt-0.5 text-xs text-emerald-700">
              No active fault conditions are recorded for this ATM.
            </p>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          {faults.map((fault) => {
            const isCritical = criticalFaults.includes(fault);
            const Icon = isCritical ? AlertCircle : AlertTriangle;

            return (
              <div
                key={fault}
                className="flex gap-3 rounded-lg border border-slate-100 p-4"
              >
                <div
                  className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-lg ${
                    isCritical
                      ? "bg-red-50 text-red-600"
                      : "bg-amber-50 text-amber-600"
                  }`}
                >
                  <Icon size={19} />
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-sm font-semibold text-slate-800">
                      {formatFaultCode(fault)}
                    </h3>

                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                        isCritical
                          ? "bg-red-50 text-red-700"
                          : "bg-amber-50 text-amber-700"
                      }`}
                    >
                      {isCritical ? "CRITICAL" : "WARNING"}
                    </span>
                  </div>

                  <p className="mt-1 text-xs leading-relaxed text-slate-500">
                    {faultDescriptions[fault]}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
