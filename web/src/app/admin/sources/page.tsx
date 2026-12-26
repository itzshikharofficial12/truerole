// Owner: Dev 1. Source health and pause (Week 2).
import type { Metadata } from "next";

import { AppShell } from "@/components/AppShell";
import { SourcesPanel } from "./SourcesPanel";

export const metadata: Metadata = { title: "Sources" };

export default function SourcesPage() {
  return (
    <AppShell title="Sources" intro="Each job board and its last run. Pausing a board is not built.">
      <SourcesPanel />
    </AppShell>
  );
}
