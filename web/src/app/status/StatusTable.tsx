"use client";

import Link from "next/link";

import { describe } from "@/components/EndpointPanel";
import { useEndpoint } from "@/lib/useEndpoint";

// Only GET routes are probed: calling a write route just to test it would change data.
const ROUTES = [
  { path: "/health", feature: "Backend is up", screen: null },
  { path: "/opportunities", feature: "Catalogue search", screen: "/explore" },
  { path: "/auth/me", feature: "Sign-in", screen: "/login" },
  { path: "/recs/feed", feature: "Recommended feed", screen: "/feed" },
  { path: "/me/profile", feature: "Student profile", screen: "/profile" },
  { path: "/me/saves", feature: "Saved listings", screen: null },
  { path: "/me/applications", feature: "Application tracker", screen: "/tracker" },
  { path: "/opportunities/review", feature: "Review queue", screen: "/admin/review" },
  { path: "/ops/sources", feature: "Source health", screen: "/admin/sources" },
  { path: "/ops/dashboards/collection", feature: "Dashboards", screen: "/admin/dashboards" },
];

function Row({ path, feature, screen }: (typeof ROUTES)[number]) {
  const state = useEndpoint<unknown>(path);
  const { label } = describe(state);
  return (
    <tr>
      <th scope="row">{screen ? <Link href={screen}>{feature}</Link> : feature}</th>
      <td className="wide">
        <code>GET {path}</code>
      </td>
      <td>
        <span className={`chip chip--${state.kind}`}>{label}</span>
      </td>
    </tr>
  );
}

export function StatusTable() {
  return (
    <div className="card table-wrap">
    <table className="table">
      <thead>
        <tr>
          <th scope="col">Feature</th>
          <th scope="col" className="wide">
            Route
          </th>
          <th scope="col">Backend says</th>
        </tr>
      </thead>
      <tbody>
        {ROUTES.map((route) => (
          <Row key={route.path} {...route} />
        ))}
      </tbody>
    </table>
    </div>
  );
}
