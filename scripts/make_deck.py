"""Builds slides/Assessment_Final.pptx - light, 7 slides, 16:9."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parents[1]
SLIDES = BASE / "slides"
OUT = SLIDES / "Assessment_Final.pptx"

INK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x6B, 0x72, 0x80)
FAINT = RGBColor(0x9C, 0xA3, 0xAF)
BLUE = RGBColor(0x25, 0x63, 0xEB)
LINE = RGBColor(0xE5, 0xE7, 0xEB)
PALE = RGBColor(0xF7, 0xF8, 0xFA)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

M = Inches(0.85)
W = prs.slide_width - 2 * M


def new_slide():
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.09))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    return s


def text(s, x, y, w, h, body, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT,
         spacing=1.2, anchor=MSO_ANCHOR.TOP, space_after=6):
    box = s.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    lines = body if isinstance(body, list) else [body]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "Helvetica Neue"
    return box


def fit(s, path, max_w, max_h, x=None, y=Inches(1.6), centre=True):
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = int(iw * ratio), int(ih * ratio)
    if centre:
        x = int((prs.slide_width - w) / 2)
    elif x is None:
        x = M
    return s.shapes.add_picture(str(path), int(x), int(y), width=w, height=h)


def card(s, x, y, w, h, label, big, sub_lines):
    box = s.shapes.add_shape(1, x, y, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = PALE
    box.line.color.rgb = LINE
    text(s, x + Inches(0.28), y + Inches(0.22), w - Inches(0.5), Inches(0.3),
         label.upper(), size=11, color=MUTED, bold=True)
    text(s, x + Inches(0.28), y + Inches(0.62), w - Inches(0.5), Inches(0.6),
         big, size=26, bold=True)
    text(s, x + Inches(0.28), y + Inches(1.28), w - Inches(0.5), h - Inches(1.4),
         sub_lines, size=11.5, color=MUTED, spacing=1.35, space_after=2)


def footer(s, left, num):
    text(s, M, Inches(6.98), Inches(10), Inches(0.3), left, size=9, color=FAINT)
    text(s, prs.slide_width - M - Inches(0.6), Inches(6.98), Inches(0.6), Inches(0.3),
         str(num), size=9, color=FAINT, align=PP_ALIGN.RIGHT)


# ============================================================ 1 title
s = new_slide()
text(s, M, Inches(1.55), W, Inches(0.4),
     "Web Scraping and Text Analytics in Quantitative Finance", size=15, color=MUTED)
text(s, M, Inches(2.05), Inches(11), Inches(1.5),
     "Does news tone predict\nAI-chip returns?", size=44, bold=True, spacing=1.05)
text(s, M, Inches(4.35), Inches(10), Inches(0.4),
     "Six stocks · two years · 51,497 headlines", size=20, color=MUTED)
text(s, M, Inches(5.55), Inches(6), Inches(0.4), "Barun Gurung  ·  20349397", size=16, bold=True)
text(s, M, Inches(5.95), Inches(6), Inches(0.4), "Module leader: Simon Yiu", size=14, color=MUTED)

# ============================================================ 2 architecture
s = new_slide()
text(s, M, Inches(0.55), Inches(6), Inches(0.6), "System architecture", size=26, bold=True)

fit(s, SLIDES / "architecture_light3.png", Inches(7.55), Inches(5.0),
    x=Inches(0.05), y=Inches(1.95), centre=False)

rx = Inches(7.15)
rw = Inches(5.3)
text(s, rx, Inches(1.45), rw, Inches(4.9), [
    "Three sources",
    "     GDELT news API · House Clerk · Yahoo Finance",
    "One pipeline",
    "     Scrapy -> dedupe -> FinBERT -> weekly panel",
    "Guardrails",
    "     robots.txt · throttling · resumable state",
    "Two outputs",
    "     notebook for the analysis, JSON for the dashboard",
], size=13.5, color=INK, spacing=1.2, space_after=10)
footer(s, "every box in the diagram is code in the repository", 2)

# ============================================================ 3 data
s = new_slide()
text(s, M, Inches(0.5), W, Inches(0.5), "Three datasets, three sources", size=26, bold=True)
text(s, M, Inches(1.06), W, Inches(0.35),
     "Prices and news cover two years; disclosures are transactions, not portfolios",
     size=13, color=MUTED)

cw = Inches(3.72)
gap = Inches(0.30)
y0 = Inches(1.58)
ch = Inches(2.35)

card(s, M, y0, cw, ch, "Price", "3,006 bars", [
    "Yahoo Finance via yfinance",
    "6 tickers · adjusted close",
    "Dec 2024 – Dec 2026",
])
card(s, M + cw + gap, y0, cw, ch, "News", "51,497 headlines", [
    "GDELT API · Dec 2024 – Nov 2025",
    "CNBC · WSJ · MarketWatch · SA",
    "weekly after dedupe",
])
card(s, M + 2 * (cw + gap), y0, cw, ch, "Holdings", "1,620 trades", [
    "US House Clerk · 401 PDFs",
    "63 members · $1k–$5m bands",
    "median 25-day lag",
])

text(s, M, Inches(4.35), Inches(5.3), Inches(0.4), "What the holdings data looks like", size=13, bold=True)
text(s, M, Inches(4.75), Inches(5.3), Inches(1.7), [
    "MSFT, ACN and NVDA are the most",
    "disclosed names. Three of our six",
    "sit in the top twenty, and all",
    "three are bought more than sold.",
], size=12, color=MUTED, spacing=1.4, space_after=2)

fit(s, SLIDES / "chart_congress.png", Inches(6.55), Inches(2.45),
    x=Inches(6.30), y=Inches(4.15), centre=False)
footer(s, "disclosure amounts are ranges; 45-day legal filing window", 3)

# ============================================================ 4 processing
s = new_slide()
text(s, M, Inches(0.5), W, Inches(0.5), "Processing and analysis", size=26, bold=True)
text(s, M, Inches(1.05), W, Inches(0.35),
     "Every headline scored, then averaged into one number per stock per week",
     size=13, color=MUTED)

fit(s, SLIDES / "chart_price_tone.png", Inches(7.85), Inches(4.75),
    x=Inches(0.40), y=Inches(1.65), centre=False)

rx = Inches(8.45)
rw = Inches(4.1)
text(s, rx, Inches(1.80), rw, Inches(4.3), [
    "FinBERT, not a word list",
    "     each headline -> P(pos) − P(neg)",
    "57% neutral",
    "     most wire copy reports,",
    "     it does not judge",
    "630 ticker-weeks",
    "     tone joined to price, weekly",
    "Same words, both directions",
    "     repetition is not signal",
], size=13.5, color=INK, spacing=1.2, space_after=10)
footer(s, "ProsusAI/finbert · 480 headlines per second on a laptop GPU", 4)

# ============================================================ 5 tests
s = new_slide()
text(s, M, Inches(0.5), W, Inches(0.5), "The tests", size=26, bold=True)
text(s, M, Inches(1.02), W, Inches(0.35),
     "Rank the six names by tone each week, hold the top two, short the bottom two",
     size=13, color=MUTED)

fit(s, SLIDES / "chart_evidence.png", Inches(11.9), Inches(4.15), y=Inches(1.42))

text(s, M, Inches(5.70), W, Inches(0.45),
     "IC −0.005 (t −0.1) across 101 weeks        ·        long/short −36%   vs   equal weight +103%",
     size=14, bold=True)
text(s, M, Inches(6.16), W, Inches(0.4),
     "No forward information in the ranking, and no money in trading it.",
     size=12, color=MUTED)
footer(s, "630 ticker-weeks · 101 weekly cross-sections", 5)

# ============================================================ 6 insights
s = new_slide()
text(s, M, Inches(0.55), W, Inches(0.5), "What the data says", size=26, bold=True)

items = [
    ("−0.005", "No forward signal",
     "Rank correlation between this week's tone and next week's return, over 101 weeks."),
    ("−36% vs +103%", "Trading it destroys value",
     "Long the two most positive, short the two most negative, against holding all six."),
    ("57%", "Repetition is not direction",
     "Most headlines are neutral, and the same words top both the positive and negative corpora."),
    ("17 trades", "Congress holds the same names",
     "NVDA is the third most-disclosed ticker: 15 buys to 2 sells."),
]

y = Inches(1.60)
for big, head, sub in items:
    text(s, M, y, Inches(3.2), Inches(0.5), big, size=21, bold=True, color=BLUE)
    text(s, M + Inches(3.4), y - Inches(0.02), Inches(8.3), Inches(0.35), head, size=15, bold=True)
    text(s, M + Inches(3.4), y + Inches(0.34), Inches(8.3), Inches(0.4), sub, size=12, color=MUTED)
    y += Inches(1.16)

footer(s, "51,497 headlines · 630 ticker-weeks · 1,620 disclosed trades", 6)

# ============================================================ 7 conclusion
s = new_slide()
text(s, M, Inches(0.60), W, Inches(0.6), "Conclusion", size=28, bold=True)

points = [
    ("Headlines are one narrow slice of tone.",
     "On their own they are not a trading signal: they follow price in the same week and say nothing about the next."),
    ("Tone is broader than the headline.",
     "What executives, fund managers and policymakers say in interviews, calls and hearings may carry more of it - and scraping can reach that audio and transcribe it."),
    ("The pipeline is the useful part.",
     "Scrape, dedupe, score, aggregate weekly, test. Swap the source and the same chain works for richer text."),
    ("Signals are more convincing together.",
     "A 50-day breakout, positive tone and a congressional buy side by side may give an indication worth acting on."),
    ("And the bar is now set.",
     "Headlines alone score an IC of -0.005 over 630 ticker-weeks. Any richer tone source has to beat that baseline."),
]

y = Inches(1.55)
for head, sub in points:
    ax = s.shapes.add_shape(1, M, y + Inches(0.11), Inches(0.09), Inches(0.09))
    ax.fill.solid(); ax.fill.fore_color.rgb = BLUE; ax.line.fill.background()
    text(s, M + Inches(0.30), y, Inches(11.0), Inches(0.32), head, size=15, bold=True)
    text(s, M + Inches(0.30), y + Inches(0.32), Inches(11.0), Inches(0.3), sub, size=11.5, color=MUTED)
    y += Inches(0.94)

text(s, M, Inches(6.35), Inches(11.2), Inches(0.4),
     "A null result, tested on 630 ticker-weeks, is still a result.", size=13, color=FAINT)
footer(s, "Thank you - questions", 7)

prs.save(OUT)
print("wrote", OUT)
