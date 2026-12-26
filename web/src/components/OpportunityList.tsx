import Link from "next/link";

import type { Compensation, Opportunity } from "@/lib/types";

export function formatPay(pay: Compensation | null): string | null {
  const amounts = [pay?.min_amount, pay?.max_amount].filter((n): n is number => n != null);
  if (!pay || amounts.length === 0) return null;
  const range = [...new Set(amounts)].map((n) => n.toLocaleString("en-IN")).join(" to ");
  const unit = pay.period ? ` per ${pay.period}` : "";
  return `${pay.currency ?? ""} ${range}${unit}`.trim();
}

export const words = (value: string) => value.replace("_", " ");

export function PreviewNotice() {
  return (
    <p className="notice">
      Unchecked preview. These were collected from company job boards and have not been verified,
      de-duplicated or checked for eligibility.
    </p>
  );
}

export function OpportunityList({ items }: { items: Opportunity[] }) {
  return (
    <div className="stack">
      {items.some((item) => item.status !== "published") && <PreviewNotice />}
      <div className="card">
        <ul className="listing">
          {items.map((item) => (
            <li key={item.id ?? item.apply_url}>
              <span className="avatar" aria-hidden="true">
                {item.organization.slice(0, 1)}
              </span>
              <div>
                <h2>
                  {item.id ? (
                    <Link href={`/opportunities/${item.id}`}>{item.title}</Link>
                  ) : (
                    item.title
                  )}
                </h2>
                <p className="listing__meta">
                  <span>{item.organization}</span>
                  <span>{item.locations.join("; ") || "Location not stated"}</span>
                  {formatPay(item.compensation) && <span>{formatPay(item.compensation)}</span>}
                </p>
              </div>
              <div className="listing__tags">
                {item.type && (
                  <span className={`chip${item.type === "internship" ? " chip--accent" : ""}`}>
                    {words(item.type)}
                  </span>
                )}
                {item.work_mode && <span className="chip">{item.work_mode}</span>}
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
