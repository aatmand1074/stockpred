import Link from "next/link";
import { SearchBar } from "@/components/SearchBar";
import { WatchlistPanel } from "@/components/WatchlistPanel";

const FEATURED_SYMBOLS = [
  { symbol: "AAPL", name: "Apple Inc.", exchange: "NASDAQ" },
  { symbol: "TSLA", name: "Tesla Inc.", exchange: "NASDAQ" },
  { symbol: "MSFT", name: "Microsoft", exchange: "NASDAQ" },
  { symbol: "GOOGL", name: "Alphabet", exchange: "NASDAQ" },
  { symbol: "RELIANCE.NS", name: "Reliance Industries", exchange: "NSE" },
  { symbol: "INFY.NS", name: "Infosys", exchange: "NSE" },
];

export default function DashboardPage() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      {/* Hero search */}
      <div className="text-center mb-10">
        <h1 className="text-3xl font-bold mb-2">Stock Analysis Dashboard</h1>
        <p className="text-muted text-sm mb-6">
          Explore price data, technical indicators, and forecast estimates.
        </p>
        <SearchBar />
      </div>

      {/* Main grid: featured + watchlist */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Featured symbols */}
        <div className="lg:col-span-2">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-muted mb-3">
            Featured Symbols
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {FEATURED_SYMBOLS.map(({ symbol, name, exchange }) => (
              <Link
                key={symbol}
                href={`/stocks/${symbol}`}
                className="block p-4 bg-surface border border-border rounded-lg hover:border-accent transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <span className="font-mono font-bold text-accent">{symbol}</span>
                    <p className="text-sm text-muted mt-0.5">{name}</p>
                  </div>
                  <span className="text-xs text-muted bg-surface-2 px-2 py-1 rounded">
                    {exchange}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>

        {/* Watchlist */}
        <div className="lg:col-span-1">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-muted mb-3">
            My Watchlist
          </h2>
          <WatchlistPanel />
        </div>
      </div>

      <div
        className="mt-8 p-4 border border-warning/30 rounded-lg bg-warning/5 text-xs text-muted text-center"
        role="note"
      >
        ⚠ All data is simulated for educational purposes. Not investment advice. Markets involve risk.
      </div>
    </div>
  );
}
