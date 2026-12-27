"use client";

import Link from "next/link";
import type { ReactNode } from "react";

import { API_URL } from "@/lib/api";
import { useEndpoint, type EndpointState } from "@/lib/useEndpoint";

export function describe(state: EndpointState<unknown>): { label: string; detail: string } {
  switch (state.kind) {
    case "loading":
      return { label: "Checking", detail: "Waiting for the backend." };
    case "offline":
      return { label: "Backend offline", detail: `Nothing answered at ${API_URL}. Run make api.` };
    case "missing":
      return { label: "Not built", detail: "The backend is running but has no route for this yet." };
    case "signed-out":
      return { label: "Sign-in needed", detail: "Sign in with your college account to see this." };
    case "forbidden":
      return { label: "Not allowed", detail: "Your account cannot open this." };
    case "error":
      return {
        label: "Failing",
        detail: state.status ? `The route answered ${state.status}.` : "The reply was not readable.",
      };
    case "empty":
      return { label: "Working, no data", detail: "The route answered with an empty list." };
    case "ready":
      return { label: "Working", detail: "The route answered with data." };
  }
}

interface Props<T> {
  path: string;
  /** What will appear here once the route returns data. */
  expects: string;
  /** Omit while the response shape is not agreed. */
  children?: (data: T) => ReactNode;
  /** One line instead of a panel, for screens that have content of their own. */
  compact?: boolean;
}

export function EndpointPanel<T>({ path, expects, children, compact }: Props<T>) {
  const state = useEndpoint<T>(path);
  if (state.kind === "ready" && children) return <>{children(state.data)}</>;

  const { label, detail } = describe(state);
  if (state.kind === "loading" && !compact) {
    return (
      <div className="card skeleton" role="status">
        <span className="visually-hidden">Loading</span>
      </div>
    );
  }
  if (compact) {
    return (
      <p className="strip" role="status">
        <span className={`chip chip--${state.kind}`}>{label}</span>
        <span>
          {expects}: {detail}
        </span>
        {state.kind === "signed-out" && <Link href="/login">Sign in</Link>}
      </p>
    );
  }
  return (
    <section className="panel" role="status">
      <p className={`chip chip--${state.kind}`}>{label}</p>
      <h2>{expects}</h2>
      <p>{detail}</p>
      {state.kind === "ready" && <p>This screen waits for an agreed response shape.</p>}
      {state.kind === "signed-out" && (
        <Link className="btn" href="/login">
          Sign in
        </Link>
      )}
      <code>GET {path}</code>
    </section>
  );
}
