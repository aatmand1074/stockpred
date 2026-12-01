# 04 — Data Models and API Contract

## TypeScript Types (`packages/types/src/index.ts`)

```typescript
// ─── Primitives ──────────────────────────────────────────────────────────────

export type Exchange = "NASDAQ" | "NYSE" | "NSE" | "BSE";
export type Currency = "USD" | "INR";
export type Direction = "bullish" | "bearish" | "neutral";
export type SentimentLabel = "positive" | "neutral" | "negative";
export type ForecastHorizon = 1 | 7 | 30 | 90;
export type RangeKey = "1D" | "1W" | "1M" | "6M" | "1Y" | "5Y";
export type IndicatorKey = "SMA_20" | "SMA_50" | "SMA_200" | "EMA_20" | "EMA_50" | "RSI_14" | "MACD" | "VOLUME_MA";

// ─── Market data ─────────────────────────────────────────────────────────────

export interface SearchResult {
  symbol: string;
  name: string;
  exchange: Exchange;
  currency: Currency;
  price: number;
  changePercent: number;
}

export interface Quote {
  symbol: string;
  name: string;
  price: number;           // last trade price
  change: number;          // absolute daily change
  changePercent: number;   // e.g. 1.23 = +1.23 %
  marketCap: number;       // in native currency units
  volume: number;          // today's volume
  avgVolume: number;       // 30-day average volume
  weekHigh52: number;
  weekLow52: number;
  currency: Currency;
  exchange: Exchange;
  timestamp: string;       // ISO 8601, last update time
  marketStatus: "open" | "closed" | "pre" | "post" | "delayed";
}

export interface Candle {
  timestamp: string;       // ISO 8601, start of period
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

// ─── Indicators ──────────────────────────────────────────────────────────────

export interface DataPoint {
  timestamp: string;
  value: number;
}

export interface MacdPoint {
  timestamp: string;
  macd: number;
  signal: number;
  histogram: number;
}

export interface IndicatorSeries {
  symbol: string;
  indicator: IndicatorKey;
  period?: number;
  data: DataPoint[];            // for SMA, EMA, RSI, VOLUME_MA
  macdData?: MacdPoint[];       // only for MACD
}

export interface SupportResistanceLevel {
  price: number;
  type: "support" | "resistance";
  strength: number;             // 1–5, how many times touched
}

// ─── Forecast ────────────────────────────────────────────────────────────────

export interface ForecastPoint {
  timestamp: string;
  predicted: number;
  lower80: number;
  upper80: number;
  lower95: number;
  upper95: number;
}

export interface ForecastFactor {
  name: string;
  direction: Direction;
  weight: number;               // 0.0–1.0
  description: string;
}

export interface Forecast {
  symbol: string;
  horizon: ForecastHorizon;     // in trading days
  generatedAt: string;          // ISO 8601
  model: string;                // "mock-v1" | "ml-v1.2.0"
  disclaimer: string;
  points: ForecastPoint[];
  factors: ForecastFactor[];
}

// ─── Sentiment ───────────────────────────────────────────────────────────────

export interface NewsArticle {
  id: string;
  title: string;
  source: string;
  url: string;
  publishedAt: string;          // ISO 8601
  sentiment: SentimentLabel;
  score: number;                // −1 to 1
}

export interface SentimentSummary {
  symbol: string;
  score: number;                // aggregate −1 to 1
  label: SentimentLabel;
  trend: DataPoint[];           // daily sentiment score, last 30 days
  articles: NewsArticle[];
  updatedAt: string;
}

// ─── Watchlist ───────────────────────────────────────────────────────────────

export interface WatchlistItem {
  symbol: string;
  name: string;
  exchange: Exchange;
  currency: Currency;
  addedAt: string;
  price: number;
  changePercent: number;
  sparkline: number[];          // last 30 daily closes, oldest first
}

// ─── API error ───────────────────────────────────────────────────────────────

export interface ApiError {
  code: string;
  message: string;
  status: number;
}

export interface ApiErrorResponse {
  error: ApiError;
}
```

---

## Pydantic Models (`apps/api/app/schemas/models.py`)

