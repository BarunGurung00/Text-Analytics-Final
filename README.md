# Text-Analytics-Final

News-driven equity signals across six AI-chip names: NVDA, AMD, AVGO, MU, TSM, INTC.

Scrape headlines and prices, score the text with FinBERT, aggregate to a weekly
panel, test whether sentiment carries information about next-week returns, turn
that into a long/short ranking rule, and surface it in a dashboard.

## Layout

| Path | What lives there |
|---|---|
| `scraper/` | Scrapy project (`newsspider`) — RSS + HTML news |
| `notebooks/` | Collection, scoring, prices, modelling |
| `data/processed/` | Durable artefacts (committed) |
| `data/state/` | Incremental-scraping state (committed) |
| `data/raw/` | HTML caches and raw jsonl (gitignored) |
| `dashboard/` | Next.js viewer |
| `slides/` | Final presentation |

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then add your keys
```

## Data flow

```
scrape -> dedupe -> FinBERT score -> weekly panel -> panel regression
       -> rank-based long/short backtest -> dashboard_data.json -> Next.js
```

## Durability rules

1. `news_scored.csv` is **append-only**. Never rewrite it.
2. `git pull` before a run, `git push` after one.
3. `scripts/sync.sh` does both in one step.
4. Write to `.tmp` then rename, so a killed process never truncates a CSV.

## Window and basket

- Prices and news: 2 years, Dec 2024 - Nov 2026.
- Basket: NVDA, AMD, AVGO, MU, TSM, INTC (pending per-ticker recall check).
- Cap: 100 headlines per ticker per day.
