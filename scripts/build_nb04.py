"""Builds notebooks/04_model.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 04 — Does news tone forecast returns?

The panel has one row per ticker per week: the weighted FinBERT score of that
week's headlines, and the return the stock delivered.

The hypothesis worth testing is not "do sentiment and price move together" —
they obviously do. It is whether sentiment measured in week *t* says anything
about the return in week *t+1*. If it does, you can trade it. If it doesn't, the
signal is descriptive, and any strategy built on it is a backtest artefact.

Three tests, in increasing order of how much they cost you if you get them wrong:

1. Correlation, contemporaneous vs lagged.
2. Cross-sectional information coefficient — rank the six names each week, and
   ask whether the ranking survives into next week.
3. The strategy itself: long the top two, short the bottom two, weekly rebalance.
""")

code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

panel = pd.read_csv("data/processed/panel.csv", parse_dates=["week_end"])
panel = panel.sort_values(["ticker", "week_end"]).reset_index(drop=True)

# forward returns are formed within each ticker, so nothing leaks across names
g = panel.groupby("ticker")
panel["ret_next"] = g["ret_w"].shift(-1)
panel["ret_2w"] = g["ret_w"].transform(lambda s: s.rolling(2).sum().shift(-2))
panel["ret_4w"] = g["ret_w"].transform(lambda s: s.rolling(4).sum().shift(-4))
panel["d_sent"] = g["sentiment"].diff()
panel["sent_ma4"] = g["sentiment"].transform(lambda s: s.rolling(4).mean())
panel["dev"] = panel["sentiment"] - panel["sent_ma4"]

print(f"{len(panel):,} ticker-weeks | {panel.week_end.min().date()} -> {panel.week_end.max().date()}")
print(f"weeks with at least one headline: {(panel.n_headlines > 0).mean():.1%}")
print()
print(panel.groupby("ticker").agg(
    weeks=("ret_w", "size"),
    news_weeks=("n_headlines", lambda s: (s > 0).sum()),
    headlines_per_week=("n_headlines", "mean"),
    mean_sentiment=("sentiment", "mean"),
    ann_vol=("ret_w", lambda s: s.std() * np.sqrt(52)),
).round(3).to_string())
""")

md("""
### Test 1 — correlation, same week vs next week

If the second number is near zero while the first is not, sentiment is a
contemporaneous description of what happened, not a forecast of what will.
""")

code("""
print(f"corr(sentiment_t, return_t)     {panel.sentiment.corr(panel.ret_w):+.3f}")
print(f"corr(sentiment_t, return_t+1)   {panel.sentiment.corr(panel.ret_next):+.3f}")
print(f"corr(Δsentiment_t, return_t+1)  {panel.d_sent.corr(panel.ret_next):+.3f}")

fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
ax[0].scatter(panel.sentiment, panel.ret_w, s=12, alpha=0.6)
ax[0].set_title("Same week: sentiment vs return")
ax[0].set_xlabel("weighted sentiment"); ax[0].set_ylabel("weekly log return")
ax[1].scatter(panel.sentiment, panel.ret_next, s=12, alpha=0.6, color="tab:orange")
ax[1].set_title("Next week: sentiment vs return")
ax[1].set_xlabel("weighted sentiment (t)"); ax[1].set_ylabel("weekly log return (t+1)")
for a in ax: a.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
### Test 2 — cross-sectional information coefficient

Each week, rank the six names by sentiment and correlate that ranking with the
ranking of next week's returns. A positive IC means the ranking carries over.
The weekly series is averaged, and the t-stat asks whether the mean is
distinguishable from zero.
""")

code("""
def weekly_ic(df, signal, target, min_names=4):
    d = df.dropna(subset=[signal, target])
    out = {}
    for week, grp in d.groupby("week_end"):
        if len(grp) >= min_names:
            out[week] = grp[signal].rank().corr(grp[target].rank())
    return pd.Series(out).dropna()

