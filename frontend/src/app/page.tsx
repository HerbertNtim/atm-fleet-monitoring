import { OverviewDashboard } from "@/components/dashboard/OverviewDashboard";
import {
  getAlarmEvents,
  getFleetStatus,
  getFleetSummary,
} from "@/lib/api";
import { connection } from "next/server";

export const instant = false;

export default async function OverviewPage() {
  await connection();

  const [summary, atms, alarms] = await Promise.all([
    getFleetSummary(),
    getFleetStatus(),
    getAlarmEvents(),
  ]);

  return (
    <OverviewDashboard
      summary={summary}
      atms={atms}
      alarms={alarms}
    />
  );
}
