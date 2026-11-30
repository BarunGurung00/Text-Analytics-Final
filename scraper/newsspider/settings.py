from pathlib import Path

# repo root: scraper/newsspider/settings.py -> scraper/newsspider -> scraper -> root
BASE_DIR = Path(__file__).resolve().parents[2]

BOT_NAME = "newsspider"

SPIDER_MODULES = ["newsspider.spiders"]
NEWSPIDER_MODULE = "newsspider.spiders"

# Identify honestly and honour robots.txt.
USER_AGENT = "text-analytics-final/1.0 (+academic project; contact: student@example.edu)"
ROBOTSTXT_OBEY = True

# Be a good citizen: this is a polite crawler, not a scraper arms race.
CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 2
DOWNLOAD_DELAY = 0.5
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 10.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.5
RETRY_TIMES = 2

# We only need the feed XML, not images or JS.
DOWNLOAD_TIMEOUT = 30
AJAXCRAWL_ENABLED = False

ITEM_PIPELINES = {
    "newsspider.pipelines.SchemaPipeline": 200,
    "newsspider.pipelines.DedupeCapPipeline": 300,
}

# Append-only jsonl in the repo. The notebooks read from here and write the
# durable CSV, which is what actually gets committed.
FEEDS = {
    str(BASE_DIR / "data" / "raw" / "news_raw.jl"): {
        "format": "jsonlines",
        "encoding": "utf8",
        "overwrite": False,
    }
}

LOG_LEVEL = "INFO"
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

# scrapy resumable-crawl job dir (local only)
JOBDIR = str(BASE_DIR / "data" / "state" / "jobdir")

# scrapy 2.20 exposes a localhost control server and writes a discovery file
# under ~/Library; disabled - we run crawls from the CLI only.
REMOTE_CONTROL_ENABLED = False
