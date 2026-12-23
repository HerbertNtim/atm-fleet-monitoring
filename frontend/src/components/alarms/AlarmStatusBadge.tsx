
import type { AlarmSeverity, EventStatus } from "@/types";

interface AlarmStatusBadgeProps {
  value: AlarmSeverity | EventStatus;
}

const styles: Record<AlarmSeverity | EventStatus, string> = {
  WARNING: "bg-amber-100 text-amber-800 ring-amber-600/20",
  CRITICAL: "bg-red-100 text-red-800 ring-red-600/20",
  ACTIVE: "bg-red-100 text-red-800 ring-red-600/20",
  RESOLVED: "bg-emerald-100 text-emerald-800 ring-emerald-600/20",
};

export function AlarmStatusBadge({ value }: AlarmStatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${styles[value]}`}
    >
      {value}
    </span>
  );
}
