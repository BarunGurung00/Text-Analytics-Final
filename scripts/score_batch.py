"""Batch scorer - same logic as notebooks/02_score.ipynb, runnable headless.

Reads data/raw/news_raw.jl, skips anything already in data/processed/news_scored.csv,
scores the rest with FinBERT and checkpoints atomically.
"""
import json
import os
import time
from pathlib import Path

import pandas as pd
import torch
from transformers import pipeline

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "news_raw.jl"
MERGED = BASE / "data" / "processed" / "news_raw.csv"
OUT = BASE / "data" / "processed" / "news_scored.csv"
BATCH = 32
CHECKPOINT = 2000


def load_raw():
    if MERGED.exists():
        df = pd.read_csv(MERGED, parse_dates=["published"])
        df["headline"] = df["clean_headline"]
    else:
        rows = [json.loads(line) for line in RAW.open(encoding="utf8")]
        df = pd.DataFrame(rows)
        df["headline"] = df["headline"]
    df["published"] = pd.to_datetime(df["published"], errors="coerce", utc=True)
    df = df.dropna(subset=["published", "headline"]).reset_index(drop=True)
    df["key"] = df["url"].fillna("") + "|" + df["headline"].str.lower().str.strip()
    return df


def main():
    raw = load_raw()
    done = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame()
    if not done.empty:
        done["key"] = done["url"].fillna("") + "|" + done["clean_headline"].str.lower().str.strip()
        todo = raw[~raw["key"].isin(set(done["key"]))].reset_index(drop=True)
    else:
        todo = raw

    print(f"corpus {len(raw):,} | scored {len(done):,} | todo {len(todo):,}", flush=True)
    if todo.empty:
        return

    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else -1)
    print("device:", device, flush=True)
    finbert = pipeline(
        "sentiment-analysis",
        model="ProsusAI/finbert",
        tokenizer="ProsusAI/finbert",
        device=device,
        truncation=True,
        max_length=512,
    )

    base = done.drop(columns=["key"], errors="ignore") if not done.empty else pd.DataFrame()
    records = []
    n_total = len(base)
    t0 = time.time()

    for start in range(0, len(todo), BATCH):
        chunk = todo.iloc[start:start + BATCH]
        texts = chunk["headline"].astype(str).str[:512].tolist()
        try:
            preds = finbert(texts, batch_size=BATCH)
        except Exception as exc:
            print("batch failed:", exc, flush=True)
            continue

        for row, pred in zip(chunk.itertuples(), preds):
            label, s = pred["label"].lower(), float(pred["score"])
            pp = s if label == "positive" else 0.0
            pn = s if label == "negative" else 0.0
            records.append({
                "date": row.published.date().isoformat(),
                "headline": row.headline,
                "clean_headline": row.headline,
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
            frame = pd.DataFrame(records)
            combined = pd.concat([base, frame], ignore_index=True) if len(base) else frame
            tmp = OUT.with_suffix(".csv.tmp")
            combined.to_csv(tmp, index=False)
            os.replace(tmp, OUT)
            base = combined
            records = []
            rate = (start + len(chunk)) / max(time.time() - t0, 1e-9)
            print(f"  {start+len(chunk):>6,}/{len(todo):,}  {rate:.0f}/s", flush=True)

    if records:
        frame = pd.DataFrame(records)
        combined = pd.concat([base, frame], ignore_index=True) if len(base) else frame
        tmp = OUT.with_suffix(".csv.tmp")
        combined.to_csv(tmp, index=False)
        os.replace(tmp, OUT)

    print(f"done: {n_total:,} rows in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
