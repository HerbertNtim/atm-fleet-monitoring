import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { AtmDetailView } from "@/components/atms/ATMDetailPage";
import { mockAtmStatuses } from "@/lib/mock-data";

interface AtmDetailPageProps {
  params: Promise<{
    atmId: string;
  }>;
}

export async function generateStaticParams() {
  return mockAtmStatuses.map((atm) => ({
    atmId: atm.atmId,
  }));
}

export async function generateMetadata({
  params,
}: AtmDetailPageProps): Promise<Metadata> {
  const { atmId } = await params;

  return {
    title: `${atmId} Details`,
  };
}

export default async function AtmDetailPage({
  params,
}: AtmDetailPageProps) {
  const { atmId } = await params;

  const atm = mockAtmStatuses.find(
    (item) => item.atmId === atmId,
  );

  if (!atm) {
    notFound();
  }

  return <AtmDetailView atm={atm} />;
}
