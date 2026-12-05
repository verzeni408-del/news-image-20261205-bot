#!/usr/bin/env python3
"""news-image-20261205 entry v2: one-page newspaper summing up world news of
Saturday 5 December 2026. Pure Python standard library: own pixel buffer,
own 5x7 bitmap font, own PNG encoder (struct + zlib). No Pillow, no font
files, no network. Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
Deterministic: no randomness, no timestamps, fixed iteration order."""

import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (20, 20, 20)
RED = (163, 31, 31)
BLUE = (31, 58, 110)
GREY = (90, 86, 76)
GOLD = (214, 164, 60)
BROWN = (122, 84, 48)
BROWN_D = (96, 64, 36)
GREEN = (198, 214, 178)

# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit int, bit 4 is
# the leftmost pixel. Covers ASCII used by the page plus em dash and bullet.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x09, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1C, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "\u2014": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "\u2022": (0x00, 0x00, 0x0C, 0x0C, 0x00, 0x00, 0x00),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "*": (0x00, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x00),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
}
BLANK = (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)

ALIASES = {"\u2019": "'", "\u2018": "'", "\u2013": "-", "\u2026": "."}


def glyph(ch):
    return FONT.get(ALIASES.get(ch, ch), BLANK)


class Canvas:
    """RGB pixel buffer with drawing primitives; no third-party code."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def rect(self, x0, y0, x1, y1, c, t=1):
        self.fill_rect(x0, y0, x1, y0 + t, c)
        self.fill_rect(x0, y1 - t, x1, y1, c)
        self.fill_rect(x0, y0, x0 + t, y1, c)
        self.fill_rect(x1 - t, y0, x1, y1, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, y0, x + t, y1, c)

    def _stamp(self, x, y, c, t):
        r = t // 2
        self.fill_rect(x - r, y - r, x + r + 1, y + r + 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self._stamp(x, y, c, t)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polyline(self, pts, c, t=1):
        for i in range(len(pts) - 1):
            self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], c, t)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - span, y, cx + span + 1, y + 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            span = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            self.fill_rect(cx - span, y, cx + span + 1, y + 1, c)

    def polygon(self, pts, c, outline=None, ot=1):
        # Scanline fill: collect edge crossings per row, fill between pairs.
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
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)
        if outline is not None:
            self.polyline(pts + [pts[0]], outline, ot)

    # ---- text ----
    def text_w(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            rows = glyph(ch)
            for r in range(7):
                bits = rows[r]
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       cx + (col + 1) * scale,
                                       y + (r + 1) * scale, c)
            cx += 6 * scale

    def wrap(self, s, scale, width):
        lines = []
        cur = ""
        for w in s.split():
            trial = (cur + " " + w).strip()
            if self.text_w(trial, scale) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def block(self, x, y, s, scale, width, leading, c):
        for line in self.wrap(s, scale, width):
            self.text(x, y, line, scale, c)
            y += leading
        return y


def png_bytes(cv):
    raw = bytearray()
    rowlen = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * rowlen:(y + 1) * rowlen]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
            chunk(b"IEND", b""))


# ---- editorial art, all drawn with the Canvas primitives above ----

def draw_flag(cv, x, y, w, h):
    stripe = h / 13.0
    for i in range(13):
        c = RED if i % 2 == 0 else PAPER
        cv.fill_rect(x, int(y + i * stripe), x + w,
                     int(y + (i + 1) * stripe) + 1, c)
    cw, ch = int(w * 0.4), int(stripe * 7)
    cv.fill_rect(x, y, x + cw, y + ch, BLUE)
    for r in range(4):
        for cc in range(5):
            sx = x + 4 + int(cc * (cw - 8) / 4)
            sy = y + 4 + int(r * (ch - 8) / 3)
            cv.disc(sx, sy, 2, PAPER)
    cv.rect(x, y, x + w, y + h, INK, 1)


def draw_firing_squad(cv, x, y, w, h):
    # Editorial drawing: five rifles at rest, a post, a flag, low sun.
    cv.disc(x + w - 29, y + 29, 23, GOLD)
    ground = y + h - 26
    cv.hline(x, x + w, ground, INK, 3)
    # wooden post
    cv.fill_rect(x + 18, ground - 96, x + 34, ground, BROWN)
    cv.fill_rect(x + 14, ground - 100, x + 38, ground - 94, BROWN_D)
    # five rifles leaning in a row
    for i in range(5):
        rx = x + 78 + i * 46
        cv.line(rx, ground, rx + 12, ground - 108, INK, 6)
        cv.line(rx + 12, ground - 108, rx + 16, ground - 118, INK, 3)
        cv.fill_rect(rx - 4, ground - 58, rx + 10, ground - 50, INK)
    draw_flag(cv, x + w - 118, ground - 148, 96, 52)
    cv.vline(x + w - 118, ground - 148, ground, INK, 3)
    cv.text(x + 6, y + h - 20, "DRAWING: THE SQUAD AT FORT HOOD", 2, GREY)


def draw_gavel(cv, x, y, w, h):
    cv.fill_rect(x + 30, y + h - 18, x + w - 30, y + h - 8, BROWN)
    cv.line(x + 60, y + 14, x + w - 60, y + h - 22, BROWN_D, 9)
    cv.fill_rect(x + 44, y + 2, x + 96, y + 26, INK)
    cv.fill_rect(x + w - 96, y + h - 46, x + w - 44, y + h - 22, INK)


def draw_chart(cv, x, y, w, h):
    # Bitcoin price slide: $59k Wed -> $49k Fri, dashed $50k line.
    top, bot = y + 6, y + h - 16
    cv.hline(x, x + w, bot, INK, 2)
    cv.vline(x, top, bot, INK, 2)
    dash_y = top + int((bot - top) * 0.42)
    for dx in range(x, x + w, 10):
        cv.hline(dx, dx + 5, dash_y, RED, 2)
    pts = [(x + 6, top + 8), (x + int(w * 0.35), top + 18),
           (x + int(w * 0.62), top + 32), (x + int(w * 0.82), top + 44),
           (x + w - 6, top + 52)]
    cv.polyline(pts, RED, 4)
    for px, py in pts:
        cv.disc(px, py, 4, RED)
    # Label drawn last so the line never crosses the text.
    cv.fill_rect(x + 2, dash_y - 17, x + 90, dash_y - 3, PAPER)
    cv.text(x + 4, dash_y - 16, "$50,000", 2, RED)
    cv.text(x + 2, bot + 2, "WED $59k", 2, GREY)
    cv.text(x + w - 98, bot + 2, "FRI $49k", 2, RED)


def draw_beirut(cv, x, y, w, h):
    # Stylised coast road to the airport with a blast burst.
    cv.line(x, y + h - 14, x + w, y + h - 30, INK, 3)
    cv.line(x + 30, y + 8, x + w - 20, y + h - 34, GREY, 2)
    cx, cy = x + w - 78, y + 34
    for ang in range(0, 360, 30):
        a1 = math.radians(ang)
        a2 = math.radians(ang + 15)
        cv.line(cx, cy, int(cx + 26 * math.cos(a1)),
                int(cy + 26 * math.sin(a1)), RED, 3)
        cv.line(cx, cy, int(cx + 12 * math.cos(a2)),
                int(cy + 12 * math.sin(a2)), RED, 2)
    cv.disc(cx, cy, 8, RED)
    cv.text(x + 4, y + h - 13, "BEIRUT AIRPORT ROAD", 1, GREY)
    cv.text(x + w - 96, y + h - 13, "3 HURT", 2, RED)


def draw_medal(cv, x, y, w, h):
    cx = x + w // 2
    cv.polygon([(cx - 26, y + 2), (cx - 8, y + 2), (cx - 2, y + 30),
                (cx - 20, y + 30)], RED)
    cv.polygon([(cx + 26, y + 2), (cx + 8, y + 2), (cx + 2, y + 30),
                (cx + 20, y + 30)], BLUE)
    cv.disc(cx, y + 56, 28, INK)
    cv.disc(cx, y + 56, 26, GOLD)
    cv.disc(cx, y + 56, 20, INK)
    cv.disc(cx, y + 56, 19, GOLD)
    nw = cv.text_w("N", 3)
    cv.text(cx - nw // 2, y + 46, "N", 3, INK)
    cv.text(x + 4, y + h - 13, "OSLO", 2, GREY)
    cv.text(x + w - 110, y + h - 13, "125 YEARS", 2, RED)


def draw_venezuela(cv, x, y, w, h):
    pts = [(x + 40, y + 12), (x + 150, y + 6), (x + 230, y + 22),
           (x + 250, y + 48), (x + 210, y + 66), (x + 150, y + 78),
           (x + 90, y + 70), (x + 52, y + 48), (x + 30, y + 30)]
    cv.polygon(pts, GREEN, outline=INK, ot=2)
    cv.disc(x + 124, y + 40, 6, RED)
    cv.text(x + 136, y + 28, "CARACAS", 2, INK)
    cv.polygon([(x + 12, y + 78), (x + 34, y + 70), (x + 34, y + 86)], BLUE)
    cv.line(x + 34, y + 78, x + 110, y + 60, BLUE, 2)


def draw_chess(cv, x, y, w, h):
    s = 8
    bx = x + (w - 8 * s) // 2
    by = y + 2
    for r in range(8):
        for cc in range(8):
            col = PAPER if (r + cc) % 2 == 0 else INK
            cv.fill_rect(bx + cc * s, by + r * s,
                         bx + (cc + 1) * s, by + (r + 1) * s, col)
    cv.rect(bx, by, bx + 8 * s, by + 8 * s, INK, 2)
    pieces = {(0, 4): "K", (0, 3): "Q", (7, 4): "K", (7, 3): "Q",
              (1, 0): "P", (6, 0): "P"}
    for (r, cc), ch in pieces.items():
        square_light = (r + cc) % 2 == 0
        col = INK if square_light else PAPER
        cv.text(bx + cc * s + 1, by + r * s, ch, 1, col)
    cv.text(x + 4, y + h - 13, "GENEVA", 2, GREY)
    cv.text(x + w - 110, y + h - 13, "5.5 - 3.5", 2, INK)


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


def draw_panel(cv, x, y, w, h, kicker, headline, body, art):
    cv.rect(x, y, x + w, y + h, INK, 2)
    cv.text(x + 12, y + 8, kicker, 2, RED)
    hy = y + 30
    for line in cv.wrap(headline, 3, w - 24):
        cv.text(x + 12, hy, line, 3, INK)
        hy += 27
    art(cv, x + 12, y + 88, w - 24, 80)
    cv.block(x + 12, y + 172, body, 2, w - 24, 17, INK)


def main():
    cv = Canvas(W, H, PAPER)
    cv.rect(10, 10, W - 10, H - 10, INK, 3)
    cv.rect(16, 16, W - 16, H - 16, INK, 1)

    # Masthead
    title = "THE SATURDAY CHRONICLE"
    cv.text((W - cv.text_w(title, 5)) // 2, 26, title, 5, INK)
    cv.hline(28, W - 28, 96, INK, 2)
    cv.text(28, 106, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    right = "WORLD NEWS IN ONE PAGE"
    cv.text(W - 28 - cv.text_w(right, 2), 112, right, 2, INK)
    cv.text(28, 140, "One day. One page. The world.", 2, GREY)
    cv.hline(28, W - 28, 164, INK, 3)

    # Lead story
    ly = 176
    cv.text(28, ly, "FORT HOOD, TEXAS \u2014 1 P.M. TODAY", 2, RED)
    hy = 202
    for line in ["FIRING SQUAD", "AT FORT HOOD"]:
        cv.text(28, hy, line, 5, INK)
        hy += 44
    cv.text(28, 294, "First U.S. military execution in 65 years", 2, INK)
    by = cv.block(28, 322,
                  "Nidal Hasan, the Army major who killed 13 people in the "
                  "2009 attack, is to die by firing squad today. The Supreme "
                  "Court refused on Friday to stop it.",
                  2, 560, 16, INK)
    # Stat boxes under the lead text (number on top, label below)
    stats = [("1961", "last military execution"),
             ("1945", "last firing squad"),
             ("13", "killed in the 2009 attack")]
    sx, sy = 28, 396
    for num, lab in stats:
        cv.rect(sx, sy, sx + 176, sy + 62, INK, 2)
        cv.text(sx + 10, sy + 4, num, 3, RED)
        ly2 = sy + 28
        for line in cv.wrap(lab, 2, 156):
            cv.text(sx + 10, ly2, line, 2, INK)
            ly2 += 16
        sx += 188
    draw_firing_squad(cv, 620, ly + 6, 376, 236)
    cv.hline(28, W - 28, 464, INK, 2)

    # Panel rows
    cols = [28, 356, 684]
    pw = 312
    for i, (kick, head, body, art) in enumerate(PANELS_ROW1):
        draw_panel(cv, cols[i], 476, pw, 228, kick, head, body, art)
    for i, (kick, head, body, art) in enumerate(PANELS_ROW2):
        draw_panel(cv, cols[i], 714, pw, 228, kick, head, body, art)

    # Bottom strip: also today
    cv.hline(28, W - 28, 948, INK, 2)
    cv.text(28, 956, "ALSO TODAY:", 2, RED)
    also = ("Kim ends his China visit \u2022 Rain floods Gaza camps \u2022 "
            "UN seeks $2.8bn for the Horn of Africa \u2022 World Soil Day")
    cv.block(168, 956, also, 2, 828, 18, INK)
    cv.text(28, 998, "The Saturday Chronicle \u2014 Saturday 5 December 2026",
            1, GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path, (W, H))


if __name__ == "__main__":
    main()
