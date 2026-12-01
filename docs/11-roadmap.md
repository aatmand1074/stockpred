# 11 — Roadmap

## Critical Path

```
Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → [Phase 5]
  Docs      API       Charts    Panels    Quality   Live/ML
  Scaffold  Mock      Forecast  Sentiment  E2E      (optional)
```

Phases 0–4 deliver a fully working mock-data app. Phase 5 is the live-data extension.

---

## Phase 0 — Scaffolding and Documentation
**Estimated effort:** 2–3 days  
**Dependencies:** None  

### Tasks
- [x] Write architecture docs (01–11)
- [x] Create monorepo root: `pnpm-workspace.yaml`, root `package.json`, `.gitignore`, `.env.example`
- [x] Scaffold `apps/web` with `create-next-app` (TypeScript, App Router, Tailwind)
- [x] Scaffold `apps/api` with FastAPI + Uvicorn + Pydantic v2
- [x] Create `packages/types` with shared TypeScript interfaces
- [x] Configure ESLint + Prettier for `apps/web`
- [x] Configure Ruff + Black + Mypy for `apps/api`
- [x] Set up Vitest for `apps/web`
- [x] Set up pytest for `apps/api`
- [x] Apply design tokens (CSS custom properties) to `globals.css`
- [x] Add `<Disclaimer>` component and wire into root layout footer

### Definition of Done
- `pnpm dev` in `apps/web` → renders a blank Next.js page at `localhost:3000`
- `uvicorn app.main:app --reload` in `apps/api` → OpenAPI docs at `localhost:8000/api/v1/docs`
- Disclaimer visible in page footer
- Both lint/type-check commands pass with zero errors

---

## Phase 1 — Mock Data and Core API
**Estimated effort:** 3–4 days  
**Dependencies:** Phase 0  

### Tasks
- [x] Implement `MockMarketDataProvider` (search, quote, candles — 6 symbols)
- [x] Implement `MockForecastProvider` (GBM, confidence bands)
- [x] Implement `MockSentimentProvider` (synthetic scores + headlines)
- [x] Wire all FastAPI routers with provider factory
- [x] Add symbol validation middleware (`validate_symbol`)
- [x] Write `apiClient.ts` (typed fetch wrapper with error handling)
- [x] Write TanStack Query hooks: `useSearch`, `useQuote`, `useCandles`, `useForecast`, `useIndicators`, `useSentiment`
- [x] Wire `QueryClientProvider` in Next.js root layout
- [x] Implement `SearchBar` with debounced autocomplete
- [x] Implement basic `/stocks/[symbol]` page rendering raw JSON (no charts yet)
- [x] Integration tests: all 6 endpoints × known symbols return 200 with valid schema

### Definition of Done
- Navigating to `/stocks/AAPL` renders quote data from the FastAPI mock
- All 6 API endpoints return correct response shapes
- Invalid symbol (`/stocks/FAKEXYZ`) shows a 404 error state
- All integration tests pass

---

## Phase 2 — Charts and Indicators
**Estimated effort:** 3–4 days  
**Dependencies:** Phase 1  

### Tasks
- [x] Install `lightweight-charts@4` in `apps/web`
- [x] Implement `PriceChart` (candlestick series, range selector tabs, zoom, crosshair)
- [x] Implement `ChartTypeTabs` (Candlestick ↔ Line toggle)
- [x] Implement `IndicatorChart` (RSI sub-panel, MACD sub-panel, Volume sub-panel)
- [x] Implement `IndicatorToggle` (checkboxes to show/hide SMA/EMA overlays)
- [x] Implement `ForecastChart` (historical + predicted line + confidence bands + "today" divider)
- [x] Implement `HorizonSelector` (1d/7d/30d/90d tabs)
- [x] Implement indicator computation in FastAPI `services/indicators.py`
- [x] Wire `GET /indicators/{symbol}` endpoint
- [x] Write `chartAdapters.ts` to convert API types → Lightweight Charts data
- [x] Unit tests for all indicator functions (SMA, EMA, RSI, MACD) with known fixtures

### Definition of Done
- Price chart renders with candlestick and line modes, all range selectors work
- RSI, MACD, and Volume sub-panels toggle on/off without chart reload
- Forecast chart shows prediction line and confidence bands with "today" divider
- Disclaimer text visible immediately below the forecast chart
- Indicator unit tests all pass

---

