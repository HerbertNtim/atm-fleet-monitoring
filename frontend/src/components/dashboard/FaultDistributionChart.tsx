"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { FaultCount } from "@/types";
import { formatFaultCode } from "@/lib/utils";

interface FaultDistributionChartProps {
  faultCounts: FaultCount[];
}

export function FaultDistributionChart({
  faultCounts,
}: FaultDistributionChartProps) {
  const chartData = faultCounts.map((fault) => ({
    name: formatFaultCode(fault.faultCode),
    count: fault.atmCount,
  }));

  return (
    <section className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
      <div className="mb-5">
        <h2 className="text-base font-semibold text-slate-900">
          Fault Distribution
        </h2>
        <p className="mt-1 text-xs text-slate-500">
          Number of ATMs affected by each detected fault
        </p>
      </div>

      {chartData.length === 0 ? (
        <div className="flex h-64 items-center justify-center text-sm text-slate-500">
          No fault data available.
        </div>
      ) : (
        <div className="h-64 min-w-0">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={chartData}
              layout="vertical"
              margin={{ top: 4, right: 16, bottom: 4, left: 8 }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                horizontal={false}
                stroke="#e2e8f0"
              />

              <XAxis
                type="number"
                allowDecimals={false}
                tick={{ fill: "#64748b", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />

              <YAxis
                type="category"
                dataKey="name"
                width={125}
                tick={{ fill: "#64748b", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />

              <Tooltip
                formatter={(value) => [value, "Affected ATMs"]}
                cursor={{ fill: "#f1f5f9" }}
              />

              <Bar
                dataKey="count"
                fill="#eab308"
                radius={[0, 5, 5, 0]}
                barSize={19}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
