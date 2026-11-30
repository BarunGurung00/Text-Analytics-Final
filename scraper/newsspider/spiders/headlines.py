"""Headline spider - going-forward collection.

Google News RSS disallows /rss/search in its robots.txt, so this spider uses
publisher feeds that are published for syndication. Those feeds are market-wide
rather than per-ticker, so each article is attributed to a ticker by matching the
company name in the headline.

Feeds are polled daily (or hourly); the dedupe pipeline keyed on
data/state/last_seen.json guarantees an article is only ever stored once, which
is what makes repeated runs cheap.

Usage:
    scrapy crawl headlines                 # all feeds, last 2 days
    scrapy crawl headlines -a days=7       # ignore anything older than 7 days
"""
import re
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import scrapy

from newsspider.items import NewsItem

FEEDS = {
    "CNBC": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
    "MarketWatch": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
    "SeekingAlpha": "https://seekingalpha.com/market_currents.xml",
    "WSJ": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
}

# word boundaries so "MU" does not match "must" and "INTC" not "intact"
PATTERNS = {
    "NVDA": re.compile(r"\b(nvidia|nvda)\b", re.I),
    "AMD": re.compile(r"\b(amd|advanced micro devices)\b", re.I),
    "AVGO": re.compile(r"\b(broadcom|avgo)\b", re.I),
    "MU": re.compile(r"\b(micron|mu)\b", re.I),
    "TSM": re.compile(r"\b(tsmc|taiwan semiconductor)\b", re.I),
    "INTC": re.compile(r"\b(intel|intc)\b", re.I),
}


def attribute_ticker(title: str):
    """Return the first ticker mentioned in the headline, or None."""
    for ticker, pattern in PATTERNS.items():
        if pattern.search(title):
            return ticker
    return None


class HeadlinesSpider(scrapy.Spider):
    name = "headlines"
    allowed_domains = ["cnbc.com", "dowjones.io", "seekingalpha.com", "a.dj.com"]

    def __init__(self, days: int = 2, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.days = int(days)
        self.cutoff = datetime.now(timezone.utc) - timedelta(days=self.days)
        self.unmatched = 0

    async def start(self):
        for source, url in FEEDS.items():
            yield scrapy.Request(
                url,
                callback=self.parse_feed,
                cb_kwargs={"source": source},
                dont_filter=True,
            )

    def parse_feed(self, response, source):
        nodes = response.xpath("//item")
        self.logger.info("%s: %d items", source, len(nodes))

        for node in nodes:
            title = (node.xpath("./title/text()").get() or "").strip()
            link = (node.xpath("./link/text()").get() or "").strip()
            pub = (node.xpath("./pubDate/text()").get() or "").strip()
            if not title or not link:
                continue

            try:
                published = parsedate_to_datetime(pub)
            except (TypeError, ValueError):
                continue
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            if published < self.cutoff:
                continue

            ticker = attribute_ticker(title)
            if not ticker:
                self.unmatched += 1
                continue

            yield NewsItem(
                ticker=ticker,
                headline=title,
                published=published.astimezone(timezone.utc).isoformat(timespec="seconds"),
                source=source,
                url=link,
                query=source,
            )
