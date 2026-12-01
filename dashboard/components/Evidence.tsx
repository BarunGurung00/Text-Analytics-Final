"use client";

import {
  Bar, BarChart, CartesianGrid, Cell, Line, LineChart, ReferenceLine,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

type Props = {
  evidence: any;
  headline: { corr_same_week: number; corr_next_week: number; headlines: number; ticker_weeks: number };
};

export default function Evidence({ evidence, headline }: Props) {
  const ic = evidence.ic_series as { week: string; ic: number }[];

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {[
          ["corr, same week", `+${headline.corr_same_week.toFixed(2)}`],
          ["corr, next week", headline.corr_next_week.toFixed(3)],
          ["cross-sectional IC", `${evidence.ic_mean.toFixed(3)} (t ${evidence.ic_t})`],
          ["long/short", `${(evidence.ls_total * 100).toFixed(1)}%`],
        ].map(([k, v]) => (
          <div key={k} className="card p-4">
            <div className="text-xs uppercase tracking-widest text-muted">{k}</div>
            <div className="num mt-1 text-2xl font-semibold">{v}</div>
          </div>
        ))}
      </div>

      <div className="card p-5">
        <div className="mb-1 text-sm font-medium">Weekly information coefficient</div>
        <div className="mb-4 text-xs text-muted">
          Rank correlation between tone and next-week return, per week. A working signal
          would sit visibly above zero.
        </div>
        <div style={{ height: 220 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={ic} margin={{ top: 4, right: 8, left: -22, bottom: 0 }}>
              <CartesianGrid stroke="#161c28" vertical={false} />
              <XAxis dataKey="week" tick={false} axisLine={{ stroke: "#1e2635" }} />
              <YAxis domain={[-1, 1]} tick={{ fill: "#5f6b7d", fontSize: 10 }} axisLine={false} />
              <ReferenceLine y={0} stroke="#2b3648" />
              <Tooltip
                contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
              />
              <Bar dataKey="ic" isAnimationActive={false}>
                {ic.map((d, i) => (
                  <Cell key={i} fill={d.ic >= 0 ? "#2dd4a7" : "#f2637c"} fillOpacity={0.8} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card p-5">
        <div className="mb-1 text-sm font-medium">Growth of $1: sentiment long/short vs the sector</div>
        <div className="mb-4 text-xs text-muted">
          Long the two most positive names, short the two most negative, weekly.
        </div>
        <div style={{ height: 260 }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={evidence.curve} margin={{ top: 4, right: 12, left: -18, bottom: 0 }}>
              <CartesianGrid stroke="#161c28" vertical={false} />
              <XAxis dataKey="week" tick={{ fill: "#5f6b7d", fontSize: 10 }} minTickGap={60} axisLine={{ stroke: "#1e2635" }} />
              <YAxis tick={{ fill: "#5f6b7d", fontSize: 10 }} axisLine={false} />
              <ReferenceLine y={1} stroke="#2b3648" strokeDasharray="3 3" />
              <Tooltip
                contentStyle={{ background: "#121722", border: "1px solid #1e2635", borderRadius: 8, fontSize: 12 }}
              />
              <Line type="monotone" dataKey="ew" stroke="#5b8cff" dot={false} strokeWidth={2} isAnimationActive={false} name="equal weight" />
              <Line type="monotone" dataKey="ls" stroke="#f2637c" dot={false} strokeWidth={2} isAnimationActive={false} name="long/short" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
