"""Rough visual preview of the pptx (no LibreOffice on this machine).

Renders each slide with PIL using the real shape geometry from the file, so
overflow and placement problems show up before anyone opens PowerPoint.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation

BASE = Path(__file__).resolve().parents[1]
DECK = BASE / "slides" / "Final_Presentation.pptx"
OUT = BASE / ".tmp" / "deck_preview"
OUT.mkdir(parents=True, exist_ok=True)

SCALE = 1400 / 13.333  # px per inch
FONT = "/System/Library/Fonts/Helvetica.ttc"
FONT_B = "/System/Library/Fonts/Helvetica.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, int(size * SCALE / 72 * 1.0))


prs = Presentation(DECK)
w_px = int(prs.slide_width / 914400 * SCALE)
h_px = int(prs.slide_height / 914400 * SCALE)

for idx, slide in enumerate(prs.slides, 1):
    img = Image.new("RGB", (w_px, h_px), "white")
    d = ImageDraw.Draw(img)

    for sh in slide.shapes:
        x = sh.left / 914400 * SCALE
        y = sh.top / 914400 * SCALE
        w = sh.width / 914400 * SCALE
        h = sh.height / 914400 * SCALE

        if sh.shape_type == 13:  # picture
            try:
                pic = Image.open(sh.image.blob and __import__("io").BytesIO(sh.image.blob))
                pic = pic.convert("RGB").resize((max(1, int(w)), max(1, int(h))))
                img.paste(pic, (int(x), int(y)))
            except Exception as exc:
                d.rectangle([x, y, x + w, y + h], outline="#cccccc")
                print("picture failed", exc)
            continue

        if sh.has_text_frame and sh.text_frame.text.strip():
            cy = y
            for p in sh.text_frame.paragraphs:
                if not p.runs:
                    continue
                size = p.runs[0].font.size.pt if p.runs[0].font.size else 18
                bold = bool(p.runs[0].font.bold)
                colour = "#111827"
                if p.runs[0].font.color and p.runs[0].font.color.rgb:
                    colour = f"#{p.runs[0].font.color.rgb}"
                f = font(size, bold)

                for hard in p.runs[0].text.split("\n"):
                    line = ""
                    for word in hard.split(" "):
                        probe = (line + " " + word).strip()
                        if d.textlength(probe, font=f) > w and line:
                            d.text((x, cy), line, font=f, fill=colour)
                            cy += size * SCALE / 72 * 1.28
                            line = word
                        else:
                            line = probe
                    if line:
                        d.text((x, cy), line, font=f, fill=colour)
                        cy += size * SCALE / 72 * 1.28

            if cy > h_px:
                print(f"slide {idx}: text overflows bottom ({cy:.0f}px)")

        # page number helper
    d.rectangle([0, 0, w_px, 8], fill="#2563eb")
    img.save(OUT / f"slide{idx}.png")
    print("rendered", idx)

# contact sheet, 2 columns
files = sorted(OUT.glob("slide*.png"), key=lambda p: int(p.stem.replace("slide", "")))
cols, rows = 2, (len(files) + 1) // 2
tw, th = w_px // 2, h_px // 2
sheet = Image.new("RGB", (cols * tw + 30, rows * th + 20 * rows), "#e5e7eb")
for i, f in enumerate(files):
    im = Image.open(f).resize((tw, th))
    cx = (i % cols) * (tw + 10)
    cy = (i // cols) * (th + 20)
    sheet.paste(im, (cx, cy))
sheet.save(OUT / "contact.png")
print("wrote", OUT / "contact.png")
