"use client";

import Form from "next/form";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect } from "react";

import { EndpointPanel } from "@/components/EndpointPanel";
import { OpportunityList } from "@/components/OpportunityList";
import { Pager } from "@/components/Pager";
import { rememberExplore } from "@/lib/lastExplore";
import type { OpportunityPage } from "@/lib/types";

// Query parameter names are proposals until the catalogue API is agreed.
const PAGE_SIZE = 20;
const TEXT_FILTERS = [
  { name: "company", label: "Company" },
  { name: "location", label: "Location" },
];
const SELECT_FILTERS = [
  { name: "work_mode", label: "Work mode", options: ["remote", "hybrid", "onsite"] },
  { name: "source", label: "Source", options: ["greenhouse", "lever", "ashby"] },
];
const TYPES = [
  ["", "All"],
  ["internship", "Internships"],
  ["full_time", "Full-time"],
  ["hackathon", "Hackathons"],
];

export function Explore() {
  const params = useSearchParams();
  const here = params.size ? `/explore?${params}` : "/explore";
  useEffect(() => rememberExplore(here), [here]);

  const page = Math.max(1, Math.floor(Number(params.get("page"))) || 1);
  const used = new URLSearchParams([...params].filter(([key, value]) => value && key !== "page"));
  const query = used.toString();
  const type = params.get("type") ?? "";
  const extra = [...TEXT_FILTERS, ...SELECT_FILTERS].filter(({ name }) => used.has(name)).length;

  // Any change of filter starts again from page 1, so only the pager sets a page.
  const link = (key: string, value: string) => {
    const next = new URLSearchParams(used);
    if (value) next.set(key, value);
    else next.delete(key);
    return next.size ? `/explore?${next}` : "/explore";
  };

  const request = new URLSearchParams(used);
  request.set("offset", String((page - 1) * PAGE_SIZE));
  request.set("limit", String(PAGE_SIZE));

  return (
    <>
      <nav className="tabs" aria-label="Listing type">
        {TYPES.map(([value, label]) => (
          <Link key={label} href={link("type", value)} aria-current={type === value}>
            {label}
          </Link>
        ))}
      </nav>
      <Form action="/explore" className="card finder" key={query}>
        <input type="hidden" name="type" value={type} />
        <div className="finder__main">
          <input
            type="search"
            name="role"
            aria-label="Search by role"
            placeholder="Search by role, for example data analyst"
            defaultValue={params.get("role") ?? ""}
          />
          <button type="submit" className="btn">
            Search
          </button>
        </div>
        <details open={extra > 0}>
          <summary>More filters{extra > 0 && ` (${extra} on)`}</summary>
          <div className="filters">
            {TEXT_FILTERS.map(({ name, label }) => (
              <label key={name}>
                {label}
                <input name={name} defaultValue={params.get(name) ?? ""} />
              </label>
            ))}
            {SELECT_FILTERS.map(({ name, label, options }) => (
              <label key={name}>
                {label}
                <select name={name} defaultValue={params.get(name) ?? ""}>
                  <option value="">Any</option>
                  {options.map((option) => (
                    <option key={option} value={option}>
                      {option}
                    </option>
                  ))}
                </select>
              </label>
            ))}
          </div>
        </details>
      </Form>
      <EndpointPanel<OpportunityPage>
        path={`/opportunities?${request}`}
        expects="Listings"
      >
        {({ items, total }) =>
          items.length > 0 ? (
            <>
              <OpportunityList items={items} />
              <Pager
                page={page}
                size={PAGE_SIZE}
                total={total}
                hrefFor={(n) => link("page", n > 1 ? String(n) : "")}
              />
            </>
          ) : (
            <section className="panel" role="status">
              <h2>{total > 0 ? "That page does not exist" : "No listings match"}</h2>
              <p>
                {total > 0
                  ? "There are fewer pages than that."
                  : "Try a shorter role name or fewer filters."}
              </p>
              <Link className="btn btn--quiet" href={total > 0 ? link("page", "") : "/explore"}>
                {total > 0 ? "Go to the first page" : "Clear all filters"}
              </Link>
            </section>
          )
        }
      </EndpointPanel>
    </>
  );
}
