
import { AlarmEventsView } from "@/components/alarms/AlarmEventsView";
import { getAlarmEvents } from "@/lib/api";
import { connection } from "next/server";

export const metadata = {
  title: "Alarm Events | ATM Fleet Monitoring",
  description: "Monitor and inspect simulated ATM alarm events.",
};

export const instant = false;

export default async function AlarmsPage() {
  await connection();
  const events = await getAlarmEvents();

  return <AlarmEventsView events={events} />;
}

