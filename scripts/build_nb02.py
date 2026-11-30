"""Builds notebooks/02_score.ipynb (one-off generator)."""
import json
from pathlib import Path

CELLS = []


def md(text):
    CELLS.append(("markdown", text.strip("\n")))


def code(text):
    CELLS.append(("code", text.strip("\n")))


md("""
# 02 — Scoring headlines with FinBERT

`01_collect.ipynb` leaves a merged, deduplicated corpus in
`data/processed/news_raw.csv`. This notebook turns each headline into a
three-way sentiment distribution using FinBERT (`ProsusAI/finbert`), a BERT
model further pre-trained on financial filings and newswires.

Scoring is **incremental**: anything already present in
`data/processed/news_scored.csv` is skipped, so the notebook can be re-run
after the crawler adds more rows and it only pays for the new ones.

Environment: `pip install transformers torch` (the first run downloads ~440 MB
of model weights, once).
""")

code("""
import os, time
from pathlib import Path

import pandas as pd

RAW = Path("data/processed/news_raw.csv")
OUT = Path("data/processed/news_scored.csv")
FALLBACK = Path("data/raw/news_raw.jl")

raw = pd.read_csv(RAW, parse_dates=["published"]) if RAW.exists() else pd.DataFrame()
if raw.empty:
    import json
    raw = pd.DataFrame([json.loads(l) for l in FALLBACK.open(encoding="utf8")])
    raw["published"] = pd.to_datetime(raw["published"], errors="coerce", utc=True)

raw = raw.dropna(subset=["published", "clean_headline"]).reset_index(drop=True)
raw["key"] = raw["url"].fillna("") + "|" + raw["clean_headline"].str.lower().str.strip()

done = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame()
if not done.empty:
    done["key"] = done["url"].fillna("") + "|" + done["clean_headline"].str.lower().str.strip()
    todo = raw[~raw["key"].isin(set(done["key"]))].reset_index(drop=True)
else:
    todo = raw

print(f"corpus        : {len(raw):,} headlines")
print(f"already scored: {len(done):,}")
print(f"to score      : {len(todo):,}")
if len(todo):
    print(todo["ticker"].value_counts().to_string())
""")

md("""
### Model

`ProsusAI/finbert` returns a softmax over positive / neutral / negative. The
scalar used downstream is `P(pos) − P(neg)`, so a neutral headline scores near
zero instead of being forced to a polarity.

Scoring runs in batches of 32 on whatever accelerator is available — CUDA on
Colab, MPS on Apple silicon, CPU otherwise. Headlines are far shorter than
FinBERT's 512-token limit, so truncation is a formality.
""")

code("""
import torch
from transformers import pipeline

device = 0 if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else -1)
print("device:", "cuda" if device == 0 else "mps" if device == "mps" else "cpu")

finbert = pipeline(
    "sentiment-analysis",
    model="ProsusAI/finbert",
    tokenizer="ProsusAI/finbert",
    device=device,
    truncation=True,
    max_length=512,
)

sample = todo["clean_headline"].head(16).tolist() or ["Nvidia beats estimates"]
t0 = time.time()
finbert(sample, batch_size=16)
per_item = (time.time() - t0) / len(sample)
print(f"{per_item*1000:.0f} ms/headline  ->  {len(todo)/max(per_item,1e-9)/60:.0f} min for {len(todo):,} rows")
""")

md("""
### Scoring loop

Checkpoints every 500 headlines to an atomic write, so an interrupted run keeps
everything scored so far. Re-running the cell picks up where it stopped.
""")

code("""
BATCH = 32
CHECKPOINT = 500
base = done.drop(columns=["key"], errors="ignore") if not done.empty else pd.DataFrame()

def flush(records, n_total):
    frame = pd.DataFrame(records)
    combined = pd.concat([base, frame], ignore_index=True) if len(base) else frame
    tmp = OUT.with_suffix(".csv.tmp")
    combined.to_csv(tmp, index=False)
    os.replace(tmp, OUT)
    print(f"  checkpoint: {n_total:,} rows written")

records, n_total = [], len(base)
t_start = time.time()

for start in range(0, len(todo), BATCH):
    chunk = todo.iloc[start:start + BATCH]
    texts = chunk["clean_headline"].astype(str).str[:512].tolist()
    try:
        preds = finbert(texts, batch_size=BATCH)
    except Exception as exc:
        print("batch failed, skipping:", exc)
        continue

    for row, pred in zip(chunk.itertuples(), preds):
        label = pred["label"].lower()
        s = float(pred["score"])
        if label == "positive":
            pp, pn = s, 0.0
        elif label == "negative":
            pp, pn = 0.0, s
        else:
            pp, pn = 0.0, 0.0

        records.append({
            "date": row.published.date().isoformat(),
            "headline": row.clean_headline,
            "clean_headline": row.clean_headline,
            "source": row.source,
            "url": row.url,
            "ticker": row.ticker,
            "sentiment_label": label,
            "p_pos": pp,
            "p_neg": pn,
            "p_neu": 1 - s,
            "sentiment": pp - pn,
            "relevance": 1.0,
        })
        n_total += 1

    if len(records) >= CHECKPOINT:
        flush(records, n_total)
        base = pd.concat([base, pd.DataFrame(records)], ignore_index=True)
        records = []

    if start % (BATCH * 20) == 0:
        rate = (start + len(chunk)) / max(time.time() - t_start, 1e-9)
        print(f"{start + len(chunk):>6,}/{len(todo):,}  {rate:.1f}/s  "
              f"eta {(len(todo) - start - len(chunk)) / max(rate, 1e-9) / 60:.0f} min")

if records:
    flush(records, n_total)
print(f"done: {n_total:,} rows in {time.time() - t_start:.0f}s")
""")

md("""
### Result

The distribution should be neutral-heavy — that is the expected signature of a
financial newswire, where most items are informational rather than evaluative.
""")

code("""
scored = pd.read_csv(OUT, parse_dates=["date"])

print(f"rows: {len(scored):,} | window: {scored.date.min().date()} -> {scored.date.max().date()}")
print()
print(scored["sentiment_label"].value_counts(normalize=True).mul(100).round(1).to_string())
print()
print(f"scalar range: {scored.sentiment.min():+.2f} .. {scored.sentiment.max():+.2f}")
print()
print("per ticker:")
print(scored.groupby("ticker").agg(headlines=("sentiment", "size"),
                                   mean_sentiment=("sentiment", "mean")).round(3).to_string())
""")

code("""
# A quick sanity read: the most positive and most negative rows.
# If these look wrong, the labels are wrong and nothing downstream is worth running.
print("most positive")
print(scored.nlargest(3, "sentiment")[["date", "ticker", "clean_headline", "sentiment"]].to_string(index=False))
print("\\nmost negative")
print(scored.nsmallest(3, "sentiment")[["date", "ticker", "clean_headline", "sentiment"]].to_string(index=False))
""")

md("""
### Next

`news_scored.csv` now holds every headline with its probabilities. The next
notebook aggregates it to a weekly per-ticker panel and joins prices — that
panel is what the model is estimated on.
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

out = Path("notebooks/02_score.ipynb")
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf8")
print("wrote", out, len(CELLS), "cells")
