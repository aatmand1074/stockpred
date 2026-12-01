# 07 — Frontend Design

## Folder Structure (`apps/web/src/`)

```
src/
├── app/
│   ├── layout.tsx                 # Root layout: Header + Footer (Disclaimer)
│   ├── page.tsx                   # Dashboard (search + watchlist)
│   ├── stocks/
│   │   └── [symbol]/
│   │       ├── page.tsx           # Stock detail page
│   │       └── loading.tsx        # Skeleton
│   ├── not-found.tsx
│   └── error.tsx
├── components/
│   ├── charts/
│   │   ├── PriceChart.tsx         # Candlestick / line chart (Lightweight Charts)
│   │   ├── ForecastChart.tsx      # History + prediction + bands
│   │   ├── IndicatorChart.tsx     # RSI, MACD, Volume sub-panels
│   │   └── Sparkline.tsx          # Tiny 7-day sparkline (SVG, no library)
│   ├── stock/
│   │   ├── StockHeader.tsx        # Quote stats bar
│   │   ├── SentimentPanel.tsx     # Score + trend + headlines
│   │   └── ExplanationPanel.tsx   # Factor breakdown
│   ├── watchlist/
│   │   ├── WatchlistPanel.tsx     # Full watchlist panel
│   │   └── WatchlistRow.tsx       # Single row: symbol, price, sparkline
│   ├── search/
│   │   ├── SearchBar.tsx          # Input + autocomplete dropdown
│   │   └── SearchResult.tsx       # Single result row
│   └── ui/
│       ├── Disclaimer.tsx         # Reusable disclaimer text block
│       ├── Badge.tsx              # Exchange, market status badges
│       ├── PriceChange.tsx        # ▲/▼ + color + aria-label
│       ├── Skeleton.tsx           # Loading skeleton block
│       └── ErrorState.tsx         # Error boundary fallback
├── hooks/
│   ├── useSearch.ts               # TanStack Query: search
│   ├── useQuote.ts                # TanStack Query: quote
│   ├── useCandles.ts              # TanStack Query: candles
│   ├── useIndicators.ts           # TanStack Query: indicators
│   ├── useForecast.ts             # TanStack Query: forecast
│   ├── useSentiment.ts            # TanStack Query: sentiment
│   └── useWatchlist.ts            # Zustand store + localStorage sync
├── store/
│   └── watchlistStore.ts          # Zustand store definition
├── lib/
│   ├── apiClient.ts               # Typed fetch wrapper
│   ├── formatters.ts              # Currency, number, date formatters
│   └── chartAdapters.ts           # Convert API types → Lightweight Charts data
└── types/
    └── index.ts                   # Re-exports from packages/types
```

---

## Route Map

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | `app/page.tsx` | Dashboard: search bar, watchlist, recently viewed |
| `/stocks/[symbol]` | `app/stocks/[symbol]/page.tsx` | Full stock detail view |
| `/stocks/[symbol]/loading.tsx` | — | Skeleton shown during data fetch |
| `*` | `app/not-found.tsx` | 404 page |

---

## Component Tree

```
<RootLayout>
  <Header>
    <SkipToContentLink />
    <Logo />
    <SearchBar />              ← autocomplete, debounced
    <WatchlistToggleButton />  ← mobile drawer trigger
  </Header>
  <main>
    {/* Dashboard (/) */}
    <DashboardPage>
      <HeroSearch />           ← large search with market summary
      <WatchlistPanel />
      <RecentlyViewed />
    </DashboardPage>

    {/* Stock detail (/stocks/[symbol]) */}
    <StockDetailPage>
      <StockHeader>
        <SymbolBadge />
        <PriceChange />
        <StatGrid />           ← mkt cap, vol, 52W range
        <WatchlistButton />
      </StockHeader>
      <ChartSection>
        <RangeTabs />          ← 1D 1W 1M 6M 1Y 5Y
        <ChartTypeTabs />      ← Candlestick / Line
        <IndicatorToggle />    ← SMA, EMA, RSI, MACD checkboxes
        <PriceChart />         ← Lightweight Charts canvas
        <IndicatorChart />     ← sub-panels: RSI, MACD, Volume
      </ChartSection>
      <ForecastSection>
        <HorizonSelector />    ← 1d 7d 30d 90d
        <Disclaimer variant="inline" />
        <ForecastChart />
      </ForecastSection>
      <BottomGrid>
        <SentimentPanel />
        <ExplanationPanel />
      </BottomGrid>
    </StockDetailPage>
  </main>
  <Footer>
    <Disclaimer variant="footer" />
  </Footer>
</RootLayout>
```

