"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Suspense, useState, type ReactNode } from "react";

import { Account } from "./Account";
import { Icon, type IconName } from "./Icon";

const GROUPS: { name: string; links: { href: string; label: string; icon: IconName }[] }[] = [
  {
    name: "Student",
    links: [
      { href: "/feed", label: "Feed", icon: "feed" },
      { href: "/explore", label: "Explore", icon: "explore" },
      { href: "/tracker", label: "Tracker", icon: "tracker" },
      { href: "/profile", label: "Profile", icon: "profile" },
    ],
  },
  {
    name: "Admin",
    links: [
      { href: "/admin/dashboards", label: "Overview", icon: "overview" },
      { href: "/admin/sources", label: "Sources", icon: "sources" },
      { href: "/admin/review", label: "Review queue", icon: "review" },
      { href: "/status", label: "Build status", icon: "status" },
    ],
  },
];

function Links({ pathname }: { pathname: string | null }) {
  return GROUPS.map(({ name, links }) => (
    <div key={name} className="side__group">
      <p>{name}</p>
      {links.map(({ href, label, icon }) => (
        <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>
          <Icon name={icon} />
          {label}
        </Link>
      ))}
    </div>
  ));
}

function CurrentLinks() {
  const pathname = usePathname();
  // A job page is part of Explore.
  return <Links pathname={pathname.startsWith("/opportunities/") ? "/explore" : pathname} />;
}

export function AppShell({
  title,
  intro,
  children,
}: {
  /** Leave out when the page draws its own heading. */
  title?: string;
  intro?: string;
  children: ReactNode;
}) {
  const [open, setOpen] = useState(false);

  return (
    <div className="shell">
      <header className="side">
        <div className="side__top">
          <Link href="/" className="brand">
            <Image src="/logo.jpg" alt="" width={36} height={36} />
            TrueRole
          </Link>
          <button
            type="button"
            className="side__toggle"
            aria-expanded={open}
            aria-controls="side-nav"
            onClick={() => setOpen(!open)}
          >
            <Icon name="menu" />
            <span className="visually-hidden">Menu</span>
          </button>
        </div>
        <nav id="side-nav" aria-label="Main" data-open={open} onClick={() => setOpen(false)}>
          <Suspense fallback={<Links pathname={null} />}>
            <CurrentLinks />
          </Suspense>
          <Account />
        </nav>
      </header>
      <main className="page">
        {title && (
          <div className="page__head">
            <h1>{title}</h1>
            <p>{intro}</p>
          </div>
        )}
        {children}
      </main>
    </div>
  );
}
