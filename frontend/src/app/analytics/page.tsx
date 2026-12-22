import type { Metadata } from "next";
import { Activity } from "lucide-react";
import { PagePlaceholder } from "@/components/PagePlaceholder";

export const metadata: Metadata = {
  title: "Analytics",
};

export default function AnalyticsPage() {
  return (
    <PagePlaceholder
      title="Analytics"
      description="Explore historical ATM telemetry, operational trends and fleet performance."
      icon={Activity}
    />
  );
}
