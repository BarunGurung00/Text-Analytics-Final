"""Figure for the report: pre- and post-disclosure excess returns."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
res = pd.read_csv(BASE / "data/processed/disclosure_returns.csv")

INK, MUTED, GRID = "#111827", "#6B7280", "#E5E7EB"
BLUE, GREEN, RED = "#2563EB", "#059669", "#DC2626"

plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})

groups = ["pre_excess", "post_excess"]
labels = ["Before disclosure\n(trade to filing)", "After disclosure\n(filing + 30 days)"]

fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = np.arange(len(groups))
w = 0.36

for i, (action, colour) in enumerate([("buy", GREEN), ("sell", RED)]):
    sub = res[res.action == action]
    means = [sub[g].mean() * 100 for g in groups]
    errs = [sub[g].std() / np.sqrt(len(sub)) * 100 for g in groups]
    ax.bar(x + (i - 0.5) * w, means, w, yerr=errs, capsize=3, color=colour,
           alpha=0.85, label=f"{action}s (n={len(sub)})")

ax.axhline(0, color=INK, lw=0.9)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("excess return vs SPY, %")
ax.set_title("Disclosed trades: excess return before and after the filing", loc="left", fontsize=10)
ax.legend(frameon=False, fontsize=8)
ax.grid(axis="y", color=GRID, lw=0.6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
plt.tight_layout()
out = BASE / "slides" / "chart_disclosures.png"
plt.savefig(out, dpi=200, facecolor="white")
print("wrote", out)
