
import Link from "next/link";
import { ArrowLeft, ArrowUpRight, CalendarClock, Database, ShieldAlert } from "lucide-react";
import type { AlarmEvent } from "@/types";
import { AlarmStatusBadge } from "./AlarmStatusBadge";

interface AlarmDetailViewProps {
  event: AlarmEvent;
}

function formatTimestamp(value: string) {
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "full",
    timeStyle: "medium",
    timeZone: "UTC",
  }).format(new Date(value));
}

function formatFaultCode(value: string) {
  return value
    .split("_")
    .map((word) => word.charAt(0) + word.slice(1).toLowerCase())
    .join(" ");
}

export function AlarmDetailView({ event }: AlarmDetailViewProps) {
  const details = [
    { label: "Event ID", value: event.eventId },
    { label: "ATM ID", value: event.atmId },
    { label: "Fault code", value: event.faultCode },
    { label: "Severity", value: event.severity },
    { label: "Event status", value: event.eventStatus },
    { label: "Data source", value: event.dataSource },
  ];

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <Link
        href="/alarms"
        className="inline-flex items-center gap-2 text-sm font-medium text-slate-300 hover:text-yellow-400"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to alarm events
      </Link>

      <div className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-6 shadow-sm">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <ShieldAlert className="h-5 w-5 text-slate-500" />
              <span className="text-sm font-medium text-slate-500">
                Alarm event
              </span>
            </div>

            <h1 className="mt-2 text-2xl font-semibold text-slate-900">
              {formatFaultCode(event.faultCode)}
            </h1>

            <p className="mt-1 text-sm text-slate-500">{event.eventId}</p>
          </div>

          <div className="flex flex-wrap gap-2">
            <AlarmStatusBadge value={event.severity} />
            <AlarmStatusBadge value={event.eventStatus} />
          </div>
        </div>

        <div className="mt-6 rounded-lg bg-[#eeece4] p-4">
          <p className="text-sm font-medium text-slate-500">
            Event description
          </p>
          <p className="mt-2 text-sm leading-6 text-slate-800">
            {event.message}
          </p>
        </div>

        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          {details.map((detail) => (
            <div key={detail.label}>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-400">
                {detail.label}
              </p>
              <p className="mt-1 wrap-break-word text-sm font-medium text-slate-900">
                {detail.value}
              </p>
            </div>
          ))}
        </div>

        <div className="mt-6 border-t pt-5">
          <div className="flex items-center gap-2 text-slate-500">
            <CalendarClock className="h-4 w-4" />
            <span className="text-xs font-medium uppercase tracking-wide">
              Recorded timestamp (UTC)
            </span>
          </div>
          <p className="mt-2 text-sm font-medium text-slate-900">
            {formatTimestamp(event.timestamp)}
          </p>
        </div>

        <div className="mt-6 border-t pt-5">
          <div className="flex items-center gap-2 text-slate-500">
            <Database className="h-4 w-4" />
            <span className="text-xs font-medium uppercase tracking-wide">
              Source information
            </span>
          </div>
          <p className="mt-2 text-sm text-slate-700">
            This event is part of the synthetic ATM fleet simulation dataset.
          </p>
        </div>

        <div className="mt-6">
          <Link
            href={`/atms/${event.atmId}`}
            className="inline-flex items-center gap-2 rounded-lg bg-yellow-400 px-4 py-2.5 text-sm font-semibold text-slate-950 hover:bg-yellow-300"
          >
            View ATM details
            <ArrowUpRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </div>
  );
}