---

## State Design

### Server state (TanStack Query)

```typescript
// apps/web/src/hooks/useQuote.ts
export function useQuote(symbol: string) {
  return useQuery({
    queryKey: ["quote", symbol],
    queryFn: () => apiClient.get<Quote>(`/quotes/${symbol}`),
    staleTime: 60_000,          // 60 s
    retry: 2,
  });
}

// apps/web/src/hooks/useForecast.ts
export function useForecast(symbol: string, horizon: ForecastHorizon) {
  return useQuery({
    queryKey: ["forecast", symbol, horizon],
    queryFn: () => apiClient.get<Forecast>(`/forecast/${symbol}?horizon=${horizon}`),
    staleTime: 300_000,         // 5 min (forecast rarely changes)
    enabled: !!symbol,
  });
}
```

### Client state (Zustand)

```typescript
// apps/web/src/store/watchlistStore.ts
interface WatchlistStore {
  items: WatchlistItem[];
  add:    (item: WatchlistItem) => void;
  remove: (symbol: string) => void;
  reorder:(symbols: string[]) => void;
}

export const useWatchlistStore = create<WatchlistStore>()(
  persist(
    (set) => ({
      items: [],
      add:    (item) => set((s) => ({ items: [...s.items.filter(i => i.symbol !== item.symbol), item] })),
      remove: (sym)  => set((s) => ({ items: s.items.filter(i => i.symbol !== sym) })),
      reorder:(syms) => set((s) => ({ items: syms.map(sym => s.items.find(i => i.symbol === sym)!).filter(Boolean) })),
    }),
    { name: "stockpred-watchlist", storage: createJSONStorage(() => localStorage) }
  )
);
```

---

## Chart Layer Architecture

TradingView Lightweight Charts uses an imperative API. Each chart component follows this pattern:

```typescript
// PriceChart.tsx (simplified)
"use client";
import { useEffect, useRef } from "react";
import { createChart, IChartApi } from "lightweight-charts";
import { toCandlestickData } from "@/lib/chartAdapters";

export function PriceChart({ candles }: { candles: Candle[] }) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi>();

  useEffect(() => {
    if (!containerRef.current) return;
    const chart = createChart(containerRef.current, {
      layout: { background: { color: "#0a0e1a" }, textColor: "#e8ecf0" },
      grid:   { vertLines: { color: "#1e2d4a" }, horzLines: { color: "#1e2d4a" } },
    });
    chartRef.current = chart;
    const series = chart.addCandlestickSeries({ ... });
    series.setData(toCandlestickData(candles));
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, []);

  // Update data when candles change
  useEffect(() => {
    // ... setData on existing series
  }, [candles]);

  return <div ref={containerRef} style={{ width: "100%", height: 400 }}
              role="img" aria-label={`Price chart`} />;
}
```

**Forecast confidence bands** use two `AreaSeries` (one for 95%, one for 80%) rendered on a separate chart pane, plus a `LineSeries` for the predicted line.

---

## Loading / Empty / Error States

| State | Component | Behavior |
|-------|-----------|----------|
| Loading | `Skeleton` blocks | Show grey pulsing blocks matching final layout shape |
| Empty search | `SearchBar` | "No results for X" message in dropdown |
| Symbol not found | `ErrorState` | "We couldn't find symbol X. Try AAPL or RELIANCE.NS." |
| API error | `ErrorState` | "Something went wrong. Try again." + retry button |
| Empty watchlist | `WatchlistPanel` | "Add stocks with ★ to track them here." |

---

## Design Tokens

```css
/* apps/web/src/app/globals.css */
:root {
  --color-bg:        #0a0e1a;
  --color-surface:   #131929;
  --color-surface-2: #1a2438;
  --color-border:    #1e2d4a;
  --color-text:      #e8ecf0;
  --color-muted:     #6b7a99;
  --color-green:     #00d084;
  --color-red:       #ff4757;
  --color-accent:    #3d7eff;
  --color-warning:   #ffa502;
  --color-forecast:  #a855f7;
  --color-band:      rgba(168, 85, 247, 0.12);
  --color-today-line:#ffa502;

  --font-mono: "JetBrains Mono", "Fira Code", monospace;
  --font-sans: "Inter", system-ui, sans-serif;

  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;

  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
}
```

