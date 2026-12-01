# Text-Analytics-Final

Does financial news tone predict stock returns? Six AI-chip names — NVDA, AMD,
AVGO, MU, TSM, INTC — two years of headlines, one honest answer.

**Result:** tone moves with price in the same week (+0.27) and carries no
information about the following week (−0.001). The long/short strategy built on
it loses 20.5% a year while the equal-weighted sector gains 38.2%.

## Layout

| Path | Contents |
|---|---|
| `scraper/newsspider/` | Scrapy project: GDELT backfill, publisher RSS, dedupe pipelines |
| `notebooks/` | The submission — 01 to 07, executed with outputs |
| `scripts/` | Headless twins of the notebooks, plus the dashboard export |
| `data/processed/` | Durable artefacts (committed) |
| `data/raw/` | Scraped raw material and PDF caches (gitignored) |
| `data/state/` | Incremental scraping state (committed) |
| `dashboard/` | Next.js viewer (reads `data/dashboard_data.json`) |

## Notebooks

| # | Notebook | What it shows |
|---|---|---|
| 01 | `01_collect` | Merging scraped + earlier corpus, ticker attribution, coverage |
| 02 | `02_score` | FinBERT scoring, incremental and checkpointed |
| 03 | `03_panel` | Prices, weekly aggregation, the ticker-week panel |
| 04 | `04_model` | Correlation, cross-sectional IC, long/short backtest |
| 05 | `05_confluence` | MA × sentiment rule, four states, word clouds, headline length |
| 06 | `06_disclosures` | House PTR scraping, most-traded tickers, buy/sell split |
| 07 | `07_summary` | The whole argument on one page |

All notebooks are executed and committed with their outputs, so they can be read
without running anything.

## Data

| File | Rows | Description |
|---|---|---|
| `news_scored.csv` | 50,814 | headline, source, url, ticker, FinBERT probabilities, sentiment |
| `news_raw.csv` | 46,140 | deduplicated corpus before scoring |
| `prices.csv` | 2,994 | 6 tickers, daily adjusted close |
| `panel.csv` | 624 | ticker-week: sentiment, headline count, weekly return |
| `disclosures.csv` | 1,147 | House trades: member, ticker, action, date, amount band |
| `dashboard_data.json` | — | everything the app needs, exported in one file |

## Reproducing

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# optional: refresh the news corpus
cd scraper
scrapy crawl headlines -a days=3          # going forward
scrapy crawl backfill -a start=2024-12-01 -a end=2025-11-30 -a window_days=7

# rebuild pipeline and dashboard
cd ..
python scripts/merge_a2.py
python scripts/score_batch.py
python scripts/build_panel.py
python scripts/scrape_disclosures.py 400
python scripts/export_dashboard.py
```

## Notes on the collection

- **GDELT** caps a response at 250 records and throttles by IP (~1 request per
  15 s from a single host). The spider therefore windows by date rather than
  fetching a year in one call; 71 of 312 windows were still lost to 429s.
- **Google News RSS** is disallowed by its `robots.txt` for `/rss/search`; the
  spider aborts rather than bypassing it. Publisher feeds are used instead.
- **Deduping** is a SHA-1 of the normalised headline plus URL, with state
  committed to git, so re-runs are incremental and survive a wiped runtime.
- **House disclosures** are PDFs behind a yearly ZIP index. Only `P` filings
  (periodic transaction reports) contain trades; amounts are ranges and the
  median lag between trade and filing is 25 days.

## Durability rules

1. `news_scored.csv` is append-only; never rewrite it.
2. `git pull` before a run, `git push` after one (`scripts/sync.sh`).
3. Write to `.tmp` then rename, so a killed process never truncates a file.
4. Pipeline takes ~2 minutes end to end once the crawl exists; only the crawl is
   slow and rate-limited.
