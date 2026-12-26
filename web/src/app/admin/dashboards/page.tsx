// Owner: Dev 1. Operational dashboards (Week 4).
import type { Metadata } from "next";

import { AppShell } from "@/components/AppShell";
import { DashboardPanels } from "./DashboardPanels";

export const metadata: Metadata = { title: "Overview" };

export default function DashboardsPage() {
  return (
    <AppShell title="Overview" intro="How the last collection runs went.">
      <DashboardPanels />
    </AppShell>
  );
}
