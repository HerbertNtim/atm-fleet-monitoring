"use client";

import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

import type { FleetSummary } from "@/types";

interface FleetHealthChartProps {
  summary: FleetSummary;
}

const STATUS_COLORS = {
  ONLINE: "#10b981",
  OFFLINE: "#ef4444",
  DEGRADED: "#f59e0b",
};

export function FleetHealthChart({ summary }: FleetHealthChartProps) {
  const chartData = [
    {
      name: "Online",
      value: summary.onlineAtms,
      color: STATUS_COLORS.ONLINE,
    },
    {
      name: "Offline",
      value: summary.offlineAtms,
      color: STATUS_COLORS.OFFLINE,
    },
    {
      name: "Degraded",
      value: summary.degradedAtms,
      color: STATUS_COLORS.DEGRADED,
    },
  ];

  const percentage = (value: number) =>
    summary.totalAtms > 0
      ? `${((value / summary.totalAtms) * 100).toFixed(0)}%`
      : "0%";

  return (
    <section className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
      <div className="mb-5">
        <h2 className="text-base font-semibold text-slate-900">
          Fleet Health
        </h2>
        <p className="mt-1 text-xs text-slate-500">
          Distribution of ATM operational status
        </p>
      </div>

      <div className="grid items-center gap-4 sm:grid-cols-2">
        <div className="relative h-56 min-w-0">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={chartData}
                dataKey="value"
                nameKey="name"
                innerRadius={62}
                outerRadius={88}
                paddingAngle={3}
                stroke="none"
              >
                {chartData.map((entry) => (
                  <Cell key={entry.name} fill={entry.color} />
                ))}
              </Pie>

              <Tooltip
                formatter={(value) => [value, "ATMs"]}
              />
            </PieChart>
          </ResponsiveContainer>

          <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-3xl font-bold text-slate-900">
              {summary.totalAtms}
            </span>
            <span className="text-xs text-slate-500">Total ATMs</span>
          </div>
        </div>

        <div className="space-y-5">
          {chartData.map((item) => (
            <div key={item.name}>
              <div className="mb-2 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: item.color }}
                  />
                  <span className="text-sm text-slate-600">
                    {item.name}
                  </span>
                </div>

                <span className="text-sm font-semibold text-slate-900">
                  {item.value}
                </span>
              </div>

              <div className="h-1.5 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full transition-all"
                  style={{
                    width: percentage(item.value),
                    backgroundColor: item.color,
                  }}
                />
              </div>

              <p className="mt-1 text-right text-xs text-slate-400">
                {percentage(item.value)}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
