#!/usr/bin/env python3
"""Draw entry.png (1024x1024) for the make.fun news-image-20261206 bounty.

Build-time helper only. It needs Pillow and DejaVu, which are NOT part of
the graded entry: the grader runs main.py (standard library only), which
copies the finished entry.png to /output/entry.png. The picture itself is
vector shapes plus text drawn from stories.json -- no photos, no external
artwork, no pictures of real people. Run: python3 render.py
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
SIZE = 1024

NAVY = (20, 33, 61)
GOLD = (217, 164, 65)
PAPER = (247, 243, 234)
INK = (26, 32, 44)
MUTED = (74, 85, 104)
CRIMSON = (185, 28, 28)
WHITE = (255, 255, 255)
CARD_BG = (255, 255, 255)
EDGE = (203, 213, 225)

REGION_FILL = {
    "EUROPE": (29, 78, 216),
    "ASIA": (180, 83, 9),
    "MIDDLE EAST": (124, 58, 237),
    "NORTH AMERICA": (15, 118, 110),
    "SOUTH AMERICA": (21, 128, 61),
    "AFRICA": (194, 65, 12),
    "OCEANIA": (3, 105, 161),
    "WORLD": (71, 85, 105),
}

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf",
]


def load_font(bold, size):
    suffix = "Bold" if bold else "Regular"
    plain = "" if bold else ""
    for pattern in FONT_DIRS:
        for name in (suffix, plain):
            if not name:
                continue
            path = pattern % name
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    # DejaVu regular file has no "Regular" in its name.
    for pattern in FONT_DIRS:
        path = pattern % ""
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise SystemExit("no usable font found on this machine")


def text_width(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap_text(draw, text, fnt, width):
    out, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if text_width(draw, trial, fnt) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def spaced_text(draw, pos, text, fnt, fill, gap=6):
    """Draw text with letter spacing; returns the x just past the text."""
    x, y = pos
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += text_width(draw, ch, fnt) + gap
    return x


def fit_headline(draw, text, fnt, width):
    while text_width(draw, text, fnt) > width and fnt.size > 17:
        fnt = load_font(True, fnt.size - 1)
    return fnt


def draw_globe(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=4)
    draw.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=GOLD, width=3)
    draw.line([cx - r, cy, cx + r, cy], fill=GOLD, width=3)
    draw.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 0, 360, fill=GOLD, width=3)


def draw_header(draw):
    draw.rectangle([0, 0, SIZE, 148], fill=NAVY)
    draw.rectangle([0, 148, SIZE, 152], fill=GOLD)
    draw_globe(draw, 948, 74, 46)
    draw.text((28, 26), "SUNDAY 6 DECEMBER 2026",
              font=load_font(True, 56), fill=WHITE)
    spaced_text(draw, (30, 100), "THE WORLD IN ONE IMAGE",
                load_font(True, 25), GOLD, gap=7)


def draw_lead(draw, lead):
    top, bottom = 168, 352
    draw.rounded_rectangle([28, top, SIZE - 28, bottom], radius=10,
                           fill=NAVY, outline=GOLD, width=2)
    draw.rectangle([28, top + 10, 40, bottom - 10], fill=CRIMSON)
    draw.text((58, top + 14), lead["tag"],
              font=load_font(True, 19), fill=GOLD)
    draw.text((56, top + 44), lead["headline"],
              font=load_font(True, 56), fill=WHITE)
    lines = wrap_text(draw, lead["summary"], load_font(False, 23),
                      SIZE - 28 - 56 - 28)
    y = top + 118
    for line in lines[:2]:
        draw.text((58, y), line, font=load_font(False, 23),
                  fill=(226, 232, 240))
        y += 31


def draw_card(draw, story, x0, y0, w, h):
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=8,
                           fill=CARD_BG, outline=EDGE, width=1)
    tag = story["region"]
    tag_font = load_font(True, 15)
    tw = text_width(draw, tag, tag_font)
    draw.rounded_rectangle([x0 + 14, y0 + 10, x0 + 14 + tw + 18, y0 + 30],
                           radius=10, fill=REGION_FILL[tag])
    draw.text((x0 + 23, y0 + 12), tag, font=tag_font, fill=WHITE)
    head_font = fit_headline(draw, story["headline"], load_font(True, 23), w - 28)
    draw.text((x0 + 14, y0 + 36), story["headline"], font=head_font, fill=NAVY)
    body_font = load_font(False, 18)
    lines = wrap_text(draw, story["summary"], body_font, w - 28)
    y = y0 + 66
    for line in lines[:2]:
        draw.text((x0 + 14, y), line, font=body_font, fill=MUTED)
        y += 22


def draw_footer(draw, data):
    foot = load_font(False, 15)
    draw.text((28, 976), data["footer_sources"], font=foot, fill=MUTED)
    draw.text((28, 996),
              "Also today: US stocks start 23-hour trading tonight; Japan plans $18.8bn household aid.  "
              "All stories first reported 6 Dec 2026.",
              font=foot, fill=MUTED)


def main():
    with open(os.path.join(BASE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    stories = data["stories"]
    assert len(stories) == 10, len(stories)

    canvas = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(canvas)

    draw_header(draw)
    draw_lead(draw, data["lead"])

    card_w, card_h = 474, 112
    for i, story in enumerate(stories):
        col, row = i % 2, i // 2
        x = 28 + col * (card_w + 20)
        y = 368 + row * (card_h + 10)
        draw_card(draw, story, x, y, card_w, card_h)

    draw_footer(draw, data)

    out = os.path.join(BASE, "entry.png")
    canvas.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
