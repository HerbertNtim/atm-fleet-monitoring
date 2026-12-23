import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

import { DashboardShell } from "@/components/DashboardShell";
import { ApolloProvider } from "@/components/providers/ApolloProvider";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: {
    default: "ATM Fleet Monitoring",
    template: "%s | ATM Fleet Monitoring",
  },
  description:
    "A simulated ATM fleet monitoring, telemetry and security dashboard.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased`}
      >
        <ApolloProvider>
          <DashboardShell>{children}</DashboardShell>
        </ApolloProvider>
      </body>
    </html>
  );
}
