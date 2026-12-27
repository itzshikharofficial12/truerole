"use client";

import { useEffect, useState } from "react";

import { api, ApiError } from "./api";

/** What the backend actually answered. Screens render each of these honestly. */
export type EndpointState<T> =
  | { kind: "loading" }
  | { kind: "offline" }
  | { kind: "missing" }
  | { kind: "signed-out" }
  | { kind: "forbidden" }
  | { kind: "error"; status: number | null }
  | { kind: "empty" }
  | { kind: "ready"; data: T };

function fromError<T>(error: unknown): EndpointState<T> {
  if (error instanceof ApiError) {
    if (error.status === 404 || error.status === 405) return { kind: "missing" };
    if (error.status === 401) return { kind: "signed-out" };
    if (error.status === 403) return { kind: "forbidden" };
    return { kind: "error", status: error.status };
  }
  // fetch() rejects with TypeError when nothing is listening or CORS blocks the call.
  if (error instanceof TypeError) return { kind: "offline" };
  return { kind: "error", status: null };
}

export function useEndpoint<T>(path: string): EndpointState<T> {
  const [result, setResult] = useState<{ path: string; state: EndpointState<T> } | null>(null);

  useEffect(() => {
    // No AbortController: extensions that wrap fetch report every abort as an unhandled
    // rejection. A stale answer is ignored instead.
    let stale = false;
    api<T>(path)
      .then((data): EndpointState<T> =>
        Array.isArray(data) && data.length === 0 ? { kind: "empty" } : { kind: "ready", data },
      )
      .catch((error: unknown) => fromError<T>(error))
      .then((state) => {
        if (!stale) setResult({ path, state });
      });
    return () => {
      stale = true;
    };
  }, [path]);

  // A result for an older path counts as still loading.
  return result?.path === path ? result.state : { kind: "loading" };
}
