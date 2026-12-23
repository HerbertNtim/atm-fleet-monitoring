
import { mockAlarmEvents } from "@/lib/mock-data";
import { AlarmEventsView } from "@/components/alarms/AlarmEventsView";

export const metadata = {
  title: "Alarm Events | ATM Fleet Monitoring",
  description: "Monitor and inspect simulated ATM alarm events.",
};

export default function AlarmsPage() {
  return <AlarmEventsView events={mockAlarmEvents} />;
}