---

## Responsive Breakpoints (Tailwind)

| Breakpoint | Width | Layout change |
|------------|-------|---------------|
| `sm` | 640 px | Single column; bottom nav |
| `md` | 768 px | Two-column stock detail |
| `lg` | 1024 px | Full sidebar for watchlist |
| `xl` | 1280 px | Wider chart area |

---

## ASCII Layout Sketches

### Desktop (`>= 1024 px`)

```
┌─────────────────────────────────────────────────────────────────┐
│ ■ StockPred   [Search ticker or company…        ]  [★ Watchlist]│
├─────────────────────────────────────────────────────────────────┤
│ AAPL · Apple Inc.  ▲ $193.42  +1.23 (+0.64%)  NASDAQ · Delayed  │
│ Mkt Cap 2.98T  |  Vol 52.3M  |  52W 164.08 – 199.62  |  [★ Add] │
├──────────────────────────────────┬──────────────────────────────┤
│ [1D][1W][1M][6M][1Y][5Y] [C][L]  │  Forecast: [7 days ▼]        │
│                                  │  ⚠ Est. only. Not advice.    │
│                                  │                              │
│  ████ PRICE CHART ██████████     │  ████ FORECAST CHART ██████  │
│                                  │  ·····predicted·····         │
│  [SMA20][SMA50][RSI][MACD] ☑     │  ░░░░░95% band░░░░░          │
│                                  │  ▓▓▓▓▓80% band▓▓▓▓▓          │
├──────────────────────────────────┤  │Today                      │
│  RSI sub-panel ─────────────     ├──────────────────────────────┤
│                                  │  Sentiment: ● Positive 0.62  │
│  MACD histogram │signal│line      │  ↗ Trend (last 30 days)      │
│                                  │  "Apple Q4 beats estimates"  │
│  Volume bars + MA                │  · Reuters · 2h ago · pos.   │
├──────────────────────────────────┴──────────────────────────────┤
│  Why this forecast?                                             │
│  Trend ↑ (0.35)  ·  Momentum neutral (0.20)  ·  Sentiment ↑ (0.10)│
├─────────────────────────────────────────────────────────────────┤
│  ⚠ For educational purposes only. Not investment advice.        │
│     Markets involve risk.                                       │
└─────────────────────────────────────────────────────────────────┘
```

### Mobile (`< 640 px`)

```
┌───────────────────────┐
│ ■ StockPred   [🔍] [★]│
├───────────────────────┤
│ AAPL ▲ $193.42 +0.64% │
│ NASDAQ · Delayed      │
├───────────────────────┤
│ [1D][1W][1M][6M][1Y]  │
│ ████ PRICE CHART ████ │
├───────────────────────┤
│ Indicators: [toggle ▼]│
│ ████ RSI ████████████ │
├───────────────────────┤
│ Forecast [7d ▼]       │
│ ⚠ Est. only           │
│ ████ FORECAST ███████ │
├───────────────────────┤
│ Sentiment: ● +0.62    │
│ [3 headlines…]        │
├───────────────────────┤
│ Why this forecast?    │
│ [Trend ↑][RSI ⟷]     │
├───────────────────────┤
│ ⚠ Not investment      │
│   advice.             │
└───────────────────────┘
```

---

## Accessibility Notes

- `<SkipToContentLink>`: `<a href="#main-content">Skip to main content</a>` as first element in `<Header>`.
- `PriceChange` component: `<span aria-label="up 1.23 dollars, 0.64 percent">▲ +$1.23 (+0.64%)</span>`.
- Chart containers: `role="img"` with `aria-label="Candlestick price chart for AAPL"`.
- All color indicators (green/red) also carry ▲/▼ symbol and text label.
- Interactive chart keyboard shortcuts: Left/Right arrows move crosshair; `+`/`-` zoom.
- Disclaimer text: contrast ratio > 4.5:1; never hidden or translucent.
- Focus rings: `outline: 2px solid var(--color-accent); outline-offset: 2px` on all focusable elements.
- Minimum touch target: 44 × 44 px for mobile tap targets.
