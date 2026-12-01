"use client";
import { useWatchlistStore } from "@/store";
import type { Quote, Currency, Exchange } from "@stockpred/types";

interface Props {
  quote: Quote;
}

export function WatchButton({ quote }: Props) {
  const { has, add, remove } = useWatchlistStore();
  const watching = has(quote.symbol);

  function toggle() {
    if (watching) {
      remove(quote.symbol);
    } else {
      add({
        symbol: quote.symbol,
        name: quote.name,
        exchange: quote.exchange as Exchange,
        currency: quote.currency as Currency,
        addedAt: new Date().toISOString(),
        price: quote.price,
        changePercent: quote.changePercent,
        sparkline: [],
      });
    }
  }

  return (
    <button
      onClick={toggle}
      aria-pressed={watching}
      className={`flex items-center gap-1.5 px-3 py-1.5 text-xs rounded border transition-colors ${
        watching
          ? "bg-accent text-black border-accent"
          : "border-border text-muted hover:border-accent hover:text-accent"
      }`}
    >
      <svg
        width="12"
        height="12"
        viewBox="0 0 24 24"
        fill={watching ? "currentColor" : "none"}
        stroke="currentColor"
        strokeWidth="2"
      >
        <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
      </svg>
      {watching ? "Watching" : "+ Watch"}
    </button>
  );
}
