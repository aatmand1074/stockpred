"use client";
import { useState, useRef, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useSearch } from "@/hooks/useSearch";
import type { SearchResult } from "@stockpred/types";

export function SearchBar() {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const router = useRouter();
  const containerRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const { data, isFetching } = useSearch(query);
  const results: SearchResult[] = data?.results ?? [];

  useEffect(() => {
    setOpen(query.length >= 2 && (results.length > 0 || isFetching));
  }, [query, results.length, isFetching]);

  useEffect(() => {
    function onClickOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  function select(symbol: string) {
    setQuery("");
    setOpen(false);
    router.push(`/stocks/${symbol}`);
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Escape") {
      setOpen(false);
      inputRef.current?.blur();
    }
  }

  return (
    <div ref={containerRef} className="relative w-full max-w-xl mx-auto">
      <div className="relative">
        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-muted pointer-events-none">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" />
          </svg>
        </span>
        <input
          ref={inputRef}
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={onKeyDown}
          onFocus={() => query.length >= 2 && setOpen(true)}
          placeholder="Search symbol or company name…"
          aria-label="Search stocks"
          aria-expanded={open}
          aria-haspopup="listbox"
          className="w-full pl-9 pr-4 py-2.5 bg-surface border border-border rounded-lg text-sm placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
        />
        {isFetching && (
          <span className="absolute right-3 top-1/2 -translate-y-1/2">
            <span className="w-3 h-3 border border-muted border-t-accent rounded-full animate-spin block" />
          </span>
        )}
      </div>

      {open && (
        <ul
          role="listbox"
          className="absolute z-50 mt-1 w-full bg-surface border border-border rounded-lg shadow-xl overflow-hidden"
        >
          {results.length === 0 && !isFetching && (
            <li className="px-4 py-3 text-sm text-muted">No results for &ldquo;{query}&rdquo;</li>
          )}
          {results.map((r) => (
            <li key={r.symbol} role="option" aria-selected={false}>
              <button
                onClick={() => select(r.symbol)}
                className="w-full flex items-center justify-between px-4 py-3 text-sm hover:bg-surface-2 transition-colors text-left"
              >
                <div className="flex items-center gap-3">
                  <span className="font-mono font-bold text-accent w-24 truncate">{r.symbol}</span>
                  <span className="text-muted truncate">{r.name}</span>
                </div>
                <div className="flex items-center gap-2 flex-shrink-0">
                  <span className={`text-xs font-mono ${r.changePercent >= 0 ? "text-green" : "text-red"}`}>
                    {r.changePercent >= 0 ? "+" : ""}{r.changePercent.toFixed(2)}%
                  </span>
                  <span className="text-xs text-muted bg-surface-2 px-1.5 py-0.5 rounded">{r.exchange}</span>
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
