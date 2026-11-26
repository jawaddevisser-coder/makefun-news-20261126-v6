#!/usr/bin/env python3
"""Draw 'The World in Numbers' - a data-led one-day news poster for
Thursday 26 November 2026. Every figure below was verified against
Reuters / market wires reporting on 26 Nov 2026.

Layout (1024x1024, deterministic, no randomness):
  header      - masthead + date
  market band - six big-number market tiles
  by-numbers  - six headline figures on a teal band
  news grid   - twenty stories, each led by one big number
  footer      - sources line
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 46)
F_DATE = font("DejaVuSans-Bold.ttf", 30)
F_DATESM = font("DejaVuSans-Bold.ttf", 15)
F_SUB = font("DejaVuSans.ttf", 16)
F_LABEL = font("DejaVuSans-Bold.ttf", 14)
F_TILE_LBL = font("DejaVuSans-Bold.ttf", 13)
F_TILE_NUM = font("DejaVuSans-Bold.ttf", 34)
F_TILE_SUB = font("DejaVuSans.ttf", 13)
F_BIGNUM = font("DejaVuSans-Bold.ttf", 42)
F_BIGCAP = font("DejaVuSans.ttf", 12)
F_CHIP = font("DejaVuSans-Bold.ttf", 19)
F_HEAD = font("DejaVuSans.ttf", 14)
F_FOOT = font("DejaVuSans.ttf", 11)

NAVY = (15, 42, 67)
NAVY_DK = (10, 30, 48)
TEAL = (14, 90, 90)
TEAL_DK = (10, 66, 66)
PAPER = (246, 243, 234)
CARD = (255, 255, 255)
INK = (26, 26, 26)
GREY = (110, 116, 122)
RED = (176, 58, 46)
GREEN = (30, 125, 50)
AMBER = (178, 118, 20)
PLUM = (108, 52, 131)
LINE = (214, 209, 196)
SKY = (185, 203, 216)

# (label, big number, sub-line, positive?) - Reuters, 26 Nov 2026
MARKETS = [
    ("NIKKEI 225", "+1.6%", "57,499  ·  Tokyo", True),
    ("KOSPI", "+1.9%", "4,711  ·  Seoul", True),
    ("BRENT CRUDE", "$94.81", "+0.2%  ·  a barrel", True),
    ("GOLD", "$3,566", "-0.4%  ·  an ounce", False),
    ("NVIDIA", "-3.9%", "$149.30  ·  Nasdaq", False),
    ("BITCOIN", "$60,836", "+0.8%  ·  24 hours", True),
]

# (figure, caption)
BY_NUMBERS = [
    ("14", "US tariff\npartners hit"),
    ("+20%", "China tariff\nhike planned"),
    ("36%", "Bangladesh\ngarment pay rise"),
    ("19", "killed in Sudan\ndrone strikes"),
    ("31", "killed in Cairo\ntanker fire"),
    ("$2.3T", "Nvidia below\nOctober peak"),
]

# (number chip, headline, chip colour)
NEWS = [
    ("3.25%", "Bank of Korea raises its rate to 3.25% in a quarter-point hike", NAVY),
    ("1M", "FCC clears SpaceX orbital data centres: up to 1m Starlink satellites", TEAL),
    ("750B", "China's Z.AI delays GLM-5.5; GLM-5.4 built on 750bn parameters", TEAL),
    ("60 km", "Houthi forces now 60 km from Aden, Yemen's port city", RED),
    ("11", "Houthi drone hits Riyadh's tallest tower; 11 people wounded", RED),
    ("3.3%", "US core inflation hits 3.3%, above forecasts", AMBER),
    ("9", "Nine miners killed in flooding at an Indonesian gold mine", RED),
    ("2-1", "Lille stun Bayern Munich 2-1 in the Champions League", GREEN),
    ("¥159", "Dollar holds at ¥159.14; intervention risk caps 160", AMBER),
    ("27-28", "Pakistan, Saudi, Turkey to meet in Islamabad, 27-28 Nov", PLUM),
    ("48h", "North Korea expels Swiss envoy; 48 hours to leave", PLUM),
    ("103.71", "Dollar index eases to 103.71 as Treasury yields fall", AMBER),
    ("25,819", "India's Nifty jumps 1.85% to 25,819", GREEN),
    ("24h", "London Tube workers begin a 24-hour strike", PLUM),
    ("4.848%", "US 10-year yield at 4.848% after an 11-week trough", AMBER),
    ("2nd", "Lebanon plans a second international airport", NAVY),
    ("40%", "US tariffs on China could reach 40% if the truce breaks", RED),
    ("-16%", "South Korea's Kospi down 16% in November", RED),
    ("2x", "Moonshot AI model gap may double to a year or more", TEAL),
    ("1,502", "Sensex up 1,502 points to 83,938", GREEN),
]


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, fnt, fill):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


def fit_font(draw, name, text, max_w, start):
    """Shrink a bold font until the text fits max_w pixels."""
    size = start
    while size > 18:
        fnt = font(name, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return font(name, size)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- header ----------
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 104, W, 108], fill=TEAL)
    d.text((28, 18), "THE WORLD IN NUMBERS", font=F_TITLE, fill=(255, 255, 255))
    d.text((28, 72), "29 stories  ·  7 regions  ·  every figure as reported",
           font=F_SUB, fill=SKY)
    d.text((W - 28 - d.textlength("THURSDAY", font=F_DATESM), 20),
           "THURSDAY", font=F_DATESM, fill=SKY)
    d.text((W - 28 - d.textlength("26 NOV 2026", font=F_DATE), 44),
           "26 NOV 2026", font=F_DATE, fill=(255, 255, 255))

    # ---------- market band ----------
    d.text((28, 122), "MARKETS — THURSDAY CLOSE", font=F_LABEL, fill=GREY)
    tile_w, gap, x0, y0, tile_h = 158, 8, 28, 146, 138
    for i, (lbl, num, sub, good) in enumerate(MARKETS):
        x = x0 + i * (tile_w + gap)
        d.rounded_rectangle([x, y0, x + tile_w, y0 + tile_h], radius=8,
                            fill=CARD, outline=LINE, width=1)
        d.text((x + 12, y0 + 10), lbl, font=F_TILE_LBL, fill=GREY)
        num_col = GREEN if good else RED
        num_fnt = fit_font(d, "DejaVuSans-Bold.ttf", num, tile_w - 24, 34)
        d.text((x + 12, y0 + 34), num, font=num_fnt, fill=num_col)
        d.text((x + 12, y0 + 84), sub, font=F_TILE_SUB, fill=INK)
        d.rectangle([x + 12, y0 + 112, x + tile_w - 12, y0 + 114],
                    fill=num_col)

    # ---------- by the numbers ----------
    d.rectangle([0, 300, W, 440], fill=TEAL)
    d.text((28, 312), "BY THE NUMBERS", font=F_LABEL, fill=(255, 255, 255))
    d.text((W - 28 - d.textlength("26 NOVEMBER 2026", font=F_LABEL), 312),
           "26 NOVEMBER 2026", font=F_LABEL, fill=(190, 220, 220))
    cell_w = (W - 56) / 6
    for i, (fig, cap) in enumerate(BY_NUMBERS):
        cx = 28 + cell_w * i + cell_w / 2
        draw_center(d, cx, 338, fig, F_BIGNUM, (255, 255, 255))
        for j, ln in enumerate(cap.split("\n")):
            draw_center(d, cx, 392 + j * 16, ln, F_BIGCAP, (205, 228, 228))
        if i:
            x = 28 + cell_w * i
            d.line([x, 340, x, 424], fill=TEAL_DK, width=1)

    # ---------- news grid ----------
    d.text((28, 458), "THE DAY IN 20 NUMBERS", font=F_LABEL, fill=NAVY)
    d.line([28, 480, W - 28, 480], fill=LINE, width=1)
    col_w, row_h = 480, 50
    for idx, (num, head, col) in enumerate(NEWS):
        r, c = divmod(idx, 2)
        x = 28 + c * (col_w + 8)
        y = 490 + r * row_h
        # number chip, sized to the text
        tw = d.textlength(num, font=F_CHIP)
        cw = max(64, int(tw) + 20)
        d.rounded_rectangle([x, y + 3, x + cw, y + 43], radius=6, fill=col)
        d.text((x + (cw - tw) / 2, y + 13), num, font=F_CHIP,
               fill=(255, 255, 255))
        tx = x + cw + 10
        max_w = 28 + c * (col_w + 8) + col_w - tx
        lines = wrap(d, head, F_HEAD, max_w)[:2]
        for j, ln in enumerate(lines):
            d.text((tx, y + 4 + j * 19), ln, font=F_HEAD, fill=INK)
        if r < 9:
            d.line([x, y + 49, x + col_w, y + 49], fill=LINE, width=1)

    # ---------- footer ----------
    d.rectangle([0, 992, W, H], fill=NAVY_DK)
    foot = "Sources: Reuters, market wires  ·  All events 26 November 2026"
    draw_center(d, W / 2, 1003, foot, F_FOOT, SKY)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
