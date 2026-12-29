import type { Metadata } from "next";
import { connection } from "next/server";
import { AtmFleetView } from "@/components/atms/ATMFleetView";
import { getFleetStatus } from "@/lib/api";

export const metadata: Metadata = {
  title: "ATM Fleet",
  description: "Monitor and manage the simulated ATM fleet.",
};

export const instant = false;

export default async function AtmFleetPage() {
  await connection();
  const atms = await getFleetStatus();

  return <AtmFleetView atms={atms} />;
}
