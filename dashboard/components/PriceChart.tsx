"use client";

import { useEffect, useRef } from "react";
import {
  ColorType,
  CrosshairMode,
  createChart,
  type IChartApi,
  type ISeriesApi,
} from "lightweight-charts";
import type { Candle } from "@/lib/types";

type Props = {
  data: Candle[];
  showMa: boolean;
  height?: number;
};

export default function PriceChart({ data, showMa, height = 360 }: Props) {
  const holder = useRef<HTMLDivElement | null>(null);
  const chart = useRef<IChartApi | null>(null);
  const candles = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const ma = useRef<ISeriesApi<"Line"> | null>(null);

  useEffect(() => {
    if (!holder.current) return;
    const c = createChart(holder.current, {
      layout: {
        background: { type: ColorType.Solid, color: "transparent" },
        textColor: "#7c8798",
        fontFamily: "ui-monospace, monospace",
      },
      grid: {
        vertLines: { color: "#161c28" },
        horzLines: { color: "#161c28" },
      },
      rightPriceScale: { borderColor: "#1e2635" },
      timeScale: { borderColor: "#1e2635", rightOffset: 4 },
      crosshair: { mode: CrosshairMode.Normal },
      handleScale: { axisPressedMouseMove: true },
      autoSize: true,
    });

    candles.current = c.addCandlestickSeries({
      upColor: "#2dd4a7",
      downColor: "#f2637c",
      borderUpColor: "#2dd4a7",
      borderDownColor: "#f2637c",
      wickUpColor: "#2dd4a7",
      wickDownColor: "#f2637c",
      priceLineVisible: false,
    });

    ma.current = c.addLineSeries({
      color: "#5b8cff",
      lineWidth: 1,
      priceLineVisible: false,
      lastValueVisible: false,
      crosshairMarkerVisible: false,
    });

    chart.current = c;
    return () => c.remove();
  }, []);

  useEffect(() => {
    if (!candles.current || !ma.current) return;
    candles.current.setData(
      data.map((d) => ({
        time: d.date,
        open: d.open,
        high: d.high,
        low: d.low,
        close: d.close,
      })) as any
    );
    ma.current.setData(
      showMa
        ? (data.filter((d) => Number.isFinite(d.ma50)).map((d) => ({
            time: d.date,
            value: d.ma50,
          })) as any)
        : []
    );
    chart.current?.timeScale().fitContent();
  }, [data, showMa]);

  return <div ref={holder} style={{ height }} className="w-full" />;
}
