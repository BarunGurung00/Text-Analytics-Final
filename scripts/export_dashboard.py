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

NAMES = {
    "NVDA": "NVIDIA",
    "AMD": "AMD",
    "AVGO": "Broadcom",
    "MU": "Micron",
    "TSM": "TSMC",
    "INTC": "Intel",
}


def main():
    prices = pd.read_csv(P / "prices.csv", parse_dates=["date"]).sort_values(["ticker", "date"])
    panel = pd.read_csv(P / "panel.csv", parse_dates=["week_end"]).sort_values(["ticker", "week_end"])
    scored = pd.read_csv(P / "news_scored.csv", parse_dates=["date"])
    disc = pd.read_csv(P / "disclosures.csv", parse_dates=["txn_date", "filed"])

    prices["ma20"] = prices.groupby("ticker").close.transform(lambda s: s.rolling(20).mean())
    prices["ma50"] = prices.groupby("ticker").close.transform(lambda s: s.rolling(50).mean())

    tickers = []
    for sym, g in prices.groupby("ticker"):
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
                 "close": round(float(c), 2),
                 "ma50": round(float(m), 2)}
                for d, c, m in zip(g.date, g.close, g.ma50)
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

    disclosures = {
        "trades": int(len(disc)),
        "members": int(disc.member.nunique()),
        "median_lag_days": int(disc.lag_days.median()),
        "top": [
            {"ticker": t, "buy": int(r.get("buy", 0)), "sell": int(r.get("sell", 0)),
             "total": int(r["total"])}
            for t, r in top.iterrows()
        ],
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
    }

    OUT.write_text(json.dumps(payload, indent=1))
    print(f"wrote {OUT} ({OUT.stat().st_size/1e6:.2f} MB)")
    print(f"tickers {len(tickers)} | news items {len(news)} | disclosure rows {len(disclosures['top'])}")


if __name__ == "__main__":
    main()
