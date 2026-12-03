"""Export everything the dashboard needs into one JSON file.

The Next.js app reads this at build time; it never talks to the scrapers or the
model. Regenerating the dashboard is therefore a matter of re-running this file
after the pipeline has been refreshed.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
P = BASE / "data" / "processed"
OUT = BASE / "data" / "dashboard_data.json"

ORDER = ["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]

NAMES = {
    "NVDA": "NVIDIA",
    "AMD": "Advanced Micro Devices",
    "AVGO": "Broadcom",
    "MU": "Micron",
    "TSM": "TSMC",
    "INTC": "Intel",
}


def main():
    prices = pd.read_csv(P / "ohlcv.csv", parse_dates=["date"]).sort_values(["ticker", "date"])
    panel = pd.read_csv(P / "panel.csv", parse_dates=["week_end"]).sort_values(["ticker", "week_end"])
    scored = pd.read_csv(P / "news_scored.csv", parse_dates=["date"])
    disc = pd.read_csv(P / "disclosures.csv", parse_dates=["txn_date", "filed"])

    prices["ma20"] = prices.groupby("ticker").close.transform(lambda s: s.rolling(20).mean())
    prices["ma50"] = prices.groupby("ticker").close.transform(lambda s: s.rolling(50).mean())

    tickers = []
    for sym in ORDER:
        g = prices[prices.ticker == sym]
        g = g.dropna(subset=["ma50"])
        wk = panel[panel.ticker == sym]
        last = g.iloc[-1]
        tone = wk.sentiment.iloc[-1] if len(wk) else None
        above = bool(last.close > last.ma50)
        tone_pos = bool(tone is not None and tone > 0)

        if above and tone_pos:
            state = "aligned-positive"
        elif not above and not tone_pos:
            state = "aligned-negative"
        elif above:
            state = "trend-only"
        else:
            state = "tone-only"

        tickers.append({
            "symbol": sym,
            "name": NAMES.get(sym, sym),
            "last_close": round(float(last.close), 2),
            "ma50": round(float(last.ma50), 2),
            "above_ma50": above,
            "sentiment_week": None if tone is None else round(float(tone), 3),
            "tone_positive": tone_pos,
            "state": state,
            "news_weeks": int((wk.n_headlines > 0).sum()),
            "corr_same_week": round(float(wk.sentiment.corr(wk.ret_w)), 3) if len(wk) > 5 else None,
            "series": [
                {"date": d.strftime("%Y-%m-%d"),
                 "open": round(float(o), 2),
                 "high": round(float(h), 2),
                 "low": round(float(l), 2),
                 "close": round(float(c), 2),
                 "volume": int(v),
                 "ma50": round(float(m), 2)}
                for d, o, h, l, c, v, m in zip(g.date, g.open, g.high, g.low, g.close, g.volume, g.ma50)
            ],
            "weekly": [
                {"week": d.strftime("%Y-%m-%d"),
                 "sentiment": None if pd.isna(s) else round(float(s), 3),
                 "headlines": int(n),
                 "ret": None if pd.isna(r) else round(float(r), 4)}
                for d, s, n, r in zip(wk.week_end, wk.sentiment, wk.n_headlines, wk.ret_w)
            ],
        })

    recent = scored.sort_values("date", ascending=False).head(400)
    news = [
        {"date": r.date.strftime("%Y-%m-%d"),
         "ticker": r.ticker,
         "headline": r.clean_headline,
         "source": r.source,
         "sentiment": round(float(r.sentiment), 3)}
        for r in recent.itertuples()
    ]

    top = (disc.dropna(subset=["ticker"])
           .groupby(["ticker", "action"]).size().unstack(fill_value=0))
    top["total"] = top.sum(axis=1)
    top = top.sort_values("total", ascending=False).head(20)

    monthly = (disc.assign(month=disc.txn_date.dt.to_period("M").dt.to_timestamp())
               .pivot_table(index="month", columns="action", values="ticker", aggfunc="size")
               .fillna(0).astype(int).reset_index())
    monthly_rows = [
        {"month": r.month.strftime("%Y-%m"),
         "buy": int(getattr(r, "buy", 0)), "sell": int(getattr(r, "sell", 0))}
        for r in monthly.itertuples()
    ]

    disclosures = {
        "monthly": monthly_rows,
        "trades": int(len(disc)),
        "members": int(disc.member.nunique()),
        "median_lag_days": int(disc.lag_days.median()),
        "top": [
            {"ticker": t, "buy": int(r.get("buy", 0)), "sell": int(r.get("sell", 0)),
             "total": int(r["total"])}
            for t, r in top.iterrows()
        ],
    }

    # ---- narrative: term frequencies and headline length ----
    import re
    from collections import Counter

    STOP = {
        # generic english
        "with", "this", "that", "from", "after", "into", "than", "their", "they",
        "have", "has", "are", "was", "were", "its", "but", "not", "for", "and",
        "the", "you", "your", "our", "his", "her", "who", "why", "how", "what",
        "when", "where", "will", "would", "could", "should", "may", "might",
        "about", "over", "under", "more", "most", "some", "such", "very", "just",
        "now", "then", "here", "there", "still", "even", "much", "many", "best",
        "make", "made", "get", "gets", "one", "two", "new", "next", "back",
        # finance boilerplate
        "nvidia", "nvda", "amd", "broadcom", "avgo", "micron", "tsmc", "intel",
        "stock", "stocks", "shares", "share", "market", "markets", "said", "says",
        "year", "years", "week", "today", "company", "companies", "investors",
        "price", "prices", "trading", "trade", "report", "reports", "analyst",
    }

    def terms(frame, n=18):
        text = " ".join(frame.clean_headline.astype(str)).lower()
        words = [w for w in re.findall(r"[a-z]{4,}", text) if w not in STOP]
        return [{"term": w, "count": c} for w, c in Counter(words).most_common(n)]

    label = scored.sentiment_label.astype(str).str.lower()
    scored["words"] = scored.clean_headline.astype(str).str.split().str.len()

    def split_terms(n=12):
        pos_c = Counter(w for w in re.findall(r"[a-z]{4,}", " ".join(
            scored.loc[label == "positive", "clean_headline"].astype(str)).lower())
            if w not in STOP)
        neg_c = Counter(w for w in re.findall(r"[a-z]{4,}", " ".join(
            scored.loc[label == "negative", "clean_headline"].astype(str)).lower())
            if w not in STOP)
        total = pos_c + neg_c
        out = []
        for term, _ in total.most_common(n):
            p_, n_ = pos_c[term], neg_c[term]
            out.append({"term": term, "positive": p_, "negative": n_,
                        "lean": round((p_ - n_) / max(p_ + n_, 1), 2)})
        return out

    narrative = {
        "top_all": terms(scored),
        "term_split": split_terms(12),
        "top_positive": terms(scored[label == "positive"]),
        "top_negative": terms(scored[label == "negative"]),
        "labels": {
            k: int((label == k).sum()) for k in ["positive", "neutral", "negative"]
        },
        "length": {
            "by_label": {
                k: round(float(scored.loc[label == k, "words"].mean()), 2)
                for k in ["positive", "neutral", "negative"]
            },
            "histogram": [
                {"words": int(b), "n": int(c)}
                for b, c in scored["words"].clip(upper=30).value_counts().sort_index().items()
            ],
        },
    }

    # ---- evidence: IC, backtest, correlation ----
    panel = panel.sort_values(["ticker", "week_end"])
    panel["ret_next"] = panel.groupby("ticker").ret_w.shift(-1)
    q = panel.dropna(subset=["sentiment", "ret_next"])
    ics = [g.sentiment.rank().corr(g.ret_next.rank())
           for _, g in q.groupby("week_end") if len(g) >= 4]
    ic_mean = float(pd.Series(ics).mean())
    ic_t = float(pd.Series(ics).mean() / pd.Series(ics).std() * np.sqrt(len(ics)))

    rows = []
    for w, g in q.groupby("week_end"):
        if len(g) < 4:
            continue
        g = g.copy()
        g["r"] = g.sentiment.rank(ascending=False, method="first")
        rows.append({
            "week": w.strftime("%Y-%m-%d"),
            "ls": float(g[g.r <= 2].ret_next.mean() - g[g.r > len(g) - 2].ret_next.mean()),
            "ew": float(g.ret_next.mean()),
        })
    bt = pd.DataFrame(rows)
    curve = []
    ls_v, ew_v = 1.0, 1.0
    for r in bt.itertuples():
        ls_v *= 1 + r.ls
        ew_v *= 1 + r.ew
        curve.append({"week": r.week, "ls": round(ls_v, 4), "ew": round(ew_v, 4)})

    ics_series = [{"week": w.strftime("%Y-%m-%d"), "ic": round(float(v), 3)}
                  for w, v in zip(q.groupby("week_end").groups.keys(), ics)]

    evidence = {
        "ic_mean": round(ic_mean, 3),
        "ic_t": round(ic_t, 2),
        "ic_weeks": len(ics),
        "ic_series": ics_series,
        "ls_total": round(ls_v - 1, 3),
        "ew_total": round(ew_v - 1, 3),
        "curve": curve,
        "corr": {
            t: {
                "same": round(float(g.sentiment.corr(g.ret_w)), 3),
                "next": round(float(g.sentiment.corr(g.ret_next)), 3),
            }
            for t, g in panel.groupby("ticker")
        },
    }

    payload = {
        "generated_at": pd.Timestamp.utcnow().isoformat(timespec="seconds"),
        "window": {
            "prices": [prices.date.min().strftime("%Y-%m-%d"), prices.date.max().strftime("%Y-%m-%d")],
            "news": [scored.date.min().strftime("%Y-%m-%d"), scored.date.max().strftime("%Y-%m-%d")],
        },
        "headline": {
            "corr_same_week": round(float(panel.sentiment.corr(panel.ret_w)), 3),
            "corr_next_week": round(float(panel.sentiment.corr(panel.groupby("ticker").ret_w.shift(-1))), 3),
            "headlines": int(len(scored)),
            "ticker_weeks": int(len(panel)),
        },
        "tickers": tickers,
        "news": news,
        "disclosures": disclosures,
        "narrative": narrative,
        "evidence": evidence,
    }

    OUT.write_text(json.dumps(payload, indent=1))

    # copy for the Next.js app, so it is self-contained when deployed on its own
    app_copy = BASE / "dashboard" / "data" / "dashboard_data.json"
    app_copy.parent.mkdir(parents=True, exist_ok=True)
    app_copy.write_text(json.dumps(payload, indent=1))
    print(f"wrote {OUT} ({OUT.stat().st_size/1e6:.2f} MB)")
    print(f"tickers {len(tickers)} | news items {len(news)} | disclosure rows {len(disclosures['top'])}")


if __name__ == "__main__":
    main()
