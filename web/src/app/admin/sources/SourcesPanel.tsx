"use client";

import { useState } from "react";

import { EndpointPanel } from "@/components/EndpointPanel";
import { Pager } from "@/components/Pager";
import type { BoardResult } from "@/lib/types";

const PAGE_SIZE = 12;
const number = (value: number | null) => value?.toLocaleString("en-IN") ?? "Unknown";

function Boards({ rows }: { rows: BoardResult[] }) {
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const filters = ["all", ...new Set(rows.map((row) => row.source)), "failed"];
  const shown = rows.filter(
    (row) =>
      (filter === "all" || (filter === "failed" ? !row.ok : row.source === filter)) &&
      row.company.toLowerCase().includes(search.trim().toLowerCase()),
  );

  return (
    <section className="card">
      <div className="card__head">
        <div className="tabs" role="group" aria-label="Filter boards">
          {filters.map((name) => (
            <button
              key={name}
              type="button"
              aria-pressed={filter === name}
              onClick={() => {
                setFilter(name);
                setPage(1);
              }}
            >
              {name}
            </button>
          ))}
        </div>
        <input
          type="search"
          className="search"
          aria-label="Search companies"
          placeholder="Search companies"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value);
            setPage(1);
          }}
        />
      </div>
      <div className="table-wrap" tabIndex={0} role="region" aria-label="Job boards">
        <table className="table">
          <thead>
            <tr>
              <th scope="col">Company</th>
              <th scope="col" className="wide">
                Source
              </th>
              <th scope="col">Last run</th>
              <th scope="col" className="num">
                Fetched
              </th>
              <th scope="col" className="num">
                Kept
              </th>
              <th scope="col" className="wide">
                Checked at
              </th>
            </tr>
          </thead>
          <tbody>
            {shown.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE).map((row) => (
              <tr key={`${row.source}-${row.board}`}>
                <th scope="row">{row.company}</th>
                <td className="wide">{row.source}</td>
                <td>
                  <span className={`chip chip--${row.ok ? "ok" : "error"}`}>
                    {row.ok ? "Succeeded" : "Failed"}
                  </span>
                  {row.error && <p className="muted">{row.error}</p>}
                </td>
                <td className="num">{number(row.count)}</td>
                <td className="num">{number(row.kept)}</td>
                <td className="wide">{new Date(row.finished_at).toLocaleString("en-IN")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pager page={page} size={PAGE_SIZE} total={shown.length} onPick={setPage} />
      {shown.length === 0 && <p className="muted">No boards match.</p>}
    </section>
  );
}

export function SourcesPanel() {
  return (
    <EndpointPanel<BoardResult[]> path="/ops/sources" expects="No collection run saved yet">
      {(rows) => <Boards rows={rows} />}
    </EndpointPanel>
  );
}
