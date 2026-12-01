"use client";
import { useQuote } from "@/hooks/useQuote";
import { useForecast } from "@/hooks/useForecast";
import { useSentiment } from "@/hooks/useSentiment";
import { useCandles } from "@/hooks/useCandles";
import { PriceChart } from "@/components/charts/PriceChart";
import { ForecastChart } from "@/components/charts/ForecastChart";
import { IndicatorChart } from "@/components/charts/IndicatorChart";
import { WatchButton } from "@/components/WatchButton";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import {
  StockHeaderSkeleton,
  ForecastSkeleton,
  SentimentSkeleton,
} from "@/components/Skeleton";
import { useUIStore } from "@/store";
import type { ForecastHorizon } from "@stockpred/types";

const HORIZONS: { value: ForecastHorizon; label: string }[] = [
  { value: 1, label: "1D" },
  { value: 7, label: "7D" },
  { value: 30, label: "30D" },
  { value: 90, label: "90D" },
];

interface Props {
  symbol: string;
}

export function StockDetail({ symbol }: Props) {
  const { forecastHorizon, setForecastHorizon } = useUIStore();

  const { data: quote, isLoading: quoteLoading, error: quoteError } = useQuote(symbol);
  const { data: forecast } = useForecast(symbol, forecastHorizon);
  const { data: sentiment } = useSentiment(symbol);
  const { data: candlesResponse } = useCandles(symbol, "1M");

  if (quoteError) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-16 text-center">
        <h2 className="text-xl font-bold mb-2 text-red">Symbol Not Found</h2>
        <p className="text-muted">We couldn&apos;t find <code className="font-mono">{symbol}</code>. Try AAPL or RELIANCE.NS.</p>
      </div>
    );
  }

  if (quoteLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        <StockHeaderSkeleton />
        <ForecastSkeleton />
        <SentimentSkeleton />
      </div>
    );
  }

  if (!quote) return null;

  const isPositive = quote.change >= 0;

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-6">
      {/* Stock header */}
      <div className="bg-surface border border-border rounded-lg p-5">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h1 className="text-2xl font-bold font-mono text-accent">{quote.symbol}</h1>
              <span className="text-sm text-muted bg-surface-2 px-2 py-0.5 rounded">{quote.exchange}</span>
              <span className="text-xs text-warning bg-warning/10 px-2 py-0.5 rounded">Delayed</span>
            </div>
            <p className="text-muted text-sm mt-1">{quote.name}</p>
          </div>
          <div className="flex items-start gap-4">
            <div className="text-right">
              <div className="text-3xl font-bold font-mono">
                {quote.currency === "USD" ? "$" : "₹"}
                {quote.price.toFixed(2)}
              </div>
              <div
                className={`text-sm font-mono ${isPositive ? "text-green" : "text-red"}`}
                aria-label={`${isPositive ? "up" : "down"} ${Math.abs(quote.change).toFixed(2)} ${quote.currency}, ${Math.abs(quote.changePercent).toFixed(2)} percent`}
              >
                {isPositive ? "▲" : "▼"} {isPositive ? "+" : ""}
                {quote.change.toFixed(2)} ({isPositive ? "+" : ""}
                {quote.changePercent.toFixed(2)}%)
              </div>
            </div>
            <WatchButton quote={quote} />
          </div>
        </div>

        {/* Stats grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-5 pt-5 border-t border-border">
          {[
            { label: "Market Cap", value: formatLargeNumber(quote.marketCap, quote.currency) },
            { label: "Volume", value: formatLargeNumber(quote.volume) },
            { label: "52W High", value: `${quote.currency === "USD" ? "$" : "₹"}${quote.weekHigh52.toFixed(2)}` },
            { label: "52W Low", value: `${quote.currency === "USD" ? "$" : "₹"}${quote.weekLow52.toFixed(2)}` },
          ].map(({ label, value }) => (
            <div key={label}>
              <p className="text-xs text-muted">{label}</p>
              <p className="font-mono text-sm mt-0.5">{value}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Price chart */}
      <ErrorBoundary>
        <PriceChart symbol={symbol} />
      </ErrorBoundary>

      {/* Forecast section */}
      <ErrorBoundary fallback={<ForecastSkeleton />}>
      <div className="bg-surface border border-border rounded-lg p-5">
        <div className="flex items-center justify-between mb-3 flex-wrap gap-3">
          <h2 className="font-semibold">Price Forecast</h2>
          <div className="flex items-center gap-1">
            {HORIZONS.map(({ value, label }) => (
              <button
                key={value}
                onClick={() => setForecastHorizon(value)}
                aria-pressed={forecastHorizon === value}
                className={`px-2.5 py-1 text-xs rounded transition-colors ${
                  forecastHorizon === value
                    ? "bg-accent text-black font-semibold"
                    : "text-muted hover:text-accent hover:bg-surface-2"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {forecast && (
          <>
            <div
              className="text-xs text-warning bg-warning/10 border border-warning/20 rounded p-2 mb-4"
              data-testid="forecast-disclaimer"
              role="note"
            >
              ⚠ {forecast.disclaimer}
            </div>

            {candlesResponse && (
              <ForecastChart
                candles={candlesResponse.candles}
                forecast={forecast}
                currency={quote.currency}
              />
            )}

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
              {forecast.points.slice(0, 4).map((pt) => (
                <div key={pt.timestamp} className="bg-surface-2 rounded p-3">
                  <p className="text-xs text-muted">{new Date(pt.timestamp).toLocaleDateString()}</p>
                  <p className="font-mono text-sm mt-1 text-forecast">
                    {quote.currency === "USD" ? "$" : "₹"}{pt.predicted.toFixed(2)}
                  </p>
                  <p className="text-xs text-muted mt-0.5">
                    80%: {pt.lower80.toFixed(2)}–{pt.upper80.toFixed(2)}
                  </p>
                </div>
              ))}
            </div>

            {forecast.factors.length > 0 && (
              <div className="mt-4 pt-4 border-t border-border">
                <p className="text-xs text-muted mb-2 uppercase tracking-wider">Why this forecast?</p>
                <div className="flex flex-wrap gap-2">
                  {forecast.factors.map((f) => (
                    <div key={f.name} className="flex items-center gap-1.5 text-xs">
                      <span className={f.direction === "bullish" ? "text-green" : f.direction === "bearish" ? "text-red" : "text-muted"}>
                        {f.direction === "bullish" ? "↑" : f.direction === "bearish" ? "↓" : "→"}
                      </span>
                      <span>{f.name}</span>
                      <span className="text-muted">({Math.round(f.weight * 100)}%)</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}

        {!forecast && <ForecastSkeleton />}
      </div>
      </ErrorBoundary>

      {/* Indicator sub-panels */}
      <ErrorBoundary>
        <IndicatorChart symbol={symbol} />
      </ErrorBoundary>

      {/* Sentiment section */}
      <ErrorBoundary>
      {sentiment ? (
        <div className="bg-surface border border-border rounded-lg p-5">
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-semibold">Sentiment</h2>
            <div className="flex items-center gap-2">
              <span className={`w-2.5 h-2.5 rounded-full ${sentiment.label === "positive" ? "bg-green" : sentiment.label === "negative" ? "bg-red" : "bg-muted"}`} />
              <span className="capitalize text-sm font-medium">{sentiment.label}</span>
              <span className="text-muted text-xs">Score: {sentiment.score.toFixed(2)}</span>
            </div>
          </div>

          {/* Score bar */}
          <div className="mb-4">
            <div className="h-1.5 bg-surface-2 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${
                  sentiment.score > 0 ? "bg-green" : sentiment.score < 0 ? "bg-red" : "bg-muted"
                }`}
                style={{ width: `${Math.min(100, Math.abs(sentiment.score) * 100)}%`, marginLeft: sentiment.score < 0 ? "auto" : undefined }}
              />
            </div>
            <div className="flex justify-between text-xs text-muted mt-1">
              <span>Bearish</span>
              <span>Neutral</span>
              <span>Bullish</span>
            </div>
          </div>

          <div className="space-y-2">
            {sentiment.articles.slice(0, 5).map((art) => (
              <div key={art.id} className="flex items-start gap-3 p-3 bg-surface-2 rounded">
                <span className={`mt-0.5 w-2 h-2 rounded-full flex-shrink-0 ${art.sentiment === "positive" ? "bg-green" : art.sentiment === "negative" ? "bg-red" : "bg-muted"}`} />
                <div>
                  <p className="text-sm">{art.title}</p>
                  <p className="text-xs text-muted mt-0.5">
                    {art.source} · {new Date(art.publishedAt).toLocaleDateString()}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : <SentimentSkeleton />}
      </ErrorBoundary>
    </div>
  );
}

function formatLargeNumber(n: number, currency?: string): string {
  const sym = currency === "USD" ? "$" : currency === "INR" ? "₹" : "";
  if (n >= 1e12) return `${sym}${(n / 1e12).toFixed(2)}T`;
  if (n >= 1e9) return `${sym}${(n / 1e9).toFixed(2)}B`;
  if (n >= 1e6) return `${sym}${(n / 1e6).toFixed(2)}M`;
  return `${sym}${n.toLocaleString()}`;
}
