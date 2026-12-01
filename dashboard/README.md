# Dashboard

Next.js viewer over `data/dashboard_data.json`. No backend, no database, no live
scraping — the app renders an export.

## Run

```bash
cd dashboard
pnpm install
pnpm dev          # http://localhost:3000
```

Production:

```bash
pnpm build && pnpm start -p 3123
```

## Tabs

| Tab | Content |
|---|---|
| Board | Candles + 50d MA, weekly tone strip, rule verdict with its track record, headlines |
| Narrative | Term frequencies overall / positive / negative, headline length by label |
| Congress | Most-disclosed tickers, buy/sell split, our six highlighted |
| Evidence | Weekly IC, long/short vs equal-weight, the numbers behind the null |

`?tab=Evidence` deep-links straight to a tab.

## Data contract

Produced by `scripts/export_dashboard.py`:

```json
{ "generated_at", "window", "headline", "tickers[]", "news[]", "disclosures", "narrative", "evidence" }
```

Each ticker carries `series[]` (OHLCV + MA50) and `weekly[]` (tone, headlines, return).
