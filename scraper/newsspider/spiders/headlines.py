"""Headline spider.

Pulls per-ticker news from Google News RSS, which aggregates CNBC, Reuters,
Yahoo, Seeking Alpha and the rest into a single, scrapable feed per query.
RSS is used rather than raw HTML because it is stable, allowed, and carries
title + publication date + source + link in one document.

Usage:
    scrapy crawl headlines                      # last 2 days, all tickers
    scrapy crawl headlines -a days=14           # backfill two weeks
    scrapy crawl headlines -a tickers=NVDA,AMD  # subset
"""
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote_plus

import scrapy

from newsspider.items import NewsItem

# ticker -> search phrase used against Google News
TICKERS = {
    "NVDA": "NVIDIA",
    "AMD": "AMD",
    "AVGO": "Broadcom",
    "MU": "Micron",
    "TSM": "TSMC",
    "INTC": "Intel",
}

FEED = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


class HeadlinesSpider(scrapy.Spider):
    name = "headlines"
    allowed_domains = ["news.google.com"]

    def __init__(self, days: int = 2, tickers: str | None = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.days = int(days)
        self.cutoff = datetime.now(timezone.utc) - timedelta(days=self.days)

        wanted = [t.strip().upper() for t in tickers.split(",")] if tickers else list(TICKERS)
        unknown = [t for t in wanted if t not in TICKERS]
        if unknown:
            raise ValueError(f"unknown tickers: {unknown}")
        self.tickers = wanted

    def start_requests(self):
        for ticker in self.tickers:
            query = quote_plus(f"{TICKERS[ticker]} stock when:{self.days}d")
            yield scrapy.Request(
                FEED.format(q=query),
                callback=self.parse_feed,
                cb_kwargs={"ticker": ticker},
                dont_filter=True,
            )

    def parse_feed(self, response, ticker):
        items = response.xpath("//item")
        self.logger.info("%s: %d items in feed", ticker, len(items))

        for node in items:
            title = (node.xpath("./title/text()").get() or "").strip()
            link = (node.xpath("./link/text()").get() or "").strip()
            pub = (node.xpath("./pubDate/text()").get() or "").strip()

            # Google News appends " - Publisher" to every title; split it off.
            source = ""
            if " - " in title:
                title, source = title.rsplit(" - ", 1)

            try:
                published = parsedate_to_datetime(pub)
            except (TypeError, ValueError):
                continue
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            if published < self.cutoff:
                continue

            yield NewsItem(
                ticker=ticker,
                headline=title.strip(),
                published=published.astimezone(timezone.utc).isoformat(timespec="seconds"),
                source=source.strip(),
                url=link,
                query=f"{TICKERS[ticker]} stock",
            )
