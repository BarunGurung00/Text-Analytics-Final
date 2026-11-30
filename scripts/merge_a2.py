"""Merge the A2 corpus into the scraped corpus -> data/processed/news_raw.csv.

Mirrors notebooks/01_collect.ipynb so the notebook and the headless run cannot
diverge. A2's 31k headlines arrive already scored; they are re-scored here by
02_score so the whole panel comes from one model pass.
"""
import json
import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "news_raw.jl"
OUT = BASE / "data" / "processed" / "news_raw.csv"
A2_URL = "https://raw.githubusercontent.com/BarunGurung00/Text-Analytics-A2/main/news_scored.csv"

PATTERNS = {
    "NVDA": re.compile(r"\b(nvidia|nvda)\b", re.I),
    "AMD": re.compile(r"\b(amd|advanced micro devices)\b", re.I),
    "AVGO": re.compile(r"\b(broadcom|avgo)\b", re.I),
    "MU": re.compile(r"\b(micron|mu)\b", re.I),
    "TSM": re.compile(r"\b(tsmc|taiwan semiconductor)\b", re.I),
    "INTC": re.compile(r"\b(intel|intc)\b", re.I),
}


def attribute(title):
    for ticker, pattern in PATTERNS.items():
        if pattern.search(str(title)):
            return ticker
    return None


def normalise(title):
    title = re.sub(r"[^a-z0-9 ]", " ", str(title).lower())
    return re.sub(r"\s+", " ", title).strip()


def main():
    raw = pd.DataFrame([json.loads(line) for line in RAW.open(encoding="utf8")])
    raw["published"] = pd.to_datetime(raw["published"], errors="coerce", utc=True)
    raw = raw.rename(columns={"headline": "clean_headline"})

    a2 = pd.read_csv(A2_URL)
    a2["published"] = pd.to_datetime(a2["date"], utc=True)
    a2["ticker"] = a2["clean_headline"].map(attribute)
    a2["source"] = a2["source"].fillna("A2")

    cols = ["ticker", "published", "clean_headline", "source", "url"]
    combined = pd.concat([raw[cols], a2[cols]], ignore_index=True)
    combined = combined.dropna(subset=["ticker", "published", "clean_headline"])

    combined["key"] = combined["clean_headline"].map(normalise)
    before = len(combined)
    combined = combined.drop_duplicates("key").drop(columns="key").sort_values("published")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(OUT, index=False)

    print(f"scraped {len(raw):,} + a2 {len(a2):,} -> {before:,} merged -> {len(combined):,} unique")
    print(combined["ticker"].value_counts().to_string())
    print("window:", combined["published"].min().date(), "->", combined["published"].max().date())


if __name__ == "__main__":
    main()
