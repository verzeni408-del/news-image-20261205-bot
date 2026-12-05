#!/usr/bin/env python3
"""news-image-20261205 entry v3: THE WORLD IN ONE DAY.

One front page summing up Saturday 5 December 2026: the Fort Hood firing
squad lead, six illustrated stories, and a 20-story day-in-brief index -
27 dated stories across 6 continents. Pure Python standard library:
hand-rolled RGB buffer, hand-drawn 5x7 bitmap glyphs stored as strings,
hand-built PNG encoder (struct + zlib). No Pillow, no font files, no
network, no randomness, no timestamps. Writes
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). 1024x1024, < 1 MiB.
"""

import math
import os
import struct
import zlib

PAGE_W, PAGE_H = 1024, 1024
PAPER = (247, 242, 230)
INK = (22, 22, 22)
RED = (164, 32, 32)
BLUE = (34, 60, 112)
GREY = (96, 92, 82)
GOLD = (216, 166, 62)
TEAL = (38, 96, 88)
GREEN = (90, 120, 70)
BROWN = (122, 84, 48)
BROWN_D = (96, 64, 36)

# 5x7 bitmap glyphs, one row per string, "#" = ink. Written by hand.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}
EMPTY_GLYPH = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def glyph_rows(ch):
    return GLYPHS.get(ch, EMPTY_GLYPH)


class Sheet:
    """RGB pixel buffer plus the drawing verbs the page needs."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.paint(0, 0, w, h, bg)

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def paint(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def frame(self, x0, y0, x1, y1, c, t=1):
        self.paint(x0, y0, x1, y0 + t, c)
        self.paint(x0, y1 - t, x1, y1, c)
        self.paint(x0, y0, x0 + t, y1, c)
        self.paint(x1 - t, y0, x1, y1, c)

    def hrule(self, x0, x1, y, c, t=1):
        self.paint(x0, y, x1, y + t, c)

    def vrule(self, x, y0, y1, c, t=1):
        self.paint(x, y0, x + t, y1, c)

    def stroke(self, x0, y0, x1, y1, c, t=1):
        # Bresenham with a square stamp of side t.
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        r = t // 2
        while True:
            self.paint(x - r, y - r, x + r + 1, y + r + 1, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def trail(self, pts, c, t=1):
        for i in range(len(pts) - 1):
            self.stroke(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                        c, t)

    def blob(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = int(math.sqrt(max(0, r * r - dy * dy)))
            self.paint(cx - span, y, cx + span + 1, y + 1, c)

    def oval(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            span = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            self.paint(cx - span, y, cx + span + 1, y + 1, c)

    def shape(self, pts, c, edge=None, et=1):
        # Scanline fill of a closed polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.paint(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)
        if edge is not None:
            self.trail(pts + [pts[0]], edge, et)

    # ---- text ----
    def measure(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def put(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for r in range(7):
                row = rows[r]
                for col in range(5):
                    if row[col] == "1":
                        self.paint(cx + col * scale, y + r * scale,
                                   cx + (col + 1) * scale,
                                   y + (r + 1) * scale, c)
            cx += 6 * scale

    def split_lines(self, s, scale, width):
        lines, cur = [], ""
        for word in s.split():
            trial = (cur + " " + word).strip()
            if self.measure(trial, scale) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, width, leading, c):
        for line in self.split_lines(s, scale, width):
            self.put(x, y, line, scale, c)
            y += leading
        return y


def encode_png(sheet):
    raw = bytearray()
    stride = sheet.w * 3
    for y in range(sheet.h):
        raw.append(0)
        raw += sheet.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
            chunk(b"IEND", b""))


# ---- editorial art, drawn with the Sheet verbs above ----

def art_firing_squad(cv, x, y, w, h):
    """Lead art: eight rifles at rest, a post, a flag, a low sun."""
    cv.blob(x + w - 34, y + 30, 22, GOLD)
    ground = y + h - 30
    cv.hrule(x, x + w, ground, INK, 3)
    # wooden post
    cv.paint(x + 16, ground - 92, x + 32, ground, BROWN)
    cv.paint(x + 12, ground - 96, x + 36, ground - 90, BROWN_D)
    # eight rifles leaning in a row
    for i in range(8):
        rx = x + 64 + i * 36
        cv.stroke(rx, ground, rx + 10, ground - 100, INK, 5)
        cv.stroke(rx + 10, ground - 100, rx + 14, ground - 110, INK, 3)
        cv.paint(rx - 4, ground - 56, rx + 8, ground - 48, INK)
    # flag on a pole
    cv.vrule(x + w - 108, ground - 132, ground, INK, 3)
    fw, fh = 84, 46
    for i in range(13):
        c = RED if i % 2 == 0 else PAPER
        top = int(i * fh / 13)
        bot = int((i + 1) * fh / 13)
        cv.paint(x + w - 106, ground - 132 + top,
                 x + w - 106 + fw, ground - 132 + bot, c)
    cv.paint(x + w - 106, ground - 132, x + w - 106 + 34,
             ground - 132 + int(fh * 7 / 13), BLUE)
    cv.frame(x + w - 106, ground - 132, x + w - 22, ground - 86, INK, 1)
    cv.put(x + 4, y + h - 18, "DRAWING: THE SQUAD AT FORT HOOD", 1, GREY)


def art_gavel(cv, x, y, w, h):
    """Bolton: a judge's gavel over its sounding block."""
    cv.paint(x + 46, y + h - 22, x + w - 46, y + h - 10, BROWN)
    cv.stroke(x + 96, y + 16, x + w - 70, y + h - 26, BROWN_D, 8)
    cv.paint(x + 52, y + 6, x + 116, y + 30, INK)
    cv.paint(x + w - 116, y + h - 48, x + w - 52, y + h - 24, INK)
    cv.put(x + 4, y + h - 12, "6 MONTHS", 2, RED)


