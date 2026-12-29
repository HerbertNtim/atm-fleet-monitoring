import {
  Activity,
  AlertCircle,
  Monitor,
  Wifi,
} from "lucide-react";

import type {
  AlarmEvent,
  AtmStatus,
  FleetSummary,
} from "@/types";

import { StatCard } from "./StatCard";
import { FleetHealthChart } from "./FleetHealthChart";
import { FaultDistributionChart } from "./FaultDistributionChart";
import { RecentAtmTable } from "./RecentATMTable";
import { RecentAlarmList } from "./RecentAlarmList";

interface OverviewDashboardProps {
  summary: FleetSummary;
  atms: AtmStatus[];
  alarms: AlarmEvent[];
}

export function OverviewDashboard({
  summary,
  atms,
  alarms,
}: OverviewDashboardProps) {
  const activeAlarms = alarms.filter(
    (alarm) => alarm.eventStatus === "ACTIVE",
  );

  const criticalAlarms = activeAlarms.filter(
    (alarm) => alarm.severity === "CRITICAL",
  ).length;

  return (
    <div className="space-y-6">
      {/* Page heading */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-100">
            Fleet Overview
          </h1>

          <p className="mt-1 text-sm text-slate-400">
            Monitor the operational health and security of your ATM fleet.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start rounded-lg border border-yellow-400/30 bg-yellow-400/10 px-3 py-2">
          <span className="h-2 w-2 animate-pulse rounded-full bg-yellow-400" />
          <span className="text-xs font-medium text-yellow-200">
            Synthetic data
          </span>
        </div>
      </div>

      {/* KPI cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total ATMs"
          value={summary.totalAtms}
          description="Registered virtual ATM devices"
          icon={Monitor}
          iconBackground="bg-yellow-100"
          iconColor="text-yellow-800"
        />

        <StatCard
          title="Online ATMs"
          value={summary.onlineAtms}
          description="Currently operational"
          icon={Wifi}
          iconBackground="bg-emerald-50"
          iconColor="text-emerald-600"
          valueColor="text-emerald-600"
        />

        <StatCard
          title="Offline ATMs"
          value={summary.offlineAtms}
          description="Network disconnected"
          icon={AlertCircle}
          iconBackground="bg-red-50"
          iconColor="text-red-600"
          valueColor="text-red-600"
        />

        <StatCard
          title="Degraded ATMs"
          value={summary.degradedAtms}
          description="Require operational attention"
          icon={Activity}
          iconBackground="bg-amber-50"
          iconColor="text-amber-600"
          valueColor="text-amber-600"
        />
      </div>

      {/* Charts */}
      <div className="grid gap-6 xl:grid-cols-2">
        <FleetHealthChart summary={summary} />

        <FaultDistributionChart
          faultCounts={summary.faultCounts}
        />
      </div>

      {/* Operational activity summary */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
          <div>
            <p className="text-sm font-medium text-slate-500">
              Active Alarm Events
            </p>
            <p className="mt-2 text-2xl font-bold text-slate-900">
              {activeAlarms.length}
            </p>
          </div>

          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-amber-50 text-amber-600">
            <Activity size={21} />
          </div>
        </div>

        <div className="flex items-center justify-between rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
          <div>
            <p className="text-sm font-medium text-slate-500">
              Critical Alarm Events
            </p>
            <p className="mt-2 text-2xl font-bold text-red-600">
              {criticalAlarms}
            </p>
          </div>

          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-red-50 text-red-600">
            <AlertCircle size={21} />
          </div>
        </div>
      </div>

      {/* Recent telemetry */}
      <RecentAtmTable atms={atms} />

      {/* Recent alarm activity */}
      <RecentAlarmList alarms={activeAlarms} />

      <p className="text-center text-xs text-slate-500">
        Dashboard values are illustrative synthetic data and do not represent
        live ATM infrastructure.
      </p>
    </div>
  );
}
