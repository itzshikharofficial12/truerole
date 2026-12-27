import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";

import { Fox } from "@/components/Fox";
import { LoginPanel } from "./LoginPanel";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  return (
    <main className="signin">
      <Link href="/" className="wordmark">
        TrueRole
      </Link>
      <Fox className="signin__fox" alt="" />
      <div>
        <h1>Sign in</h1>
        <Suspense fallback={<p role="status">Loading…</p>}>
          <LoginPanel />
        </Suspense>
      </div>
    </main>
  );
}
