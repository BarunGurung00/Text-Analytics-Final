"use client";

import {
  Bar, BarChart, CartesianGrid, Cell, Label, Legend, ReferenceLine,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

type Split = { term: string; positive: number; negative: number; lean: number };

export default function Narrative({ data }: { data: any }) {
  const split: Split[] = data.term_split ?? [];
  // diverging: positive to the right, negative to the left of a shared zero line
  const rows = [...split]
    .sort((a, b) => (a.positive + a.negative) - (b.positive + b.negative))
    .map((d) => ({ ...d, positive: d.positive, negative: -d.negative }));

  return (
    <div className="space-y-5">
      <div className="card p-5">
        <div className="text-sm font-medium">The same words, both sides</div>
        <div className="mb-4 text-xs text-muted">
          how often each term appears in positive versus negative headlines — bars that are
          balanced mean the word carries no direction
        </div>
        <div style={{ height: 420 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 20, bottom: 24, left: 10 }}>
              <CartesianGrid stroke="#161c28" horizontal={false} />
              <XAxis
                type="number"
                tick={{ fill: "#5f6b7d", fontSize: 11 }}
                axisLine={{ stroke: "#1e2635" }}
                tickLine={false}
                tickFormatter={(v: number) => Math.abs(v).toString()}
              >
                <Label value="headlines containing the term (negative ← → positive)" position="bottom" offset={6} fill="#5f6b7d" fontSize={11} />
              </XAxis>
              <YAxis
                type="category"
                dataKey="term"
                width={92}
                tick={{ fill: "#c8d2e0", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              >
                <Label value="term" angle={-90} position="insideLeft" fill="#5f6b7d" fontSize={11} offset={14} />
              </YAxis>
              <ReferenceLine x={0} stroke="#2b3648" />
              <Tooltip
                contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
                formatter={(value: number, name: string) => [Math.abs(value).toLocaleString(), name]}
              />
              <Legend verticalAlign="top" height={28} iconType="square" wrapperStyle={{ fontSize: 11 }} />
              <Bar dataKey="positive" fill="#2dd4a7" isAnimationActive={false} name="positive headlines" radius={[0, 3, 3, 0]} />
              <Bar dataKey="negative" fill="#f2637c" isAnimationActive={false} name="negative headlines" radius={[3, 0, 0, 3]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <div className="text-sm font-medium">Which words actually lean</div>
          <div className="mb-4 text-xs text-muted">
            lean = (positive − negative) ÷ total mentions, from −1 to +1
          </div>
          <div className="space-y-2">
            {[...split].sort((a, b) => b.lean - a.lean).slice(0, 6).map((d) => (
              <div key={d.term} className="flex items-center gap-3">
                <span className="w-24 shrink-0 text-[13px] text-white/90">{d.term}</span>
                <div className="h-2 flex-1 overflow-hidden rounded bg-white/5">
                  <div
                    className={d.lean >= 0 ? "h-full bg-up" : "h-full bg-down"}
                    style={{ width: `${Math.min(Math.abs(d.lean) * 100, 100)}%` }}
                  />
                </div>
                <span className="num w-12 text-right text-[12px] text-muted">{d.lean.toFixed(2)}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5">
          <div className="text-sm font-medium">Headline length by sentiment</div>
          <div className="mb-4 text-xs text-muted">
            longer copy says nothing about direction — the spread is under one word
          </div>
          <div className="grid grid-cols-3 gap-3">
            {Object.entries(data.length.by_label).map(([k, v]: any) => (
              <div key={k} className="rounded-lg border border-edge bg-black/20 p-4">
                <div className="text-[11px] uppercase tracking-widest text-muted">{k}</div>
                <div className="num mt-1 text-xl font-semibold">{v}</div>
                <div className="text-[11px] text-muted">words</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
