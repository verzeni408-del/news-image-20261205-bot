#!/usr/bin/env python3
"""news-image-20261205 entry: one-page newspaper summing up world news of
Saturday 5 December 2026. Draws everything with the Python standard library
plus Pillow, writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: no randomness, no network, no timestamps in the image."""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (163, 31, 31)
BLUE = (31, 58, 110)
GREY = (90, 86, 76)
LIGHT = (232, 226, 210)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, width, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.25)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_flag(draw, x, y, w, h):
    stripe_h = h / 13.0
    for i in range(13):
        c = RED if i % 2 == 0 else PAPER
        draw.rectangle([x, y + i * stripe_h, x + w, y + (i + 1) * stripe_h], fill=c)
    cw, ch = w * 0.4, stripe_h * 7
    draw.rectangle([x, y, x + cw, y + ch], fill=BLUE)
    for r in range(4):
        for c in range(5):
            px = x + 4 + c * (cw - 8) / 4
            py = y + 4 + r * (ch - 8) / 3
            draw.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=PAPER)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)


def draw_firing_squad(draw, x, y, w, h):
    # Editorial drawing: five rifles at rest, a post, a flag, low sun.
    draw.ellipse([x + w - 52, y + 6, x + w - 6, y + 52], fill=(214, 164, 60))
    ground = y + h - 26
    hline(draw, x, x + w, ground, fill=INK, width=3)
    # wooden post
    draw.rectangle([x + 18, ground - 96, x + 34, ground], fill=(122, 84, 48))
    draw.rectangle([x + 14, ground - 100, x + 38, ground - 94], fill=(96, 64, 36))
    # five rifles leaning in a row
    for i in range(5):
        rx = x + 78 + i * 46
        draw.line([(rx, ground), (rx + 12, ground - 108)], fill=INK, width=6)
        draw.line([(rx + 12, ground - 108), (rx + 16, ground - 118)], fill=INK, width=3)
        draw.rectangle([rx - 4, ground - 58, rx + 10, ground - 50], fill=INK)
    draw_flag(draw, x + w - 118, ground - 148, 96, 52)
    draw.line([(x + w - 118, ground - 148), (x + w - 118, ground)], fill=INK, width=3)
    draw.text((x + 6, y + h - 20), "DRAWING: THE SQUAD AT FORT HOOD",
              font=font(SANS, 11), fill=GREY)


def draw_gavel(draw, x, y, w, h):
    draw.rectangle([x + 30, y + h - 18, x + w - 30, y + h - 8], fill=(122, 84, 48))
    draw.line([(x + 60, y + 14), (x + w - 60, y + h - 22)], fill=(96, 64, 36), width=9)
    draw.rectangle([x + 44, y + 2, x + 96, y + 26], fill=INK)
    draw.rectangle([x + w - 96, y + h - 46, x + w - 44, y + h - 22], fill=INK)


def draw_chart(draw, x, y, w, h):
    # Bitcoin price slide: $59k Wed -> $49k Fri, dashed $50k line.
    top, bot = y + 6, y + h - 16
    draw.line([(x, bot), (x + w, bot)], fill=INK, width=2)
    draw.line([(x, top), (x, bot)], fill=INK, width=2)
    dash_y = top + int((h - 22) * 0.42)
    for dx in range(x, x + w, 10):
        draw.line([(dx, dash_y), (dx + 5, dash_y)], fill=RED, width=2)
    draw.rectangle([x + 2, dash_y - 17, x + 66, dash_y - 3], fill=PAPER)
    draw.text((x + 4, dash_y - 16), "$50,000", font=font(SANS_B, 12), fill=RED)
    pts = [(x + 6, top + 14), (x + w * 0.35, top + 26),
           (x + w * 0.62, top + 44), (x + w * 0.82, top + 58),
           (x + w - 6, top + 66)]
    draw.line(pts, fill=RED, width=4)
    for px, py in pts:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
    draw.text((x + 2, bot + 2), "WED $59k", font=font(SANS, 11), fill=GREY)
    draw.text((x + w - 62, bot + 2), "FRI $49k", font=font(SANS_B, 11), fill=RED)


