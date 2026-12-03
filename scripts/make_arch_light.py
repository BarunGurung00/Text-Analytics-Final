"""Light 3-source architecture diagram for the slides."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BG = "white"
BOX = "#F7F8FA"
EDGE = "#D5DAE2"
TEXT = "#111827"
MUTED = "#6B7280"
BLUE = "#2563EB"
GREEN = "#059669"
PINK = "#DC2626"
AMBER = "#D97706"

W, H = 16, 7.6
fig, ax = plt.subplots(figsize=(W, H), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, W); ax.set_ylim(-0.9, H); ax.axis("off")


def box(x, y, w, h, title, sub="", edge=EDGE, accent=None, ts=13, ss=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                linewidth=1.1, edgecolor=edge, facecolor=BOX, zorder=2))
    if accent:
        ax.add_patch(FancyBboxPatch((x + 0.02, y + 0.06), 0.06, h - 0.12,
                                    boxstyle="round,pad=0,rounding_size=0.03",
                                    linewidth=0, facecolor=accent, zorder=3))
    ax.text(x + w / 2, y + (h * 0.63 if sub else h * 0.5), title, ha="center", va="center",
            color=TEXT, fontsize=ts, fontweight="bold", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center",
                color=MUTED, fontsize=ss, zorder=4)


def arrow(x1, y1, x2, y2, color=MUTED):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13,
                                 linewidth=1.3, color=color, zorder=1, shrinkA=1, shrinkB=1))


def tag(x, y, t):
    ax.text(x, y, t, ha="center", va="center", color=MUTED, fontsize=8.5, style="italic", zorder=6)


# row 1 - sources (three)
ax.text(0.55, 7.25, "1  SOURCES", color=MUTED, fontsize=9, fontweight="bold")
box(0.55, 6.00, 4.90, 1.05, "GDELT DOC 2.0", "news API · 2024 – 2026", accent=BLUE)
box(5.65, 6.00, 4.30, 1.05, "US House Clerk", "financial disclosure ZIP to XML", accent=AMBER)
box(10.15, 6.00, 4.30, 1.05, "Yahoo Finance", "daily OHLCV · 6 tickers", accent=GREEN)

# row 2 - collection
ax.text(0.55, 5.35, "2  COLLECTION", color=MUTED, fontsize=9, fontweight="bold")
box(0.55, 4.10, 9.60, 1.05, "Scrapy spiders",
    "backfill.py · headlines.py · robots.txt · throttle · 42,369 articles", accent=BLUE)
box(10.15, 4.10, 4.30, 1.05, "Parser + price pull",
    "xml -> 401 PTR pdfs · yfinance", accent=GREEN, ss=8.6)

arrow(3.00, 5.95, 3.00, 5.20, BLUE)
arrow(7.80, 5.95, 7.80, 5.20, AMBER)
arrow(12.30, 5.95, 12.30, 5.20, GREEN)

# row 3 - storage
ax.text(0.55, 3.70, "3  STORE", color=MUTED, fontsize=9, fontweight="bold")
box(0.55, 2.55, 6.60, 0.95, "data/raw  +  dedupe state",
    "SHA-1 of normalised headline + URL · resume safe", ts=11.5, ss=8.6)
box(7.45, 2.55, 7.00, 0.95, "data/processed",
    "news_scored.csv · prices.csv · panel.csv · disclosures.csv", ts=11.5, ss=8.6)

arrow(3.85, 4.05, 3.85, 3.55, BLUE)
arrow(8.40, 4.05, 8.40, 3.55, AMBER)
arrow(12.30, 4.05, 12.30, 3.55, GREEN)

# row 4 - process
ax.text(0.55, 2.15, "4  PROCESS", color=MUTED, fontsize=9, fontweight="bold")
box(0.55, 0.95, 4.70, 1.05, "FinBERT scoring", "ProsusAI/finbert · 480 headlines/sec", accent=BLUE, ts=11.5, ss=8.6)
box(5.55, 0.95, 4.70, 1.05, "Weekly panel", "tone + return · 630 ticker-weeks", accent=GREEN, ts=11.5, ss=8.6)
box(10.55, 0.95, 3.90, 1.05, "Tests", "IC · long/short · variants", accent=PINK, ts=11.5, ss=8.6)

arrow(5.30, 1.48, 5.50, 1.48, BLUE)
arrow(10.30, 1.48, 10.50, 1.48, GREEN)
arrow(2.90, 2.50, 2.90, 2.05, MUTED)
tag(2.90, 2.28, "headlines")

# row 5 - output
ax.text(0.55, 0.55, "5  OUTPUT", color=MUTED, fontsize=9, fontweight="bold")
box(1.20, -0.60, 6.40, 0.90, "Assessment_Final.ipynb", "7 sections · executed · 14 figures",
    edge="#BFD0F5", accent=BLUE, ts=11, ss=8.4)
box(8.40, -0.60, 6.10, 0.90, "dashboard_data.json -> Next.js", "board · narrative · congress · evidence",
    edge="#BFE6D8", accent=GREEN, ts=11, ss=8.4)

arrow(12.20, 0.90, 12.20, 0.35, GREEN)
arrow(9.90, 0.90, 7.40, 0.35, MUTED)

plt.savefig("slides/architecture_light3.png", facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("wrote slides/architecture_light3.png")
