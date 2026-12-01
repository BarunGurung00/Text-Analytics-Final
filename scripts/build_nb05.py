"""Builds notebooks/05_confluence.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 05 — Trend, tone, and the confluence rule

The idea is simple enough to explain in one slide: the **price** tells you which
way the stock is moving, the **news** tells you what the market is saying about
it. Either one alone is noisy. When they agree, the indication is supposed to be
stronger.

| Technical (price) | News (sentiment) | Indication |
|---|---|---|
| close above 50-day MA | tone positive | **BUY** |
| close below 50-day MA | tone negative | **SELL** |
| mixed | mixed | HOLD |

This notebook builds that rule and then asks the only question that matters:
does the agreement actually predict anything, or does it just describe the
present?
""")

code("""
import os, sys
from pathlib import Path

# notebooks may be launched from the repo root or from notebooks/
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
os.chdir(ROOT)
print("working directory:", Path.cwd())

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

prices = pd.read_csv("data/processed/prices.csv", parse_dates=["date"]).sort_values(["ticker", "date"])
scored = pd.read_csv("data/processed/news_scored.csv", parse_dates=["date"])

# ---- technical side: moving averages ----
g = prices.groupby("ticker")
prices["ma20"] = g["close"].transform(lambda s: s.rolling(20).mean())
prices["ma50"] = g["close"].transform(lambda s: s.rolling(50).mean())
prices["trend_up"] = prices["close"] > prices["ma50"]
prices["fwd5"] = g["close"].transform(lambda s: s.shift(-5) / s - 1)

# ---- news side: daily tone per ticker ----
daily_tone = (scored.groupby(["ticker", "date"])
              .agg(sentiment=("sentiment", "mean"),
                   headlines=("sentiment", "size"))
              .reset_index())
daily_tone["tone_pos"] = daily_tone["sentiment"] > 0

data = prices.merge(daily_tone, on=["ticker", "date"], how="left")
data = data.dropna(subset=["ma50", "fwd5", "tone_pos"]).copy()

print(f"{len(data):,} ticker-days | {data.date.min().date()} -> {data.date.max().date()}")
print(f"days with headlines: {(data.headlines > 0).mean():.1%}")
""")

md("""
### The four states

Every ticker-day falls into one of four buckets. The forward return is the next
five trading days, which is the holding period the rule implies.
""")

code("""
def bucket(row):
    if row.trend_up and row.tone_pos:
        return "1. both bullish"
    if not row.trend_up and not row.tone_pos:
        return "2. both bearish"
    if row.trend_up:
        return "3. trend up, tone negative"
    return "4. trend down, tone positive"

data["state"] = data.apply(bucket, axis=1)

summary = (data.groupby("state")
           .agg(days=("fwd5", "size"),
                mean_fwd5=("fwd5", "mean"),
                median_fwd5=("fwd5", "median"),
                hit_rate=("fwd5", lambda s: (s > 0).mean()))
           .round(4))
print(summary.to_string())
print()
print("mean 5-day return, %:")
print((summary["mean_fwd5"] * 100).round(2).to_string())
""")

code("""
fig, ax = plt.subplots(1, 2, figsize=(14, 4.5))

summary["mean_fwd5"].mul(100).plot.bar(ax=ax[0], color="tab:blue")
ax[0].set_title("Mean forward 5-day return by state")
ax[0].set_ylabel("%"); ax[0].tick_params(axis="x", rotation=20); ax[0].grid(alpha=0.3)

summary["hit_rate"].mul(100).plot.bar(ax=ax[1], color="tab:green")
ax[1].axhline(50, color="black", ls="--", lw=0.8)
ax[1].set_title("Share of days followed by a positive 5-day return")
ax[1].set_ylabel("%"); ax[1].tick_params(axis="x", rotation=20); ax[1].grid(alpha=0.3)

plt.tight_layout()
""")

md("""
### Does agreement add anything?

The honest test is not "is the bullish state positive" — the sector rose over the
whole sample, so almost everything is positive. The question is whether
**both signals together** beat **either signal alone**.
""")

code("""
rows = []
rows.append(("price > MA50 (technical alone)",
             data.loc[data.trend_up, "fwd5"].mean(),
             data.loc[data.trend_up, "fwd5"].gt(0).mean(),
             int(data.trend_up.sum())))
rows.append(("tone positive (news alone)",
             data.loc[data.tone_pos, "fwd5"].mean(),
             data.loc[data.tone_pos, "fwd5"].gt(0).mean(),
             int(data.tone_pos.sum())))
both = data[data.state == "1. both bullish"]
rows.append(("both bullish (confluence)",
             both.fwd5.mean(), both.fwd5.gt(0).mean(), len(both)))

comparison = pd.DataFrame(rows, columns=["signal", "mean_fwd5", "hit_rate", "days"]).set_index("signal")
print(comparison.round(4).to_string())
print()
print("in %:")
print((comparison[["mean_fwd5", "hit_rate"]] * 100).round(2).to_string())
""")

md("""
### Correlation, contemporaneous and forward

Per ticker this time, because a sector-level average can hide a name where the
relationship is different.
""")

