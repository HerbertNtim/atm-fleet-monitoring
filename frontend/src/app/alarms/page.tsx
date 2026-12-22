import type { Metadata } from "next";
import { Bell } from "lucide-react";
import { PagePlaceholder } from "@/components/PagePlaceholder";

export const metadata: Metadata = {
  title: "Alarm Events",
};

export default function AlarmEventsPage() {
  return (
    <PagePlaceholder
      title="Alarm Events"
      description="Review detected faults, investigate critical alerts and track resolved events."
      icon={Bell}
    />
  );
}
