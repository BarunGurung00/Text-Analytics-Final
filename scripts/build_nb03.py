"""Builds notebooks/03_panel.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 03 — Prices and the weekly panel

Everything so far has been about text. This notebook brings in the market side
and joins the two.

The unit is the **ticker-week**: one row per stock per week, carrying the week's
close, its log return, the mean FinBERT score of that week's headlines, and how
many headlines there were. Every later test — correlation, information
coefficient, the confluence rule, the backtest — runs on this table.

Weekly rather than daily because news volume is lumpy: a quiet Tuesday and a
busy Thursday would make daily sentiment very noisy, while a week averages out
to something a person would actually call "the tone this week".
""")

code("""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
os.chdir(ROOT)

TICKERS = ["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]
START, END = "2024-12-01", "2026-12-01"
""")

md("""
### Prices

Daily closes from yfinance, adjusted for splits and dividends. Cached to
`data/processed/prices.csv` so the notebook does not re-download on every run.
""")

code("""
prices_path = Path("data/processed/prices.csv")
if prices_path.exists():
    prices = pd.read_csv(prices_path, parse_dates=["date"])
    print(f"[cached] {len(prices):,} rows")
else:
    import yfinance as yf
    frames = []
    for t in TICKERS:
        h = yf.download(t, start=START, end=END, progress=False, auto_adjust=True)
        if isinstance(h.columns, pd.MultiIndex):
            h.columns = h.columns.get_level_values(0)
        h = h.reset_index()
        h.columns = [str(c).lower().replace(" ", "_") for c in h.columns]
        h["ticker"] = t
        frames.append(h[["date", "close", "ticker"]])
    prices = pd.concat(frames, ignore_index=True)
    prices["date"] = pd.to_datetime(prices["date"]).dt.tz_localize(None).dt.normalize()
    prices.sort_values(["ticker", "date"]).to_csv(prices_path, index=False)
    print(f"[fetched] {len(prices):,} rows")

print(prices.groupby("ticker").agg(days=("close", "size"),
                                   first=("date", "min"),
                                   last=("date", "max"),
                                   low=("close", "min"),
                                   high=("close", "max")).to_string())
""")

md("""
### Weekly returns

Resampled to weeks ending Friday. Log returns rather than simple returns,
because they add up across weeks, which matters once we look at 2- and 4-week
horizons.
""")

code("""
frames = []
for ticker, grp in prices.groupby("ticker"):
    w = grp.set_index("date")["close"].resample("W-FRI").last().dropna().to_frame("close")
    w["ret_w"] = np.log(w["close"]).diff()
    w["ticker"] = ticker
    frames.append(w.reset_index().rename(columns={"date": "week_end"}))

weekly_px = pd.concat(frames, ignore_index=True)
print(f"{len(weekly_px):,} ticker-weeks")
print(weekly_px.groupby("ticker").ret_w.agg(["count", "mean", "std"]).round(4).to_string())
""")

md("""
### Weekly tone

Headlines are grouped by ticker and by the week their publication date falls in.
Mean sentiment is the quantity used everywhere downstream; `n_headlines` is kept
because a week built from two headlines should not be trusted the same as a week
built from two hundred.
""")

code("""
scored = pd.read_csv("data/processed/news_scored.csv", parse_dates=["date"])
scored["week_end"] = scored["date"].dt.to_period("W-FRI").dt.end_time.dt.normalize()

weekly_tone = (scored.groupby(["ticker", "week_end"])
               .agg(sentiment=("sentiment", "mean"),
                    n_headlines=("sentiment", "size"),
                    pos_share=("sentiment_label", lambda s: (s == "positive").mean()),
                    neg_share=("sentiment_label", lambda s: (s == "negative").mean()))
               .reset_index())

print(f"{len(weekly_tone):,} ticker-weeks with news")
print(weekly_tone.groupby("ticker").agg(weeks=("sentiment", "size"),
                                        mean_sent=("sentiment", "mean"),
                                        headlines=("n_headlines", "mean")).round(3).to_string())
""")

md("""
### The join

Left join on prices, so every trading week exists even when no headline was
published. Those weeks keep `n_headlines = 0` rather than inheriting last week's
tone — carrying sentiment forward would manufacture agreement between sentiment
and price that was never observed.
""")

code("""
panel = weekly_px.merge(weekly_tone, on=["ticker", "week_end"], how="left")
panel["n_headlines"] = panel["n_headlines"].fillna(0).astype(int)
panel = panel.sort_values(["ticker", "week_end"]).reset_index(drop=True)

panel_path = Path("data/processed/panel.csv")
panel.to_csv(panel_path, index=False)

print(f"panel: {len(panel):,} ticker-weeks -> {panel_path}")
print(f"weeks: {panel.week_end.min().date()} -> {panel.week_end.max().date()}")
print(f"weeks with news: {(panel.n_headlines > 0).mean():.1%}")
print()
print(panel.groupby("ticker").agg(weeks=("ret_w", "size"),
                                  news_weeks=("n_headlines", lambda s: (s > 0).sum()),
                                  headlines_per_week=("n_headlines", "mean"),
                                  ann_vol=("ret_w", lambda s: s.std() * np.sqrt(52))).round(3).to_string())
""")

md("""
### First look

Before any modelling: does tone move with the same week's return, and does it
move with the next week's?
""")

code("""
panel["ret_next"] = panel.groupby("ticker").ret_w.shift(-1)

print(f"corr(sentiment_t, return_t)    {panel.sentiment.corr(panel.ret_w):+.3f}")
print(f"corr(sentiment_t, return_t+1)  {panel.sentiment.corr(panel.ret_next):+.3f}")

fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
ax[0].scatter(panel.sentiment, panel.ret_w, s=12, alpha=0.6)
ax[0].set_title("Same week"); ax[0].set_xlabel("sentiment"); ax[0].set_ylabel("weekly log return")
ax[1].scatter(panel.sentiment, panel.ret_next, s=12, alpha=0.6, color="tab:orange")
ax[1].set_title("Next week"); ax[1].set_xlabel("sentiment (t)"); ax[1].set_ylabel("return (t+1)")
for a in ax: a.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
The right-hand panel is the one that matters. A cloud with no slope is the
honest starting point for everything that follows — and, as notebooks 04 and 05
confirm, it stays that way once the tests get stricter.
""")

nb = {
    "cells": [
        {
            "cell_type": kind,
            "metadata": {},
            "source": src.splitlines(keepends=True),
            **({"outputs": [], "execution_count": None} if kind == "code" else {}),
        }
        for kind, src in CELLS
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "name": "python3", "language": "python"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out = Path("notebooks/03_panel.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
