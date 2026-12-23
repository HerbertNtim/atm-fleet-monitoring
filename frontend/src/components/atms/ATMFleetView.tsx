"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
  Search,
  SlidersHorizontal,
  ChevronRight,
  Monitor,
  Thermometer,
  Wallet,
  RotateCcw,
} from "lucide-react";

import type {
  AtmOperationalStatus,
  AtmStatus,
  Connectivity,
} from "@/types";

import { mockAtmStatuses } from "@/lib/mock-data";
import { formatDateTime } from "@/lib/utils";
import { AtmStatusBadge } from "./ATMStatusBadge";

type StatusFilter = "ALL" | AtmOperationalStatus;
type ConnectivityFilter = "ALL" | Connectivity;

export function AtmFleetView() {
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("ALL");
  const [connectivityFilter, setConnectivityFilter] =
    useState<ConnectivityFilter>("ALL");

  const filteredAtms = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase();

    return mockAtmStatuses.filter((atm) => {
      const matchesSearch = atm.atmId.toLowerCase().includes(normalizedSearch);

      const matchesStatus =
        statusFilter === "ALL" || atm.status === statusFilter;

      const matchesConnectivity =
        connectivityFilter === "ALL" ||
        atm.connectivity === connectivityFilter;

      return matchesSearch && matchesStatus && matchesConnectivity;
    });
  }, [search, statusFilter, connectivityFilter]);

  const hasActiveFilters =
    search !== "" ||
    statusFilter !== "ALL" ||
    connectivityFilter !== "ALL";

  function resetFilters() {
    setSearch("");
    setStatusFilter("ALL");
    setConnectivityFilter("ALL");
  }

  const counts = {
    total: mockAtmStatuses.length,
    online: mockAtmStatuses.filter((atm) => atm.status === "ONLINE").length,
    offline: mockAtmStatuses.filter((atm) => atm.status === "OFFLINE").length,
    degraded: mockAtmStatuses.filter((atm) => atm.status === "DEGRADED").length,
  };

  return (
    <section className="space-y-6">
      {/* Page heading */}
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-100">
          ATM Fleet
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Monitor and inspect all virtual ATM devices in the fleet.
        </p>
      </div>

      {/* Summary cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <SummaryCard label="Total ATMs" value={counts.total} color="text-slate-900" />
        <SummaryCard label="Online" value={counts.online} color="text-emerald-600" />
        <SummaryCard label="Offline" value={counts.offline} color="text-red-600" />
        <SummaryCard label="Degraded" value={counts.degraded} color="text-amber-600" />
      </div>

      {/* Filters */}
      <div className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-4 shadow-sm">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
          <div className="relative flex-1">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search by ATM ID..."
              aria-label="Search ATMs by ID"
              className="h-10 w-full rounded-lg border border-slate-200 bg-white pl-10 pr-3 text-sm text-slate-700 outline-none placeholder:text-slate-400 transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-100"
            />
          </div>

          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="flex items-center gap-2">
              <SlidersHorizontal size={16} className="text-slate-400" />
              <select
                value={statusFilter}
                onChange={(event) =>
                  setStatusFilter(event.target.value as StatusFilter)
                }
                aria-label="Filter by ATM status"
                className="h-10 min-w-36 rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-700 outline-none focus:border-yellow-500"
              >
                <option value="ALL">All statuses</option>
                <option value="ONLINE">Online</option>
                <option value="OFFLINE">Offline</option>
                <option value="DEGRADED">Degraded</option>
              </select>
            </div>

            <select
              value={connectivityFilter}
              onChange={(event) =>
                setConnectivityFilter(
                  event.target.value as ConnectivityFilter,
                )
              }
              aria-label="Filter by connectivity"
              className="h-10 min-w-40 rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-700 outline-none focus:border-yellow-500"
            >
              <option value="ALL">All connectivity</option>
              <option value="CONNECTED">Connected</option>
              <option value="DISCONNECTED">Disconnected</option>
            </select>

            {hasActiveFilters && (
              <button
                type="button"
                onClick={resetFilters}
                className="flex h-10 items-center justify-center gap-2 rounded-lg px-3 text-sm font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800"
              >
                <RotateCcw size={15} />
                Reset
              </button>
            )}
          </div>
        </div>

        <p className="mt-3 text-xs text-slate-500">
          Showing {filteredAtms.length} of {counts.total} ATMs
        </p>
      </div>

      {/* ATM table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-[#f8f6ef] shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Registered Devices
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Device health and latest telemetry readings
            </p>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Monitor size={15} />
            Synthetic fleet
          </div>
        </div>

        {filteredAtms.length === 0 ? (
          <div className="flex min-h-64 flex-col items-center justify-center px-5 text-center">
            <Search size={28} className="text-slate-300" />
            <h3 className="mt-3 text-sm font-semibold text-slate-800">
              No ATMs found
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Try changing your search or filter criteria.
            </p>
            <button
              type="button"
              onClick={resetFilters}
              className="mt-4 text-sm font-semibold text-yellow-800 hover:text-yellow-950"
            >
              Clear filters
            </button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-212.5 text-left">
              <thead className="bg-slate-50">
                <tr>
                  {[
                    "ATM Device",
                    "Operational Status",
                    "Temperature",
                    "Cash Level",
                    "Connectivity",
                    "Hardware",
                    "Detected Faults",
                    "",
                  ].map((heading) => (
                    <th
                      key={heading}
                      className="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500"
                    >
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredAtms.map((atm) => (
                  <AtmTableRow key={atm.atmId} atm={atm} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <p className="text-center text-xs text-slate-400">
        All displayed device readings are synthetic simulation data.
      </p>
    </section>
  );
}

function SummaryCard({
  label,
  value,
  color,
}: {
  label: string;
  value: number;
  color: string;
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm">
      <p className="text-sm font-medium text-slate-500">{label}</p>
      <p className={`mt-2 text-3xl font-bold ${color}`}>{value}</p>
    </div>
  );
}

function AtmTableRow({ atm }: { atm: AtmStatus }) {
  return (
    <tr className="transition-colors hover:bg-slate-50">
      <td className="px-5 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100 text-slate-600">
            <Monitor size={17} />
          </div>
          <div>
            <p className="text-sm font-semibold text-slate-800">
              {atm.atmId}
            </p>
            <p className="mt-0.5 text-[11px] text-slate-400">
              {formatDateTime(atm.timestamp)}
            </p>
          </div>
        </div>
      </td>

      <td className="px-5 py-4">
        <AtmStatusBadge status={atm.status} />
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
        <div className="flex min-w-24 items-center gap-2">
          <Wallet size={15} className="shrink-0 text-slate-400" />
          <span
            className={`text-sm font-medium ${
              atm.cashLevelPct <= 12
                ? "text-red-600"
                : "text-slate-600"
            }`}
          >
            {atm.cashLevelPct}%
          </span>
        </div>
      </td>

      <td className="px-5 py-4">
        <ConnectivityIndicator connectivity={atm.connectivity} />
      </td>

      <td className="px-5 py-4">
        <span
          className={`text-xs font-medium ${
            atm.hardwareStatus === "HEALTHY"
              ? "text-emerald-700"
              : "text-red-700"
          }`}
        >
          {atm.hardwareStatus === "HEALTHY" ? "Healthy" : "Fault"}
        </span>
      </td>

      <td className="px-5 py-4">
        {atm.detectedFaults.length > 0 ? (
          <span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700">
            {atm.detectedFaults.length} detected
          </span>
        ) : (
          <span className="text-xs text-slate-400">None</span>
        )}
      </td>

      <td className="px-5 py-4 text-right">
        <Link
          href={`/atms/${atm.atmId}`}
          aria-label={`View details for ${atm.atmId}`}
          className="inline-flex items-center justify-center rounded-lg p-2 text-slate-400 transition hover:bg-yellow-100 hover:text-yellow-800"
        >
          <ChevronRight size={19} />
        </Link>
      </td>
    </tr>
  );
}

function ConnectivityIndicator({
  connectivity,
}: {
  connectivity: Connectivity;
}) {
  const connected = connectivity === "CONNECTED";

  return (
    <div className="flex items-center gap-2">
      <span
        className={`h-2 w-2 rounded-full ${
          connected ? "bg-emerald-500" : "bg-red-500"
        }`}
      />
      <span className="text-xs text-slate-600">
        {connected ? "Connected" : "Disconnected"}
      </span>
    </div>
  );
}