def art_chart(cv, x, y, w, h):
    """Bitcoin: the slide from $59k to $49k, dashed $50k line."""
    top, bot = y + 4, y + h - 18
    cv.hrule(x, x + w, bot, INK, 2)
    cv.vrule(x, top, bot, INK, 2)
    dy = top + 16
    for dx in range(x, x + w, 10):
        cv.hrule(dx, dx + 5, dy, RED, 2)
    pts = [(x + 6, top + 4), (x + int(w * 0.35), top + 12),
           (x + int(w * 0.62), top + 22), (x + int(w * 0.82), top + 28),
           (x + w - 6, top + 30)]
    cv.trail(pts, RED, 4)
    for px, py in pts:
        cv.blob(px, py, 4, RED)
    cv.put(x + 2, bot + 3, "WED $59k", 1, GREY)
    cv.put(x + w - 66, bot + 3, "FRI $49k", 1, RED)


def art_blast(cv, x, y, w, h):
    """Beirut: a blast burst over the airport road."""
    cv.stroke(x, y + h - 16, x + w, y + h - 32, INK, 3)
    cv.stroke(x + 24, y + 6, x + w - 16, y + h - 36, GREY, 2)
    cx, cy = x + w - 72, y + 22
    for ang in range(0, 360, 30):
        a1 = math.radians(ang)
        a2 = math.radians(ang + 15)
        cv.stroke(cx, cy, int(cx + 18 * math.cos(a1)),
                  int(cy + 18 * math.sin(a1)), RED, 3)
        cv.stroke(cx, cy, int(cx + 9 * math.cos(a2)),
                  int(cy + 9 * math.sin(a2)), RED, 2)
    cv.blob(cx, cy, 6, RED)
    cv.put(x + 4, y + h - 12, "AIRPORT ROAD", 1, GREY)
    cv.put(x + w - 72, y + h - 12, "3 HURT", 2, RED)


def art_sarov(cv, x, y, w, h):
    """Sarov: the closed nuclear city plant, a powder blast, no radiation."""
    cv.paint(x + 20, y + 22, x + 150, y + h - 16, GREY)
    cv.paint(x + 150, y + 34, x + 210, y + h - 16, BLUE)
    cv.paint(x + 216, y + 8, x + 232, y + h - 16, INK)
    for i in range(3):
        wx = x + 36 + i * 36
        cv.paint(wx, y + 32, wx + 20, y + 48, PAPER)
    cx, cy = x + w - 40, y + 20
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.stroke(cx, cy, int(cx + 16 * math.cos(a)),
                  int(cy + 16 * math.sin(a)), RED, 3)
    cv.blob(cx, cy, 5, RED)
    cv.put(x + 4, y + h - 12, "SAROV", 1, GREY)
    cv.put(x + w - 72, y + h - 12, "5 DEAD", 2, RED)


