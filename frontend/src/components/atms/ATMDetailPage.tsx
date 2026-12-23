import Link from "next/link";
import {
  ArrowLeft,
  Activity,
  Thermometer,
  Wallet,
  Wifi,
  Cpu,
  LucideIcon,
  Database,
  AlertCircle,
} from "lucide-react";

import type { AtmStatus } from "@/types";
import {
  formatDateTime,
  getStatusStyles,
} from "@/lib/utils";

import { AtmFaultList } from "./ATMFaultList";

interface AtmDetailViewProps {
  atm: AtmStatus;
}

export function AtmDetailView({ atm }: AtmDetailViewProps) {
  return (
    <section className="space-y-6">
      {/* Breadcrumb and heading */}
      <div>
        <Link
          href="/atms"
          className="mb-4 inline-flex items-center gap-2 text-sm font-medium text-slate-400 transition hover:text-yellow-400"
        >
          <ArrowLeft size={16} />
          Back to ATM Fleet
        </Link>

        <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-yellow-400 text-slate-950">
                <Activity size={23} />
              </div>

              <div>
                <h1 className="text-2xl font-bold tracking-tight text-slate-100">
                  {atm.atmId}
                </h1>
                <p className="mt-0.5 text-sm text-slate-400">
                  ATM device details and telemetry
                </p>
              </div>
            </div>
          </div>

          <span
            className={`inline-flex w-fit items-center rounded-full px-3 py-1.5 text-xs font-semibold ring-1 ring-inset ${getStatusStyles(atm.status)}`}
          >
            {atm.status}
          </span>
        </div>
      </div>

      {/* Telemetry cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Temperature"
          value={
            atm.temperatureC === null
              ? "Unavailable"
              : `${atm.temperatureC.toFixed(1)}°C`
          }
          icon={Thermometer}
          description="Latest temperature reading"
          warning={
            atm.temperatureC !== null && atm.temperatureC >= 43
          }
        />

        <MetricCard
          label="Cash Level"
          value={`${atm.cashLevelPct}%`}
          icon={Wallet}
          description="Remaining simulated cash"
          warning={atm.cashLevelPct <= 12}
        />

        <MetricCard
          label="Connectivity"
          value={
            atm.connectivity === "CONNECTED"
              ? "Connected"
              : "Disconnected"
          }
          icon={Wifi}
          description="Network connection status"
          warning={atm.connectivity === "DISCONNECTED"}
        />

        <MetricCard
          label="Hardware"
          value={
            atm.hardwareStatus === "HEALTHY"
              ? "Healthy"
              : "Fault detected"
          }
          icon={Cpu}
          description="Simulated hardware status"
          warning={atm.hardwareStatus === "FAULT"}
        />
      </div>

      {/* Device information */}
      <div className="grid gap-6 xl:grid-cols-2">
        <section className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900">
            Device Information
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            Identification and telemetry metadata
          </p>

          <div className="mt-5 divide-y divide-slate-100">
            <InfoRow label="ATM Identifier" value={atm.atmId} />
            <InfoRow label="Message Identifier" value={atm.messageId} />
            <InfoRow
              label="Last Telemetry"
              value={formatDateTime(atm.timestamp)}
            />
            <InfoRow label="Data Source" value={atm.dataSource} />
            <InfoRow
              label="Detected Faults"
              value={`${atm.detectedFaults.length}`}
            />
          </div>
        </section>

        <section className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900">
            Operational Summary
          </h2>

          <p className="mt-1 text-xs text-slate-500">
            Current device health assessment
          </p>

          <div className="mt-5 space-y-4">
            <SummaryRow
              label="Operational Status"
              value={atm.status}
              healthy={atm.status === "ONLINE"}
            />

            <SummaryRow
              label="Network Connectivity"
              value={atm.connectivity}
              healthy={atm.connectivity === "CONNECTED"}
            />

            <SummaryRow
              label="Hardware Condition"
              value={atm.hardwareStatus}
              healthy={atm.hardwareStatus === "HEALTHY"}
            />

            <SummaryRow
              label="Telemetry Source"
              value="Synthetic Simulation"
              healthy
            />
          </div>
        </section>
      </div>

      {/* Fault details */}
      <AtmFaultList faults={atm.detectedFaults} />

      {/* Data notice */}
      <div className="flex items-start gap-3 rounded-xl border border-yellow-300 bg-yellow-50 p-4">
        <Database size={19} className="mt-0.5 shrink-0 text-yellow-800" />

        <div>
          <p className="text-sm font-semibold text-yellow-950">
            Synthetic telemetry
          </p>
          <p className="mt-1 text-xs leading-relaxed text-yellow-900">
            This device information comes from the local simulation dataset.
            It is not a live connection to a deployed ATM or AWS IoT Core.
          </p>
        </div>
      </div>
    </section>
  );
}

function MetricCard({
  label,
  value,
  icon: Icon,
  description,
  warning = false,
}: {
  label: string;
  value: string;
  icon: LucideIcon;
  description: string;
  warning?: boolean;
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-slate-500">{label}</p>

        <div
          className={`flex h-10 w-10 items-center justify-center rounded-lg ${
            warning
              ? "bg-amber-50 text-amber-600"
              : "bg-yellow-100 text-yellow-800"
          }`}
        >
          <Icon size={20} />
        </div>
      </div>

      <p
        className={`mt-3 text-xl font-bold ${
          warning ? "text-amber-600" : "text-slate-900"
        }`}
      >
        {value}
      </p>

      <p className="mt-1 text-xs text-slate-500">{description}</p>
    </div>
  );
}

function InfoRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 py-3">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="break-all text-right text-sm font-medium text-slate-800">
        {value}
      </span>
    </div>
  );
}

function SummaryRow({
  label,
  value,
  healthy,
}: {
  label: string;
  value: string;
  healthy: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-sm text-slate-500">{label}</span>

      <span
        className={`inline-flex items-center gap-1.5 text-xs font-semibold ${
          healthy ? "text-emerald-700" : "text-amber-700"
        }`}
      >
        {healthy ? (
          <Activity size={14} />
        ) : (
          <AlertCircle size={14} />
        )}
        {value}
      </span>
    </div>
  );
}
