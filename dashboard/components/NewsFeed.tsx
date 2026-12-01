"use client";

import type { NewsItem } from "@/lib/types";

export default function NewsFeed({ items }: { items: NewsItem[] }) {
  return (
    <div className="card flex h-[360px] flex-col">
      <div className="flex items-center justify-between border-b border-edge px-4 py-3">
        <div className="text-xs uppercase tracking-widest text-muted">Latest headlines</div>
        <div className="text-xs text-muted">{items.length} shown</div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto">
        {items.map((n, i) => (
          <div key={i} className="border-b border-edge/60 px-4 py-2.5 last:border-0">
            <div className="flex items-start gap-2">
              <span
                className={`mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full ${
                  n.sentiment > 0.15 ? "bg-up" : n.sentiment < -0.15 ? "bg-down" : "bg-muted"
                }`}
              />
              <div className="min-w-0">
                <div className="truncate text-[13px] leading-snug text-white/90">{n.headline}</div>
                <div className="num mt-1 text-[11px] text-muted">
                  {n.date} · {n.source || "wire"} · {n.sentiment > 0 ? "+" : ""}
                  {n.sentiment.toFixed(2)}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