def art_papua(cv, x, y, w, h):
    """Papua: the island shape and the toll in big red numerals."""
    pts = [(x + 14, y + 26), (x + 70, y + 10), (x + 150, y + 8),
           (x + 230, y + 14), (x + 262, y + 26), (x + 220, y + 38),
           (x + 140, y + 40), (x + 70, y + 38), (x + 26, y + 34)]
    cv.shape(pts, GREEN, edge=INK, et=2)
    cv.blob(x + 120, y + 26, 5, RED)
    cv.put(x + 132, y + 20, "WAMENA", 2, INK)
    cv.put(x + 4, y + h - 12, "11,000 FLED", 1, GREY)
    cv.put(x + w - 86, y + h - 12, "62 DEAD", 2, RED)


def art_chess(cv, x, y, w, h):
    """Chess: an 8x8 board with kings, queens and pawns."""
    s = 7
    bx = x + (w - 8 * s) // 2
    by = y + 2
    for r in range(8):
        for cc in range(8):
            col = PAPER if (r + cc) % 2 == 0 else INK
            cv.paint(bx + cc * s, by + r * s,
                     bx + (cc + 1) * s, by + (r + 1) * s, col)
    cv.frame(bx, by, bx + 8 * s, by + 8 * s, INK, 2)
    pieces = {(0, 4): "K", (0, 3): "Q", (7, 4): "K", (7, 3): "Q",
              (1, 0): "P", (6, 0): "P"}
    for (r, cc), ch in pieces.items():
        light = (r + cc) % 2 == 0
        cv.put(bx + cc * s + 1, by + r * s, ch, 1, INK if light else PAPER)
    cv.put(x + 4, y + h - 12, "GENEVA", 1, GREY)
    cv.put(x + w - 108, y + h - 12, "5.5 - 3.5", 2, INK)


PANELS = [
    ("WASHINGTON", "BOLTON GETS 6 MONTHS",
     "Ex-Trump adviser jailed Friday.",
     art_gavel),
    ("MARKETS", "BITCOIN BELOW $50,000",
     "Lowest since Aug 2024; down 15% in two days.",
     art_chart),
    ("BEIRUT", "GRENADE WOUNDS 3",
     "Army patrol hit on airport road.",
     art_blast),
    ("SAROV, RUSSIA", "BLAST KILLS 5",
     "Powder blast at nuclear arms centre.",
     art_sarov),
    ("PAPUA", "62 KILLED IN UNREST",
     "Police count 62 dead, 69 hurt; 11,000 displaced.",
     art_papua),
    ("SPORT", "SINDAROV LEADS 5.5-3.5",
     "Game 9 drawn in 41 moves Friday; rest day today.",
     art_chess),
]

# 20 more dated stories, verified against Friday's reporting.
# (region, one line) - region drawn in red, rest in ink.
BRIEF = [
    ("TEHRAN", "Iran ready for talks with US, Pezeshkian says"),
    ("LONDON", "UK, France call fake leaders' call a forgery"),
    ("WASHINGTON", "TSMC pledges $100bn more for US chips"),
    ("NEW DELHI", "India lifts key rate 50bp to 6%"),
    ("KYIV", "Germany summons envoy; Kyiv hit by missiles"),
    ("OSLO", "Nobel chair ousted, first in 125 years"),
    ("CARACAS", "Gonzalez home after 27 months in exile"),
    ("BEIJING", "Kim ends state visit to China"),
    ("GAZA", "Rain floods displacement camps"),
    ("HORN OF AFRICA", "UN seeks $2.8bn to fight famine"),
    ("WASHINGTON", "Democrats take 260 House seats, most since 1990"),
    ("NEW YORK", "Nvidia slides; markets fall on AI fears"),
    ("WASHINGTON", "Trump backs Nvidia chief Huang"),
    ("HAVANA", "Cuba condemns leaflet plane in its airspace"),
    ("LONDON", "King Charles, tech chiefs set AI-risk rules"),
    ("GENEVA", "WMO: El Nino may last into 2027"),
    ("DOHA", "Vance meets Gulf envoys on Iran outreach"),
    ("DHAKA", "ADB approves $350m for Bangladesh schools"),
    ("NEW DELHI", "Parliament passes women's quota bills"),
    ("MUMBAI", "Andhra, Baroda reach cricket final"),
]


