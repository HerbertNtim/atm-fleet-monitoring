import type {
  AlarmSeverity,
  AtmOperationalStatus,
  FaultCode,
} from "@/types";

export function formatStatus(status: AtmOperationalStatus): string {
  const labels: Record<AtmOperationalStatus, string> = {
    ONLINE: "Online",
    OFFLINE: "Offline",
    DEGRADED: "Degraded",
  };

  return labels[status];
}

export function getStatusStyles(status: AtmOperationalStatus): string {
  const styles: Record<AtmOperationalStatus, string> = {
    ONLINE: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
    OFFLINE: "bg-red-50 text-red-700 ring-red-600/20",
    DEGRADED: "bg-amber-50 text-amber-700 ring-amber-600/20",
  };

  return styles[status];
}

export function getSeverityStyles(severity: AlarmSeverity): string {
  const styles: Record<AlarmSeverity, string> = {
    WARNING: "bg-amber-50 text-amber-700 ring-amber-600/20",
    CRITICAL: "bg-red-50 text-red-700 ring-red-600/20",
  };

  return styles[severity];
}

export function formatFaultCode(faultCode: FaultCode): string {
  const labels: Record<FaultCode, string> = {
    HIGH_TEMPERATURE: "High Temperature",
    LOW_CASH: "Low Cash",
    NETWORK_DISCONNECTED: "Network Disconnected",
    HARDWARE_FAULT: "Hardware Fault",
    SENSOR_READING_INVALID: "Invalid Sensor Reading",
  };

  return labels[faultCode];
}

export function formatDateTime(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Invalid date";
  }

  return new Intl.DateTimeFormat("en-GH", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
    timeZone: "UTC",
  }).format(date);
}
