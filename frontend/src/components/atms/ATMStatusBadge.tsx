import type { AtmOperationalStatus } from "@/types";
import { formatStatus, getStatusStyles } from "@/lib/utils";

interface AtmStatusBadgeProps {
  status: AtmOperationalStatus;
}

export function AtmStatusBadge({ status }: AtmStatusBadgeProps) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset ${getStatusStyles(status)}`}
    >
      <span
        className={`h-1.5 w-1.5 rounded-full ${
          status === "ONLINE"
            ? "bg-emerald-500"
            : status === "OFFLINE"
              ? "bg-red-500"
              : "bg-amber-500"
        }`}
      />
      {formatStatus(status)}
    </span>
  );
}
