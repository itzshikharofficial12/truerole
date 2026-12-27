"use client";

import Link from "next/link";
import { useState } from "react";

import { api } from "@/lib/api";
import type { Me } from "@/lib/types";
import { useEndpoint } from "@/lib/useEndpoint";

/** Who is signed in, with a way in or out. Shows nothing until the server has answered. */
export function Account() {
  const me = useEndpoint<Me>("/auth/me");
  const [failed, setFailed] = useState(false);

  async function signOut() {
    setFailed(false);
    try {
      await api("/auth/logout", { method: "POST" });
      // A full page load: Next keeps visited pages in memory, and the next person must not see them.
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign("/login");
    } catch {
      setFailed(true);
    }
  }

  if (me.kind === "signed-out") {
    return (
      <div className="account">
        <Link href="/login" className="btn btn--quiet">
          Sign in
        </Link>
      </div>
    );
  }
  if (me.kind !== "ready") return null;
  return (
    <div className="account">
      <p title={me.data.email}>{me.data.email}</p>
      <button type="button" className="btn btn--quiet" onClick={signOut}>
        Sign out
      </button>
      {failed && <p role="alert">You are still signed in. Try again.</p>}
    </div>
  );
}
