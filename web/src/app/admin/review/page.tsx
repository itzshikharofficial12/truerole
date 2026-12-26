// Owner: Dev 2. Admin review queue (Week 2).
import type { Metadata } from "next";

import { AppShell } from "@/components/AppShell";
import { ReviewPanel } from "./ReviewPanel";

export const metadata: Metadata = { title: "Review queue" };

export default function ReviewQueuePage() {
  return (
    <AppShell
      title="Review queue"
      intro="Doubtful listings wait here with their reason. Approve and reject are not built."
    >
      <div className="split">
        <ReviewPanel />
        <aside className="card stack">
          <h2>What will be held</h2>
          <p className="muted">
            Listings from untrusted sources, or that fail a check on apply link, deadline,
            eligibility, relevance or pay. Every decision is stored with its reason.
          </p>
        </aside>
      </div>
    </AppShell>
  );
}
