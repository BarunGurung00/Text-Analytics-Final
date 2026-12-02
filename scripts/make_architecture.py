"""Renders the system architecture diagram used in the slides."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BG = "#0b0e14"
BOX = "#121722"
EDGE = "#243043"
TEXT = "#e6ebf5"
MUTED = "#8792a6"
BLUE = "#5b8cff"
GREEN = "#2dd4a7"
PINK = "#f2637c"
AMBER = "#f5b642"

W, H = 16, 8.2
fig, ax = plt.subplots(figsize=(W, H), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def box(x, y, w, h, title, sub="", edge=EDGE, accent=None, ts=12.5, ss=8.6, tc=TEXT):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.1",
        linewidth=1.2, edgecolor=edge, facecolor=BOX, zorder=2,
    ))
    if accent:
        ax.add_patch(FancyBboxPatch(
            (x, y), 0.06, h,
            boxstyle="round,pad=0,rounding_size=0.03",
            linewidth=0, facecolor=accent, zorder=3,
        ))
    ax.text(x + w / 2, y + (h * 0.63 if sub else h * 0.5), title,
            ha="center", va="center", color=tc, fontsize=ts, fontweight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center",
                color=MUTED, fontsize=ss, zorder=4)


def arrow(x1, y1, x2, y2, color=MUTED, lw=1.4):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
        linewidth=lw, color=color, zorder=1, shrinkA=1, shrinkB=1,
    ))


def tag(x, y, text, color=MUTED):
    ax.text(x, y, text, ha="center", va="center", color=color, fontsize=8,
            style="italic", zorder=6)


# ---- row 1: sources -------------------------------------------------------
ax.text(0.55, 7.85, "1  SOURCES", color=MUTED, fontsize=8.5, fontweight="bold")
box(0.55, 6.60, 3.30, 1.00, "GDELT DOC 2.0", "news API · Dec 2024 – Nov 2025", accent=BLUE)
box(4.15, 6.60, 3.30, 1.00, "Publisher RSS", "CNBC · WSJ · MarketWatch · SA", accent=BLUE)
box(7.75, 6.60, 3.30, 1.00, "US House Clerk", "disclosure ZIP to XML index", accent=AMBER)
box(11.35, 6.60, 3.30, 1.00, "Yahoo Finance", "daily OHLCV · 6 tickers", accent=GREEN)

# ---- row 2: collection ----------------------------------------------------
ax.text(0.55, 5.95, "2  COLLECTION", color=MUTED, fontsize=8.5, fontweight="bold")
box(0.55, 4.75, 6.90, 1.00, "Scrapy spiders", "backfill.py · headlines.py · robots.txt · throttle · 42,369 articles", accent=BLUE)
box(7.75, 4.75, 3.30, 1.00, "PDF parser", "xml index to 401 PTR filings", accent=AMBER, ss=8.2)
box(11.35, 4.75, 3.30, 1.00, "Price pull", "yfinance · auto-adjust · 3,006 rows", accent=GREEN, ss=8.2)

arrow(2.20, 6.55, 2.20, 5.80, BLUE)
arrow(5.80, 6.55, 5.00, 5.80, BLUE)
arrow(9.40, 6.55, 9.40, 5.80, AMBER)
arrow(13.00, 6.55, 13.00, 5.80, GREEN)

# ---- row 3: storage -------------------------------------------------------
ax.text(0.55, 4.35, "3  STORE", color=MUTED, fontsize=8.5, fontweight="bold")
box(0.55, 3.30, 6.90, 0.90, "data/raw  +  dedupe state",
    "SHA-1 of normalised headline + URL · last_seen.json · re-runs are incremental",
    ts=11.5, ss=8.2)
box(7.75, 3.30, 6.90, 0.90, "data/processed",
    "news_scored.csv · prices.csv · panel.csv · disclosures.csv",
    ts=11.5, ss=8.2)

arrow(3.20, 4.70, 3.20, 4.25, BLUE)
arrow(9.40, 4.70, 9.40, 4.25, AMBER)
arrow(13.00, 4.70, 13.00, 4.25, GREEN)

# ---- row 4: processing ----------------------------------------------------
ax.text(0.55, 2.85, "4  PROCESS", color=MUTED, fontsize=8.5, fontweight="bold")
box(0.55, 1.70, 4.30, 1.00, "FinBERT scoring", "ProsusAI/finbert · 480 headlines/sec", accent=BLUE, ts=11.5, ss=8.2)
box(5.30, 1.70, 4.30, 1.00, "Weekly panel", "tone + return · 630 ticker-weeks", accent=GREEN, ts=11.5, ss=8.2)
box(10.05, 1.70, 4.60, 1.00, "Tests", "IC · long/short · confluence · variants", accent=PINK, ts=11.5, ss=8.2)

arrow(4.85, 2.20, 5.25, 2.20, BLUE)
arrow(9.60, 2.20, 10.00, 2.20, GREEN)
arrow(2.70, 3.25, 2.70, 2.75, MUTED)
tag(2.70, 3.02, "headlines")

# ---- row 5: outputs -------------------------------------------------------
ax.text(0.55, 1.25, "5  OUTPUT", color=MUTED, fontsize=8.5, fontweight="bold")
box(0.55, 0.20, 7.30, 0.90, "Assessment_Final.ipynb", "7 sections · executed · 14 figures", edge=BLUE, ts=11, ss=8.2)
box(8.30, 0.20, 6.35, 0.90, "dashboard_data.json  ->  Next.js", "board · narrative · congress · evidence", edge=GREEN, ts=11, ss=8.2)

# both deliverables flow out of the tests stage
arrow(10.90, 1.66, 7.30, 1.12, MUTED)
arrow(12.60, 1.66, 12.60, 1.12, GREEN)

fig.text(0.55 / W, 0.02, "Web Scraping and Text Analytics in Quantitative Finance  ·  Barun Gurung 20349397",
         color=MUTED, fontsize=7.5, ha="left")

out = Path(__file__).resolve().parents[1] / "slides" / "architecture.png"
out.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(out, facecolor=BG, bbox_inches="tight", pad_inches=0.22)
print("wrote", out)
