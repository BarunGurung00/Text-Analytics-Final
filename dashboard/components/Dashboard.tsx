"use client";

import { useMemo, useState } from "react";
import PriceChart from "./PriceChart";
import SentimentStrip from "./SentimentStrip";
import VerdictCard from "./VerdictCard";
import NewsFeed from "./NewsFeed";
import Congress from "./Congress";
import Evidence from "./Evidence";
import Narrative from "./Narrative";
import type { Dataset } from "@/lib/types";

const TABS = ["Board", "Narrative", "Congress", "Evidence"] as const;
const RANGES = [
  { label: "1M", days: 30 },
  { label: "3M", days: 90 },
  { label: "6M", days: 182 },
  { label: "1Y", days: 365 },
  { label: "ALL", days: 9999 },
];

export default function Dashboard({ data, initialTab = "Board" }: { data: Dataset; initialTab?: string }) {
  const [tab, setTab] = useState<(typeof TABS)[number]>(
    (TABS as readonly string[]).includes(initialTab) ? (initialTab as any) : "Board"
  );
  const [symbol, setSymbol] = useState(data.tickers[0]?.symbol ?? "NVDA");
  const [range, setRange] = useState("3M");
  const [showMa, setShowMa] = useState(true);
  const [showTone, setShowTone] = useState(true);

  const ticker = data.tickers.find((t) => t.symbol === symbol) ?? data.tickers[0];

  const series = useMemo(() => {
    const days = RANGES.find((r) => r.label === range)?.days ?? 90;
    const cutoff = new Date(Date.now() - days * 864e5).toISOString().slice(0, 10);
    const cut = ticker.series.filter((d) => d.date >= cutoff);
    return cut.length > 2 ? cut : ticker.series.slice(-days);
  }, [ticker, range]);

  const toneWeeks = useMemo(() => {
    const days = RANGES.find((r) => r.label === range)?.days ?? 90;
    const cutoff = new Date(Date.now() - days * 864e5).toISOString().slice(0, 10);
    return ticker.weekly.filter((w) => w.week >= cutoff);
  }, [ticker, range]);

  const headlines = useMemo(
    () => data.news.filter((n) => n.ticker === symbol).slice(0, 40),
    [data.news, symbol]
  );

  return (
    <div className="mx-auto max-w-[1400px] px-6 py-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">
            News tone &amp; the AI-chip complex
          </h1>
          <p className="mt-1 text-sm text-muted">
            {data.headline.headlines.toLocaleString()} headlines · {data.headline.ticker_weeks} ticker-weeks ·
            {" "}{data.window.prices[0]} → {data.window.prices[1]}
          </p>
        </div>
        <div className="flex gap-6 text-right">
          <div>
            <div className="text-[11px] uppercase tracking-widest text-muted">corr same week</div>
            <div className="num text-lg text-up">+{data.headline.corr_same_week.toFixed(2)}</div>
          </div>
          <div>
            <div className="text-[11px] uppercase tracking-widest text-muted">corr next week</div>
            <div className="num text-lg text-down">{data.headline.corr_next_week.toFixed(3)}</div>
          </div>
        </div>
      </header>

      <nav className="mt-6 flex gap-1 border-b border-edge">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`-mb-px border-b-2 px-4 py-2 text-sm transition-colors ${
              tab === t ? "border-accent text-white" : "border-transparent text-muted hover:text-white/80"
            }`}
          >
            {t}
          </button>
        ))}
      </nav>

      {tab === "Board" && (
        <section className="mt-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap gap-2">
              {data.tickers.map((t) => (
                <button
                  key={t.symbol}
                  onClick={() => setSymbol(t.symbol)}
                  className={`pill border ${
                    t.symbol === symbol
                      ? "border-accent bg-accent/15 text-white"
                      : "border-edge text-muted hover:text-white"
                  }`}
                >
                  {t.symbol}
                </button>
              ))}
            </div>
            <div className="flex items-center gap-2">
              <div className="flex overflow-hidden rounded-md border border-edge">
                {RANGES.map((r) => (
                  <button
                    key={r.label}
                    onClick={() => setRange(r.label)}
                    className={`px-3 py-1 text-xs ${
                      range === r.label ? "bg-white/10 text-white" : "text-muted hover:text-white"
                    }`}
                  >
                    {r.label}
                  </button>
                ))}
              </div>
              <button
                onClick={() => setShowMa((v) => !v)}
                className={`pill border ${showMa ? "border-accent/60 text-white" : "border-edge text-muted"}`}
              >
                MA50
              </button>
              <button
                onClick={() => setShowTone((v) => !v)}
                className={`pill border ${showTone ? "border-accent/60 text-white" : "border-edge text-muted"}`}
              >
                Sentiment
              </button>
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
            <div className="card overflow-hidden p-3">
              <div className="mb-2 flex items-center justify-between px-1">
                <div className="text-sm font-medium">
                  {ticker.symbol} <span className="text-muted">· {ticker.name}</span>
                </div>
                <div className="num text-xs text-muted">
                  {series[0]?.date} → {series[series.length - 1]?.date}
                </div>
              </div>
              <PriceChart data={series} showMa={showMa} />
              {showTone && (
                <div className="mt-2 border-t border-edge pt-2">
                  <div className="mb-1 px-1 text-[11px] uppercase tracking-widest text-muted">
                    weekly tone
                  </div>
                  <SentimentStrip data={toneWeeks} />
                </div>
              )}
            </div>

            <div className="space-y-4">
              <VerdictCard ticker={ticker} />
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-[1fr_360px]">
            <div className="card p-5">
              <div className="text-sm font-medium">What this page is</div>
              <p className="mt-2 text-sm leading-relaxed text-muted">
                A monitor of news tone against price. Tone and price move together in the
                same week; tone does not lead price into the next week. The verdict above
                reports what the rule says now, together with what that rule has actually
                earned.
              </p>
            </div>
            <NewsFeed items={headlines} />
          </div>
        </section>
      )}

      {tab === "Narrative" && (
        <section className="mt-5">
          <Narrative data={data.narrative} />
        </section>
      )}

      {tab === "Congress" && (
        <section className="mt-5">
          <Congress data={data.disclosures} />
        </section>
      )}

      {tab === "Evidence" && (
        <section className="mt-5">
          <Evidence evidence={data.evidence} headline={data.headline} />
        </section>
      )}

      <footer className="mt-8 flex flex-wrap items-center justify-between gap-2 border-t border-edge pt-4 text-[11px] text-muted">
        <div>
          {data.headline.headlines.toLocaleString()} headlines · 6 tickers ·
          FinBERT (ProsusAI) · GDELT + publisher RSS + House disclosures
        </div>
        <div className="num">generated {data.generated_at}</div>
      </footer>
    </div>
  );
}
