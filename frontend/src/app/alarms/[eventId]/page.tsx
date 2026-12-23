import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { mockAlarmEvents } from "@/lib/mock-data";
import { AlarmDetailView } from "@/components/alarms/AlarmEventDetail";

interface AlarmDetailPageProps {
  params: Promise<{
    eventId: string;
  }>;
}

export function generateStaticParams() {
  return mockAlarmEvents.map((event) => ({
    eventId: event.eventId,
  }));
}

export async function generateMetadata({
  params,
}: AlarmDetailPageProps): Promise<Metadata> {
  const { eventId } = await params;
  const event = mockAlarmEvents.find(
    (item) => item.eventId === eventId,
  );

  return {
    title: event
      ? `${event.eventId} | Alarm Events`
      : "Alarm Not Found | ATM Fleet Monitoring",
  };
}

export default async function AlarmDetailPage({
  params,
}: AlarmDetailPageProps) {
  const { eventId } = await params;

  const event = mockAlarmEvents.find(
    (item) => item.eventId === eventId,
  );

  if (!event) {
    notFound();
  }

  return <AlarmDetailView event={event} />;
}
