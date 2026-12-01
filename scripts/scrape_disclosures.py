"""Scrape House periodic transaction reports (PTRs) and extract trades.

Source: disclosures-clerk.house.gov
  1. yearly index ZIP -> XML (member, filing type, date, DocID)
  2. PTR PDF per DocID -> text -> (ticker, action, transaction date, amount band)

Only `P` filings are transaction reports; the rest are annual reports, candidate
filings and amendments. PDFs are cached under data/raw/house/pdfs so the parse
step can be re-run without re-downloading.
"""
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw" / "house"
PDFS = RAW / "pdfs"
OUT = BASE / "data" / "processed" / "disclosures.csv"

INDEX_YEARS = [2025, 2026]
PDF_URL = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{year}/{docid}.pdf"
UA = "text-analytics-final/1.0 (academic project)"

TXN = re.compile(r"\b([PS])\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})\s+\$([\d,]+)\s*-\s*\$([\d,]+)")
TICK = re.compile(r"\(([A-Z][A-Z0-9.\-]{0,5})\)")


def load_index():
    rows = []
    for year in INDEX_YEARS:
        path = RAW / f"{year}FD.xml"
        if not path.exists():
            print(f"missing {path}")
            continue
        root = ET.parse(path).getroot()
        for m in root.findall("Member"):
            d = {c.tag: (c.text or "").strip() for c in m}
            if d.get("FilingType") != "P":
                continue
            d["index_year"] = year
            rows.append(d)
    df = pd.DataFrame(rows)
    df["filed"] = pd.to_datetime(df["FilingDate"], format="%m/%d/%Y", errors="coerce")
    df["member"] = (df["First"].str.strip() + " " + df["Last"].str.strip()).str.strip()
    return df[["member", "StateDst", "filed", "DocID", "index_year"]].rename(
        columns={"StateDst": "state_district", "DocID": "doc_id"})


def download(doc_id, year):
    PDFS.mkdir(parents=True, exist_ok=True)
    path = PDFS / f"{doc_id}.pdf"
    if path.exists() and path.stat().st_size > 1000:
        return path
    req = urllib.request.Request(PDF_URL.format(year=year, docid=doc_id), headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            path.write_bytes(r.read())
        time.sleep(0.25)
        return path
    except Exception as exc:
        print(f"  download failed {doc_id}: {exc}")
        return None


def parse_pdf(path):
    import pdfplumber

    trades = []
    try:
        with pdfplumber.open(path) as pdf:
            text = "\n".join((p.extract_text() or "") for p in pdf.pages)
    except Exception as exc:
        print(f"  parse failed {path.name}: {exc}")
        return trades

    lines = [ln.strip() for ln in text.splitlines()]
    for i, line in enumerate(lines):
        for m in TXN.finditer(line):
            action, txn_date, _, low, high = m.groups()
            asset = line[: m.start()].strip()

            ticker = None
            for probe in [line[m.end():], *(lines[i + 1: i + 3] if i + 1 < len(lines) else [])]:
                hit = TICK.search(probe or "")
                if hit:
                    ticker = hit.group(1)
                    break

            trades.append({
                "ticker": ticker,
                "action": "buy" if action == "P" else "sell",
                "txn_date": txn_date,
                "amount_low": int(low.replace(",", "")),
                "amount_high": int(high.replace(",", "")),
                "asset": asset[:120],
            })
    return trades


def main(limit=400):
    index = load_index()
    index = index.sort_values("filed", ascending=False).head(limit)
    print(f"PTRs to process: {len(index)}")

    rows = []
    for n, rec in enumerate(index.itertuples(), 1):
        path = download(rec.doc_id, rec.index_year)
        if not path:
            continue
        for t in parse_pdf(path):
            t.update({"member": rec.member, "state_district": rec.state_district,
                      "filed": rec.filed.date().isoformat()})
            rows.append(t)
        if n % 25 == 0:
            print(f"  {n}/{len(index)} filings, {len(rows)} trades", flush=True)

    df = pd.DataFrame(rows)
    if df.empty:
        print("no trades parsed")
        return

    df["txn_date"] = pd.to_datetime(df["txn_date"], format="%m/%d/%Y", errors="coerce")
    df["filed"] = pd.to_datetime(df["filed"], errors="coerce")
    df["amount_mid"] = (df["amount_low"] + df["amount_high"]) / 2
    df["lag_days"] = (df["filed"] - df["txn_date"]).dt.days

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)

    print(f"\ntrades: {len(df):,} | filings: {df.member.nunique()} members")
    print(f"with ticker: {df.ticker.notna().mean():.1%}")
    print(f"date range: {df.txn_date.min().date()} -> {df.txn_date.max().date()}")
    print(f"median disclosure lag: {df.lag_days.median():.0f} days")
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main(limit=int(sys.argv[1]) if len(sys.argv) > 1 else 400)
