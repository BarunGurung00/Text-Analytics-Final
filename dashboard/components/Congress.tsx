"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Disclosure } from "@/lib/types";

const OURS = new Set(["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]);

export default function Congress({ data }: { data: Disclosure }) {
  const rows = data.top.map((d) => ({ ...d, ours: OURS.has(d.ticker) }));

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {[
          ["Transactions", data.trades.toLocaleString()],
          ["Members", data.members.toString()],
          ["Median lag", `${data.median_lag_days} days`],
          ["Tickers traded", data.top.length.toString()],
        ].map(([k, v]) => (
          <div key={k} className="card p-4">
            <div className="text-xs uppercase tracking-widest text-muted">{k}</div>
            <div className="num mt-1 text-2xl font-semibold">{v}</div>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <div className="mb-4 flex items-baseline justify-between">
          <div className="text-sm font-medium">Most-disclosed tickers</div>
          <div className="text-xs text-muted">our six highlighted</div>
        </div>
        <div style={{ height: 420 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} layout="vertical" margin={{ left: 8, right: 16 }}>
              <CartesianGrid stroke="#161c28" horizontal={false} />
              <XAxis type="number" tick={{ fill: "#5f6b7d", fontSize: 11 }} axisLine={false} />
              <YAxis
                type="category"
                dataKey="ticker"
                width={58}
                tick={{ fill: "#c8d2e0", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
              />
              <Bar dataKey="buy" stackId="a" isAnimationActive={false}>
                {rows.map((r, i) => (
                  <Cell key={i} fill={r.ours ? "#2dd4a7" : "#2f3a4b"} />
                ))}
              </Bar>
              <Bar dataKey="sell" stackId="a" isAnimationActive={false} radius={[0, 4, 4, 0]}>
                {rows.map((r, i) => (
                  <Cell key={i} fill={r.ours ? "#f2637c" : "#3f4a5c"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <p className="text-xs leading-relaxed text-muted">
        Periodic transaction reports only, with amounts disclosed in bands and a median
        25-day lag between trade and filing. Descriptive, not a signal.
      </p>
    </div>
  );
}
