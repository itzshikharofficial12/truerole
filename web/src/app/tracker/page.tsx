import type { Metadata } from "next";

import { AppShell } from "@/components/AppShell";
import { TrackerPanel } from "./TrackerPanel";

export const metadata: Metadata = { title: "Tracker" };

const BOARDS = [
  {
    name: "Jobs and internships",
    stages: ["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "No response"],
  },
  { name: "Hackathons", stages: ["Saved", "Registered", "Submitted", "Result"] },
];

export default function TrackerPage() {
  return (
    <AppShell title="Tracker" intro="Where every application stands. Only you can see it.">
      <TrackerPanel />
      {BOARDS.map(({ name, stages }) => (
        <section key={name} className="card">
          <div className="card__head">
            <h2>{name}</h2>
          </div>
          <ol className="board" tabIndex={0} aria-label={`${name} stages`}>
            {stages.map((stage) => (
              <li key={stage}>
                <h3>{stage}</h3>
                <p>Nothing here</p>
              </li>
            ))}
          </ol>
        </section>
      ))}
    </AppShell>
  );
}
