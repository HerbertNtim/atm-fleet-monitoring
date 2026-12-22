import type { Metadata } from "next";
import { AtmFleetView } from "@/components/atms/ATMFleetView";

export const metadata: Metadata = {
  title: "ATM Fleet",
  description: "Monitor and manage the simulated ATM fleet.",
};

export default function AtmFleetPage() {
  return <AtmFleetView />;
}