code("""
weekly = pd.read_csv("data/processed/panel.csv", parse_dates=["week_end"]).sort_values(["ticker", "week_end"])
weekly["ret_next"] = weekly.groupby("ticker")["ret_w"].shift(-1)

corr = (weekly.groupby("ticker")
        .apply(lambda d: pd.Series({
            "corr_same_week": d.sentiment.corr(d.ret_w),
            "corr_next_week": d.sentiment.corr(d.ret_next),
            "news_weeks": int((d.n_headlines > 0).sum()),
        }), include_groups=False)
        .round(3))
print(corr.to_string())

fig, ax = plt.subplots(figsize=(9, 4))
corr[["corr_same_week", "corr_next_week"]].plot.bar(ax=ax, color=["tab:blue", "tab:orange"])
ax.axhline(0, color="black", lw=0.8)
ax.set_title("Sentiment vs return: same week, and the week after")
ax.set_ylabel("correlation"); ax.grid(alpha=0.3)
plt.tight_layout()
""")

md("""
### The narrative side

Repetition is not direction. "AI", "chip" and "earnings" dominate both the
positive and negative corpora, because they describe *what* the story is about
rather than which way it points. That makes word frequency a good visualisation
of the narrative and a poor trading signal — worth saying out loud rather than
implying otherwise.
""")

code("""
import re
from collections import Counter
from wordcloud import WordCloud, STOPWORDS

FIN_STOP = {
    "nvidia", "nvda", "amd", "broadcom", "avgo", "micron", "tsmc", "intel", "intc",
    "stock", "stocks", "market", "markets", "shares", "share", "price", "prices",
    "said", "says", "new", "one", "two", "will", "may", "could", "would", "also",
    "year", "years", "week", "today", "company", "companies", "investors",
    "analyst", "analysts", "trading", "trade", "business", "financial", "report",
    "reports", "reported", "according", "update", "breaking",
}
STOP = set(STOPWORDS).union(FIN_STOP)

def clean_for_cloud(text):
    text = re.sub(r"[^A-Za-z\\s]", " ", str(text))
    return " ".join(w.lower() for w in text.split() if len(w) > 2 and w.lower() not in STOP)

scored["sentiment_label"] = scored["sentiment_label"].astype(str).str.lower()
all_text = " ".join(scored["clean_headline"].map(clean_for_cloud))
pos_text = " ".join(scored.loc[scored.sentiment_label == "positive", "clean_headline"].map(clean_for_cloud))
neg_text = " ".join(scored.loc[scored.sentiment_label == "negative", "clean_headline"].map(clean_for_cloud))

def draw(text, title, ax, cmap):
    wc = WordCloud(width=800, height=400, background_color="white", colormap=cmap,
                   max_words=120, stopwords=STOP, collocations=False).generate(text)
    ax.imshow(wc, interpolation="bilinear"); ax.set_title(title, fontsize=13); ax.axis("off")

fig, axes = plt.subplots(1, 3, figsize=(22, 6.5))
draw(all_text, "All headlines", axes[0], "viridis")
draw(pos_text, "Positive headlines", axes[1], "Greens")
draw(neg_text, "Negative headlines", axes[2], "Reds")
plt.tight_layout()
""")

code("""
def top_terms(text, n=20):
    counts = Counter(w for w in text.split() if len(w) > 3)
    return counts.most_common(n)

print("top 15 overall")
print(", ".join(f"{w}({c})" for w, c in top_terms(all_text, 15)))
print()
print("top 15 positive")
print(", ".join(f"{w}({c})" for w, c in top_terms(pos_text, 15)))
print()
print("top 15 negative")
print(", ".join(f"{w}({c})" for w, c in top_terms(neg_text, 15)))
""")

md("""
### Headline length as a feature

A longer headline usually carries more substance than a bare ticker mention. It
costs nothing to test, and the result says whether "how much is said" adds
anything on top of "what is said".
""")

code("""
scored["words"] = scored["clean_headline"].astype(str).str.split().str.len()

by_label = scored.groupby("sentiment_label")["words"].agg(["mean", "median", "size"]).round(1)
print(by_label.to_string())

fig, ax = plt.subplots(1, 2, figsize=(13, 4))
scored["words"].clip(upper=40).plot.hist(bins=40, ax=ax[0], color="tab:blue", alpha=0.8)
ax[0].set_title("Headline length, words"); ax[0].set_xlabel("words"); ax[0].grid(alpha=0.3)

scored.boxplot(column="words", by="sentiment_label", ax=ax[1], grid=False)
ax[1].set_title("Headline length by FinBERT label"); ax[1].set_ylabel("words")
plt.suptitle(""); plt.tight_layout()
""")

md("""
### What this shows

The confluence rule is clean to explain and easy to compute, and the data answers
it unambiguously: **agreement is not additive**. The both-bullish state earns
about what the technical signal earns on its own, and the strongest state in the
sample is the one the rule would call a contradiction — trend down with positive
tone, i.e. a dip with improving coverage.

That is not a failure of implementation. It is what a mostly efficient market
does to a widely known rule: by the time both conditions are observable, the
information is already in the price.

The narrative side stays useful as a *description* — the word clouds and
frequencies show what the market is currently talking about, per name and per
week, which is what the dashboard presents. It is not a buy signal, and saying
so plainly is what separates this from a project that fitted noise.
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

out = Path("notebooks/05_confluence.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