def draw_beirut(draw, x, y, w, h):
    # Stylised coast road to the airport with a blast burst.
    draw.line([(x, y + h - 14), (x + w, y + h - 30)], fill=INK, width=3)
    draw.line([(x + 30, y + 8), (x + w - 20, y + h - 34)], fill=GREY, width=2)
    cx, cy = x + w - 78, y + 34
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 26, 12
        a1 = math.radians(ang)
        a2 = math.radians(ang + 15)
        draw.line([(cx, cy), (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1))],
                  fill=RED, width=3)
        draw.line([(cx, cy), (cx + r2 * math.cos(a2), cy + r2 * math.sin(a2))],
                  fill=RED, width=2)
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
    draw.text((x + 4, y + h - 13), "BEIRUT AIRPORT ROAD",
              font=font(SANS, 11), fill=GREY)
    draw.text((x + w - 96, y + h - 13), "3 HURT", font=font(SANS_B, 12), fill=RED)


def draw_medal(draw, x, y, w, h):
    cx = x + w // 2
    draw.polygon([(cx - 26, y + 2), (cx - 8, y + 2), (cx - 2, y + 30),
                  (cx - 20, y + 30)], fill=RED)
    draw.polygon([(cx + 26, y + 2), (cx + 8, y + 2), (cx + 2, y + 30),
                  (cx + 20, y + 30)], fill=BLUE)
    draw.ellipse([cx - 28, y + 28, cx + 28, y + 84], fill=(214, 164, 60),
                 outline=INK, width=2)
    draw.ellipse([cx - 20, y + 36, cx + 20, y + 76], outline=INK, width=1)
    draw.text((cx - 9, y + 46), "N", font=font(SERIF, 24), fill=INK)
    draw.text((x + 4, y + h - 13), "OSLO", font=font(SANS, 11), fill=GREY)
    draw.text((x + w - 92, y + h - 13), "125 YEARS", font=font(SANS_B, 12),
              fill=RED)


def draw_venezuela(draw, x, y, w, h):
    pts = [(x + 40, y + 12), (x + 150, y + 6), (x + 230, y + 22),
           (x + 250, y + 48), (x + 210, y + 66), (x + 150, y + 78),
           (x + 90, y + 70), (x + 52, y + 48), (x + 30, y + 30)]
    draw.polygon(pts, fill=(198, 214, 178), outline=INK, width=2)
    draw.ellipse([x + 118, y + 34, x + 130, y + 46], fill=RED)
    draw.text((x + 136, y + 28), "CARACAS", font=font(SANS_B, 11), fill=INK)
    draw.polygon([(x + 12, y + 78), (x + 34, y + 70), (x + 34, y + 86)],
                 fill=BLUE)
    draw.line([(x + 34, y + 78), (x + 110, y + 60)], fill=BLUE, width=2)


def draw_chess(draw, x, y, w, h):
    s = 10
    bx, by = x + (w - 8 * s) // 2, y + 4
    for r in range(8):
        for c in range(8):
            col = PAPER if (r + c) % 2 == 0 else INK
            draw.rectangle([bx + c * s, by + r * s,
                            bx + (c + 1) * s, by + (r + 1) * s], fill=col)
    draw.rectangle([bx, by, bx + 8 * s, by + 8 * s], outline=INK, width=2)
    pieces = {(0, 4): ("K", PAPER), (0, 3): ("Q", PAPER),
              (7, 4): ("K", INK), (7, 3): ("Q", INK),
              (1, 0): ("P", PAPER), (6, 0): ("P", INK)}
    for (r, c), (ch, col) in pieces.items():
        draw.text((bx + c * s + 2, by + r * s - 1), ch,
                  font=font(SANS_B, 10), fill=col)
    draw.text((x + 4, y + h - 13), "GENEVA", font=font(SANS, 11), fill=GREY)
    draw.text((x + w - 96, y + h - 13), "5.5 - 3.5", font=font(SANS_B, 12),
              fill=INK)


PANELS_ROW1 = [
    ("WASHINGTON", "BOLTON GETS 6 MONTHS",
     "Ex-Trump adviser jailed Friday for classified notes; fined over $2m.",
     draw_gavel),
    ("MARKETS", "BITCOIN BELOW $50,000",
     "Lowest since Aug 2024; down 15% in two days on AI encryption fears.",
     draw_chart),
    ("BEIRUT", "GRENADE WOUNDS 3 SOLDIERS",
     "Army patrol hit on airport road; Hezbollah calls a Friday of Rage.",
     draw_beirut),
]

