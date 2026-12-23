import Link from "next/link";
import { ArrowRight, Thermometer, Wallet } from "lucide-react";

import type { AtmStatus } from "@/types";
import {
  formatDateTime,
  formatStatus,
  getStatusStyles,
} from "@/lib/utils";

interface RecentAtmTableProps {
  atms: AtmStatus[];
}

export function RecentAtmTable({ atms }: RecentAtmTableProps) {
  return (
    <section className="overflow-hidden rounded-xl border border-slate-200 bg-[#f8f6ef] shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 p-5">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            Recent ATM Telemetry
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Latest available readings from the simulated fleet
          </p>
        </div>

        <Link
          href="/atms"
          className="flex items-center gap-2 text-xs font-semibold text-yellow-800 transition-colors hover:text-yellow-950"
        >
          View all ATMs
          <ArrowRight size={15} />
        </Link>
      </div>

      {atms.length === 0 ? (
        <div className="p-8 text-center text-sm text-slate-500">
          No ATM telemetry available.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full min-w-175 text-left">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  ATM ID
                </th>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Status
                </th>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Temperature
                </th>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Cash Level
                </th>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Connectivity
                </th>
                <th className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Last Updated
                </th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {atms.map((atm) => (
                <tr
                  key={atm.atmId}
                  className="transition-colors hover:bg-slate-50"
                >
                  <td className="px-5 py-4">
                    <span className="text-sm font-semibold text-slate-800">
                      {atm.atmId}
                    </span>
                  </td>

                  <td className="px-5 py-4">
                    <span
                      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${getStatusStyles(atm.status)}`}
                    >
                      {formatStatus(atm.status)}
                    </span>
                  </td>

                  <td className="px-5 py-4">
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <Thermometer size={15} className="text-slate-400" />
                      {atm.temperatureC === null
                        ? "Unavailable"
                        : `${atm.temperatureC.toFixed(1)}°C`}
                    </div>
                  </td>

                  <td className="px-5 py-4">
                    <div className="flex items-center gap-2 text-sm text-slate-600">
                      <Wallet size={15} className="text-slate-400" />
                      {atm.cashLevelPct}%
                    </div>
                  </td>

                  <td className="px-5 py-4">
                    <div className="flex items-center gap-2">
                      <span
                        className={`h-2 w-2 rounded-full ${
                          atm.connectivity === "CONNECTED"
                            ? "bg-emerald-500"
                            : "bg-red-500"
                        }`}
                      />
                      <span className="text-sm text-slate-600">
                        {atm.connectivity === "CONNECTED"
                          ? "Connected"
                          : "Disconnected"}
                      </span>
                    </div>
                  </td>

                  <td className="px-5 py-4 text-xs text-slate-500">
                    {formatDateTime(atm.timestamp)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
