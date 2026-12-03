"use client";

import {
  Bar, BarChart, CartesianGrid, Cell, Label, Legend, ReferenceLine,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import type { Disclosure } from "@/lib/types";

const OURS = new Set(["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]);

export default function Congress({ data }: { data: Disclosure }) {
  const net = data.top.map((d) => ({
    ticker: d.ticker,
    ours: OURS.has(d.ticker),
    net: d.buy - d.sell,
    buy: d.buy,
    sell: d.sell,
  })).filter((d) => d.buy + d.sell > 0)
    .sort((a, b) => b.net - a.net)
    .slice(0, 12);

  const monthly = (data as any).monthly ?? [];

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {[
          ["Transactions", data.trades.toLocaleString()],
          ["Members", data.members.toString()],
          ["Median lag", `${data.median_lag_days} days`],
          ["Tickers traded", "410"],
        ].map(([k, v]) => (
          <div key={k} className="card p-4">
            <div className="text-xs uppercase tracking-widest text-muted">{k}</div>
            <div className="num mt-1 text-2xl font-semibold">{v}</div>
          </div>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <div className="text-sm font-medium">Net disclosed direction</div>
          <div className="mb-4 text-xs text-muted">
            buys minus sells, by ticker · ▸ marks our six
          </div>
          <div style={{ height: 400 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={net} layout="vertical" margin={{ top: 4, right: 18, bottom: 22, left: 8 }}>
                <CartesianGrid stroke="#161c28" horizontal={false} />
                <XAxis
                  type="number"
                  tick={{ fill: "#5f6b7d", fontSize: 11 }}
                  axisLine={{ stroke: "#1e2635" }}
                  tickLine={false}
                >
                  <Label
                    value="net transactions (buys − sells)"
                    position="bottom"
                    offset={6}
                    fill="#5f6b7d"
                    fontSize={11}
                  />
                </XAxis>
                <YAxis
                  type="category"
                  dataKey="ticker"
                  width={84}
                  tick={{ fill: "#c8d2e0", fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  tickFormatter={(v: string) => (OURS.has(v) ? `▸ ${v}` : v)}
                  interval={0}
                />
                <ReferenceLine x={0} stroke="#2b3648" />
                <Tooltip
                  contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
                  formatter={(value: number, _n, p: any) => [
                    `${value > 0 ? "+" : ""}${value} net  (${p.payload.buy} buy / ${p.payload.sell} sell)`,
                    p.payload.ticker,
                  ]}
                />
                <Bar dataKey="net" isAnimationActive={false} radius={2}>
                  {net.map((d, i) => (
                    <Cell key={i} fill={d.net >= 0 ? "#2dd4a7" : "#f2637c"} fillOpacity={d.ours ? 1 : 0.45} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <div className="text-sm font-medium">Disclosed transactions per month</div>
          <div className="mb-4 text-xs text-muted">stacked by direction</div>
          <div style={{ height: 380 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthly} margin={{ top: 4, right: 12, bottom: 22, left: 4 }}>
                <CartesianGrid stroke="#161c28" vertical={false} />
                <XAxis
                  dataKey="month"
                  tick={{ fill: "#5f6b7d", fontSize: 10 }}
                  minTickGap={24}
                  axisLine={{ stroke: "#1e2635" }}
                  tickLine={false}
                >
                  <Label value="month of transaction" position="bottom" offset={6} fill="#5f6b7d" fontSize={11} />
                </XAxis>
                <YAxis tick={{ fill: "#5f6b7d", fontSize: 11 }} axisLine={false} tickLine={false}>
                  <Label
                    value="transactions"
                    angle={-90}
                    position="insideLeft"
                    fill="#5f6b7d"
                    fontSize={11}
                    offset={10}
                  />
                </YAxis>
                <Tooltip
                  contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
                />
                <Legend verticalAlign="top" height={28} iconType="square" wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="buy" stackId="a" fill="#2dd4a7" isAnimationActive={false} name="buys" />
                <Bar dataKey="sell" stackId="a" fill="#f2637c" isAnimationActive={false} name="sells" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <p className="text-xs leading-relaxed text-muted">
        Periodic transaction reports only. Amounts are disclosed in bands, and the median gap
        between trade and filing is 25 days, so this describes the past rather than predicting anything.
      </p>
    </div>
  );
}