```python
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field
from datetime import datetime

Exchange = Literal["NASDAQ", "NYSE", "NSE", "BSE"]
Currency = Literal["USD", "INR"]
Direction = Literal["bullish", "bearish", "neutral"]
SentimentLabel = Literal["positive", "neutral", "negative"]
MarketStatus = Literal["open", "closed", "pre", "post", "delayed"]

class SearchResultSchema(BaseModel):
    symbol: str
    name: str
    exchange: Exchange
    currency: Currency
    price: float
    change_percent: float = Field(alias="changePercent")

class QuoteSchema(BaseModel):
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float = Field(alias="changePercent")
    market_cap: float = Field(alias="marketCap")
    volume: int
    avg_volume: int = Field(alias="avgVolume")
    week_high_52: float = Field(alias="weekHigh52")
    week_low_52: float = Field(alias="weekLow52")
    currency: Currency
    exchange: Exchange
    timestamp: datetime
    market_status: MarketStatus = Field(alias="marketStatus")

class CandleSchema(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int

class DataPointSchema(BaseModel):
    timestamp: datetime
    value: float

class MacdPointSchema(BaseModel):
    timestamp: datetime
    macd: float
    signal: float
    histogram: float

class IndicatorSeriesSchema(BaseModel):
    symbol: str
    indicator: str
    period: int | None = None
    data: list[DataPointSchema] = []
    macd_data: list[MacdPointSchema] | None = Field(None, alias="macdData")

class ForecastPointSchema(BaseModel):
    timestamp: datetime
    predicted: float
    lower_80: float = Field(alias="lower80")
    upper_80: float = Field(alias="upper80")
    lower_95: float = Field(alias="lower95")
    upper_95: float = Field(alias="upper95")

class ForecastFactorSchema(BaseModel):
    name: str
    direction: Direction
    weight: float = Field(ge=0.0, le=1.0)
    description: str

class ForecastSchema(BaseModel):
    symbol: str
    horizon: Literal[1, 7, 30, 90]
    generated_at: datetime = Field(alias="generatedAt")
    model: str
    disclaimer: str
    points: list[ForecastPointSchema]
    factors: list[ForecastFactorSchema]

class NewsArticleSchema(BaseModel):
    id: str
    title: str
    source: str
    url: str
    published_at: datetime = Field(alias="publishedAt")
    sentiment: SentimentLabel
    score: float = Field(ge=-1.0, le=1.0)

class SentimentSummarySchema(BaseModel):
    symbol: str
    score: float = Field(ge=-1.0, le=1.0)
    label: SentimentLabel
    trend: list[DataPointSchema]
    articles: list[NewsArticleSchema]
    updated_at: datetime = Field(alias="updatedAt")

class ApiErrorSchema(BaseModel):
    code: str
    message: str
    status: int
```

---

## REST API Contract

**Base URL:** `http://localhost:8000/api/v1`

All responses are `Content-Type: application/json`. Timestamps are ISO 8601 strings.

---

### `GET /search`

Search for symbols by partial name or ticker.

**Query parameters:**

| Param | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `q` | string | Yes | — | Search query (min 2 chars) |
| `limit` | int | No | 10 | Max results (1–20) |

**Response 200:**
```json
{
  "results": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "exchange": "NASDAQ",
      "currency": "USD",
      "price": 193.42,
      "changePercent": 0.64
    }
  ],
  "total": 1
}
```

**Error 400** (query too short):
```json
{ "error": { "code": "INVALID_QUERY", "message": "Query must be at least 2 characters", "status": 400 } }
```

---

### `GET /quotes/{symbol}`

Get the current quote for a symbol.

**Path parameters:** `symbol` — uppercase ticker (e.g. `AAPL`, `RELIANCE.NS`)

**Response 200:**
```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "price": 193.42,
  "change": 1.23,
  "changePercent": 0.64,
  "marketCap": 2980000000000,
  "volume": 52300000,
  "avgVolume": 58100000,
  "weekHigh52": 199.62,
  "weekLow52": 164.08,
  "currency": "USD",
  "exchange": "NASDAQ",
  "timestamp": "2024-01-15T16:00:00Z",
  "marketStatus": "delayed"
}
```

