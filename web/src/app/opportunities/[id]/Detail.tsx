"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

import { Description } from "@/components/Description";
import { EndpointPanel } from "@/components/EndpointPanel";
import { formatPay, PreviewNotice, words } from "@/components/OpportunityList";
import { lastExplore } from "@/lib/lastExplore";
import type { Opportunity } from "@/lib/types";

const day = (value: string | null) => value?.slice(0, 10) ?? null;

/** null means the company did not say. */
function facts(item: Opportunity): [string, string | null][] {
  const common: [string, string | null][] = [
    ["Location", item.locations.join("; ") || null],
    ["Work mode", item.work_mode],
    ["Pay", formatPay(item.compensation)],
    ["Graduation years", item.grad_years?.join(", ") ?? null],
  ];
  if (!item.event) return [...common, ["Apply by", day(item.deadline)]];
  return [
    ...common,
    ["Register by", day(item.event.registration_deadline)],
    ["Starts", day(item.event.starts_at)],
    ["Ends", day(item.event.ends_at)],
  ];
}

function Facts({ item }: { item: Opportunity }) {
  const all = facts(item);
  const missing = all.filter(([, value]) => value === null).map(([term]) => term.toLowerCase());
  return (
    <>
      <dl className="stated">
        {all.map(
          ([term, value]) =>
            value !== null && (
              <div key={term}>
                <dt>{term}</dt>
                <dd>{value}</dd>
              </div>
            ),
        )}
      </dl>
      {missing.length > 0 && (
        <p className="muted">Not stated by the company: {missing.join(", ")}.</p>
      )}
    </>
  );
}

/** Returns to the list exactly as it was left: same filters, same page. */
function BackToExplore() {
  const router = useRouter();
  return (
    <Link
      className="muted"
      href="/explore"
      onClick={(event) => {
        const last = lastExplore();
        if (!last || event.metaKey || event.ctrlKey || event.shiftKey) return;
        event.preventDefault();
        router.push(last);
      }}
    >
      Back to Explore
    </Link>
  );
}

export function Detail({ id }: { id: string }) {
  const [answer, setAnswer] = useState<"asking" | "yes" | "no" | null>(null);

  return (
    <>
    <BackToExplore />
    <EndpointPanel<Opportunity>
      path={`/opportunities/${encodeURIComponent(id)}`}
      expects="Listing details (or no listing has this id)"
    >
      {(item) => (
        <div className="stack">
          <header className="page__head">
            <h1>{item.title}</h1>
            <p>
              {item.organization}
              {item.type && <span className="chip chip--accent">{words(item.type)}</span>}
            </p>
          </header>
          {item.status !== "published" && <PreviewNotice />}
          <article className="detail">
            <div className="card">
              {item.description ? (
                <Description text={item.description} />
              ) : (
                <p>The company gave no description.</p>
              )}
            </div>
            <aside className="card">
              {/^https?:\/\//.test(item.apply_url) && (
                <a
                  className="btn"
                  href={item.apply_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  onClick={() => setAnswer("asking")}
                >
                  Apply on the official site
                </a>
              )}
              {answer === "asking" && (
                <div className="ask" role="status">
                  <p>Did you apply?</p>
                  <button type="button" className="btn btn--quiet" onClick={() => setAnswer("yes")}>
                    Yes, I applied
                  </button>
                  <button type="button" className="btn btn--quiet" onClick={() => setAnswer("no")}>
                    Not yet
                  </button>
                </div>
              )}
              {answer === "yes" && (
                <p role="status">Not saved. The applications route is not built.</p>
              )}
              {answer === "no" && (
                <p role="status">Nothing marked. Opening a link is not applying.</p>
              )}
              <Facts item={item} />
            </aside>
          </article>
        </div>
      )}
    </EndpointPanel>
    </>
  );
}
