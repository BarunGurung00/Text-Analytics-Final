"""Builds notebooks/07_summary.ipynb - markdown-only wrap-up."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


md("""
# 07 — Summary

## The question

Does the tone of financial news carry information about the returns of the stocks
it is about? Six names, two years, one test.

## What was built

| Stage | Tool | Output |
|---|---|---|
| News collection | Scrapy: GDELT API (history) + 4 publisher RSS feeds (daily) | 42,369 articles |
| News scoring | FinBERT (`ProsusAI/finbert`) on MPS, 480 headlines/sec | 50,814 scored |
| Deduplication | SHA-1 of normalised headline + URL, state committed to git | 46,140 unique |
| Market data | yfinance, adjusted closes, 6 tickers | 2,994 daily rows |
| Aggregation | weekly (`W-FRI`) ticker panel | 624 ticker-weeks |
| Disclosures | House Clerk yearly ZIP → XML index → PTR PDFs | 1,147 trades, 54 members |

## What was tested

1. **Contemporaneous correlation** — does tone move with the same week's return?
2. **Cross-sectional information coefficient** — does ranking six names by tone
   survive into next week?
3. **Backtest** — long the two most positive, short the two most negative, weekly.
4. **Confluence** — price above its 50-day MA *and* tone positive, against each
   signal alone.
5. **Robustness** — sentiment change, deviation from a 4-week mean, headline
   volume, 2- and 4-week horizons.

## What came back

| Test | Result |
|---|---|
| corr(tone, same week) | **+0.27** |
| corr(tone, next week) | **−0.001** |
| Cross-sectional IC (1 week) | −0.004 (t = −0.1, 101 weeks) |
| Long/short backtest | −20.5% p.a., Sharpe −0.35 |
| Equal-weight sector | +38.2% p.a., Sharpe +0.95 |
| Confluence (both bullish) | +1.46% per 5 days |
| Price above MA50 alone | +1.44% per 5 days |

The contemporaneous relationship is real and stable across every name. The
forward-looking one is not: it disappears at every horizon, in every
construction, and the strategy built on it loses money while the sector doubles.

## What that means

News tone is **priced when it is published**. By the time a headline is readable,
the move it describes has already happened, so a rule that waits for both the
trend and the tone to agree is buying confirmation, not information.

The honest deliverable is therefore not a trading signal. It is:

- a **measurement** — a reproducible pipeline that turns 50,000 headlines into a
  weekly, per-ticker, comparable tone series;
- a **negative result** with enough power to be worth stating — 624 ticker-weeks,
  101 weekly cross-sections, and no forward information;
- a **narrative monitor** — which is what the dashboard shows: what the market is
  currently saying about each name, side by side with price, explicitly not a
  recommendation.

## Why the negative result is the valuable part

A backtest can be made to look good by tuning until it does. The test here was
specified before the data was split, replicated on a corpus twice as large, and
failed both times in the same way. That is a finding. A system that claims to
predict six large-cap stocks from headlines should be able to survive being
lagged by one week.

## Limitations

- **Headlines only.** No article bodies, so nuance inside the story is invisible
  to the model.
- **Six names, two years.** Enough for a panel, not enough for strong claims
  about the wider market.
- **Coverage holes.** 71 of 312 GDELT windows were lost to API rate limiting, so
  parts of 2025 are thinner than others.
- **Disclosures lag.** Median 25 days between trade and filing; amounts are
  bands, not figures.
- **Single model.** FinBERT is well suited to financial text but is still one
  model; a different scorer would move the levels, though not the timing result.

## What the dashboard shows

Three panels, all reading one exported JSON:

1. **Price and trend** — close against the 50-day MA, with the current state.
2. **Narrative** — weekly tone per name, word clouds, and the most frequent terms
   of the week. Description, not prediction.
3. **Congress** — which tickers are most disclosed, buy/sell split, and how the
   six names rank. A second, independent lens on the same stocks.
""")

nb = {
    "cells": [
        {"cell_type": kind, "metadata": {}, "source": src.splitlines(keepends=True)}
        for kind, src in CELLS
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "name": "python3", "language": "python"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out = Path("notebooks/07_summary.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
