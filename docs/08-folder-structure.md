# 08 — Folder Structure

## Full Monorepo Tree

```
stockpredection/                      ← repo root
│
├── apps/
│   ├── web/                          ← Next.js 15 frontend
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── layout.tsx        ← Root layout (Header + Footer)
│   │   │   │   ├── page.tsx          ← Dashboard
│   │   │   │   ├── not-found.tsx
│   │   │   │   ├── error.tsx
│   │   │   │   └── stocks/
│   │   │   │       └── [symbol]/
│   │   │   │           ├── page.tsx  ← Stock detail
│   │   │   │           └── loading.tsx
│   │   │   ├── components/
│   │   │   │   ├── charts/
│   │   │   │   │   ├── PriceChart.tsx
│   │   │   │   │   ├── ForecastChart.tsx
│   │   │   │   │   ├── IndicatorChart.tsx
│   │   │   │   │   └── Sparkline.tsx
│   │   │   │   ├── stock/
│   │   │   │   │   ├── StockHeader.tsx
│   │   │   │   │   ├── SentimentPanel.tsx
│   │   │   │   │   └── ExplanationPanel.tsx
│   │   │   │   ├── watchlist/
│   │   │   │   │   ├── WatchlistPanel.tsx
│   │   │   │   │   └── WatchlistRow.tsx
│   │   │   │   ├── search/
│   │   │   │   │   ├── SearchBar.tsx
│   │   │   │   │   └── SearchResult.tsx
│   │   │   │   └── ui/
│   │   │   │       ├── Disclaimer.tsx
│   │   │   │       ├── Badge.tsx
│   │   │   │       ├── PriceChange.tsx
│   │   │   │       ├── Skeleton.tsx
│   │   │   │       └── ErrorState.tsx
│   │   │   ├── hooks/
│   │   │   │   ├── useSearch.ts
│   │   │   │   ├── useQuote.ts
│   │   │   │   ├── useCandles.ts
│   │   │   │   ├── useIndicators.ts
│   │   │   │   ├── useForecast.ts
│   │   │   │   ├── useSentiment.ts
│   │   │   │   └── useWatchlist.ts
│   │   │   ├── store/
│   │   │   │   └── watchlistStore.ts
│   │   │   ├── lib/
│   │   │   │   ├── apiClient.ts      ← typed fetch with error handling
│   │   │   │   ├── formatters.ts     ← formatPrice, formatChange, formatDate
│   │   │   │   └── chartAdapters.ts  ← Candle[] → LightweightCharts data
│   │   │   └── types/
│   │   │       └── index.ts          ← re-exports from packages/types
│   │   ├── public/
│   │   │   └── favicon.ico
│   │   ├── tailwind.config.ts
│   │   ├── next.config.ts
│   │   ├── tsconfig.json
│   │   ├── vitest.config.ts
│   │   ├── playwright.config.ts
│   │   └── package.json
│   │
│   └── api/                          ← Python FastAPI backend
│       ├── app/
│       │   ├── __init__.py
│       │   ├── main.py               ← FastAPI app + CORS + router mounts
│       │   ├── config.py             ← Settings (Pydantic BaseSettings)
│       │   ├── dependencies.py       ← Provider DI (get_market_provider etc.)
│       │   ├── routers/
│       │   │   ├── __init__.py
│       │   │   ├── search.py
│       │   │   ├── quotes.py
│       │   │   ├── candles.py
│       │   │   ├── indicators.py
│       │   │   ├── forecast.py
│       │   │   └── sentiment.py
│       │   ├── providers/
│       │   │   ├── __init__.py
│       │   │   ├── base.py           ← Abstract base classes
│       │   │   ├── exceptions.py     ← SymbolNotFoundError etc.
│       │   │   ├── factory.py        ← create_market_provider() etc.
│       │   │   ├── mock/
│       │   │   │   ├── __init__.py
│       │   │   │   ├── market.py
│       │   │   │   ├── forecast.py
│       │   │   │   └── sentiment.py
│       │   │   └── live/             ← Future live implementations
│       │   │       ├── __init__.py
│       │   │       ├── alpha_vantage.py  ← stub
│       │   │       ├── ml_service.py     ← stub
│       │   │       └── news_api.py       ← stub
│       │   ├── services/
│       │   │   ├── __init__.py
│       │   │   └── indicators.py     ← Pure computation functions
│       │   └── schemas/
│       │       ├── __init__.py
│       │       └── models.py         ← Pydantic v2 schemas
│       ├── tests/
│       │   ├── conftest.py
│       │   ├── test_indicators.py    ← correctness tests
│       │   ├── test_routers.py       ← integration tests (TestClient)
│       │   └── providers/
│       │       └── compliance_test.py ← provider interface contract tests
│       ├── MODELS.md                 ← ML model changelog (future)
│       ├── requirements.txt
│       ├── requirements-dev.txt
│       └── pyproject.toml            ← ruff, black, pytest config
│
├── packages/
│   └── types/                        ← Shared TypeScript types
│       ├── src/
│       │   └── index.ts              ← All exported interfaces
│       ├── tsconfig.json
│       └── package.json
│
├── mock-data/                        ← Optional static JSON fixtures
│   ├── symbols.json                  ← List of supported symbols + metadata
│   └── candles/
│       ├── AAPL_1Y.json
│       ├── TSLA_1Y.json
│       ├── MSFT_1Y.json
│       ├── GOOGL_1Y.json
│       ├── RELIANCE.NS_1Y.json
│       └── INFY.NS_1Y.json
│
├── docs/                             ← Architecture documents (this folder)
│   ├── 01-requirements.md
│   ├── 02-architecture.md
│   ├── 03-tech-decisions.md
│   ├── 04-data-models-and-api.md
│   ├── 05-provider-interfaces.md
│   ├── 06-indicators-and-forecasting.md
│   ├── 07-frontend-design.md
│   ├── 08-folder-structure.md
│   ├── 09-testing-and-quality.md
│   ├── 10-security-compliance.md
│   └── 11-roadmap.md
│
├── .env.example                      ← Template for local env vars
├── .gitignore
├── package.json                      ← pnpm workspace root
├── pnpm-workspace.yaml
├── turbo.json                        ← Optional: Turborepo for parallel builds
└── README.md
```

---

## Key Configuration Files

### `pnpm-workspace.yaml`
```yaml
packages:
  - "apps/*"
  - "packages/*"
```

### Root `package.json`
```json
{
  "name": "stockpredection",
  "private": true,
  "scripts": {
    "dev:web": "pnpm --filter web dev",
    "dev:api": "pnpm --filter api dev",
    "build":   "pnpm --filter web build",
    "test":    "pnpm --filter web test && pnpm --filter api test",
    "lint":    "pnpm --filter web lint"
  }
}
```

### `.env.example`
```
# Data source: "mock" (default) or "live"
DATA_SOURCE=mock

# Required only when DATA_SOURCE=live
ALPHA_VANTAGE_KEY=
POLYGON_KEY=
NEWS_API_KEY=
ML_SERVICE_URL=http://localhost:9000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000

# CORS allowed origins (comma-separated)
CORS_ORIGINS=http://localhost:3000
```
