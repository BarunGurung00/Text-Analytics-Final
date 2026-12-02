"""Light-theme charts for the slide deck (white backgrounds, print-safe)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "slides"
OUT.mkdir(exist_ok=True)

INK = "#111827"
MUTED = "#6b7280"
GRID = "#e5e7eb"
BLUE = "#2563eb"
GREEN = "#059669"
RED = "#dc2626"
AMBER = "#d97706"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "text.color": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
})

data = BASE / "data" / "dashboard_data.json"
import json
payload = json.loads(data.read_text())

# ---------------------------------------------------------------- 1. price + tone
nvda = next(t for t in payload["tickers"] if t["symbol"] == "NVDA")
series = nvda["series"][-160:]
dates = pd.to_datetime([d["date"] for d in series])
close = [d["close"] for d in series]
ma = [d["ma50"] for d in series]

fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(11, 5.6), sharex=True,
    gridspec_kw={"height_ratios": [2.4, 1], "hspace": 0.08},
)
ax1.plot(dates, close, color=INK, lw=1.6, label="NVDA close")
ax1.plot(dates, ma, color=BLUE, lw=1.4, alpha=0.9, label="50-day MA")
ax1.fill_between(dates, close, ma, where=np.array(close) < np.array(ma),
                 color=RED, alpha=0.07, interpolate=True)
ax1.set_ylabel("USD")
ax1.legend(frameon=False, loc="upper right", fontsize=9)
ax1.grid(color=GRID, lw=0.7)
for s in ("top", "right"):
    ax1.spines[s].set_visible(False)

weeks = nvda["weekly"][-24:]
wdates = pd.to_datetime([w["week"] for w in weeks])
vals = [w["sentiment"] or 0 for w in weeks]
ax2.bar(wdates, vals, width=5, color=[GREEN if v >= 0 else RED for v in vals], alpha=0.85)
ax2.axhline(0, color=MUTED, lw=0.8)
ax2.set_ylabel("tone")
ax2.grid(color=GRID, lw=0.7, axis="y")
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

fig.text(0.005, 0.005, "price and news tone move together in the same week", color=MUTED, fontsize=9)
plt.savefig(OUT / "chart_price_tone.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close()

# ---------------------------------------------------------------- 2. evidence
ev = payload["evidence"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1, 1.15]})

ic = ev["ic_series"]
ax1.bar(range(len(ic)), [d["ic"] for d in ic], color=[GREEN if d["ic"] >= 0 else RED for d in ic], width=0.85)
ax1.axhline(0, color=INK, lw=0.9)
ax1.set_title(f"Weekly IC: mean {ev['ic_mean']:+.3f}  (t = {ev['ic_t']:+.1f})")
ax1.set_xlabel("week")
ax1.set_ylabel("rank correlation")
ax1.set_ylim(-1, 1)
ax1.set_xticks([])
ax1.grid(color=GRID, lw=0.6, axis="y")
for s in ("top", "right"):
    ax1.spines[s].set_visible(False)

curve = ev["curve"]
cd = pd.to_datetime([c["week"] for c in curve])
ax2.plot(cd, [c["ew"] for c in curve], color=BLUE, lw=2, label=f"equal weight  {(ev['ew_total'])*100:+.0f}%")
ax2.plot(cd, [c["ls"] for c in curve], color=RED, lw=2, label=f"sentiment long/short  {(ev['ls_total'])*100:+.0f}%")
ax2.axhline(1, color=MUTED, lw=0.8, ls="--")
ax2.set_title("Growth of $1")
ax2.legend(frameon=False, fontsize=9, loc="upper left")
ax2.grid(color=GRID, lw=0.6)
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)

plt.tight_layout()
plt.savefig(OUT / "chart_evidence.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close()

# ---------------------------------------------------------------- 3. narrative
narr = payload["narrative"]
fig, axes = plt.subplots(1, 3, figsize=(12, 3.9))
for ax, (title, terms, colour) in zip(
    axes,
    [("All headlines", narr["top_all"], INK),
     ("Positive", narr["top_positive"], GREEN),
     ("Negative", narr["top_negative"], RED)],
):
    top = list(reversed(terms[:10]))
    ax.barh([t["term"] for t in top], [t["count"] for t in top], color=colour, alpha=0.85)
    ax.set_title(title, loc="left")
    ax.tick_params(labelsize=9)
    ax.grid(color=GRID, lw=0.6, axis="x")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

plt.tight_layout()
plt.savefig(OUT / "chart_narrative.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close()

# ---------------------------------------------------------------- 4. congress
disc = payload["disclosures"]["top"][:14]
disc = list(reversed(disc))
ours = {"NVDA", "AMD", "AVGO", "MU", "TSM", "INTC"}

fig, ax = plt.subplots(figsize=(11, 4.6))
labels = [d["ticker"] for d in disc]
buys = [d["buy"] for d in disc]
sells = [d["sell"] for d in disc]
y = np.arange(len(disc))

ax.barh(y, buys, color=[GREEN if l in ours else "#a7b6c8" for l in labels], label="buys")
ax.barh(y, sells, left=buys, color=[RED if l in ours else "#cfd8e3" for l in labels], label="sells")
ax.set_yticks(y)
ax.set_yticklabels([f"▸ {l}" if l in ours else l for l in labels], fontsize=10)
ax.set_title("Most-disclosed tickers  ·  1,620 trades, 63 members", loc="left")
ax.legend(frameon=False, fontsize=9, loc="lower right")
ax.grid(color=GRID, lw=0.6, axis="x")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)

plt.tight_layout()
plt.savefig(OUT / "chart_congress.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close()

print("wrote charts:", sorted(p.name for p in OUT.glob("chart_*.png")))
