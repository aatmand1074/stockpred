import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import { Providers } from "./providers";
import { SearchBar } from "@/components/SearchBar";
import { BottomNav } from "@/components/BottomNav";
import { AccountLink } from "@/components/AccountLink";

export const metadata: Metadata = {
  title: "StockPred — Stock Analysis",
  description: "Educational stock analysis and forecast tool. For educational purposes only. Not investment advice.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-bg text-text">
        <a href="#main-content" className="skip-link">
          Skip to main content
        </a>
        <Providers>
          <header className="sticky top-0 z-50 border-b border-border bg-surface/95 backdrop-blur">
            <div className="max-w-7xl mx-auto px-4 h-14 flex items-center gap-4">
              <Link href="/" className="font-bold text-lg text-accent font-mono flex-shrink-0">
                StockPred
              </Link>
              <div className="flex-1 max-w-md hidden sm:block">
                <SearchBar />
              </div>
              <span className="text-xs text-muted hidden lg:block flex-shrink-0">
                Educational use only
              </span>
              <div className="ml-auto">
                <AccountLink />
              </div>
            </div>
          </header>
          <main id="main-content" className="flex-1 pb-14 sm:pb-0">
            {children}
          </main>
          <BottomNav />
          <footer className="border-t border-border bg-surface">
            <div
              className="max-w-7xl mx-auto px-4 py-4 text-center text-xs text-muted"
              data-testid="footer-disclaimer"
              role="contentinfo"
            >
              ⚠ For educational purposes only. Not investment advice. Markets involve risk.
            </div>
          </footer>
        </Providers>
      </body>
    </html>
  );
}
