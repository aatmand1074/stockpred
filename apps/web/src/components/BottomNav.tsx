"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

export function BottomNav() {
  const pathname = usePathname();

  return (
    <nav
      className="fixed bottom-0 left-0 right-0 z-50 sm:hidden border-t border-border bg-surface/95 backdrop-blur"
      aria-label="Mobile navigation"
    >
      <div className="flex items-center justify-around h-14">
        <Link
          href="/"
          aria-label="Home"
          className={`flex flex-col items-center gap-0.5 px-5 py-2 text-xs transition-colors ${
            pathname === "/" ? "text-accent" : "text-muted hover:text-text"
          }`}
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" />
            <polyline points="9 22 9 12 15 12 15 22" />
          </svg>
          <span>Home</span>
        </Link>

        <Link
          href="/watchlist"
          aria-label="Watchlist"
          className={`flex flex-col items-center gap-0.5 px-5 py-2 text-xs transition-colors ${
            pathname === "/watchlist" ? "text-accent" : "text-muted hover:text-text"
          }`}
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
          </svg>
          <span>Watchlist</span>
        </Link>
      </div>
    </nav>
  );
}
