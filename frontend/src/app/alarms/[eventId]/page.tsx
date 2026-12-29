import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { AlarmDetailView } from "@/components/alarms/AlarmEventDetail";
import { getAlarmEvents } from "@/lib/api";

interface AlarmDetailPageProps {
  params: Promise<{
    eventId: string;
  }>;
}

export const instant = false;

export async function generateMetadata({
  params,
}: AlarmDetailPageProps): Promise<Metadata> {
  const { eventId } = await params;

  return {
    title: `${eventId} | Alarm Events`,
  };
}

export default async function AlarmDetailPage({
  params,
}: AlarmDetailPageProps) {
  await connection();
  const { eventId } = await params;
  const events = await getAlarmEvents();
  const event = events.find((item) => item.eventId === eventId);

  if (!event) {
    notFound();
  }

  return <AlarmDetailView event={event} />;
}