**Error 404:**
```json
{ "error": { "code": "SYMBOL_NOT_FOUND", "message": "Symbol XYZ not found", "status": 404 } }
```

---

### `GET /candles/{symbol}`

OHLCV candles for the given range.

**Query parameters:**

| Param | Type | Default | Values |
|-------|------|---------|--------|
| `range` | string | `1M` | `1D`, `1W`, `1M`, `6M`, `1Y`, `5Y` |

**Response 200:**
```json
{
  "symbol": "AAPL",
  "range": "1M",
  "candles": [
    {
      "timestamp": "2023-12-15T00:00:00Z",
      "open": 196.09,
      "high": 197.50,
      "low": 194.83,
      "close": 197.12,
      "volume": 55213000
    }
  ]
}
```

---

### `GET /indicators/{symbol}`

Compute technical indicators from historical candle data.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `indicators` | string | `SMA_20,SMA_50,EMA_20,RSI_14,MACD,VOLUME_MA` | Comma-separated list |
| `range` | string | `1Y` | Candle range to compute over |

**Response 200:**
```json
{
  "symbol": "AAPL",
  "series": [
    {
      "indicator": "SMA_20",
      "period": 20,
      "data": [
        { "timestamp": "2024-01-02T00:00:00Z", "value": 190.45 }
      ]
    },
    {
      "indicator": "MACD",
      "macdData": [
        { "timestamp": "2024-01-02T00:00:00Z", "macd": 1.23, "signal": 0.98, "histogram": 0.25 }
      ]
    }
  ],
  "supportResistance": [
    { "price": 185.00, "type": "support", "strength": 3 },
    { "price": 200.00, "type": "resistance", "strength": 2 }
  ]
}
```

---

### `GET /forecast/{symbol}`

Generate a price forecast.

**Query parameters:**

| Param | Type | Default | Values |
|-------|------|---------|--------|
| `horizon` | int | `7` | `1`, `7`, `30`, `90` |

**Response 200:**
```json
{
  "symbol": "AAPL",
  "horizon": 7,
  "generatedAt": "2024-01-15T16:00:00Z",
  "model": "mock-v1",
  "disclaimer": "For educational purposes only. Not investment advice. Markets involve risk.",
  "points": [
    {
      "timestamp": "2024-01-16T00:00:00Z",
      "predicted": 194.10,
      "lower80": 191.20,
      "upper80": 197.00,
      "lower95": 189.50,
      "upper95": 198.70
    }
  ],
  "factors": [
    {
      "name": "Trend",
      "direction": "bullish",
      "weight": 0.35,
      "description": "Price is trading above the 50-day moving average with upward momentum."
    },
    {
      "name": "Momentum (RSI)",
      "direction": "neutral",
      "weight": 0.20,
      "description": "RSI at 54 — neither overbought nor oversold."
    }
  ]
}
```

---

### `GET /sentiment/{symbol}`

Get sentiment summary for a symbol.

**Response 200:**
```json
{
  "symbol": "AAPL",
  "score": 0.62,
  "label": "positive",
  "trend": [
    { "timestamp": "2024-01-01T00:00:00Z", "value": 0.45 }
  ],
  "articles": [
    {
      "id": "art-001",
      "title": "Apple reports record iPhone sales in Q4",
      "source": "Reuters",
      "url": "https://example.com/article",
      "publishedAt": "2024-01-14T09:30:00Z",
      "sentiment": "positive",
      "score": 0.78
    }
  ],
  "updatedAt": "2024-01-15T12:00:00Z"
}
```

---

## Pagination

Candle and indicator endpoints return all data for the requested range (no pagination). If future endpoints need pagination, the shape is:

```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "pageSize": 50,
    "total": 250,
    "hasMore": true
  }
}
```

## Rate Limiting (Phase 5)

- 60 requests / minute per IP (configurable via env `RATE_LIMIT_RPM`).
- Response headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.
- Status 429 with `{ "error": { "code": "RATE_LIMITED", ... } }` on breach.
