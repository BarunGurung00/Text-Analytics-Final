"""Builds notebooks/01_collect.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 01 — Collecting and consolidating headlines

Two sources feed the panel:

| Source | Window | What it gives |
|---|---|---|
| `data/raw/news_raw.jl` | Dec 2024 – Nov 2025 | Scrapy backfill (GDELT) |
| A2 corpus on GitHub | Dec 2025 – Nov 2026 | 31,151 headlines already scored with FinBERT |

This notebook merges them into one deduplicated table, attributes each headline to a
ticker, and checks whether every name in the basket has enough coverage to be ranked.
""")

code("""
import json, os, re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/news_raw.jl")
OUT = Path("data/processed/news_raw.csv")
A2_URL = "https://raw.githubusercontent.com/BarunGurung00/Text-Analytics-A2/main/news_scored.csv"

rows = [json.loads(line) for line in RAW.open(encoding="utf8")] if RAW.exists() else []
raw = pd.DataFrame(rows)

# Standalone fallback: no raw jsonl, but a processed corpus is already on disk.
if raw.empty and OUT.exists():
    raw = pd.read_csv(OUT, parse_dates=["published"])
    print(f"[fallback] raw scrape absent, using {OUT}")

# Last resort: only the scored corpus exists. Rebuild the raw frame from it.
if raw.empty:
    scored_path = Path("data/processed/news_scored.csv")
    if not scored_path.exists():
        raise FileNotFoundError("no news data found and nothing to download")
    raw = pd.read_csv(scored_path, parse_dates=["date"]).rename(
        columns={"date": "published", "headline": "clean_headline"})
    raw["source"] = raw.get("source", "scored")
    print(f"[fallback] rebuilding corpus frame from {scored_path}")
print("scraped rows:", f"{len(raw):,}")
if len(raw):
    raw["published"] = pd.to_datetime(raw["published"], errors="coerce", utc=True)
    print(raw["ticker"].value_counts().to_string())
    print("window:", raw["published"].min().date(), "->", raw["published"].max().date())
""")

md("""
### Attribution

The scraped feeds are market-wide, so a headline is assigned to the first company it
names. Word boundaries matter here: bare `MU` would otherwise match "must", and `INTC`
would match "intact".
""")

code("""
PATTERNS = {
    "NVDA": re.compile(r"\\b(nvidia|nvda)\\b", re.I),
    "AMD": re.compile(r"\\b(amd|advanced micro devices)\\b", re.I),
    "AVGO": re.compile(r"\\b(broadcom|avgo)\\b", re.I),
    "MU": re.compile(r"\\b(micron|mu)\\b", re.I),
    "TSM": re.compile(r"\\b(tsmc|taiwan semiconductor)\\b", re.I),
    "INTC": re.compile(r"\\b(intel|intc)\\b", re.I),
}

def attribute(title):
    for ticker, pattern in PATTERNS.items():
        if pattern.search(str(title)):
            return ticker
    return None

def normalise(title):
    title = re.sub(r"[^a-z0-9 ]", " ", str(title).lower())
    return re.sub(r"\\s+", " ", title).strip()

print(attribute("Nvidia beats estimates as demand surges"))
print(attribute("Intel must cut costs, analysts say"))
print(attribute("Micron ships HBM3E to hyperscalers"))
""")

md("""
### Merging the two corpora

A2 rows arrive without a ticker, so the same attribution runs over them. Duplicates are
removed on the normalised headline — the same story is often syndicated by several
outlets, and counting it twice would inflate whichever week it lands in.
""")

code("""
a2 = pd.read_csv(A2_URL, parse_dates=["date"])
a2 = a2.rename(columns={"date": "published"})
a2["published"] = pd.to_datetime(a2["published"], utc=True)
a2["source"] = a2.get("source", "A2")
a2["ticker"] = a2["clean_headline"].map(attribute)
a2["url"] = a2.get("url", "")

a2 = a2[["ticker", "published", "clean_headline", "source", "url"]]
raw = raw.rename(columns={"headline": "clean_headline"})
raw = raw[["ticker", "published", "clean_headline", "source", "url"]]

combined = pd.concat([raw, a2], ignore_index=True)
combined = combined.dropna(subset=["ticker", "published", "clean_headline"])

combined["key"] = combined["clean_headline"].map(normalise)
before = len(combined)
combined = combined.drop_duplicates("key").drop(columns="key")
combined = combined.sort_values("published").reset_index(drop=True)

print(f"merged {before:,} rows -> {len(combined):,} unique headlines")
print(f"dropped {before - len(combined):,} duplicates ({(before-len(combined))/before:.1%})")
""")

md("""
### Coverage check

Before ranking six names against each other, each one needs enough headlines that a
weekly average is meaningful. Anything under ~500 headlines for the year is too sparse
to rank and should be dropped from the basket.
""")

code("""
counts = (combined.groupby("ticker")
          .agg(headlines=("clean_headline", "size"),
               first=("published", "min"),
               last=("published", "max"))
          .sort_values("headlines", ascending=False))
counts["per_week"] = (counts["headlines"] / ((counts["last"] - counts["first"]).dt.days / 7)).round(1)
print(counts.to_string())
""")

code("""
monthly = (combined.assign(month=combined["published"].dt.to_period("M"))
           .pivot_table(index="month", columns="ticker", values="clean_headline", aggfunc="size")
           .fillna(0).astype(int))
print(monthly.tail(14).to_string())

ax = monthly.plot(figsize=(14, 5), lw=1.5)
ax.set_title("Headlines per ticker per month")
ax.set_ylabel("headlines")
ax.grid(alpha=0.3)
""")

md("""
### Persisting

Written atomically — a killed kernel leaves the previous CSV intact rather than a
half-written one. The file is committed, so the durable copy lives in git and not in
whatever runtime produced it.
""")

code("""
OUT.parent.mkdir(parents=True, exist_ok=True)
tmp = OUT.with_suffix(".csv.tmp")
combined.to_csv(tmp, index=False)
os.replace(tmp, OUT)

print(f"saved {len(combined):,} rows -> {OUT}")
print(combined["ticker"].value_counts().to_string())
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

out = Path("notebooks/01_collect.ipynb")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
