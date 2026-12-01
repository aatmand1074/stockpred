// Shared types between apps/web and future consumers

export type Exchange = "NASDAQ" | "NYSE" | "NSE" | "BSE";
export type Currency = "USD" | "INR";
export type Direction = "bullish" | "bearish" | "neutral";
export type SentimentLabel = "positive" | "neutral" | "negative";
export type ForecastHorizon = 1 | 7 | 30 | 90;
export type RangeKey = "1D" | "1W" | "1M" | "6M" | "1Y" | "5Y";
export type IndicatorKey =
  | "SMA_20"
  | "SMA_50"
  | "SMA_200"
  | "EMA_20"
  | "EMA_50"
  | "RSI_14"
  | "MACD"
  | "VOLUME_MA";
export type MarketStatus = "open" | "closed" | "pre" | "post" | "delayed";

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
  price: number;
  change: number;
  changePercent: number;
  marketCap: number;
  volume: number;
  avgVolume: number;
  weekHigh52: number;
  weekLow52: number;
  currency: Currency;
  exchange: Exchange;
  timestamp: string;
  marketStatus: MarketStatus;
}

export interface Candle {
  timestamp: string;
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
  data: DataPoint[];
  macdData?: MacdPoint[];
}

export interface SupportResistanceLevel {
  price: number;
  type: "support" | "resistance";
  strength: number;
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
  weight: number;
  description: string;
}

export interface Forecast {
  symbol: string;
  horizon: ForecastHorizon;
  generatedAt: string;
  model: string;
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
  publishedAt: string;
  sentiment: SentimentLabel;
  score: number;
}

export interface SentimentSummary {
  symbol: string;
  score: number;
  label: SentimentLabel;
  trend: DataPoint[];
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
  sparkline: number[];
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

// ─── API response wrappers ───────────────────────────────────────────────────

export interface SearchResponse {
  results: SearchResult[];
  total: number;
}

export interface CandlesResponse {
  symbol: string;
  range: RangeKey;
  candles: Candle[];
}

export interface IndicatorsResponse {
  symbol: string;
  series: IndicatorSeries[];
  supportResistance: SupportResistanceLevel[];
}
