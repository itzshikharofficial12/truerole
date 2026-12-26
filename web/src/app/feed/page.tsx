import type { Metadata } from "next";
import Link from "next/link";

import { AppShell } from "@/components/AppShell";
import { FeedPanel } from "./FeedPanel";

export const metadata: Metadata = { title: "Feed" };

export default function FeedPage() {
  return (
    <AppShell title="Your feed" intro="Listings you are eligible for, ranked, each with its reason.">
      <div className="split">
        <FeedPanel />
        <aside className="card stack">
          <h2>Until your feed is ready</h2>
          <p className="muted">Ranking needs your profile and checked listings.</p>
          <Link className="btn" href="/explore?type=internship">
            Browse internships
          </Link>
          <Link className="btn btn--quiet" href="/profile">
            See the profile form
          </Link>
        </aside>
      </div>
    </AppShell>
  );
}
