"""Builds notebooks/06_disclosures.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 06 — What Congress discloses trading

A different kind of scraping entirely. The House Clerk publishes, for every
member, a yearly ZIP whose XML index lists each filing — member, type, date,
document ID. Filings of type **`P`** are Periodic Transaction Reports: the
individual trades a member made, with the ticker, the transaction date, the
action and a *range* for the amount.

This section exists for two reasons. It shows that the same Scrapy/requests
pipeline reaches government sources, not only news sites; and it gives a second,
independent view of the same six stocks.

Three limits worth stating before any chart:

- amounts are **bands** (\$1,001 – \$15,000), never exact figures
- filings are due within **45 days** of the trade, so this cannot be a live signal
- these are **transactions**, not holdings — you cannot reconstruct a portfolio
""")

code("""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
os.chdir(ROOT)

tr = pd.read_csv("data/processed/disclosures.csv", parse_dates=["txn_date", "filed"])
tr = tr.dropna(subset=["txn_date", "ticker"])

print(f"trades parsed      : {len(tr):,}")
print(f"members            : {tr.member.nunique()}")
print(f"distinct tickers   : {tr.ticker.nunique()}")
print(f"transaction window : {tr.txn_date.min().date()} -> {tr.txn_date.max().date()}")
print(f"median filing lag  : {tr.lag_days.median():.0f} days")
print()
print(tr.action.value_counts(normalize=True).mul(100).round(1).to_string())
""")

md("""
### Which stocks get traded most

Bars are split by direction, so a name that is bought and sold in equal measure
looks different from one that is only ever bought.
""")

code("""
TOP = 20
counts = tr.groupby(["ticker", "action"]).size().unstack(fill_value=0)
counts["total"] = counts.sum(axis=1)
counts = counts.sort_values("total", ascending=False).head(TOP)

fig, ax = plt.subplots(figsize=(12, 7))
counts[["buy", "sell"]].sort_values("buy").plot.barh(
    stacked=True, ax=ax, color={"buy": "tab:green", "sell": "tab:red"}, alpha=0.85)
ax.set_title(f"Most-traded tickers in disclosed transactions (top {TOP})")
ax.set_xlabel("transactions"); ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
print(counts.to_string())
""")

md("""
### Net direction

`buys − sells` per ticker. This is the chart people read as an opinion, which is
exactly why the caveat has to sit next to it: 30 buys and 28 sells is not the
same statement as 30 buys and 2 sells, even though both have 30 buys.
""")

code("""
counts["net"] = counts["buy"] - counts["sell"]
net = counts.sort_values("net")

fig, ax = plt.subplots(figsize=(12, 5))
ax.barh(net.index, net["net"],
        color=np.where(net["net"] >= 0, "tab:green", "tab:red"), alpha=0.85)
ax.axvline(0, color="black", lw=0.8)
ax.set_title("Net disclosed direction (buys minus sells)")
ax.set_xlabel("net transactions"); ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
""")

md("""
### When they trade

Transactions per month by direction. Clusters usually line up with market events
rather than with any scheduled disclosure rhythm.
""")

code("""
monthly = (tr.assign(month=tr.txn_date.dt.to_period("M").dt.to_timestamp())
           .pivot_table(index="month", columns="action", values="ticker", aggfunc="size")
           .fillna(0))

fig, ax = plt.subplots(figsize=(13, 4.5))
monthly.plot(ax=ax, color={"buy": "tab:green", "sell": "tab:red"}, lw=1.8)
ax.set_title("Disclosed transactions per month")
ax.set_ylabel("transactions"); ax.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
### Where the money went (roughly)

Amounts are bands, so this uses the midpoint. A \$1M–\$5M trade contributes \$3M.
It is an order-of-magnitude picture, not an accounting figure.
""")

code("""
value = (tr.groupby(["ticker", "action"])["amount_mid"].sum()
         .unstack(fill_value=0).sort_values("buy", ascending=False).head(15) / 1e6)

fig, ax = plt.subplots(figsize=(12, 6))
value[["buy", "sell"]].plot.barh(stacked=True, ax=ax,
                                 color={"buy": "tab:green", "sell": "tab:red"}, alpha=0.85)
ax.set_title("Disclosed value by ticker, midpoints of amount bands ($m)")
ax.set_xlabel("$ millions"); ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
""")

md("""
### The six names we model

Does Congress trade the same stocks this project follows? Ranked against our own
sentiment measure, for context rather than as a signal.
""")

code("""
ours = ["NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"]
panel = pd.read_csv("data/processed/panel.csv", parse_dates=["week_end"])

disclosed = (tr.groupby("ticker")
             .agg(trades=("action", "size"),
                  buys=("action", lambda s: (s == "buy").sum()),
                  sells=("action", lambda s: (s == "sell").sum()))
             .assign(net=lambda d: d.buys - d.sells))

all_rank = counts.copy()
all_rank["trade_rank"] = all_rank["total"].rank(ascending=False, method="min")
all_rank = all_rank[all_rank.index.isin(ours)]

sent = panel.groupby("ticker").sentiment.mean().round(3)

view = (all_rank.join(sent, how="left")
        .rename(columns={"total": "trades", "trade_rank": "rank_congress", "sentiment": "mean_sentiment"})
        [["trades", "buy", "sell", "net", "rank_congress", "mean_sentiment"]]
        .sort_values("trades", ascending=False))

print(view.to_string())
print()
print(f"of the top {TOP} most-traded names, {len(view)} are ours")
""")

code("""
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))

view[["buy", "sell"]].plot.bar(ax=ax[0], color={"buy": "tab:green", "sell": "tab:red"})
ax[0].set_title("Our six names: disclosed buys and sells")
ax[0].tick_params(axis="x", rotation=0); ax[0].grid(alpha=0.3, axis="y")

ax[1].scatter(view["trades"], view["mean_sentiment"], s=90, color="tab:blue")
for t, row in view.iterrows():
    ax[1].annotate(t, (row["trades"], row["mean_sentiment"]), fontsize=9,
                   xytext=(4, 4), textcoords="offset points")
ax[1].set_xlabel("disclosed trades"); ax[1].set_ylabel("our mean weekly sentiment")
ax[1].set_title("Disclosure activity vs news tone"); ax[1].grid(alpha=0.3)

plt.tight_layout()
""")

md("""
### What this section is, and isn't

It is a working demonstration that the same scraping approach reaches
government disclosures, and it produces a genuinely interesting descriptive
dataset: which names elected officials trade, in what direction, and how far the
disclosure lags the trade.

It is **not** an investment signal. The 45-day lag alone rules that out, and the
amount bands mean position sizes are unknown. The honest use is as a second,
independent lens on the same six stocks — one that happens to be legally
required to reveal itself, months after the fact.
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

out = Path("notebooks/06_disclosures.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
