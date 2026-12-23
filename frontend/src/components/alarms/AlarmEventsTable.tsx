
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import type { AlarmEvent } from "@/types";
import { AlarmStatusBadge } from "./AlarmStatusBadge";

interface AlarmEventsTableProps {
  events: AlarmEvent[];
}

function formatTimestamp(value: string) {
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "UTC",
  }).format(new Date(value));
}

function formatFaultCode(value: string) {
  return value
    .split("_")
    .map((word) => word.charAt(0) + word.slice(1).toLowerCase())
    .join(" ");
}

export function AlarmEventsTable({ events }: AlarmEventsTableProps) {
  if (events.length === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-[#f8f6ef] px-6 py-16 text-center">
        <p className="font-medium text-slate-900">No alarm events found</p>
        <p className="mt-1 text-sm text-slate-500">
          Try changing your search or filters.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-[#f8f6ef] shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b bg-[#eeece4] text-xs uppercase text-slate-600">
            <tr>
              <th className="px-5 py-4 font-medium">Event</th>
              <th className="px-5 py-4 font-medium">ATM</th>
              <th className="px-5 py-4 font-medium">Fault</th>
              <th className="px-5 py-4 font-medium">Severity</th>
              <th className="px-5 py-4 font-medium">Status</th>
              <th className="px-5 py-4 font-medium">Timestamp (UTC)</th>
              <th className="px-5 py-4 font-medium">Details</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-100">
            {events.map((event) => (
              <tr key={event.eventId} className="hover:bg-slate-50">
                <td className="whitespace-nowrap px-5 py-4 font-medium text-slate-900">
                  {event.eventId}
                </td>

                <td className="whitespace-nowrap px-5 py-4">
                  <Link
                    href={`/atms/${event.atmId}`}
                    className="font-medium text-yellow-800 hover:underline"
                  >
                    {event.atmId}
                  </Link>
                </td>

                <td className="px-5 py-4 text-slate-700">
                  {formatFaultCode(event.faultCode)}
                </td>

                <td className="px-5 py-4">
                  <AlarmStatusBadge value={event.severity} />
                </td>

                <td className="px-5 py-4">
                  <AlarmStatusBadge value={event.eventStatus} />
                </td>

                <td className="whitespace-nowrap px-5 py-4 text-slate-500">
                  {formatTimestamp(event.timestamp)}
                </td>

                <td className="px-5 py-4">
                  <Link
                    href={`/alarms/${event.eventId}`}
                    aria-label={`View ${event.eventId}`}
                    className="inline-flex items-center gap-1 font-medium text-yellow-800 hover:underline"
                  >
                    View <ArrowUpRight className="h-4 w-4" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
