# 02 — Architecture

## System Context Diagram

```mermaid
graph TD
  User["👤 User (Browser)"]
  User -->|"HTTPS requests"| Web["Next.js 15\nApp Router\n(apps/web)"]
  Web -->|"REST /api/v1/*\n(proxy route)"| API["FastAPI\n(apps/api)"]
  API --> Factory{Provider Factory\nDATA_SOURCE env}
  Factory -->|"mock"| Mock["MockProviders\n(market, forecast, sentiment)"]
  Factory -->|"live"| Live["LiveProviders\n(Alpha Vantage / Polygon / yfinance)"]
  API -->|"future"| ML["ML Service\n(quantile forecast)"]
  Web --> TQ["TanStack Query\n(client cache)"]
  Web --> Zustand["Zustand\n(watchlist state)"]
  Web --> LS["localStorage\n(watchlist persist)"]
```

---

## Component Diagram

```mermaid
graph LR
  subgraph Browser
    SearchBar --> StockPage
    StockPage --> PriceChart
    StockPage --> ForecastChart
    StockPage --> IndicatorPanel
    StockPage --> SentimentPanel
    StockPage --> ExplanationPanel
    Dashboard --> WatchlistPanel
    Dashboard --> SearchBar
  end

  subgraph "apps/web (Next.js)"
    APIRoutes["API Route\n/api/[...path]"]
    Hooks["TanStack Query hooks\n(useQuote, useCandles, useForecast…)"]
    PriceChart --> Hooks
    ForecastChart --> Hooks
    Hooks --> APIRoutes
  end

  subgraph "apps/api (FastAPI)"
    Routers["Routers\n(search, quotes, candles,\nindicators, forecast, sentiment)"]
    IndicatorService["IndicatorService\n(SMA, EMA, RSI, MACD)"]
    ProviderFactory["ProviderFactory"]
    Routers --> IndicatorService
    Routers --> ProviderFactory
  end

  APIRoutes -->|"HTTP"| Routers
```

---

## Layering

```
┌──────────────────────────────────────────────────────┐
│  Presentation Layer  (Next.js App Router, React)     │
│  components/, app/, hooks/, store/                   │
├──────────────────────────────────────────────────────┤
│  API Proxy Layer     (Next.js route handlers)        │
│  app/api/[...path]/route.ts  — thin proxy only       │
├──────────────────────────────────────────────────────┤
│  Service Layer       (FastAPI routers + services)    │
│  Validates input, orchestrates providers             │
├──────────────────────────────────────────────────────┤
│  Provider Layer      (abstract interfaces + impls)   │
│  MarketDataProvider, ForecastProvider, Sentiment     │
├──────────────────────────────────────────────────────┤
│  Data Layer          (Mock JSON / Live API / ML)     │
└──────────────────────────────────────────────────────┘
```

**Key invariant:** The Presentation and Service layers never reference a concrete provider implementation directly. They always go through the abstract interface. The `ProviderFactory` is the only place that knows which implementation is active.

---

## Data Flow: "User searches symbol → sees forecast"

```
1. User types "AAPL" in SearchBar
        ↓ debounce 300 ms
2. useSearch hook → GET /api/v1/search?q=AAPL&limit=10
        ↓
3. Next.js API proxy → FastAPI GET /api/v1/search?q=AAPL
        ↓
4. FastAPI SearchRouter → MarketDataProvider.search("AAPL")
        ↓
5. MockMarketDataProvider.search() returns [{ symbol, name, price, exchange }]
        ↓
6. User clicks "AAPL" → navigate to /stocks/AAPL
        ↓
7. StockPage mounts → fires 4 parallel TanStack Query calls:
     a. useQuote("AAPL")        → GET /api/v1/quotes/AAPL
     b. useCandles("AAPL","1M") → GET /api/v1/candles/AAPL?range=1M
     c. useForecast("AAPL",7)   → GET /api/v1/forecast/AAPL?horizon=7
     d. useSentiment("AAPL")    → GET /api/v1/sentiment/AAPL
        ↓
8. FastAPI routes each to its provider, computes indicators from candle data
        ↓
9. Responses cached by TanStack Query (staleTime: 60 s)
        ↓
10. React renders: StockHeader, PriceChart, ForecastChart,
    SentimentPanel, ExplanationPanel — all from cache
        ↓
11. User changes forecast horizon → 7d → 30d
     → useForecast("AAPL",30) fires, cached if previously fetched
```

---

## Mock-to-Live Swap Strategy

The swap is **config-only** — no UI or service code changes.

### How it works

```python
# apps/api/app/config.py
class Settings(BaseSettings):
    DATA_SOURCE: Literal["mock", "live"] = "mock"
    ALPHA_VANTAGE_KEY: str = ""
    POLYGON_KEY: str = ""

# apps/api/app/providers/factory.py
def create_market_provider(settings: Settings) -> MarketDataProvider:
    if settings.DATA_SOURCE == "live":
        return AlphaVantageProvider(api_key=settings.ALPHA_VANTAGE_KEY)
    return MockMarketDataProvider()
```

### Checklist for switching to live

1. Set `DATA_SOURCE=live` in `.env`.
2. Provide the required API key(s).
3. Implement the concrete `LiveProvider` class (checklist in `05-provider-interfaces.md`).
4. Run the provider compliance test suite (`pytest tests/providers/`).
5. Verify indicator output is numerically identical (providers only return raw OHLCV).

### Cache layer (Phase 5)

```
API Request → Redis GET → hit? return cached JSON
                       → miss? call Provider → store in Redis (TTL 60s) → return
```

The cache sits between FastAPI routers and the provider layer. Switching from in-memory dict to Redis requires changing one dependency injection binding.

---

## Deployment Overview (planned)

```
Vercel (apps/web)  ←→  Railway / Fly.io (apps/api)
     ↑                       ↑
  Next.js                 FastAPI + Uvicorn
  Static + SSR            Python 3.12
  Edge-cached pages       Optional Redis sidecar (Phase 5)
```

Environment variables are injected at build/runtime; no secrets in source.
