"""Pipelines: normalise, then drop duplicates and cap per ticker/day.

The dedupe state lives in data/state/last_seen.json and is committed to git, so
a re-run on another machine (or after a Colab reset) never re-processes the
same headline twice.
"""
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from scrapy.exceptions import DropItem

BASE_DIR = Path(__file__).resolve().parents[2]
STATE_DIR = BASE_DIR / "data" / "state"
STATE_FILE = STATE_DIR / "last_seen.json"
DAILY_CAP = 100


def normalise(title: str) -> str:
    """Lowercase, strip punctuation and collapse whitespace."""
    title = re.sub(r"[^a-z0-9 ]", " ", str(title).lower())
    return re.sub(r"\s+", " ", title).strip()


class SchemaPipeline:
    """Fill defaults and drop rows that cannot be used downstream."""

    def process_item(self, item, spider):
        item["headline"] = re.sub(r"\s+", " ", str(item.get("headline") or "")).strip()
        item["source"] = (item.get("source") or "").strip()
        item["scraped_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")

        if len(item["headline"]) < 15:
            raise DropItem(f"headline too short: {item['headline']!r}")
        if not item.get("published"):
            raise DropItem("missing publication date")
        return item


class DedupeCapPipeline:
    """Drop anything already seen, and cap headlines per ticker per day."""

    def open_spider(self, spider):
        os.makedirs(STATE_DIR, exist_ok=True)
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, encoding="utf8") as fh:
                self.state = json.load(fh)
        else:
            self.state = {}
        self.seen = set(self.state.get("seen_hashes", []))
        self.counts = {}          # (ticker, "YYYY-MM-DD") -> rows kept
        self.kept = 0
        self.dropped = 0

    def process_item(self, item, spider):
        h = hashlib.sha1(
            (normalise(item["headline"]) + "|" + item["url"]).encode()
        ).hexdigest()[:16]
        day = item["published"][:10]
        key = (item["ticker"], day)

        if h in self.seen:
            self.dropped += 1
            raise DropItem(f"duplicate: {item['headline'][:60]}")
        if self.counts.get(key, 0) >= DAILY_CAP:
            self.dropped += 1
            raise DropItem(f"daily cap hit: {item['ticker']} {day}")

        self.seen.add(h)
        self.counts[key] = self.counts.get(key, 0) + 1
        item["hash"] = h
        self.kept += 1
        return item

    def close_spider(self, spider):
        self.state["seen_hashes"] = sorted(self.seen)
        self.state["last_run"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.state["total_seen"] = len(self.seen)

        tmp = str(STATE_FILE) + ".tmp"
        with open(tmp, "w", encoding="utf8") as fh:
            json.dump(self.state, fh)
        os.replace(tmp, STATE_FILE)      # atomic: never a half-written state file

        spider.logger.info(
            "kept %d, dropped %d, %d hashes in state",
            self.kept, self.dropped, len(self.seen),
        )
