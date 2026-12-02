"""Builds slides/Assessment_Final.pptx - light, minimal, 16:9."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

BASE = Path(__file__).resolve().parents[1]
SLIDES = BASE / "slides"
OUT = SLIDES / "Assessment_Final.pptx"

INK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x6B, 0x72, 0x80)
BLUE = RGBColor(0x25, 0x63, 0xEB)
GREEN = RGBColor(0x05, 0x96, 0x69)
RED = RGBColor(0xDC, 0x26, 0x26)
LINE = RGBColor(0xE5, 0xE7, 0xEB)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

M = Inches(0.85)          # left margin
W = prs.slide_width - 2 * M


def slide():
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(0.09))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    return s


def text(s, x, y, w, h, body, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
         spacing=1.15, anchor=MSO_ANCHOR.TOP):
    box = s.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(body if isinstance(body, list) else [body]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "Helvetica Neue"
    return box


def footer(s, text_str, num):
    text(s, M, Inches(6.95), Inches(9), Inches(0.3), text_str, size=10, color=MUTED)
    text(s, prs.slide_width - M - Inches(0.8), Inches(6.95), Inches(0.8), Inches(0.3),
         str(num), size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def fit(s, path, max_w, max_h, y, centre=True):
    """Place an image scaled to fit a box, centred horizontally."""
    from PIL import Image
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    x = (prs.slide_width - w) / 2 if centre else M
    return s.shapes.add_picture(str(path), int(x), int(y), width=int(w), height=int(h))


def picture(s, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = w
    if h:
        kw["height"] = h
    return s.shapes.add_picture(str(path), x, y, **kw)


# ---------------------------------------------------------------- 1 title
s = slide()
text(s, M, Inches(1.55), W, Inches(0.5),
     "Web Scraping and Text Analytics in Quantitative Finance", size=15, color=MUTED)
text(s, M, Inches(2.05), Inches(11.2), Inches(1.6),
     "Does news tone predict\nAI-chip returns?", size=44, bold=True, spacing=1.05)
text(s, M, Inches(4.35), Inches(11), Inches(0.5),
     "Six stocks · two years · 51,497 headlines", size=20, color=MUTED)
text(s, M, Inches(5.55), Inches(6), Inches(0.4), "Barun Gurung  ·  20349397", size=16, bold=True)
text(s, M, Inches(5.95), Inches(6), Inches(0.4), "Module leader: Simon Yiu", size=14, color=MUTED)

# ---------------------------------------------------------------- 2 question
s = slide()
text(s, M, Inches(0.9), W, Inches(0.9), "The question", size=30, bold=True)
text(s, M, Inches(2.0), Inches(10.6), Inches(3.2), [
    "Six AI-chip stocks — NVDA, AMD, AVGO, MU, TSM, INTC.",
    "Two years of news, scored headline by headline.",
    "Does this week's tone tell you anything about next week's return?",
], size=23, spacing=1.5)
text(s, M, Inches(5.5), Inches(10.6), Inches(0.8),
     "If it does, it is tradable. If it does not, it is a monitor — and worth saying so.",
     size=18, color=MUTED)
footer(s, "Web Scraping and Text Analytics in Quantitative Finance", 2)

# ---------------------------------------------------------------- 3 architecture
s = slide()
text(s, M, Inches(0.55), W, Inches(0.6), "How the system works", size=26, bold=True)
text(s, M, Inches(1.2), Inches(10), Inches(0.4),
     "Four data sources, one pipeline, two deliverables", size=15, color=MUTED)
fit(s, SLIDES / "architecture_light_cropped.png", Inches(11.3), Inches(5.35), Inches(1.50))
footer(s, "GDELT · publisher RSS · US House Clerk · Yahoo Finance", 3)

# ---------------------------------------------------------------- 4 data
s = slide()
text(s, M, Inches(0.55), W, Inches(0.6), "What the data looks like", size=26, bold=True)
text(s, M, Inches(1.2), Inches(11), Inches(0.4),
     "Price with its 50-day average, and the tone of that week's news", size=15, color=MUTED)
fit(s, SLIDES / "chart_price_tone.png", Inches(11.2), Inches(5.05), Inches(1.60))
footer(s, "51,497 headlines · 630 ticker-weeks · Dec 2024 – Dec 2026", 4)

# ---------------------------------------------------------------- 5 narrative
s = slide()
text(s, M, Inches(0.55), W, Inches(0.6), "What the news talks about", size=26, bold=True)
text(s, M, Inches(1.2), Inches(11), Inches(0.4),
     "The same words dominate good and bad weeks — repetition is not direction", size=15, color=MUTED)
fit(s, SLIDES / "chart_narrative.png", Inches(11.0), Inches(3.9), Inches(2.0))
footer(s, "term frequency after removing generic and finance stopwords", 5)

# ---------------------------------------------------------------- 6 finding
s = slide()
text(s, M, Inches(0.55), W, Inches(0.6), "The finding", size=26, bold=True)
fit(s, SLIDES / "chart_evidence.png", Inches(11.6), Inches(3.75), Inches(1.30))
text(s, M, Inches(5.35), Inches(11.6), Inches(0.5), [
    "+0.27 same week        −0.01 next week        IC −0.005  (t −0.1)",
], size=19, bold=True)
text(s, M, Inches(5.85), Inches(11.6), Inches(0.6), [
    "Long/short loses 36% while simply holding the six gains 103%.",
], size=17, color=MUTED)
footer(s, "605 weeks of cross-sectional tests · 2024-12 → 2026-12", 6)

# ---------------------------------------------------------------- 7 congress
s = slide()
text(s, M, Inches(0.55), W, Inches(0.6), "A second lens: congressional disclosures", size=26, bold=True)
text(s, M, Inches(1.2), Inches(11), Inches(0.4),
     "1,620 trades by 63 members, scraped from the House Clerk's PDFs", size=15, color=MUTED)
fit(s, SLIDES / "chart_congress.png", Inches(11.2), Inches(4.60), Inches(1.80))
footer(s, "Amounts are disclosed in bands; median 25 days between trade and filing", 7)

# ---------------------------------------------------------------- 8 lessons
s = slide()
text(s, M, Inches(0.9), W, Inches(0.9), "What we learned", size=30, bold=True)
text(s, M, Inches(2.2), Inches(11), Inches(3.6), [
    "Tone is priced when it is published, not before.",
    "The pipeline is the deliverable — the signal is not.",
    "Its use is monitoring narrative risk, not picking stocks.",
], size=25, spacing=1.7)
text(s, M, Inches(6.1), Inches(11), Inches(0.5),
     "A null result, tested on 630 ticker-weeks, is still a result.", size=17, color=MUTED)
footer(s, "Thank you — questions", 8)

prs.save(OUT)
print("wrote", OUT, "|", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
