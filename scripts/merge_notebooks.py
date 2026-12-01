"""Merge notebooks 01-07 into a single submission notebook."""
import json
from pathlib import Path

ORDER = [
    ("01_collect", "1. Data collection and consolidation"),
    ("02_score", "2. Sentiment scoring with FinBERT"),
    ("03_panel", "3. Prices and the weekly panel"),
    ("04_model", "4. Does sentiment forecast returns?"),
    ("05_confluence", "5. Trend, tone and the confluence rule"),
    ("06_disclosures", "6. Congressional disclosures"),
    ("07_summary", "7. Summary and conclusions"),
]

INTRO = """# Final Assessment — Text Analytics for Investment Decisions

**Barun Gurung**

## What this is

A end-to-end pipeline that turns financial news into a quantitative signal and
then tests whether that signal is worth anything. Six AI-chip stocks — NVDA, AMD,
AVGO, MU, TSM, INTC — two years of headlines, and an honest answer at the end.

## How to run

The notebook is self-contained. The first cell downloads the processed datasets
from the project repository; everything after that runs top to bottom in about
two minutes on a free Colab runtime. No API keys and no scraping are required to
reproduce the analysis — the scrapers themselves live in the repository and are
described in section 1.

## Structure

| Section | Question |
|---|---|
| 1 | How was the news collected, and what does the corpus look like? |
| 2 | How is each headline scored? |
| 3 | How does text become a weekly panel joined to prices? |
| 4 | Does sentiment predict the next week's return? |
| 5 | Does trend plus tone agree more than either alone? |
| 6 | What can government disclosures add? |
| 7 | What is the answer? |

---

"""

BOOT = """import os, json, urllib.request
from pathlib import Path

ROOT = Path.cwd()
BASE = "https://raw.githubusercontent.com/BarunGurung00/Text-Analytics-Final/main/data/processed/"
(ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)

for name in ["news_scored.csv", "news_raw.csv", "prices.csv", "panel.csv", "disclosures.csv"]:
    path = ROOT / "data" / "processed" / name
    if not path.exists():
        print("downloading", name)
        urllib.request.urlretrieve(BASE + name, path)

print("data ready:", sorted(p.name for p in (ROOT / "data" / "processed").glob("*.csv")))
"""


def clean(cells):
    """Drop per-notebook bootstrap cells and strip path-setup lines.

    Only the setup *lines* are removed, never a whole cell: some notebooks
    put their imports in the same cell as the chdir call, and dropping that
    cell would delete the imports with it.
    """
    out = []
    for c in cells:
        src = "".join(c["source"])
        if "Standalone mode" in src or "data ready:" in src:
            continue
        lines = [
            line for line in src.splitlines(keepends=True)
            if "os.chdir(ROOT)" not in line
            and not line.startswith("ROOT = Path")
            and "working directory:" not in line
        ]
        new_src = "".join(lines)
        if not new_src.strip():
            continue
        c = dict(c)
        c["source"] = new_src.splitlines(keepends=True)
        out.append(c)
    return out


def retitle(cells, title):
    """Replace the first markdown heading with the section title."""
    for c in cells:
        if c["cell_type"] == "markdown":
            lines = "".join(c["source"]).splitlines()
            lines[0] = f"# {title}"
            c["source"] = "\n".join(lines).splitlines(keepends=True)
            break
    return cells


def main():
    cells = []

    intro = {"cell_type": "markdown", "metadata": {}, "source": INTRO.splitlines(keepends=True)}
    cells.append(intro)
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": BOOT.splitlines(keepends=True)})

    for name, title in ORDER:
        nb = json.loads(Path(f"notebooks/{name}.ipynb").read_text())
        part = retitle(clean(nb["cells"]), title)
        cells.append({"cell_type": "markdown", "metadata": {},
                      "source": ["---\n", "\n"]})
        cells.extend(part)

    out = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "name": "python3", "language": "python"},
            "language_info": {"name": "python", "version": "3.12"},
            "colab": {"provenance": []},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    path = Path("Assessment_Final.ipynb")
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf8")
    print(f"wrote {path} with {len(cells)} cells")


if __name__ == "__main__":
    main()
