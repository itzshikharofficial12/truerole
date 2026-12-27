"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { api, API_URL, ApiError } from "@/lib/api";
import type { Me } from "@/lib/types";
import { useEndpoint } from "@/lib/useEndpoint";

// Codes sent by backend/truerole/api/students/auth_routes.py.
const ERRORS = new Map([
  ["not_allowed", "That is not a college account. Choose your college Google account."],
  ["cancelled", "Sign-in was cancelled."],
  ["expired", "That sign-in took too long or was started in another browser. Try again."],
  ["unavailable", "College sign-in is not set up on this server yet."],
]);

function DevSignIn() {
  const router = useRouter();
  const [error, setError] = useState("");

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const email = new FormData(event.currentTarget).get("email");
    setError("");
    try {
      await api<Me>("/auth/dev", { method: "POST", body: JSON.stringify({ email }) });
      router.push("/feed");
    } catch (failure) {
      const off = failure instanceof ApiError && failure.status === 404;
      setError(
        off
          ? "Development sign-in is off. Set DEV_SIGN_IN=true in backend/.env and restart the API."
          : "Sign-in failed. Check that the API and its database are running.",
      );
    }
  }

  return (
    <form className="signin__dev" onSubmit={onSubmit}>
      <label htmlFor="dev-email">Development sign-in, any email</label>
      <div>
        <input id="dev-email" name="email" type="email" required placeholder="dev@example.com" />
        <button type="submit" className="btn">
          Sign in
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}

export function LoginPanel() {
  const code = useSearchParams().get("error");
  const me = useEndpoint<Me>("/auth/me");

  if (me.kind === "ready") {
    return (
      <>
        <p>You are signed in as {me.data.email}.</p>
        <Link href="/feed" className="btn btn--accent">
          Go to your feed
        </Link>
      </>
    );
  }
  return (
    <>
      {code && (
        <p className="signin__error" role="alert">
          {ERRORS.get(code) ?? "Sign-in failed. Try again."}
        </p>
      )}
      {me.kind === "offline" && <p role="status">TrueRole&apos;s server is not answering.</p>}
      <p>Use your college Google account.</p>
      {/* A full page load: the API redirects to Google. */}
      <a href={`${API_URL}/auth/login`} className="btn btn--accent">
        Continue with Google
      </a>
      {process.env.NODE_ENV === "development" && <DevSignIn />}
      <Link href="/explore">Look around without signing in</Link>
    </>
  );
}