def draw_panel(cv, x, y, w, h, kicker, headline, body, art):
    cv.frame(x, y, x + w, y + h, INK, 2)
    cv.put(x + 12, y + 8, kicker, 2, RED)
    hy = y + 30
    for line in cv.split_lines(headline, 3, w - 24):
        cv.put(x + 12, hy, line, 3, INK)
        hy += 26
    art(cv, x + 12, y + 84, w - 24, 56)
    cv.para(x + 12, y + 146, body, 2, w - 24, 16, INK)


def build():
    cv = Sheet(PAGE_W, PAGE_H, PAPER)
    cv.frame(8, 8, PAGE_W - 8, PAGE_H - 8, INK, 3)
    cv.frame(14, 14, PAGE_W - 14, PAGE_H - 14, INK, 1)

    # Masthead
    title = "THE WORLD IN ONE DAY"
    cv.put((PAGE_W - cv.measure(title, 5)) // 2, 28, title, 5, INK)
    cv.hrule(28, PAGE_W - 28, 96, INK, 2)
    cv.put(28, 104, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    right = "27 DATED STORIES - 6 CONTINENTS"
    cv.put(PAGE_W - 28 - cv.measure(right, 2), 110, right, 2, INK)
    cv.put(28, 132, "One day. One page. Every continent.", 2, GREY)
    cv.hrule(28, PAGE_W - 28, 152, INK, 3)

    # Lead story: Fort Hood
    cv.put(28, 164, "FORT HOOD, TEXAS - 1 P.M. TODAY", 2, RED)
    hy = 190
    for line in ("FIRING SQUAD", "AT FORT HOOD"):
        cv.put(28, hy, line, 5, INK)
        hy += 44
    cv.put(28, 282, "First U.S. military execution in 65 years", 2, INK)
    cv.para(28, 306,
            "Nidal Hasan, who killed 13 people in the 2009 attack, "
            "is to die by firing squad today. The Supreme Court "
            "refused on Friday to stop it.",
            2, 560, 17, INK)
    cv.put(28, 364, "1961 - LAST MILITARY EXECUTION", 2, INK)
    cv.put(28, 382, "1945 - LAST FIRING SQUAD", 2, INK)
    cv.put(28, 400, "13 - KILLED IN THE 2009 ATTACK", 2, INK)
    art_firing_squad(cv, 620, 166, 376, 238)
    cv.hrule(28, PAGE_W - 28, 420, INK, 2)

    # Six illustrated stories, two rows of three
    cols = (28, 356, 684)
    for i in range(3):
        k, h, b, a = PANELS[i]
        draw_panel(cv, cols[i], 432, 312, 180, k, h, b, a)
    for i in range(3, 6):
        k, h, b, a = PANELS[i]
        draw_panel(cv, cols[i - 3], 624, 312, 180, k, h, b, a)

    # The day in brief: 20 more dated stories, two columns
    cv.put(28, 818, "THE DAY IN BRIEF - 20 MORE STORIES", 2, RED)
    cv.hrule(28, PAGE_W - 28, 840, INK, 2)
    for col in range(2):
        cx = 28 if col == 0 else 524
        for j in range(10):
            region, text = BRIEF[col * 10 + j]
            yy = 850 + j * 13
            cv.put(cx, yy, region, 1, RED)
            cv.put(cx + cv.measure(region + " - ", 1), yy, text, 1, INK)

    # Footer
    cv.hrule(28, PAGE_W - 28, 982, INK, 2)
    cv.put(28, 992,
            "World Soil Day - International Volunteer Day - "
            "Sources: AP, Reuters, BBC, WSJ, Al Jazeera",
            1, GREY)
    return cv


def main():
    cv = build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png(cv))
    print("wrote", path, (PAGE_W, PAGE_H))


if __name__ == "__main__":
    main()
