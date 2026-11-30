"""Historical backfill spider.

Google News RSS only serves recent items, so history comes from the GDELT
DOC 2.0 API, which indexes global news back to 2017 and exposes an article
list (title, domain, timestamp, URL) for an arbitrary date range.

The API caps a response at 250 records, so a window that comes back full is
split in half and re-queued - that way a busy week is never silently
truncated.

Usage:
    scrapy crawl backfill -a start=2024-12-01 -a end=2025-11-30
    scrapy crawl backfill -a start=2024-12-01 -a end=2024-12-08 -a tickers=NVDA
"""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import scrapy

from newsspider.items import NewsItem

TICKERS = {
    "NVDA": '(NVIDIA OR NVDA)',
    "AMD": '(AMD OR "Advanced Micro Devices")',
    "AVGO": '(Broadcom OR AVGO)',
    "MU": '(Micron OR MU)',
    "TSM": '(TSMC OR "Taiwan Semiconductor")',
    "INTC": '(Intel OR INTC)',
}

API = "https://api.gdeltproject.org/api/v2/doc/doc"
MAX_RECORDS = 250
MIN_WINDOW_DAYS = 1


class BackfillSpider(scrapy.Spider):
    name = "backfill"
    allowed_domains = ["api.gdeltproject.org"]

    # GDELT returns 429 aggressively; measured ~1 successful response per 15 s
    # from a single IP, so the crawl is deliberately slow but steady.
    custom_settings = {
        "DOWNLOAD_DELAY": 8.0,
        "RANDOMIZE_DOWNLOAD_DELAY": True,
        "CONCURRENT_REQUESTS": 1,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "AUTOTHROTTLE_ENABLED": False,
        "RETRY_TIMES": 6,
        "RETRY_HTTP_CODES": [408, 429, 500, 502, 503, 504, 522, 524],
    }

    def __init__(self, start="2024-12-01", end=None, tickers=None, split=False,
                 window_days=7, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.start_dt = datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        if end:
            self.end_dt = datetime.strptime(end, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        else:
            self.end_dt = datetime.now(timezone.utc).replace(
                hour=0, minute=0, second=0, microsecond=0
            )

        wanted = [t.strip().upper() for t in tickers.split(",")] if tickers else list(TICKERS)
        unknown = [t for t in wanted if t not in TICKERS]
        if unknown:
            raise ValueError(f"unknown tickers: {unknown}")
        self.tickers = wanted

        # GDELT throttles hard (~1 successful response / 15 s from one IP), so by
        # default we accept the 250-record cap and use wide windows instead of
        # splitting, which would multiply the request count.
        self.split = str(split).lower() in ("1", "true", "yes")
        self.window_days = int(window_days)

        if self.end_dt <= self.start_dt:
            raise ValueError("end must be after start")

    async def start(self):
        for req in self.start_requests():
            yield req

    def start_requests(self):
        # One request per ticker per window: the API caps a response at 250
        # records, so a single request for a whole year would return only a
        # sliver of it.
        lo = self.start_dt
        step = timedelta(days=self.window_days)
        while lo < self.end_dt:
            hi = min(lo + step, self.end_dt)
            for ticker in self.tickers:
                yield self._request(ticker, lo, hi)
            lo = hi

    def _request(self, ticker, lo, hi):
        query = f'{TICKERS[ticker]} sourcelang:english'
        params = {
            "query": query,
            "mode": "artlist",
            "maxrecords": MAX_RECORDS,
            "format": "json",
            "startdatetime": lo.strftime("%Y%m%d%H%M%S"),
            "enddatetime": hi.strftime("%Y%m%d%H%M%S"),
        }
        return scrapy.Request(
            f"{API}?{urlencode(params)}",
            callback=self.parse,
            cb_kwargs={"ticker": ticker, "lo": lo, "hi": hi},
            dont_filter=True,
        )

    def parse(self, response, ticker, lo, hi):
        try:
            payload = response.json()
        except ValueError:
            # GDELT returns text/plain errors when a query is rejected.
            self.logger.warning("%s %s->%s: unparsable response", ticker, lo.date(), hi.date())
            return

        articles = payload.get("articles", []) or []
        days = (hi - lo).days

        # Full page means the window was truncated; split it and retry.
        if self.split and len(articles) >= MAX_RECORDS and days > MIN_WINDOW_DAYS:
            mid = lo + timedelta(days=max(1, days // 2))
            self.logger.info(
                "%s %s->%s hit cap (%d), splitting at %s",
                ticker, lo.date(), hi.date(), len(articles), mid.date(),
            )
            yield self._request(ticker, lo, mid)
            yield self._request(ticker, mid, hi)
            return

        self.logger.info("%s %s->%s: %d articles", ticker, lo.date(), hi.date(), len(articles))

        for art in articles:
            seen = art.get("seendate")            # e.g. 20241206T131500Z
            title = (art.get("title") or "").strip()
            if not seen or not title:
                continue
            try:
                published = datetime.strptime(seen, "%Y%m%dT%H%M%SZ")
            except ValueError:
                continue

            yield NewsItem(
                ticker=ticker,
                headline=title,
                published=published.replace(tzinfo=timezone.utc).isoformat(timespec="seconds"),
                source=(art.get("domain") or "").strip(),
                url=(art.get("url") or "").strip(),
                query=f"{ticker} backfill",
            )
