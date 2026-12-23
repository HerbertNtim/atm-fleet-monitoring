
"use client";

import { useMemo, useState } from "react";
import { RotateCcw, Search } from "lucide-react";
import type { AlarmEvent, AlarmSeverity, EventStatus } from "@/types";
import { AlarmSummaryCards } from "./AlarmSummaryCard";
import { AlarmEventsTable } from "./AlarmEventsTable";

interface AlarmEventsViewProps {
  events: AlarmEvent[];
}

export function AlarmEventsView({ events }: AlarmEventsViewProps) {
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState<AlarmSeverity | "ALL">("ALL");
  const [status, setStatus] = useState<EventStatus | "ALL">("ALL");

  const filteredEvents = useMemo(() => {
    const query = search.trim().toLowerCase();

    return events
      .filter((event) => {
        const matchesSearch =
          !query ||
          event.eventId.toLowerCase().includes(query) ||
          event.atmId.toLowerCase().includes(query) ||
          event.faultCode.toLowerCase().includes(query);

        const matchesSeverity =
          severity === "ALL" || event.severity === severity;

        const matchesStatus =
          status === "ALL" || event.eventStatus === status;

        return matchesSearch && matchesSeverity && matchesStatus;
      })
      .sort(
        (a, b) =>
          new Date(b.timestamp).getTime() -
          new Date(a.timestamp).getTime(),
      );
  }, [events, search, severity, status]);

  function resetFilters() {
    setSearch("");
    setSeverity("ALL");
    setStatus("ALL");
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-100">
          Alarm Events
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Monitor, search, and inspect security and operational events across
          the simulated ATM fleet.
        </p>
      </div>

      <AlarmSummaryCards events={events} />

      <section className="space-y-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-lg font-semibold text-slate-100">
              Alarm History
            </h2>
            <p className="text-sm text-slate-400">
              {filteredEvents.length} of {events.length} events displayed
            </p>
          </div>

          <button
            type="button"
            onClick={resetFilters}
            className="inline-flex items-center justify-center gap-2 rounded-lg border border-slate-600 px-3 py-2 text-sm font-medium text-slate-200 hover:bg-slate-800"
          >
            <RotateCcw className="h-4 w-4" />
            Reset filters
          </button>
        </div>

        <div className="grid gap-3 rounded-xl border border-slate-200 bg-[#f8f6ef] p-4 md:grid-cols-3">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search event, ATM or fault..."
              className="w-full rounded-lg border py-2.5 pl-9 pr-3 text-sm text-slate-700 outline-none placeholder:text-slate-400 focus:border-yellow-500 focus:ring-2 focus:ring-yellow-100"
            />
          </div>

          <select
            value={severity}
            onChange={(event) =>
              setSeverity(event.target.value as AlarmSeverity | "ALL")
            }
            aria-label="Filter by severity"
            className="rounded-lg border px-3 py-2.5 text-sm outline-none focus:border-yellow-500"
          >
            <option value="ALL">All severities</option>
            <option value="WARNING">Warning</option>
            <option value="CRITICAL">Critical</option>
          </select>

          <select
            value={status}
            onChange={(event) =>
              setStatus(event.target.value as EventStatus | "ALL")
            }
            aria-label="Filter by event status"
            className="rounded-lg border px-3 py-2.5 text-sm outline-none focus:border-yellow-500"
          >
            <option value="ALL">All statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="RESOLVED">Resolved</option>
          </select>
        </div>

        <AlarmEventsTable events={filteredEvents} />
      </section>

      <p className="text-xs text-slate-400">
        Data source: Synthetic simulation. Events are demonstration records,
        not live ATM alerts.
      </p>
    </div>
  );
}
