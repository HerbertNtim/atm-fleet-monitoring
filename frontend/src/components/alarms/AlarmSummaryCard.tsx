
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  ShieldAlert,
} from "lucide-react";
import type { AlarmEvent } from "@/types";

interface AlarmSummaryCardsProps {
  events: AlarmEvent[];
}

export function AlarmSummaryCards({ events }: AlarmSummaryCardsProps) {
  const total = events.length;
  const active = events.filter(
    (event) => event.eventStatus === "ACTIVE",
  ).length;
  const resolved = events.filter(
    (event) => event.eventStatus === "RESOLVED",
  ).length;
  const critical = events.filter(
    (event) => event.severity === "CRITICAL",
  ).length;

  const cards = [
    {
      label: "Total Events",
      value: total,
      icon: Activity,
      description: "Recorded alarm events",
      color: "text-yellow-800 bg-yellow-100",
    },
    {
      label: "Active Events",
      value: active,
      icon: AlertTriangle,
      description: "Require attention",
      color: "text-amber-600 bg-amber-50",
    },
    {
      label: "Resolved Events",
      value: resolved,
      icon: CheckCircle2,
      description: "Successfully resolved",
      color: "text-emerald-600 bg-emerald-50",
    },
    {
      label: "Critical Events",
      value: critical,
      icon: ShieldAlert,
      description: "High-priority events",
      color: "text-red-600 bg-red-50",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((card) => {
        const Icon = card.icon;

        return (
          <div
            key={card.label}
            className="rounded-xl border border-slate-200 bg-[#f8f6ef] p-5 shadow-sm"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium text-slate-500">
                {card.label}
              </p>
              <div className={`rounded-lg p-2 ${card.color}`}>
                <Icon className="h-5 w-5" />
              </div>
            </div>

            <p className="mt-3 text-2xl font-semibold text-slate-900">
              {card.value}
            </p>

            <p className="mt-1 text-xs text-slate-500">
              {card.description}
            </p>
          </div>
        );
      })}
    </div>
  );
}
