"use client";
import { useEffect, useRef, useState } from "react";
import { createChart, type IChartApi, type UTCTimestamp } from "lightweight-charts";
import { useIndicators } from "@/hooks/useIndicators";
import { Skeleton } from "@/components/Skeleton";

type Panel = "RSI_14" | "MACD" | "VOLUME_MA";

const PANELS: { key: Panel; label: string }[] = [
  { key: "RSI_14", label: "RSI 14" },
  { key: "MACD", label: "MACD" },
  { key: "VOLUME_MA", label: "Volume MA" },
];

interface Props {
  symbol: string;
}

export function IndicatorChart({ symbol }: Props) {
  const [active, setActive] = useState<Panel>("RSI_14");
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

  const { data: indicators } = useIndicators(symbol);

  useEffect(() => {
    if (!containerRef.current || !indicators) return;

    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
    }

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
      height: 180,
    });

    if (active === "RSI_14") {
      const rsi = indicators.find((s) => s.indicator === "RSI_14");
      if (rsi) {
        const series = chart.addLineSeries({ color: "#ffa502", lineWidth: 2, title: "RSI" });
        const data = rsi.data.map((d) => ({
          time: (new Date(d.timestamp).getTime() / 1000) as UTCTimestamp,
          value: d.value,
        }));
        series.setData(data);
        const ob = chart.addLineSeries({ color: "rgba(255,71,87,0.4)", lineWidth: 1, lineStyle: 1 });
        const os = chart.addLineSeries({ color: "rgba(0,208,132,0.4)", lineWidth: 1, lineStyle: 1 });
        ob.setData(data.map((d) => ({ time: d.time, value: 70 })));
        os.setData(data.map((d) => ({ time: d.time, value: 30 })));
      }
    } else if (active === "MACD") {
      const macd = indicators.find((s) => s.indicator === "MACD");
      if (macd?.macdData) {
        const macdLine = chart.addLineSeries({ color: "#e5e5e5", lineWidth: 2, title: "MACD" });
        const signalLine = chart.addLineSeries({ color: "#ffa502", lineWidth: 2, title: "Signal" });
        const histSeries = chart.addHistogramSeries({ title: "Hist" });
        macdLine.setData(
          macd.macdData.map((d) => ({
            time: (new Date(d.timestamp).getTime() / 1000) as UTCTimestamp,
            value: d.macd,
          }))
        );
        signalLine.setData(
          macd.macdData.map((d) => ({
            time: (new Date(d.timestamp).getTime() / 1000) as UTCTimestamp,
            value: d.signal,
          }))
        );
        histSeries.setData(
          macd.macdData.map((d) => ({
            time: (new Date(d.timestamp).getTime() / 1000) as UTCTimestamp,
            value: d.histogram,
            color: d.histogram >= 0 ? "rgba(0,208,132,0.6)" : "rgba(255,71,87,0.6)",
          }))
        );
      }
    } else if (active === "VOLUME_MA") {
      const vol = indicators.find((s) => s.indicator === "VOLUME_MA");
      if (vol) {
        const series = chart.addLineSeries({ color: "#a855f7", lineWidth: 2, title: "Vol MA(20)" });
        series.setData(
          vol.data.map((d) => ({
            time: (new Date(d.timestamp).getTime() / 1000) as UTCTimestamp,
            value: d.value,
          }))
        );
      }
    }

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
  }, [indicators, active]);

  return (
    <div className="bg-surface border border-border rounded-lg p-5">
      <div className="flex items-center gap-2 mb-4">
        <span className="text-xs text-muted uppercase tracking-wider mr-1">Indicators</span>
        {PANELS.map((p) => (
          <button
            key={p.key}
            onClick={() => setActive(p.key)}
            className={`px-2 py-1 text-xs rounded transition-colors ${
              active === p.key
                ? "bg-accent text-white"
                : "text-muted hover:text-white hover:bg-surface-2"
            }`}
            aria-pressed={active === p.key}
          >
            {p.label}
          </button>
        ))}
      </div>
      {!indicators && <Skeleton className="h-44 w-full" />}
      <div
        ref={containerRef}
        className={!indicators ? "opacity-0 h-0 overflow-hidden" : ""}
        aria-label={`${symbol} ${active} indicator chart`}
      />
    </div>
  );
}
