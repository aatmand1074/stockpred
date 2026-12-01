"use client";
import Link from "next/link";
import { useWatchlistStore } from "@/store";
import type { WatchlistItem } from "@stockpred/types";

export function WatchlistPanel() {
  const { items, remove } = useWatchlistStore();

  if (items.length === 0) {
    return (
      <div className="bg-surface border border-border rounded-lg p-5">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted mb-3">Watchlist</h2>
        <p className="text-sm text-muted">
          No stocks yet. Open a stock page and click <span className="text-accent">+ Watch</span> to add it.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-surface border border-border rounded-lg p-5">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted">Watchlist</h2>
        <span className="text-xs text-muted">{items.length} stock{items.length !== 1 ? "s" : ""}</span>
      </div>
      <ul className="space-y-1">
        {items.map((item) => (
          <WatchlistRow key={item.symbol} item={item} onRemove={() => remove(item.symbol)} />
        ))}
      </ul>
    </div>
  );
}

function WatchlistRow({ item, onRemove }: { item: WatchlistItem; onRemove: () => void }) {
  const isPositive = item.changePercent >= 0;
  return (
    <li className="flex items-center gap-2 group">
      <Link
        href={`/stocks/${item.symbol}`}
        className="flex-1 flex items-center justify-between py-2 px-2 rounded hover:bg-surface-2 transition-colors min-w-0"
      >
        <div className="min-w-0">
          <span className="font-mono font-bold text-sm text-accent">{item.symbol}</span>
          <p className="text-xs text-muted truncate">{item.name}</p>
        </div>
        <div className="text-right flex-shrink-0 ml-2">
          <p className="font-mono text-sm">
            {item.currency === "USD" ? "$" : "₹"}{item.price.toFixed(2)}
          </p>
          <p className={`text-xs font-mono ${isPositive ? "text-green" : "text-red"}`}>
            {isPositive ? "+" : ""}{item.changePercent.toFixed(2)}%
          </p>
        </div>
      </Link>
      <button
        onClick={onRemove}
        aria-label={`Remove ${item.symbol} from watchlist`}
        className="opacity-0 group-hover:opacity-100 text-muted hover:text-red transition-all p-1 rounded"
      >
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
          <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </button>
    </li>
  );
}
