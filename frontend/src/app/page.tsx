import { Activity, Clock3, ShieldCheck } from "lucide-react";

export default function OverviewPage() {
  return (
    <section className="space-y-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Fleet Overview
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Monitor the operational health of your ATM fleet.
          </p>
        </div>

        <div className="flex items-center gap-2 text-sm text-slate-500">
          <Clock3 size={16} />
          <span>Dashboard workspace</span>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
              <Activity size={21} />
            </div>

            <div>
              <h2 className="text-sm font-semibold text-slate-800">
                Fleet Monitoring
              </h2>

              <p className="text-xs text-slate-500">
                Operational status and telemetry
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
              <ShieldCheck size={21} />
            </div>

            <div>
              <h2 className="text-sm font-semibold text-slate-800">
                Security Monitoring
              </h2>

              <p className="text-xs text-slate-500">
                Fault detection and alarm events
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 sm:col-span-2 xl:col-span-1">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-violet-50 text-violet-600">
              <Clock3 size={21} />
            </div>

            <div>
              <h2 className="text-sm font-semibold text-slate-800">
                Historical Analytics
              </h2>

              <p className="text-xs text-slate-500">
                Telemetry and fleet performance
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6 sm:p-8">
        <h2 className="text-lg font-semibold text-slate-900">
          Welcome to ATM Fleet Monitoring
        </h2>

        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
          This dashboard provides a centralized view of simulated ATM
          operations. You will be able to monitor device health, review
          telemetry, investigate faults and analyze historical fleet
          performance.
        </p>

        <div className="mt-6 rounded-lg border border-blue-100 bg-blue-50 p-4">
          <p className="text-sm font-medium text-blue-900">
            Development environment
          </p>

          <p className="mt-1 text-sm text-blue-700">
            The dashboard is currently running with its local frontend
            foundation. Synthetic data and AWS AppSync integration will
            be added in subsequent stages.
          </p>
        </div>
      </div>
    </section>
  );
}