## Phase 3 — Sentiment, Explanation, and Watchlist
**Estimated effort:** 2–3 days  
**Dependencies:** Phase 1  

### Tasks
- [x] Implement `SentimentPanel` (score badge, trend sparkline, headlines list)
- [x] Implement `ExplanationPanel` (factors list with direction icons and weight bars)
- [x] Implement `Sparkline` (SVG, no library, 7-day price sparkline)
- [x] Implement `WatchlistPanel` with `WatchlistRow`
- [x] Implement Zustand `watchlistStore` with `localStorage` persistence
- [x] Implement `WatchlistButton` (add/remove toggle with star icon)
- [x] Implement drag-to-reorder in `WatchlistPanel` (or up/down arrow buttons on mobile)
- [x] Wire `StockHeader` with watchlist button
- [x] Dashboard page: search hero + watchlist + recently viewed section

### Definition of Done
- Full stock detail page renders all panels (chart, forecast, sentiment, explanation)
- Adding AAPL to watchlist → visible on dashboard
- Watchlist persists on page refresh
- Sentiment panel shows score, trend, and headlines

---

## Phase 4 — Polish, Responsiveness, and Quality
**Estimated effort:** 2–3 days  
**Dependencies:** Phases 2 + 3  

### Tasks
- [x] Mobile layout: single-column, bottom nav, collapsible indicator panel
- [x] Loading skeletons for all data panels
- [x] Empty states: empty watchlist, empty search, symbol not found
- [x] Error boundaries and retry buttons
- [x] `StockHeader` stat grid responsive (stack on mobile)
- [x] `Content-Security-Policy` header in `next.config.ts`
- [x] Accessibility audit with `axe-core` (automated) and manual keyboard walkthrough
- [x] Disclaimer enforcement audit (automated E2E test across all routes)
- [x] Vitest unit tests: indicator functions, formatters, store
- [x] Playwright E2E: search flow, watchlist, disclaimer, forecast horizon change
- [x] pytest integration tests: all endpoints, error cases, schema validation
- [x] CI pipeline: GitHub Actions runs lint + test + build on PR

### Definition of Done
- Passes `axe-core` with zero critical violations
- Disclaimer E2E test passes on all routes
- No TypeScript errors, no ESLint errors, no Ruff/Black errors
- All tests pass in CI
- Renders correctly at 375 px (iPhone SE) and 1440 px (desktop)

---

## Phase 5 — Live API and ML Integration (Future)
**Estimated effort:** 5–8 days  
**Dependencies:** Phase 4  

### Tasks
- [x] Implement `AlphaVantageProvider` (or Polygon) for `MarketDataProvider`
- [x] Implement `NewsApiSentimentProvider` (lexicon scoring; enabled when `NEWS_API_KEY` is set)
- [x] Implement `MLForecastProvider` (in-process: OLS log-trend + EWMA volatility, walk-forward backtest)
- [x] Redis caching layer behind provider calls (optional via `REDIS_URL`, in-memory fallback)
- [x] Rate limiting (`slowapi`)
- [x] User authentication (FastAPI JWT + scrypt password hashing; email/password)
- [x] Cloud watchlist (FastAPI + SQLite; Postgres-ready schema)
- [ ] Deploy `apps/web` to Vercel, `apps/api` to Railway
- [ ] Environment variable injection via platform dashboards

### Top Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| NSE data availability via Alpha Vantage | Have yfinance as fallback; note ToS restrictions in `10-security-compliance.md` |
| Lightweight Charts API changes | Pin `lightweight-charts@4.x`; test on upgrade |
| ML model accuracy below user expectations | UI copy sets expectation: "estimate only, accuracy not guaranteed" |
| NewsAPI ToS changes | Design `SentimentProvider` interface to swap easily; have Benzinga as fallback |
| Cold-start latency on Railway free tier | Use health check endpoint; consider always-on tier for production |

---

## Effort Summary

| Phase | Effort | Cumulative |
|-------|--------|------------|
| 0 — Scaffolding | 2–3 days | 2–3 days |
| 1 — Mock API | 3–4 days | 5–7 days |
| 2 — Charts | 3–4 days | 8–11 days |
| 3 — Panels | 2–3 days | 10–14 days |
| 4 — Quality | 2–3 days | 12–17 days |
| **MVP total** | **12–17 days** | — |
| 5 — Live/ML | 5–8 days | 17–25 days |
