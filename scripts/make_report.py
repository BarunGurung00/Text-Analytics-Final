"""Builds the Part (ii) group report as a .docx."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "reports" / "Group_Report.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

INK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x6B, 0x72, 0x80)
HEAD1 = RGBColor(0x4B, 0x55, 0x63)
HEAD2 = RGBColor(0x6B, 0x72, 0x80)
LINK = RGBColor(0x37, 0x41, 0x51)

doc = Document()

# page + base style
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.1)
    section.right_margin = Inches(1.1)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11.5)
style.paragraph_format.space_after = Pt(8)
style.paragraph_format.line_spacing = 1.2


_bm = {"id": 1000}


def slug(text):
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "_":
            out.append("_")
    return "sec_" + "".join(out).strip("_")[:40]


def h(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = HEAD1 if level == 1 else HEAD2
        r.font.name = "Calibri"
        r.font.size = Pt(17 if level == 1 else 13.5)
        r.font.bold = True
    p.paragraph_format.space_before = Pt(16 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    # bookmark so the contents page can jump here
    _bm["id"] += 1
    bid = str(_bm["id"])
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bid)
    start.set(qn("w:name"), slug(text))
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bid)
    p._p.insert(0, start)
    p._p.append(end)
    return p


def toc_entry(text, anchor, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    if level == 2:
        p.paragraph_format.left_indent = Inches(0.3)
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("w:anchor"), anchor)
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "22" if level == 1 else "19")
    col = OxmlElement("w:color"); col.set(qn("w:val"), "374151")
    rPr.append(col); rPr.append(sz)
    run.append(rPr)
    t = OxmlElement("w:t"); t.text = text
    run.append(t)
    hl.append(run)
    p._p.append(hl)
    return p


def para(text, size=11, italic=False, color=None, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.add_run(text).font.size = Pt(11)
    return p


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = htxt
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.size = Pt(9.5)
                r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def figure(path, caption, width=6.0):
    doc.add_picture(str(path), width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.font.size = Pt(9)
    r.italic = True
    r.font.color.rgb = MUTED


# ------------------------------------------------------------------ title
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Web Scraping and Text Analytics in Quantitative Finance")
r.font.size = Pt(12)
r.font.color.rgb = MUTED

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Does news tone predict AI-chip returns?")
r.font.size = Pt(24)
r.bold = True

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("An end-to-end pipeline from scraped news to a tested trading rule")
r.font.size = Pt(12)
r.italic = True
r.font.color.rgb = MUTED

doc.add_paragraph()
for line in ["Barun Gurung  ·  20349397",
             "Module leader: Simon Yiu",
             "Part (ii): Group Report",
             "December 2026"]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(line)
    r.font.size = Pt(11)

doc.add_page_break()

# ------------------------------------------------------------------ contents
h("Contents", 1)
TOC = [
    ("1. Executive summary", 1),
    ("2. Introduction", 1),
    ("     2.1 The question", 2),
    ("     2.2 Why this question, and why these stocks", 2),
    ("     2.3 What the project delivers", 2),
    ("3. Data collection", 1),
    ("     3.1 News headlines", 2),
    ("     3.2 Prices", 2),
    ("     3.3 Congressional disclosures", 2),
    ("     3.4 Collecting responsibly", 2),
    ("     3.5 What we did not collect", 2),
    ("4. From headlines to a testable panel", 1),
    ("     4.1 Attribution and deduplication", 2),
    ("     4.2 Scoring with FinBERT", 2),
    ("     4.3 Weekly aggregation and the panel", 2),
    ("     4.4 The dashboard", 2),
    ("5. Tests and results", 1),
    ("     5.1 Same-week and next-week correlation", 2),
    ("     5.2 Cross-sectional information coefficient", 2),
    ("     5.3 The trading test", 2),
    ("     5.4 Trend plus tone", 2),
    ("     5.5 Robustness", 2),
    ("     5.6 What the tests do not say", 2),
    ("6. Do disclosed trades carry information?", 1),
    ("7. Discussion: what problem does this solve?", 1),
    ("     7.1 What would change the conclusion", 2),
    ("8. Limitations", 1),
    ("9. Conclusion", 1),
    ("References", 1),
]
for label, lvl in TOC:
    clean = label.strip()
    toc_entry(clean, slug(clean), lvl)

doc.add_page_break()

# ------------------------------------------------------------------ 1 exec summary
h("1. Executive summary", 1)

para("This report describes a pipeline that collects financial news, scores it with a language model, "
     "and tests whether the resulting tone measure predicts the returns of six AI-chip stocks: NVIDIA, AMD, "
     "Broadcom, Micron, TSMC and Intel. The work covers two years of headlines and 630 stock-week observations.")

para("The short answer is that it does not. Tone and price move together within the same week, with a "
     "correlation of +0.27, but the relationship disappears at every forward horizon we tested. Ranking the six "
     "names by tone each week produces an information coefficient of −0.005 with a t-statistic of −0.1 across "
     "101 weeks, which is indistinguishable from zero. Trading that ranking loses 36% over the sample while "
     "simply holding the six stocks gains 103%.")

para("We treat this as a result rather than a failure. The same pipeline detects the relationship that does "
     "exist, which suggests the implementation is sound, and it fails to detect one that does not, which is what "
     "a mostly efficient market should produce. Doubling the corpus from roughly 30,000 to 51,000 headlines "
     "changed nothing, which is the check we wanted before claiming a null.")

para("A secondary analysis of US House financial disclosures finds a similar picture. Members' disclosed "
     "trades show no short-window skill once market moves are removed, and following them after publication "
     "does not pay. The value of the project is therefore the measurement itself, and the discipline of "
     "reporting what it shows.")

# ------------------------------------------------------------------ 2 introduction
h("2. Introduction", 1)

h("2.1 The question", 2)
para("Financial news is written quickly and read by machines. If the tone of coverage carried information about "
     "where a stock goes next, a system that reads faster than a human could trade on it. That is the premise "
     "worth testing, and it is testable: score every headline, aggregate by stock and week, and ask whether the "
     "score from this week says anything about the return in the next.")

para("The specific hypothesis is that weekly news tone has predictive power for the following week's return, "
     "measured cross-sectionally, that is by ranking the six stocks against each other rather than by forecasting "
     "a level.")

h("2.2 Why this question, and why these stocks", 2)
para("The AI-chip complex suits the test for three reasons. Coverage is dense, so a weekly average is not built "
     "on two or three articles. The names are tightly related, which makes cross-sectional ranking meaningful: "
     "they share a common sector factor, so the ranking is closer to a like-for-like comparison than a ranking "
     "across unrelated industries. And the sector had a strong two-year run, which sets a high bar: any long-only "
     "rule will look profitable, so the benchmark has to be the sector itself.")

h("2.3 What the project delivers", 2)
para("Two artefacts. A reproducible analysis notebook, in which every number in this report can be regenerated "
     "from the committed data, and a web dashboard that presents the same measurements interactively. The "
     "scrapers, the scoring step and the tests are all in the repository, so the pipeline can be pointed at a "
     "different set of tickers or a different news source without rewriting the processing core.")

# ------------------------------------------------------------------ 3 data
h("3. Data collection", 1)

para("Four sources were used. Three provide the analysis inputs; the fourth is a separate exercise in reaching "
     "government data. Figure 1 shows how they fit together.")

figure(BASE / "slides" / "architecture_light3.png",
       "Figure 1. The pipeline: four sources, one processing chain, two outputs.", width=6.3)

h("3.1 News headlines", 2)
para("News came from the GDELT DOC 2.0 API, queried per ticker over seven-day windows. The API caps a response "
     "at 250 records, so a single request for a whole year returns only a sliver of it; windowing by date is what "
     "makes the collection complete. The spider is written in Scrapy and produced 42,369 articles covering "
     "December 2024 to November 2025.")

para("A second, smaller intake uses publisher RSS feeds (CNBC, WSJ, MarketWatch, Seeking Alpha) for daily "
     "going-forward collection. Feeds only serve recent items and are market-wide rather than per-ticker, so this "
     "path contributed few usable headlines; GDELT was used to fill the most recent week instead.")

para("The corpus was completed with 31,151 NVIDIA-focused headlines collected for Assessment 2, which cover "
     "December 2025 to November 2026. These were already scored and were merged by headline and URL.")

para("Volume is unevenly distributed. A single week of NVIDIA coverage can exceed 250 articles, while a quiet "
     "week for Micron may hold a few dozen. Because the panel averages by week rather than by article, this "
     "imbalance affects precision rather than direction, but it is the reason we keep the headline count "
     "alongside the score.")

h("3.2 Prices", 2)
para("Daily adjusted closes for the six tickers came from Yahoo Finance through the yfinance library, which "
     "queries Yahoo's public endpoints and requires no key. Three thousand and six daily bars were collected. "
     "Adjusted prices matter here: an unadjusted series would carry split-sized jumps that would dominate any "
     "return calculation.")

h("3.3 Congressional disclosures", 2)
para("The US House Clerk publishes a yearly ZIP containing an XML index of every filing. Filings of type P are "
     "Periodic Transaction Reports, which list individual trades. Four hundred and one such PDFs were downloaded "
     "and parsed, yielding 1,620 trades by 63 members across 410 tickers, with a median of 25 days between trade "
     "and filing.")

para("Two properties of this data limit what can be claimed. Amounts are disclosed in bands, typically "
     "1,001 to 15,000 dollars, so position size is unknown. And the reports are transactions rather than "
     "holdings, so a portfolio cannot be reconstructed from them.")

h("3.4 Collecting responsibly", 2)
para("Three guardrails were built into the crawler rather than added afterwards.")

bullet("Robots.txt compliance. Scrapy checks each site's rules before every request. Our first attempt used "
       "Google News RSS; its robots.txt disallows the search endpoint, so the crawl aborted. We changed source "
       "rather than working around it, which is the intended behaviour of the guardrail.")
bullet("Throttling. A fixed delay, automatic throttling and bounded retries keep request rates low. GDELT still "
       "returned HTTP 429 after roughly fifty requests and stalled the crawl for ninety minutes at a time; of 312 "
       "planned windows, 241 completed.")
bullet("Resumable state. A fingerprint of every collected headline is stored in a state file committed to the "
       "repository, so an interrupted crawl restarts without re-fetching or duplicating. This directly addresses "
       "the failure mode of the earlier assignment, where data held only in a notebook runtime was lost.")

h("3.5 What we did not collect", 2)
para("Article bodies were not scraped, only headlines. This was a deliberate trade: headline text is roughly an "
     "order of magnitude cheaper to collect and score, and FinBERT is effective on short text. It does mean the "
     "model cannot see nuance inside the article, which is a limitation discussed in section 8.")

table(
    ["Dataset", "Source", "Volume", "Period"],
    [["News", "GDELT DOC 2.0 API (Scrapy)", "42,369 articles", "Dec 2024 - Nov 2025"],
     ["News", "Assessment 2 corpus", "31,151 headlines", "Dec 2025 - Nov 2026"],
     ["Prices", "Yahoo Finance (yfinance)", "3,006 daily bars", "Dec 2024 - Dec 2026"],
     ["Disclosures", "US House Clerk, 401 PDFs", "1,620 trades", "Oct 2023 - Nov 2026"]],
    widths=[1.1, 2.2, 1.5, 1.6])
p = doc.add_paragraph()
r = p.add_run("Table 1. Sources and volumes.")
r.font.size = Pt(9); r.italic = True; r.font.color.rgb = MUTED

# ------------------------------------------------------------------ 4 processing
h("4. From headlines to a testable panel", 1)

h("4.1 Attribution and deduplication", 2)
para("The feeds are not organised by ticker, so each headline is assigned to a company by regular expression "
     "on its name. Word boundaries are essential: without them, the ticker MU matches the word must, and INTC "
     "matches intact, inflating counts for those names.")

para("Duplication is the larger problem. A story filed by Reuters is republished by Yahoo, Benzinga and others "
     "under different URLs. Counting it four times would mean a week's average tone is really one story weighted "
     "four times. Each headline is therefore fingerprinted as a hash of its normalised text, and only the first "
     "copy is kept. This removed 17.8% of rows, leaving 46,816 unique headlines.")

h("4.2 Scoring with FinBERT", 2)
para("FinBERT is a BERT model further trained on financial text. It returns a probability distribution over "
     "positive, neutral and negative. We collapse that to a scalar in the range minus one to plus one:")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("sentiment  =  P(positive)  -  P(negative)")
r.font.size = Pt(11); r.italic = True

para("This is the expected value of sentiment on a scale where positive is +1, neutral is 0 and negative is "
     "−1, so it preserves both direction and confidence. A lexicon-based method was rejected because financial "
     "polarity lives in the phrase: beats estimates is positive and guidance cut is negative, while neither the "
     "word beats nor the word guidance carries that meaning on its own.")

para("Scoring ran at approximately 480 headlines per second on the laptop GPU, so the full corpus of 51,497 "
     "headlines was scored in one pass rather than incrementally. Of these, 57% were classified neutral, 24.5% "
     "positive and 18.4% negative. Neutral dominance is the expected signature of a newswire, where most items "
     "report a fact rather than evaluate it.")

figure(BASE / "slides" / "chart_narrative.png",
       "Figure 2. Term frequency in positive and negative headlines. The same words dominate both sides, which is "
       "why counting terms cannot give direction.", width=6.2)

h("4.3 Weekly aggregation and the panel", 2)
para("Daily tone is noisy: the number of headlines swings from a handful to several hundred, and a quiet day "
     "inverts the sign. Scores are therefore averaged by ticker and calendar week, with weeks ending Friday.")

para("Returns are weekly log returns, computed from Friday close to Friday close. Log returns were chosen "
     "because they aggregate across weeks, which matters for the multi-week horizons in the robustness tests. "
     "Finally, the two are joined on ticker and week.")

figure(BASE / "slides" / "chart_price_tone.png",
       "Figure 3. NVIDIA price with its 50-day average, and the tone of each week's news beneath it.", width=5.8)

para("One decision in that join deserves emphasis. Weeks with no news are kept, with a headline count of zero, "
     "rather than inheriting the previous week's tone. Carrying sentiment forward would manufacture agreement "
     "between tone and price that was never observed. The resulting panel has 630 ticker-weeks, of which 596 "
     "carry at least one headline.")

h("4.4 The dashboard", 2)
para("The same measurements are exposed through a small web application, which reads a single JSON file exported "
     "from the notebook. It has four views: a board showing each stock's price against its 50-day average with the "
     "week's tone beneath; a narrative view comparing term frequencies in positive and negative coverage; a "
     "disclosure view of the congressional data; and an evidence view reproducing the information coefficient and "
     "the backtest curve. The application is deliberately a viewer rather than a service: it performs no scraping "
     "and no modelling at request time, so what the audience sees cannot change underneath them during a "
     "presentation. The sentiment overlay can be toggled on the price chart, which is the clearest way to show the "
     "central finding, that tone and price track each other within the week and not beyond it.")

# ------------------------------------------------------------------ 5 results
h("5. Tests and results", 1)

h("5.1 Same-week and next-week correlation", 2)
para("Tone correlates +0.27 with the same week's return and −0.01 with the following week's. The first is "
     "expected: news is written about price moves that have already happened. The second is the question, and the "
     "answer is no. In variance terms, +0.27 corresponds to roughly 7% of the variation in contemporaneous "
     "returns, which is a real but modest relationship.")

h("5.2 Cross-sectional information coefficient", 2)
para("A portfolio does not act on absolute tone, it acts on relative tone, so the more relevant test ranks the "
     "six names each week and compares that ranking with the ranking of next week's returns. Averaged over 101 "
     "weeks the information coefficient is −0.005 with a t-statistic of −0.1. For reference, a usable signal in "
     "this literature sits near +0.05 with a t-statistic above 2. Slightly under half the weeks had a positive "
     "coefficient, which is what random rankings produce.")

h("5.3 The trading test", 2)
para("The rule buys the two highest-tone names and shorts the two lowest, equal weighted, rebalanced weekly. "
     "Compared against holding all six, which is the honest benchmark given that the sector roughly doubled, the "
     "result is decisive.")

table(
    ["Strategy", "Total return", "Sharpe", "Interpretation"],
    [["Sentiment long/short", "-36%", "-0.35", "worse than random"],
     ["Equal-weight, six names", "+103%", "+1.1", "benchmark"]],
    widths=[2.0, 1.3, 1.0, 1.9])
p = doc.add_paragraph()
r = p.add_run("Table 2. Backtest over 101 weekly rebalances.")
r.font.size = Pt(9); r.italic = True; r.font.color.rgb = MUTED

figure(BASE / "slides" / "chart_evidence.png",
       "Figure 4. Weekly information coefficient (left) and cumulative value of $1 for the trading rule against "
       "the benchmark (right).", width=6.2)

h("5.4 Trend plus tone", 2)
para("A natural extension, and the idea suggested in class, is to combine a technical trend with news tone: buy "
     "when price is above its 50-day average and tone is positive. Splitting every ticker-day into four states and "
     "measuring the next five trading days gives +1.46% for the both-bullish state, against +1.44% for price above "
     "the average alone and +1.56% for positive tone alone.")

para("Agreement therefore adds nothing. The strongest state in the sample is the one the rule would call a "
     "contradiction, price below trend with improving tone, which earns +1.76% and reads as mean reversion rather "
     "than confirmation.")

h("5.5 Robustness", 2)
para("To check that the null was not an artefact of one construction, four alternatives were tested: the change "
     "in tone rather than its level, tone relative to its own four-week average, headline count on its own, and "
     "horizons of two and four weeks. All landed within noise of zero. Headline length, tested as a proxy for how "
     "substantive a story is, showed no separation either: 14.5 words for positive headlines, 13.8 for neutral "
     "and 14.0 for negative.")

h("5.6 What the tests do not say", 2)
para("Three claims are often read into a result like this, and none of them follows. The first is that sentiment "
     "is useless. The same-week correlation of +0.27 is a real relationship, and it is what makes the null "
     "informative: the pipeline detects what exists and fails to detect what does not, which is the behaviour of a "
     "working measurement rather than a broken one.")

para("The second is that no model could work. What has been rejected is one construction: FinBERT on headlines, "
     "weekly aggregation, six names, this window. A different text source, a different horizon or a different "
     "cross-section could behave differently, and the pipeline is built so that those variations can be tested "
     "without rewriting the core.")

para("The third is that the backtest is the strongest evidence. It is the most persuasive to a non-specialist "
     "audience, but a single path through one sample is weak evidence on its own. It matters here because it "
     "agrees with two independent statistical tests, not because it is decisive by itself.")

# ------------------------------------------------------------------ 6 disclosures
h("6. Do disclosed trades carry information?", 1)

para("The disclosure data allows a different question, and one that is rarely asked in student projects: do "
     "members trade well in the window before we are told about it? For each trade we compute the return from the "
     "trade date to the filing date, and subtract the return on SPY over the same window, so that general market "
     "drift is removed. A second measure runs from the filing date forward thirty days, which is the only part an "
     "outside investor could act on.")

para("Of the 1,620 trades, 683 could be matched to price data and a market window. The results are in Figure 2 "
     "and Table 3.")

figure(BASE / "slides" / "chart_disclosures.png",
       "Figure 5. Excess return versus SPY before and after disclosure, with standard error bars.", width=5.6)

table(
    ["", "Before disclosure (trade to filing)", "After disclosure (filing + 30 days)"],
    [["Buys (n=471)", "-2.01% (t = -4.3)", "-0.80% (t = -1.5)"],
     ["Sells (n=212)", "-1.32% (t = -1.4)", "-1.32% (t = -1.8)"]],
    widths=[1.4, 2.3, 2.3])
p = doc.add_paragraph()
r = p.add_run("Table 3. Excess returns versus SPY, by disclosed direction.")
r.font.size = Pt(9); r.italic = True; r.font.color.rgb = MUTED

para("Two findings stand out. First, purchases underperform the market by two percentage points between the "
     "trade and the filing, a result that is statistically strong at a t-statistic of −4.3. Members in this "
     "sample were not buying short-term winners; on average they bought into weakness that continued. Second, "
     "after the filing both directions drift down relative to the market, and the difference between buying what "
     "they bought and shorting what they sold is small and statistically insignificant.")

para("The honest reading is that disclosed trades are not a usable signal for an outside investor. The 25-day "
     "median lag is the mechanism: by the time a trade is public, the information it might have carried has been "
     "absorbed. This is consistent with the main result rather than in tension with it, and it is worth stating "
     "explicitly, because disclosure data is often presented as though copying politicians were a strategy.")

# ------------------------------------------------------------------ 7 discussion
h("7. Discussion: what problem does this solve?", 1)

para("The project began as a forecasting exercise and ends as a measurement one. That is a legitimate outcome in "
     "quantitative finance, where most candidate signals fail, and where the value of a research process lies in "
     "how quickly and honestly it can reject them.")

para("Three things were built that outlast the negative result. The first is a collection layer that is "
     "polite, resumable and reproducible, and that reaches four different kinds of source: a news API, "
     "syndication feeds, market prices and government PDFs. The second is a scoring layer that turns unstructured "
     "text into a comparable time series per asset, which is the reusable part of any text-driven strategy. The "
     "third is an evaluation layer with three independent tests, so that a future signal can be judged on the "
     "same terms rather than on a single backtest.")

para("For an investment practitioner, the practical conclusion is about roles rather than returns. Sentiment of "
     "this kind is a monitoring instrument: it tells you what story the market is currently telling about a name, "
     "and it flags when that story turns. It does not tell you what to buy. A desk could use it for narrative risk "
     "and for event awareness, and should not use it for selection.")

para("The finding is also consistent with market efficiency in its semi-strong form. If headline tone predicted "
     "next week's return, it would be a widely available, cheap signal, and it would be arbitraged. That it "
     "correlates strongly with contemporaneous returns but not with forward ones is what one expects when "
     "information is absorbed quickly.")

h("7.1 What would change the conclusion", 2)
para("Two results would overturn it. A positive information coefficient that survives on a held-out period would "
     "suggest the relationship exists but is time-varying, and would need a regime explanation. A stronger result "
     "from a richer text source, such as transcripts rather than headlines, would suggest the failure is one of "
     "measurement rather than of market efficiency. Neither has been shown here, and stating the conditions in "
     "advance is what separates a test from a search.")

# ------------------------------------------------------------------ 8 limitations
h("8. Limitations", 1)

bullet("Headlines only. Article bodies, and especially transcripts of calls and hearings, carry more of the "
       "argument than the headline does. This is the most important limitation and the clearest next step.")
bullet("Sample size. Six names and 105 weeks. That is enough to reject a strong signal, not enough to rule out a "
       "subtle one, and the sector-specific window coincides with a single strong uptrend.")
bullet("Coverage gaps. Seventy-one of 312 planned GDELT windows were lost to rate limiting, so parts of 2025 are "
       "thinner than others, and the second year leans toward NVIDIA because of the inherited corpus.")
bullet("Measurement choice. The scalar discards the neutral probability, so strongly neutral headlines and "
       "uncertain ones both score near zero. A full distribution would be more faithful.")
bullet("Disclosure limits. Amounts are bands, the sample is 401 filings rather than the full record, and the "
       "lag makes the data historical by construction.")

# ------------------------------------------------------------------ 9 conclusion
h("9. Conclusion", 1)

para("News tone for six AI-chip stocks does not predict the following week's return. The contemporaneous "
     "relationship is real at +0.27, the forward one is zero, the cross-sectional information coefficient is "
     "−0.005 over 101 weeks, and a long/short rule built on it loses 36% while the sector gains 103%. Combining "
     "tone with a moving-average trend does not help, and disclosed congressional trades do not help either.")

para("What the project demonstrates is a complete path from raw web data to a tested claim: scraping with "
     "respect for the rules, language-model scoring, careful aggregation, and three independent tests. The "
     "pipeline is the durable output. Pointed at richer text, in particular transcripts of what executives, "
     "investors and policymakers actually say, the same chain would produce a more complete measure of tone, and "
     "the bar it would have to beat is now documented.")

# ------------------------------------------------------------------ refs
h("References", 1)
for ref in [
    "Araci, D. (2019) FinBERT: Financial Sentiment Analysis with Pre-trained Language Models. arXiv:1908.10063.",
    "GDELT Project (2024) DOC 2.0 API. Available at: https://api.gdeltproject.org/api/v2/doc/doc",
    "House of Representatives (2026) Financial Disclosure Reports. Available at: https://disclosures-clerk.house.gov",
    "Loughran, T. and McDonald, B. (2011) When Is a Liability Not a Liability? Journal of Finance, 66(1).",
    "Scrapy (2024) Scrapy documentation. Available at: https://docs.scrapy.org",
    "STOCK Act (2012) Stop Trading on Congressional Knowledge Act, Public Law 112-105.",
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(ref)
    r.font.size = Pt(9.5)

doc.save(OUT)

# word count
words = sum(len(p.text.split()) for p in doc.paragraphs)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            words += len(cell.text.split())
print(f"wrote {OUT}")
print(f"word count (body + tables): {words}")
