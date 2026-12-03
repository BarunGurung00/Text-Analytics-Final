"""Rebuilds the deck keeping the written text, swapping in our real charts."""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parents[1]
S = BASE / "slides"
OUT = S / "Final_Presentation.pptx"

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
M = Inches(0.75)
W = prs.slide_width - 2 * M


def new_slide():
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.09))
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
    return s


def text(s, x, y, w, h, body, size=16, color=INK, bold=False,
         align=PP_ALIGN.LEFT, spacing=1.2, space_after=6):
    box = s.shapes.add_textbox(int(x), int(y), int(w), int(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(body if isinstance(body, list) else [body]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = "Helvetica Neue"
    return box


def fit(s, path, max_w, max_h, x=0, y=Inches(1.4), centre=True):
    iw, ih = Image.open(path).size
    r = min(max_w / iw, max_h / ih)
    w, h = int(iw * r), int(ih * r)
    if centre:
        x = int((prs.slide_width - w) / 2)
    return s.shapes.add_picture(str(path), int(x), int(y), width=w, height=h)


def footer(s, left, num):
    text(s, M, Inches(6.98), Inches(10), Inches(0.3), left, size=9, color=FAINT)
    text(s, prs.slide_width - M - Inches(0.6), Inches(6.98), Inches(0.6), Inches(0.3),
         str(num), size=9, color=FAINT, align=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- 1 title
s = new_slide()
text(s, M, Inches(1.45), W, Inches(0.4),
     "Web scraping and text analytics in quantitative finance", size=15, color=MUTED)
text(s, M, Inches(1.95), Inches(11.2), Inches(1.3),
     "Does news tone predict\nAI-chip returns?", size=42, bold=True, spacing=1.05)
text(s, M, Inches(3.75), Inches(10.4), Inches(1.0),
     "An empirical pipeline that scrapes news, scores headlines with FinBERT and tests whether weekly "
     "cross-sectional tone forecasts subsequent returns.", size=15, color=INK, spacing=1.35)
text(s, M, Inches(5.05), Inches(8), Inches(0.35),
     "https://text-analytics-final.vercel.app/", size=13, color=BLUE)
text(s, M, Inches(5.75), Inches(9), Inches(0.35),
     "Barun Gurung · 20349397", size=15, bold=True)
text(s, M, Inches(6.10), Inches(9), Inches(0.35),
     "Module leader: Simon Yiu", size=13, color=MUTED)

# ---------------------------------------------------------------- 2 architecture
s = new_slide()
text(s, M, Inches(0.50), Inches(6), Inches(0.5), "System architecture", size=25, bold=True)

fit(s, S / "architecture_light3.png", Inches(7.15), Inches(5.0), x=Inches(0.15), y=Inches(1.85), centre=False)

rx = Inches(7.85)
rw = Inches(4.6)
text(s, rx, Inches(1.35), rw, Inches(0.3), "1  Data sources", size=13, bold=True)
text(s, rx, Inches(1.68), rw, Inches(0.7),
     "GDELT news API · US House Clerk disclosures · Yahoo Finance (yfinance)", size=11.5, color=MUTED, spacing=1.3)
text(s, rx, Inches(2.55), rw, Inches(0.3), "2  Pipeline", size=13, bold=True)
text(s, rx, Inches(2.88), rw, Inches(0.9),
     "Scrapy -> dedupe (SHA1 URL) -> parser & price pull -> FinBERT scoring -> weekly panel", size=11.5, color=MUTED, spacing=1.3)
text(s, rx, Inches(3.80), rw, Inches(0.3), "3  Guardrails", size=13, bold=True)
text(s, rx, Inches(4.13), rw, Inches(0.7),
     "Respect robots.txt · request throttling · resumable state for long crawls", size=11.5, color=MUTED, spacing=1.3)
text(s, rx, Inches(5.00), rw, Inches(0.3), "4  Outputs", size=13, bold=True)
text(s, rx, Inches(5.33), rw, Inches(0.9),
     "Jupyter notebook for analysis · JSON for dashboard (Next.js)", size=11.5, color=MUTED, spacing=1.3)

text(s, M, Inches(6.55), Inches(11), Inches(0.3),
     "Design note: every box in the production diagram maps to code in the repository; processing is modular and resumable.",
     size=9.5, color=FAINT)
footer(s, "Scrape → dedupe → score → aggregate → test", 2)

# ---------------------------------------------------------------- 3 datasets
s = new_slide()
text(s, M, Inches(0.50), W, Inches(0.5), "Three datasets, three sources", size=25, bold=True)
text(s, M, Inches(1.05), Inches(11.6), Inches(0.5),
     "Prices and news: two years (Dec 2024 – Dec 2026). Disclosures: transaction reports (not portfolios) from the US House Clerk.",
     size=12, color=MUTED)

cw = Inches(3.85); gap = Inches(0.25); y0 = Inches(1.75); ch = Inches(1.95)
cards = [
    ("Price", "3,006 bars", "6 tickers via yfinance — adjusted close, weekly aggregation"),
    ("News", "51,497 headlines", "GDELT (Dec 2024–Nov 2025), weekly after dedupe"),
    ("Holdings / disclosures", "1,620 trades", "401 PDF filings · 63 members · banded $1k–$5m · median 25-day lag"),
]
for i, (label, big, sub) in enumerate(cards):
    x = M + i * (cw + gap)
    box = s.shapes.add_shape(1, int(x), int(y0), int(cw), int(ch))
    box.fill.solid(); box.fill.fore_color.rgb = PALE; box.line.color.rgb = LINE
    text(s, x + Inches(0.25), y0 + Inches(0.18), cw - Inches(0.45), Inches(0.25), label.upper(), size=10, color=MUTED, bold=True)
    text(s, x + Inches(0.25), y0 + Inches(0.48), cw - Inches(0.45), Inches(0.4), big, size=22, bold=True)
    text(s, x + Inches(0.25), y0 + Inches(0.98), cw - Inches(0.45), Inches(0.9), sub, size=10, color=MUTED, spacing=1.25)

text(s, M, Inches(4.05), Inches(11.6), Inches(0.9),
     "Three of the six tickers appear in the top twenty most-disclosed names and are net bought more than sold.",
     size=12, color=INK)

fit(s, S / "chart_congress.png", Inches(6.9), Inches(2.15), x=Inches(5.6), y=Inches(4.55), centre=False)
text(s, M, Inches(4.55), Inches(4.6), Inches(1.6), [
    "Most-disclosed names, buys vs sells.",
    "Our six are marked with ▸.",
], size=10.5, color=MUTED, spacing=1.35)
footer(s, "Disclosure amounts are ranges; 45-day legal filing window", 3)

# ---------------------------------------------------------------- 4 processing
s = new_slide()
text(s, M, Inches(0.50), W, Inches(0.5), "Processing and analysis", size=25, bold=True)

fit(s, S / "chart_price_tone.png", Inches(7.35), Inches(4.4), x=Inches(0.30), y=Inches(1.55), centre=False)

rx = Inches(7.95); rw = Inches(4.55)
steps = [
    ("01  Score headlines", "Apply FinBERT to each headline -> score = P(pos) − P(neg)."),
    ("02  Aggregate weekly", "Average scores by stock × week -> 630 ticker-weeks."),
    ("03  Join to prices", "Merge weekly tone with returns and the 50-day MA for the cross-sectional tests."),
    ("04  Sanity checks", "57% of headlines are neutral; identical words appear on both sides, so repetition alone is not signal."),
]
y = Inches(1.50)
for head, sub in steps:
    text(s, rx, y, rw, Inches(0.28), head, size=12.5, bold=True)
    text(s, rx, y + Inches(0.28), rw, Inches(0.6), sub, size=10.5, color=MUTED, spacing=1.25)
    y += Inches(1.18)

text(s, M, Inches(6.25), Inches(11.4), Inches(0.4),
     "Result: 630 ticker-weeks with matched tone and price — suitable for weekly cross-sectional ranking tests.",
     size=11, color=MUTED)
footer(s, "ProsusAI/finbert · 480 headlines per second", 4)

# ---------------------------------------------------------------- 5 tests
s = new_slide()
text(s, M, Inches(0.50), W, Inches(0.5), "Tests — rank, trade, evaluate", size=25, bold=True)
text(s, M, Inches(1.02), Inches(11.6), Inches(0.45),
     "Each week rank the six names by aggregated tone; long the top two, short the bottom two. Evaluate IC and P&L across 101 weekly cross-sections.",
     size=11.5, color=MUTED)

fit(s, S / "chart_evidence.png", Inches(11.7), Inches(3.55), y=Inches(1.70))

text(s, M, Inches(5.40), Inches(11.6), Inches(0.4),
     "Weekly IC ≈ −0.005 (t ≈ −0.1)   ·   long/short cumulative P&L −36%   ·   equal-weight benchmark +103%",
     size=13, bold=True)
text(s, M, Inches(5.90), Inches(11.6), Inches(0.4),
     "Interpretation: the ranking contains no forward information. Tone and price move together within the same week; trading the ranking produced no economic value.",
     size=11, color=MUTED)
footer(s, "101 weekly cross-sections · 630 ticker-weeks", 5)

# ---------------------------------------------------------------- 6 conclusion
s = new_slide()
text(s, M, Inches(0.50), W, Inches(0.5), "Conclusion", size=25, bold=True)

pts = [
    ("Headlines are narrow",
     "On their own, headlines largely reflect contemporaneous price moves and provide little predictive power for next-week returns."),
    ("Tone is broader than headlines",
     "Executive interviews, earnings calls and hearings contain richer forward-looking signals; expanding sources (audio to transcript) may capture that signal."),
    ("Pipeline value",
     "The modular chain (scrape -> dedupe -> score -> aggregate -> test) is reusable: swap sources to evaluate richer text without changing the processing core."),
    ("Combine signals",
     "Actionable signals are more convincing when orthogonal indicators align: technical breakouts, positive tone and disclosure activity together may merit trading consideration."),
]
y = Inches(1.30)
for head, sub in pts:
    dot = s.shapes.add_shape(1, M, y + Inches(0.09), Inches(0.09), Inches(0.09))
    dot.fill.solid(); dot.fill.fore_color.rgb = BLUE; dot.line.fill.background()
    text(s, M + Inches(0.28), y, Inches(11.2), Inches(0.3), head, size=14, bold=True)
    text(s, M + Inches(0.28), y + Inches(0.28), Inches(11.2), Inches(0.55), sub, size=10.5, color=MUTED, spacing=1.25)
    y += Inches(1.16)

text(s, M, Inches(6.35), Inches(10), Inches(0.3), "Thank you — questions", size=12, color=FAINT)
footer(s, "text-analytics-final.vercel.app", 6)

prs.save(OUT)
print("wrote", OUT)
