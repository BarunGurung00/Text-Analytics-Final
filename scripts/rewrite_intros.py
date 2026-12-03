"""Replace the six section intros (they kept their old headings) and the notebook intro."""
import json
from pathlib import Path

INTROS = {
"notebooks/01_collect.ipynb": """# 01 - Getting the data together

We pulled the news from two places. The first is the GDELT API, which we scraped with Scrapy and which covers December 2024 to November 2025. The second is the corpus from Assessment 2, which runs from December 2025 to November 2026.

This notebook merges the two, removes copies of the same story, and checks that every ticker has enough headlines for a weekly average to mean anything.""",

"notebooks/02_score.ipynb": """# 02 - Scoring the headlines

FinBERT is a BERT model trained on financial text. You give it a headline and it returns a probability for positive, neutral and negative. We turn that into one number, P(positive) minus P(negative), which sits between -1 and +1. A neutral headline comes out at zero.

Scoring is incremental. Anything already in the CSV is skipped, so we can run this again after the crawler adds more and only pay for the new rows.""",

"notebooks/03_panel.ipynb": """# 03 - Prices and the weekly table

This is where the text meets the market. The table has one row per stock per week, with that week's return and that week's tone. Every later test runs on this table, not on the headlines.

We use weeks rather than days because news volume is lumpy. One quiet Tuesday can flip the daily sign, while a week averages out to something you would actually call "the tone this week".""",

"notebooks/04_model.ipynb": """# 04 - Does any of it forecast anything?

Three tests, getting stricter as they go. The first asks whether tone and returns move together. The second asks whether the ordering means anything. The third asks whether you could have made money.""",

"notebooks/05_confluence.ipynb": """# 05 - Trend plus tone

The idea from class: the price gives you the trend, the news gives you the tone, and when both agree the indication should be stronger.

This notebook builds that rule and then checks whether the agreement is worth anything.""",

"notebooks/06_disclosures.ipynb": """# 06 - Congressional disclosures

A different kind of scraping. The House Clerk publishes a yearly ZIP with an XML index of every filing. Filings of type P are the transaction reports, and those list the actual trades.

This notebook is here for two reasons. It shows the same pipeline can reach government data, and it gives a second look at the same six stocks.

Three things to keep in mind before the charts: the amounts are ranges, the filings come up to 45 days after the trade, and these are transactions rather than holdings.""",
}

for path, text in INTROS.items():
    p = Path(path)
    nb = json.loads(p.read_text())
    for cell in nb["cells"]:
        if cell["cell_type"] == "markdown":
            cell["source"] = text.strip("\n").splitlines(keepends=True)
            break
    p.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
    print("intro replaced:", path)

# notebook-level intro used by the merge
m = Path("scripts/merge_notebooks.py")
s = m.read_text()
start = s.index('INTRO = """')
end = s.index('"""', start + 11) + 3
s = s[:start] + '''INTRO = """# Final Assessment - Text Analytics for Investment Decisions

**Barun Gurung - 20349397**

## What this is

A pipeline that turns financial news into a number, and then checks whether that number is worth anything. Six AI-chip stocks, two years of headlines, and a test that could have failed either way.

## How to run

The first cell downloads the processed data from the project repository. Everything after that runs top to bottom in about two minutes on a free Colab runtime. No API keys, and no scraping is needed to reproduce the analysis. The scrapers themselves are in the repository and described in section 1.

## What is in here

| Section | Question |
|---|---|
| 1 | Where did the news come from, and what does the corpus look like? |
| 2 | How is each headline scored? |
| 3 | How does text become a weekly table joined to prices? |
| 4 | Does the score predict the next week's return? |
| 5 | Does trend plus tone agree more than either alone? |
| 6 | What do government disclosures add? |
| 7 | So what? |

---

"""''' + s[end:]
m.write_text(s)
print("merge intro replaced")
