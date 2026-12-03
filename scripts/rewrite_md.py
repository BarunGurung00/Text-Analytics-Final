"""Rewrites the notebook markdown in a plainer voice."""
import json
from pathlib import Path

NEW = {
"01_collect": {
"# 1": """# 1. Getting the data together

We pulled the news from two places. The first is the GDELT API, which we scraped with Scrapy and which covers December 2024 to November 2025. The second is the corpus from Assessment 2, which covers the year after that.

This notebook merges the two, removes copies of the same story, and checks that every ticker has enough headlines for a weekly average to mean anything.""",

"### Attribution": """### Which company is this about?

The news feeds are not split by ticker, so we have to work out which company each headline refers to. We do it with a simple regex on the company name.

The word boundaries matter. Without them, MU matches "must" and INTC matches "intact", and the counts come out wrong.""",

"### Merging the two corpora": """### Merging and removing copies

The two corpora overlap. A story from Reuters gets picked up by Yahoo, Benzinga and a few others, so the same headline turns up several times under different URLs.

We lowercase the headline, strip the punctuation, and keep only the first copy. That removes about 18% of the rows.""",

"### Coverage check": """### Is there enough news?

Before ranking six stocks against each other, each one needs enough headlines that a weekly average is not just noise. This table is the check.""",

"### Persisting": """### Saving

Written to a temp file and then renamed, so if the kernel dies halfway we still have the old version. The CSV goes into git.""",
},

"02_score": {
"# 2": """# 2. Scoring the headlines

FinBERT is a BERT model that has been trained on financial text. You give it a headline and it returns a probability for positive, neutral and negative. We turn that into one number, P(positive) minus P(negative), which sits between -1 and +1. A neutral headline comes out at zero.

Scoring is incremental. Anything already in the CSV is skipped, so we can run this again after the crawler adds more and only pay for the new rows.""",

"### Model": """### How the model is used

Nothing is trained here. FinBERT already exists and we use it as it is.

It gives three probabilities because neutral is a real category. A lot of financial headlines just report a number and don't take a side, and forcing those into positive or negative would be inventing a signal.""",

"### Scoring loop": """### The loop

Batches of 32, and a checkpoint every 500 headlines to disk. If it gets interrupted we don't lose the work, and running it again picks up where it stopped.""",

"### Result": """### What came out

Most headlines are neutral. That is what a newswire looks like: most items report something rather than praise or criticise it.""",

"### Next": """### Next

The next notebook joins these scores to the price data.""",
},

"03_panel": {
"# 3": """# 3. Prices and the weekly table

This is where the text meets the market. The table we build here has one row per stock per week, with the week's return and the week's tone. Every later test runs on this table, not on the headlines.

We use weeks rather than days because news volume is lumpy. One quiet Tuesday can flip the daily sign, while a week averages out to something you would actually call "the tone this week".""",

"### Prices": """### Prices

Daily closes from Yahoo through yfinance, adjusted for splits and dividends. Cached to a CSV so we don't download every time we run the notebook.""",

"### Weekly returns": """### Weekly returns

Resampled to weeks ending Friday, then log returns. Log returns add up across weeks, which matters for the 2 and 4 week tests later.""",

"### Weekly tone": """### Weekly tone

Average the headline scores inside each ticker and week. We keep the headline count as well, because a week built from two headlines should not be trusted the same way as a week built from two hundred.""",

"### The join": """### Joining the two

Left join on prices, so every trading week stays even when there was no news. Those weeks keep a count of zero instead of inheriting last week's score.

That part matters. If we carried the old score forward, we would be creating agreement between tone and price that never actually happened.""",

"### First look": """### A quick look

Left is the same week, right is the following week. The right one is the one that decides everything.""",
},

"04_model": {
"# 4": """# 4. Does any of it forecast anything?

Three tests, getting stricter as they go. The first just asks whether tone and returns move together. The second asks whether the ordering means anything. The third asks whether you could have made money.""",

"### Test 1": """### Test 1: correlation

Same week and next week. The same week number is expected because the news is written about what already happened. The next week number is the actual question.""",

"### Test 2": """### Test 2: ranking

A portfolio picks between names, so the ranking matters more than the raw score. Each week we rank the six by tone, rank next week's returns, and correlate the two rankings. Then average over all the weeks.""",

"### Test 3": """### Test 3: trade it

Long the two most positive, short the two most negative, hold for a week. Compared against just holding all six, which is the fair benchmark because the whole sector went up.""",

"### Robustness": """### Other versions

In case the first version was just unlucky, we tried a few others: the change in tone rather than the level, tone compared to its own 4 week average, headline count on its own, and longer horizons.""",

"### What this means": """### What it means

The same week correlation is real. The next week one is not. Every version we tried lands around zero, and the long/short book loses money while simply holding the six doubles.

So the score tells you what already happened. It does not tell you what happens next.""",
},

"05_confluence": {
"# 5": """# 5. Trend plus tone

The idea from class: the price gives you the trend, the news gives you the tone, and when both agree the indication should be stronger.

This notebook builds that rule and then checks whether the agreement is worth anything.""",

"### The four states": """### The four buckets

Every ticker-day goes into one of four boxes, and we look at what happened over the next five trading days.""",

"### Does agreement add anything?": """### Does agreeing help?

Everything is positive, because the sector rose the whole time. So the real question is whether the two signals together beat either one on its own.""",

"### Correlation, contemporaneous and forward": """### Correlation per ticker

Same check as before but per stock, in case the average is hiding a name where it works.""",

"### The narrative side": """### Word clouds

Useful for showing what the news is talking about. Not useful for direction, because the same words show up on both sides.""",

"### Headline length as a feature": """### Headline length

A longer headline usually has more substance than a bare ticker mention, so we checked whether length says anything about the score.""",

"### What this shows": """### What this shows

Agreement adds nothing. The best bucket is actually the one the rule would call a contradiction. And the word counts explain why: it is the same vocabulary in good weeks and bad ones.""",
},

"06_disclosures": {
"# 6": """# 6. Congressional disclosures

A different kind of scraping. The House Clerk publishes a yearly ZIP with an XML index of every filing. Filings of type P are the transaction reports, and those list the actual trades.

This section is here for two reasons. It shows the same pipeline can reach government data, and it gives a second look at the same six stocks.

Three things to keep in mind before the charts: the amounts are ranges, the filings come up to 45 days after the trade, and these are transactions rather than holdings.""",

"### Which stocks get traded most": """### What gets traded

Bars split by direction, so a name that is bought and sold equally looks different from one that is only ever bought.""",

"### Net direction": """### Net direction

Buys minus sells. This is the chart people read as an opinion, which is exactly why the caveat has to sit next to it.""",

"### When they trade": """### When they trade

Transactions per month. The clusters tend to line up with market events rather than any schedule.""",

"### Where the money went (roughly)": """### Where the money went

The amounts are disclosed in bands, so this uses the midpoint. It gives an order of magnitude, not an accounting figure.""",

"### The six names we model": """### Our six names

How do the stocks we follow compare with everything else in the disclosures?""",

"### What this section is, and isn't": """### What this is and what it is not

It shows the scraping reaches government PDFs, and it gives a second independent view of the same names.

It is not a signal. The amounts are ranges, and the gap between trade and filing is 25 days at the median.""",
},

"07_summary": {
"# 7": """# 7. Summary

## The question

Does the tone of financial news tell you anything about what the stock does next?

Six AI-chip names, two years, 51,497 headlines.

## What we did

- Scraped news from GDELT with Scrapy, plus the earlier Assessment 2 corpus
- Scored every headline with FinBERT in one pass
- Removed duplicates by hashing the normalised headline
- Built a weekly table joining tone to returns, 630 ticker-weeks
- Scraped House disclosures as a second angle

## What came back

| Test | Result |
|---|---|
| Same-week correlation | +0.27 |
| Next-week correlation | -0.01 |
| Ranking (IC, 101 weeks) | -0.005, t = -0.1 |
| Long/short | -36% |
| Holding all six | +103% |

The same-week relationship is real. The forward one is not there, and trading it loses money.

## Why that is still a result

The pipeline works. It finds the relationship that exists and fails to find one that does not. Doubling the corpus from 30k to 51k headlines changed nothing, which is what you want before you claim a null.

## Limits

- Headlines only, no article bodies
- Six names, two years
- Some 2025 weeks are thin because GDELT rate limited us
- Disclosure amounts are ranges and lag by about a month

## What the dashboard shows

Three things: price against its 50 day average, the tone of the news each week, and what Congress disclosed. All from one exported JSON.""",
},
}


def norm(s):
    return s.strip().lower()


changed = 0
for nb_name, mapping in NEW.items():
    path = Path(f"notebooks/{nb_name}.ipynb")
    nb = json.loads(path.read_text())
    keys = {norm(k): v for k, v in mapping.items()}
    for cell in nb["cells"]:
        if cell["cell_type"] != "markdown":
            continue
        src = "".join(cell["source"])
        first = src.splitlines()[0] if src.splitlines() else ""
        for k, v in keys.items():
            if norm(first).startswith(norm(k)):
                cell["source"] = v.strip("\n").splitlines(keepends=True)
                changed += 1
                break
    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False))

print("markdown cells replaced:", changed)
