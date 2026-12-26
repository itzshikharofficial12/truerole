"use client";

import Link from "next/link";
import { useState } from "react";

import { EndpointPanel } from "@/components/EndpointPanel";
import type { BoardResult } from "@/lib/types";

interface Collection {
  boards: BoardResult[];
  internships: number;
}

const format = (value: number) => value.toLocaleString("en-IN");

const LATER = [
  ["Listing quality", "Needs the pipeline"],
  ["Sign-ups", "Needs sign-in"],
  ["Recommendation performance", "Needs the feed"],
  ["Application outcomes", "Needs the tracker"],
];

function Overview({ boards, internships }: Collection) {
  const ranked = [...boards].sort((a, b) => (b.kept ?? 0) - (a.kept ?? 0));
  const [picked, setPicked] = useState<BoardResult | undefined>(ranked[0]);
  const failed = boards.filter((board) => !board.ok);
  const kept = boards.reduce((sum, board) => sum + (board.kept ?? 0), 0);
  const fetched = boards.reduce((sum, board) => sum + (board.count ?? 0), 0);
  const most = Math.max(1, ranked[0]?.kept ?? 0);

  return (
    <div className="stack">
      <section className="card hero-card">
        <div>
          <h2 className="muted">Listings kept</h2>
          <span className="big">{format(kept)}</span>
          <dl className="facts">
            <div>
              <dt>Fetched</dt>
              <dd>{format(fetched)}</dd>
            </div>
            <div>
              <dt>Internships</dt>
              <dd>{format(internships)}</dd>
            </div>
            <div>
              <dt>Boards succeeded</dt>
              <dd>
                {boards.length - failed.length} of {boards.length}
              </dd>
            </div>
          </dl>
        </div>
        <div className="chart">
          <p className="muted" role="status">
            {picked ? `${picked.company}: ${format(picked.kept ?? 0)} kept` : "No boards"}
          </p>
          <ol aria-label="Listings kept by company, largest first">
            {ranked.map((board) => (
              <li key={`${board.source}-${board.board}`}>
                <button
                  type="button"
                  style={{ height: `${((board.kept ?? 0) / most) * 100}%` }}
                  aria-label={`${board.company}: ${board.kept ?? 0} kept`}
                  aria-pressed={picked === board}
                  onClick={() => setPicked(board)}
                  onMouseEnter={() => setPicked(board)}
                  onFocus={() => setPicked(board)}
                />
              </li>
            ))}
          </ol>
          <p className="muted">One column per company. Exact numbers are under Sources.</p>
        </div>
      </section>

      <div className="split">
        <section className="card">
          <div className="card__head">
            <h2>Most listings</h2>
            <Link className="btn btn--quiet" href="/admin/sources">
              All {boards.length} boards
            </Link>
          </div>
          <table className="table">
            <thead>
              <tr>
                <th scope="col">Company</th>
                <th scope="col">Source</th>
                <th scope="col" className="num">
                  Kept
                </th>
              </tr>
            </thead>
            <tbody>
              {ranked.slice(0, 6).map((board) => (
                <tr key={`${board.source}-${board.board}`}>
                  <th scope="row">{board.company}</th>
                  <td>{board.source}</td>
                  <td className="num">{format(board.kept ?? 0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
        <div className="stack">
          <section className="card stack">
            <h2>Needs you</h2>
            {failed.length === 0 ? (
              <p className="muted">No board failed on its last run.</p>
            ) : (
              failed.map((board) => (
                <p key={board.board} className="notice">
                  {board.company}: {board.error}
                </p>
              ))
            )}
          </section>
          <section className="card">
            <h2>Not measured yet</h2>
            <dl className="facts">
              {LATER.map(([name, reason]) => (
                <div key={name}>
                  <dt>{name}</dt>
                  <dd>{reason}</dd>
                </div>
              ))}
            </dl>
          </section>
        </div>
      </div>
    </div>
  );
}

export function DashboardPanels() {
  return (
    <EndpointPanel<Collection> path="/ops/dashboards/collection" expects="Collection health">
      {(data) => <Overview {...data} />}
    </EndpointPanel>
  );
}
