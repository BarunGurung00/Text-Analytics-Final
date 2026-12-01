"use client";

import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function Narrative({ data }: { data: any }) {
  const cols = [
    ["All headlines", data.top_all, "#5b8cff"],
    ["Positive", data.top_positive, "#2dd4a7"],
    ["Negative", data.top_negative, "#f2637c"],
  ] as const;

  return (
    <div className="space-y-5">
      <div className="grid gap-4 lg:grid-cols-3">
        {cols.map(([title, terms, colour]) => (
          <div key={title} className="card p-4">
            <div className="mb-3 text-sm font-medium">{title}</div>
            <div style={{ height: 300 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={terms.slice(0, 12)} layout="vertical" margin={{ left: 4, right: 10 }}>
                  <CartesianGrid stroke="#161c28" horizontal={false} />
                  <XAxis type="number" hide />
                  <YAxis
                    type="category"
                    dataKey="term"
                    width={72}
                    tick={{ fill: "#c8d2e0", fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
                  />
                  <Bar dataKey="count" fill={colour} fillOpacity={0.85} radius={[0, 3, 3, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <div className="mb-1 text-sm font-medium">Headline length by sentiment</div>
        <div className="mb-4 text-xs text-muted">
          Longer copy rarely signals anything: 14.0 words for negative stories, 13.7 for
          neutral, 14.5 for positive. A weak, unusable separation.
        </div>
        <div className="grid grid-cols-3 gap-4">
          {Object.entries(data.length.by_label).map(([k, v]: any) => (
            <div key={k} className="rounded-lg border border-edge bg-black/20 p-4">
              <div className="text-xs uppercase tracking-widest text-muted">{k}</div>
              <div className="num mt-1 text-2xl font-semibold">{v} words</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