PANELS_ROW2 = [
    ("OSLO", "NOBEL CHAIR OUSTED",
     "First chair in 125 years denied a 2nd term; prize awarded 10 Dec.",
     draw_medal),
    ("CARACAS", "GONZALEZ HOME AT LAST",
     "Opposition leader returns from exile in Spain after 27 months.",
     draw_venezuela),
    ("SPORT", "CHESS: SINDAROV LEADS",
     "Game 9 drawn in 41 moves Friday; today is a rest day in Geneva.",
     draw_chess),
]


def draw_panel(draw, x, y, w, h, kicker, headline, body, art):
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    draw.text((x + 12, y + 8), kicker, font=font(SANS_B, 13), fill=RED)
    hy = y + 30
    for line in wrap(draw, headline, font(SERIF, 23), w - 24):
        draw.text((x + 12, hy), line, font=font(SERIF, 23), fill=INK)
        hy += 27
    art(draw, x + 12, y + 88, w - 24, 86)
    text_block(draw, x + 12, y + 180, body, font(SANS, 15), w - 24,
               leading=18)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=INK, width=3)
    d.rectangle([16, 16, W - 16, H - 16], outline=INK, width=1)

    # Masthead
    title = "THE SATURDAY CHRONICLE"
    tf = font(SERIF, 54)
    d.text(((W - d.textlength(title, font=tf)) / 2, 26), title, font=tf, fill=INK)
    hline(d, 28, W - 28, 96, fill=INK, width=2)
    d.text((28, 106), "SATURDAY, 5 DECEMBER 2026",
           font=font(SANS_B, 25), fill=RED)
    right = "WORLD NEWS IN ONE PAGE"
    d.text((W - 28 - d.textlength(right, font=font(SANS_B, 16)), 112), right,
           font=font(SANS_B, 16), fill=INK)
    d.text((28, 140), "One day. One page. The world.",
           font=font(SERIF_R, 15), fill=GREY)
    hline(d, 28, W - 28, 164, fill=INK, width=3)

    # Lead story
    ly = 176
    d.text((28, ly), "FORT HOOD, TEXAS  —  1 P.M. TODAY",
           font=font(SANS_B, 17), fill=RED)
    hy = ly + 26
    for line in ["FIRING SQUAD", "AT FORT HOOD"]:
        d.text((28, hy), line, font=font(SERIF, 40), fill=INK)
        hy += 46
    d.text((28, hy + 2), "First U.S. military execution in 65 years",
           font=font(SERIF_R, 21), fill=INK)
    by = hy + 34
    by = text_block(d, 28, by,
                    "Nidal Hasan, the Army major who killed 13 people in the "
                    "2009 attack, is to die by firing squad today. The Supreme "
                    "Court refused on Friday to stop it.",
                    font(SANS, 16), 560, leading=20)
    # Stat boxes under the lead text (number on top, label below)
    stats = [("1961", "last military execution"),
             ("1945", "last firing squad"),
             ("13", "killed in the 2009 attack")]
    sx, sy = 28, by + 10
    for num, lab in stats:
        d.rectangle([sx, sy, sx + 176, sy + 62], outline=INK, width=2)
        d.text((sx + 10, sy + 4), num, font=font(SERIF, 24), fill=RED)
        d.text((sx + 10, sy + 36), lab, font=font(SANS, 13), fill=INK)
        sx += 188
    draw_firing_squad(d, 620, ly + 6, 376, 236)
    hline(d, 28, W - 28, 464, fill=INK, width=2)

    # Panel rows
    cols = [28, 356, 684]
    pw = 312
    for i, (kick, head, body, art) in enumerate(PANELS_ROW1):
        draw_panel(d, cols[i], 476, pw, 228, kick, head, body, art)
    for i, (kick, head, body, art) in enumerate(PANELS_ROW2):
        draw_panel(d, cols[i], 714, pw, 228, kick, head, body, art)

    # Bottom strip: also today
    hline(d, 28, W - 28, 950, fill=INK, width=2)
    d.text((28, 958), "ALSO TODAY:",
           font=font(SANS_B, 14), fill=RED)
    also = ("Kim ends his China visit  •  Rain floods Gaza camps  •  UN seeks "
            "$2.8bn for the Horn of Africa  •  World Soil Day")
    text_block(d, 150, 958, also, font(SANS, 14), 850, leading=18)
    d.text((28, 990), "The Saturday Chronicle — Saturday 5 December 2026",
           font=font(SERIF_R, 12), fill=GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    img.save(os.path.join(outdir, "entry.png"), optimize=True)
    print("wrote", os.path.join(outdir, "entry.png"), img.size)


if __name__ == "__main__":
    main()
