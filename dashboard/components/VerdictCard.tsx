"use client";

import { STATE_LABEL, STATE_VERDICT, type Ticker } from "@/lib/types";

const TONE = {
  buy: "text-up border-up/40 bg-up/10",
  sell: "text-down border-down/40 bg-down/10",
  hold: "text-muted border-edge bg-white/5",
};

export default function VerdictCard({ ticker }: { ticker: Ticker }) {
  const verdict = STATE_VERDICT[ticker.state] ?? STATE_VERDICT["trend-only"];
  const dist = ((ticker.last_close / ticker.ma50 - 1) * 100).toFixed(1);
  const tone = ticker.sentiment_week;

  return (
    <div className="card p-5">
      <div className="flex items-start justify-between">
        <div>
          <div className="text-xs uppercase tracking-widest text-muted">Rule verdict</div>
          <div className={`mt-2 inline-flex items-center rounded-lg border px-4 py-1.5 text-2xl font-semibold ${TONE[verdict.tone]}`}>
            {verdict.label}
          </div>
        </div>
        <div className="text-right">
          <div className="text-xs uppercase tracking-widest text-muted">{STATE_LABEL[ticker.state]}</div>
          <div className="num mt-2 text-2xl font-semibold">${ticker.last_close.toFixed(2)}</div>
          <div className={`num text-xs ${ticker.above_ma50 ? "text-up" : "text-down"}`}>
            {ticker.above_ma50 ? "above" : "below"} 50d MA by {dist}%
          </div>
        </div>
      </div>

      <div className="mt-5 space-y-2 border-t border-edge pt-4 text-sm">
        <div className="flex justify-between">
          <span className="text-muted">close &gt; MA50</span>
          <span className={ticker.above_ma50 ? "text-up" : "text-down"}>
            {ticker.above_ma50 ? "yes" : "no"} · {ticker.last_close.toFixed(2)} vs {ticker.ma50.toFixed(2)}
          </span>
        </div>
        <div className="flex justify-between">
          <span className="text-muted">tone this week</span>
          <span className={ticker.tone_positive ? "text-up" : "text-down"}>
            {tone === null ? "no news" : `${tone > 0 ? "+" : ""}${tone.toFixed(3)}`}
          </span>
        </div>
      </div>

      <div className="mt-4 rounded-lg border border-edge bg-black/20 p-3 text-xs leading-relaxed text-muted">
        <span className="text-white/80">Track record:</span> both-bullish states earned
        +1.46% over the next 5 days, versus +1.44% for price above MA50 alone. The
        agreement adds no measurable edge.
      </div>
    </div>
  );
}
