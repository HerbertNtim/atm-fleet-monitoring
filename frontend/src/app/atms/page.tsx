import type { Metadata } from "next";
import { Monitor } from "lucide-react";
import { PagePlaceholder } from "@/components/PagePlaceholder";

export const metadata: Metadata = {
  title: "ATM Fleet",
};

export default function AtmFleetPage() {
  return (
    <PagePlaceholder
      title="ATM Fleet"
      description="Monitor all simulated ATMs, inspect their operational status and review device telemetry."
      icon={Monitor}
    />
  );
}
