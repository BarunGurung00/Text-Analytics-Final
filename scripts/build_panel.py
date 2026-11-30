"""Prices + weekly panel. Mirrors notebooks/03_panel.ipynb."""
import numpy as np
import pandas as pd
import yfinance as yf
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PROC = BASE / "data" / "processed"
PRICES = PROC / "prices.csv"
PANEL = PROC / "panel.csv"
SCORED = PROC / "news_scored.csv"

TICKERS = ["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]
START, END = "2024-12-01", "2026-12-01"


def fetch_prices():
    if PRICES.exists():
        df = pd.read_csv(PRICES, parse_dates=["date"])
        print(f"[cached] {len(df):,} rows")
        return df

    frames = []
    for t in TICKERS:
        h = yf.download(t, start=START, end=END, progress=False, auto_adjust=True)
        if h.empty:
            print("no data for", t)
            continue
        if isinstance(h.columns, pd.MultiIndex):
            h.columns = h.columns.get_level_values(0)
        h = h.reset_index()
        h.columns = [str(c).lower().replace(" ", "_") for c in h.columns]
        h["ticker"] = t
        frames.append(h[["date", "close", "ticker"]])

    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None).dt.normalize()
    df = df.sort_values(["ticker", "date"])
    PROC.mkdir(parents=True, exist_ok=True)
    df.to_csv(PRICES, index=False)
    print(f"[fetched] {len(df):,} rows -> {PRICES}")
    return df


def weekly_returns(prices):
    out = []
    for t, g in prices.groupby("ticker"):
        w = (g.set_index("date")["close"]
             .resample("W-FRI").last()
             .dropna()
             .to_frame("close"))
        w["ret_w"] = np.log(w["close"]).diff()
        w["ticker"] = t
        w = w.reset_index().rename(columns={"date": "week_end"})
        out.append(w)
    return pd.concat(out, ignore_index=True)


def weekly_sentiment(scored):
    df = scored.copy()
    df["week_end"] = pd.to_datetime(df["date"]).dt.to_period("W-FRI").dt.end_time.dt.normalize()
    agg = (df.groupby(["ticker", "week_end"])
             .agg(sentiment=("sentiment", "mean"),
                  n_headlines=("sentiment", "size"),
                  pos_share=("sentiment_label", lambda s: (s == "positive").mean()),
                  neg_share=("sentiment_label", lambda s: (s == "negative").mean()))
             .reset_index())
    return agg


def main():
    prices = fetch_prices()
    rets = weekly_returns(prices)
    sent = weekly_sentiment(pd.read_csv(SCORED, parse_dates=["date"]))

    panel = rets.merge(sent, on=["ticker", "week_end"], how="left")
    panel = panel.sort_values(["ticker", "week_end"]).reset_index(drop=True)

    panel["has_news"] = panel["n_headlines"].fillna(0).astype(int)
    panel["n_headlines"] = panel["n_headlines"].fillna(0).astype(int)

    panel.to_csv(PANEL, index=False)

    print(f"\npanel: {len(panel):,} ticker-weeks -> {PANEL}")
    print(f"weeks: {panel.week_end.min().date()} -> {panel.week_end.max().date()}")
    print(f"weeks with news: {(panel.n_headlines > 0).mean():.1%}")
    print()
    cov = panel.groupby("ticker").agg(
        weeks=("ret_w", "size"),
        news_weeks=("n_headlines", lambda s: (s > 0).sum()),
        mean_headlines=("n_headlines", "mean"),
        mean_sent=("sentiment", "mean"),
        ann_vol=("ret_w", lambda s: s.std() * np.sqrt(52)),
    ).round(3)
    print(cov.to_string())
    print()
    print("corr(sentiment_t, ret_t)   :", round(panel.sentiment.corr(panel.ret_w), 3))
    print("corr(sentiment_t, ret_t+1) :", round(panel.sentiment.corr(panel.groupby("ticker").ret_w.shift(-1)), 3))


if __name__ == "__main__":
    main()
