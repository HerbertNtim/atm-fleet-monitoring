import type {
  AlarmEvent,
  AtmStatus,
  FleetSummary,
} from "@/types";

const apiBaseUrl =
  process.env.ATM_API_BASE_URL ??
  process.env.NEXT_PUBLIC_API_BASE_URL;

function getApiUrl(path: string): string {
  if (!apiBaseUrl) {
    throw new Error(
      "Missing ATM_API_BASE_URL or NEXT_PUBLIC_API_BASE_URL.",
    );
  }

  return `${apiBaseUrl.replace(/\/$/, "")}${path}`;
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(getApiUrl(path), {
    cache: "no-store",
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(
      `Dashboard API request failed (${response.status}): ${body}`,
    );
  }

  return response.json() as Promise<T>;
}

export function getFleetStatus(): Promise<AtmStatus[]> {
  return getJson<AtmStatus[]>("/fleet/status");
}

export function getFleetSummary(): Promise<FleetSummary> {
  return getJson<FleetSummary>("/fleet/summary");
}

export function getAtmStatus(atmId: string): Promise<AtmStatus> {
  return getJson<AtmStatus>(`/atms/${encodeURIComponent(atmId)}`);
}

export function getAlarmEvents(): Promise<AlarmEvent[]> {
  return getJson<AlarmEvent[]>("/alarms");
}

export function getAtmAlarmEvents(
  atmId: string,
): Promise<AlarmEvent[]> {
  return getJson<AlarmEvent[]>(
    `/atms/${encodeURIComponent(atmId)}/alarms`,
  );
}
