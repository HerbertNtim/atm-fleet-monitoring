import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { connection } from "next/server";

import { AtmDetailView } from "@/components/atms/ATMDetailPage";
import { getAtmStatus } from "@/lib/api";

interface AtmDetailPageProps {
  params: Promise<{
    atmId: string;
  }>;
}

export const instant = false;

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
  await connection();
  const { atmId } = await params;
  let atm;

  try {
    atm = await getAtmStatus(atmId);
  } catch {
    notFound();
  }

  return <AtmDetailView atm={atm} />;
}
