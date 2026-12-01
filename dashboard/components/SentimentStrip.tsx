"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { WeekPoint } from "@/lib/types";

export default function SentimentStrip({ data }: { data: WeekPoint[] }) {
  const rows = data.map((d) => ({
    week: d.week,
    sentiment: d.sentiment ?? 0,
    headlines: d.headlines,
    empty: d.sentiment === null,
  }));

  return (
    <div style={{ height: 150 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={rows} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
          <CartesianGrid stroke="#161c28" vertical={false} />
          <XAxis
            dataKey="week"
            tick={{ fill: "#5f6b7d", fontSize: 10 }}
            tickLine={false}
            axisLine={{ stroke: "#1e2635" }}
            minTickGap={40}
          />
          <YAxis
            domain={[-1, 1]}
            tick={{ fill: "#5f6b7d", fontSize: 10 }}
            tickLine={false}
            axisLine={false}
          />
          <ReferenceLine y={0} stroke="#2b3648" />
          <Tooltip
            contentStyle={{
              background: "#121722",
              border: "1px solid #1e2635",
              borderRadius: 8,
              fontSize: 12,
            }}
            formatter={(v: number) => [v.toFixed(3), "tone"]}
            labelFormatter={(l) => `week ending ${l}`}
          />
          <Bar dataKey="sentiment" isAnimationActive={false}>
            {rows.map((r, i) => (
              <Cell
                key={i}
                fill={r.empty ? "#2b3648" : r.sentiment >= 0 ? "#2dd4a7" : "#f2637c"}
                fillOpacity={r.empty ? 0.4 : 0.85}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