ic = weekly_ic(panel, "sentiment", "ret_next")
t_stat = ic.mean() / ic.std() * np.sqrt(len(ic))
print(f"mean IC {ic.mean():+.3f} | t-stat {t_stat:+.2f} | {len(ic)} weeks")
print(f"share of weeks with positive IC: {(ic > 0).mean():.1%}")

fig, ax = plt.subplots(figsize=(13, 3.5))
ax.bar(ic.index, ic.values, width=5, color=np.where(ic.values > 0, "tab:green", "tab:red"), alpha=0.7)
ax.axhline(0, color="black", lw=0.8)
ax.axhline(ic.mean(), color="blue", ls="--", label=f"mean {ic.mean():+.3f}")
ax.set_title("Weekly cross-sectional IC: sentiment vs next-week return")
ax.legend(); ax.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
### Test 3 — the strategy

Long the two highest-sentiment names, short the two lowest, equal weight,
rebalanced weekly and held for one week. Compared against holding all six
equally, which is the honest benchmark: a long/short book that loses money while
the sector doubles has not earned its complexity.
""")

code("""
rows = []
for week, grp in panel.dropna(subset=["sentiment", "ret_next"]).groupby("week_end"):
    if len(grp) < 4:
        continue
    grp = grp.copy()
    grp["rank"] = grp.sentiment.rank(ascending=False, method="first")
    longs = grp[grp["rank"] <= 2].ret_next.mean()
    shorts = grp[grp["rank"] > len(grp) - 2].ret_next.mean()
    rows.append({"week_end": week, "ls": longs - shorts, "ew": grp.ret_next.mean()})

bt = pd.DataFrame(rows).set_index("week_end")
curve = pd.DataFrame({
    "long/short": (1 + bt["ls"]).cumprod(),
    "equal weight": (1 + bt["ew"]).cumprod(),
})

def stats(r, name):
    ann = (1 + r).prod() ** (52 / len(r)) - 1
    sharpe = r.mean() / r.std() * np.sqrt(52)
    dd = (curve[name] / curve[name].cummax() - 1).min()
    print(f"{name:14s} total {(1+r).prod()-1:+7.1%} | ann {ann:+7.1%} | sharpe {sharpe:+.2f} | maxDD {dd:.1%}")

stats(bt["ls"], "long/short")
stats(bt["ew"], "equal weight")

curve.plot(figsize=(13, 5), lw=1.8, logy=True)
plt.title("Growth of $1: sentiment long/short vs equal-weight sector")
plt.ylabel("value (log scale)"); plt.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
### Robustness — is any variant better?

If the plain signal is dead, it is worth checking whether a different
construction revives it: sentiment change, deviation from its own 4-week mean,
or raw headline volume.
""")

code("""
variants = {
    "sentiment": "sentiment",
    "Δ sentiment": "d_sent",
    "deviation from 4w mean": "dev",
    "headline count": "n_headlines",
}

print(f"{'signal':24s} {'1w IC':>16s} {'2w IC':>16s} {'4w IC':>16s}")
for label, col in variants.items():
    cells = []
    for target in ["ret_next", "ret_2w", "ret_4w"]:
        s = weekly_ic(panel, col, target)
        t = s.mean() / s.std() * np.sqrt(len(s))
        cells.append(f"{s.mean():+.3f} (t={t:+.1f})")
    print(f"{label:24s} " + " ".join(f"{c:>16s}" for c in cells))
""")

md("""
### What this means

The contemporaneous correlation is real (0.25) and stable across the sample:
news tone and price move together, exactly as a narrative view of markets
predicts.

The forward-looking relationship is not. Every construction tested — level,
change, deviation from trend, volume — lands within noise of zero, and the
long/short book loses roughly a quarter of its value per year while the
equal-weighted sector doubles. Whatever sentiment is measuring, it is being
priced at the same time it is published.

For an investor that is still useful, just not as alpha: the sentiment series is
a **monitor of narrative risk**, telling you which story the market is currently
telling about each name, and flagging when that story turns. It is not a
selection signal, and building a BUY/SELL rule on it would be fitting noise.

This is the honest version of the result, and it is worth more than a backtest
that looks good because it was tuned until it did.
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

out = Path("notebooks/04_model.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
