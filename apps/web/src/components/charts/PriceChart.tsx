"use client";
import { useEffect, useRef, useState } from "react";
import { createChart, type IChartApi, type ISeriesApi, type UTCTimestamp } from "lightweight-charts";
import { useCandles } from "@/hooks/useCandles";
import { Skeleton } from "@/components/Skeleton";
import type { RangeKey } from "@stockpred/types";

const RANGES: { key: RangeKey; label: string }[] = [
  { key: "1D", label: "1D" },
  { key: "1W", label: "1W" },
  { key: "1M", label: "1M" },
  { key: "6M", label: "6M" },
  { key: "1Y", label: "1Y" },
  { key: "5Y", label: "5Y" },
];

interface Props {
  symbol: string;
}

export function PriceChart({ symbol }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const candleSeriesRef = useRef<ISeriesApi<any> | null>(null);
  const lineSeriesRef = useRef<ISeriesApi<any> | null>(null);

  const [range, setRange] = useState<RangeKey>("1M");
  const [mode, setMode] = useState<"candle" | "line">("candle");

  const { data: candlesResponse, isLoading } = useCandles(symbol, range);

  // Mount chart once
  useEffect(() => {
    if (!containerRef.current) return;
    const chart = createChart(containerRef.current, {
      layout: {
        background: { color: "transparent" },
        textColor: "#737373",
      },
      grid: {
        vertLines: { color: "#2a2a2a" },
        horzLines: { color: "#2a2a2a" },
      },
      crosshair: { mode: 1 },
      rightPriceScale: { borderColor: "#2a2a2a" },
      timeScale: { borderColor: "#2a2a2a", timeVisible: true },
      width: containerRef.current.clientWidth,
      height: 320,
    });

    const candleSeries = chart.addCandlestickSeries({
      upColor: "#00d084",
      downColor: "#ff4757",
      borderUpColor: "#00d084",
      borderDownColor: "#ff4757",
      wickUpColor: "#00d084",
      wickDownColor: "#ff4757",
    });
    const lineSeries = chart.addLineSeries({
      color: "#3d7eff",
      lineWidth: 2,
      visible: false,
    });

    chartRef.current = chart;
    candleSeriesRef.current = candleSeries;
    lineSeriesRef.current = lineSeries;

    const ro = new ResizeObserver(() => {
      if (containerRef.current) {
        chart.applyOptions({ width: containerRef.current.clientWidth });
      }
    });
    ro.observe(containerRef.current);

    return () => {
      ro.disconnect();
      chart.remove();
      chartRef.current = null;
    };
  }, []);

  // Update data when candles or mode changes
  useEffect(() => {
    if (!candlesResponse?.candles || !candleSeriesRef.current || !lineSeriesRef.current) return;
    const candles = candlesResponse.candles;
    const candleData = candles.map((c) => ({
      time: (new Date(c.timestamp).getTime() / 1000) as UTCTimestamp,
      open: c.open,
      high: c.high,
      low: c.low,
      close: c.close,
    }));
    const lineData = candles.map((c) => ({
      time: (new Date(c.timestamp).getTime() / 1000) as UTCTimestamp,
      value: c.close,
    }));
    candleSeriesRef.current.setData(candleData);
    lineSeriesRef.current.setData(lineData);
    candleSeriesRef.current.applyOptions({ visible: mode === "candle" });
    lineSeriesRef.current.applyOptions({ visible: mode === "line" });
    chartRef.current?.timeScale().fitContent();
  }, [candlesResponse, mode]);

  return (
    <div className="bg-surface border border-border rounded-lg p-5">
      <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
        <div className="flex gap-1">
          {RANGES.map((r) => (
            <button
              key={r.key}
              onClick={() => setRange(r.key)}
              className={`px-2 py-1 text-xs rounded font-mono transition-colors ${
                range === r.key
                  ? "bg-accent text-white"
                  : "text-muted hover:text-white hover:bg-surface-2"
              }`}
              aria-pressed={range === r.key}
            >
              {r.label}
            </button>
          ))}
        </div>
        <div className="flex gap-1">
          {(["candle", "line"] as const).map((m) => (
            <button
              key={m}
              onClick={() => setMode(m)}
              className={`px-2 py-1 text-xs rounded capitalize transition-colors ${
                mode === m
                  ? "bg-accent text-white"
                  : "text-muted hover:text-white hover:bg-surface-2"
              }`}
              aria-pressed={mode === m}
            >
              {m}
            </button>
          ))}
        </div>
      </div>
      {isLoading && <Skeleton className="h-80 w-full" />}
      <div
        ref={containerRef}
        className={isLoading ? "opacity-0 h-0 overflow-hidden" : ""}
        aria-label={`${symbol} price chart, ${range} range`}
      />
    </div>
  );
}
