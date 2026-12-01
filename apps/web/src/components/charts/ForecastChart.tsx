"use client";
import { useEffect, useRef } from "react";
import { createChart, type IChartApi, type UTCTimestamp } from "lightweight-charts";
import type { Candle, Forecast } from "@stockpred/types";

interface Props {
  candles: Candle[];
  forecast: Forecast;
  currency: string;
}

export function ForecastChart({ candles, forecast, currency }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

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
      rightPriceScale: { borderColor: "#2a2a2a" },
      timeScale: { borderColor: "#2a2a2a", timeVisible: true },
      width: containerRef.current.clientWidth,
      height: 260,
    });

    // Historical close line
    const histSeries = chart.addLineSeries({
      color: "#e5e5e5",
      lineWidth: 2,
      title: "History",
    });
    histSeries.setData(
      candles.map((c) => ({
        time: (new Date(c.timestamp).getTime() / 1000) as UTCTimestamp,
        value: c.close,
      }))
    );

    // 95% confidence upper band
    const band95 = chart.addAreaSeries({
      topColor: "rgba(167,139,250,0.08)",
      bottomColor: "rgba(167,139,250,0.02)",
      lineColor: "rgba(167,139,250,0.3)",
      lineWidth: 1,
      title: "95% CI",
    });
    // 80% confidence upper band
    const band80 = chart.addAreaSeries({
      topColor: "rgba(167,139,250,0.15)",
      bottomColor: "rgba(167,139,250,0.05)",
      lineColor: "rgba(167,139,250,0.4)",
      lineWidth: 1,
      title: "80% CI",
    });
    // Predicted median line
    const predSeries = chart.addLineSeries({
      color: "#a78bfa",
      lineWidth: 2,
      lineStyle: 2,
      title: "Forecast",
    });

    band95.setData(
      forecast.points.map((p) => ({
        time: (new Date(p.timestamp).getTime() / 1000) as UTCTimestamp,
        value: p.upper95,
      }))
    );
    band80.setData(
      forecast.points.map((p) => ({
        time: (new Date(p.timestamp).getTime() / 1000) as UTCTimestamp,
        value: p.upper80,
      }))
    );
    predSeries.setData(
      forecast.points.map((p) => ({
        time: (new Date(p.timestamp).getTime() / 1000) as UTCTimestamp,
        value: p.predicted,
      }))
    );

    chart.timeScale().fitContent();
    chartRef.current = chart;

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
  }, [candles, forecast]);

  const sym = currency === "USD" ? "$" : "₹";
  const lastPredicted = forecast.points[forecast.points.length - 1];

  return (
    <div>
      <div className="flex items-center gap-4 mb-3 text-xs flex-wrap">
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-4 h-0.5 bg-accent" /> History
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-4 h-0.5 bg-forecast" style={{ borderTop: "2px dashed #a78bfa" }} /> Forecast
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block w-3 h-3 rounded-sm" style={{ background: "rgba(167,139,250,0.15)", border: "1px solid rgba(167,139,250,0.4)" }} /> CI bands
        </span>
        {lastPredicted && (
          <span className="ml-auto text-forecast font-mono">
            Target: {sym}{lastPredicted.predicted.toFixed(2)}
          </span>
        )}
      </div>
      <div
        ref={containerRef}
        aria-label={`${forecast.symbol} forecast chart, ${forecast.horizon}-day horizon`}
      />
    </div>
  );
}
