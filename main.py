#!/usr/bin/env python3
"""news-image-20261203 -- sum up Thursday 3 December 2026 world news.

Draws a newspaper-style front page (1024x1024 PNG) with six stories from
the 3 December 2026 news cycle, verified against primary sources
(AP, Reuters, BBC, California Attorney General, Copernicus).

Python 3.13, standard library only. Hand-written 5x7 bitmap font and
hand-written PNG encoder (zlib + struct). No network, no clock, no
randomness: running it twice writes identical bytes to /output/entry.png.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (20, 20, 20)
RED = (163, 22, 33)
GREY = (96, 90, 78)
FAINT = (226, 218, 196)

# ---------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 characters, '#' = ink.
FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "10110", "11001", "10001", "10001", "11110", "10000"),
    "q": ("00000", "01101", "10011", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10001", "10101", "10101", "01010"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "\u00b0": ("01100", "10010", "01100", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0] for _ in range(w * h))
        self.px2 = bytearray(bg[1] for _ in range(w * h))
        self.px3 = bytearray(bg[2] for _ in range(w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = y * self.w + x
            self.px[i], self.px2[i], self.px3[i] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, filled=False):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if filled:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - r <= d2 <= r * r + r:
                        self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        ymin = min(y0, y1, y2)
        ymax = max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centered(self, y, s, scale, color):
        x = (self.w - self.text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- stories
# Each story: (tag, headline, summary, source line, icon key)
STORIES = [
    ("UNITED STATES  |  POLITICS",
     "SENATE PASSES NEW EPSTEIN FILES BILL",
     "The Senate votes unanimously for a second Epstein files law, letting "
     "survivors and states sue over withheld records. It now goes to "
     "President Trump.",
     "AP  -  Washington",
     "document"),
    ("UNITED STATES  |  DEFENCE",
     "TRUMP: $1.5 TRILLION DEFENCE BUDGET \"CANNOT BE CUT\"",
     "President Trump urges Congress to approve a $1.5 trillion military "
     "budget for 2027, warning that any cut would put US security at risk.",
     "Truth Social / Reuters",
     "bars"),
    ("PARAGUAY",
     "EX-FIRST LADY CHARGED IN BANK COLLAPSE SCANDAL",
     "Prosecutors charge ex-first lady Leticia Ocampos with money "
     "laundering in the probe into the ueno bank collapse that toppled her "
     "husband, ex-president Pena.",
     "Reuters  -  Asuncion",
     "bank"),
    ("UKRAINE",
     "RUSSIAN STRIKE HITS KYIV OPERA HOUSE",
     "A Russian drone strike damages Kyiv's National Opera, killing an "
     "orchestra member and others in a day of attacks that left 21 people "
     "dead across Ukraine.",
     "Reuters  -  Kyiv",
     "burst"),
    ("AFRICA  |  MIGRATION",
     "224 DEAD AS MIGRANT BOAT SINKS OFF MAURITANIA",
     "At least 224 people die when a boat carrying migrants from Senegal "
     "to Spain capsizes off Nouadhibou, one of the deadliest Atlantic "
     "crossings in years.",
     "BBC / Reuters",
     "boat"),
    ("CLIMATE",
     "NOVEMBER: FIRST MONTH ABOVE 2\u00b0C OF WARMING",
     "November is the first month on record averaging more than 2\u00b0C "
     "above pre-industrial levels, at 2.05\u00b0C, Copernicus data show, "
     "driven by warming and El Nino.",
     "Copernicus / AP",
     "thermo"),
]


def draw_icon(cv, kind, x, y, color, accent):
    """Small geometric pictogram, about 56 x 48, in the block's top corner."""
    if kind == "document":
        cv.rect(x + 8, y + 2, 34, 44, INK)
        cv.rect(x + 11, y + 5, 28, 38, PAPER)
        cv.triangle(x + 32, y + 2, x + 42, y + 2, x + 42, y + 12, INK)
        cv.triangle(x + 33, y + 4, x + 40, y + 4, x + 40, y + 11, PAPER)
        for i, yy in enumerate((14, 21, 28, 35)):
            cv.rect(x + 14, y + yy, 22 - i * 3, 2, INK)
        cv.circle(x + 38, y + 38, 7, accent, filled=True)
    elif kind == "bars":
        for i, hgt in enumerate((14, 24, 34, 44)):
            cv.rect(x + 4 + i * 13, y + 46 - hgt, 9, hgt, color)
        cv.line(x + 2, y + 4, x + 52, y + 4, accent)
        cv.line(x + 2, y + 4, x + 2, y + 46, accent)
    elif kind == "bank":
        cv.triangle(x + 4, y + 16, x + 28, y + 2, x + 52, y + 16, color)
        for i in range(3):
            cv.rect(x + 10 + i * 15, y + 20, 6, 20, color)
        cv.rect(x + 4, y + 42, 48, 4, color)
        cv.circle(x + 28, y + 11, 3, accent, filled=True)
    elif kind == "burst":
        cx, cy = x + 28, y + 24
        for ang in range(0, 360, 30):
            r = 22
            ex = cx + int(r * math.cos(math.radians(ang)))
            ey = cy + int(r * math.sin(math.radians(ang)))
            cv.line(cx, cy, ex, ey, color)
        cv.circle(cx, cy, 8, accent, filled=True)
    elif kind == "boat":
        cv.line(x + 28, y + 2, x + 28, y + 26, color)
        cv.triangle(x + 30, y + 4, x + 30, y + 24, x + 48, y + 24, accent)
        cv.triangle(x + 6, y + 26, x + 50, y + 26, x + 44, y + 40, color)
        cv.triangle(x + 6, y + 26, x + 44, y + 40, x + 12, y + 40, color)
        cv.line(x + 2, y + 44, x + 54, y + 44, color)
    elif kind == "thermo":
        cv.rect(x + 22, y + 2, 12, 30, color)
        cv.rect(x + 25, y + 5, 6, 24, PAPER)
        cv.rect(x + 25, y + 16, 6, 13, accent)
        cv.circle(x + 28, y + 36, 10, color, filled=True)
        cv.circle(x + 28, y + 36, 6, accent, filled=True)
        for i in range(3):
            cv.line(x + 38, y + 8 + i * 7, x + 44, y + 8 + i * 7, color)


def draw_globe(cv, cx, cy, r, color):
    cv.circle(cx, cy, r, color)
    cv.line(cx - r, cy, cx + r, cy, color)
    cv.line(cx, cy - r, cx, cy + r, color)
    for k in range(-2, 3):
        if k == 0:
            continue
        rx = abs(k) * r // 3
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            if abs(dy) >= r:
                continue
            xx = int(rx * math.sqrt(1 - (dy * dy) / (r * r)))
            cv.set(cx + xx, yy, color)
            cv.set(cx - xx, yy, color)


def draw_page():
    cv = Canvas(W, H, PAPER)
    # outer double border
    cv.rect(14, 14, W - 28, 2, INK)
    cv.rect(14, H - 16, W - 28, 2, INK)
    cv.rect(14, 14, 2, H - 28, INK)
    cv.rect(W - 16, 14, 2, H - 28, INK)
    cv.rect(20, 20, W - 40, 1, INK)
    cv.rect(20, H - 21, W - 40, 1, INK)

    # masthead
    draw_globe(cv, 92, 66, 34, INK)
    draw_globe(cv, 932, 66, 34, INK)
    cv.text_centered(36, "THE WORLD TODAY", 6, INK)
    cv.rect(28, 96, W - 56, 2, INK)
    cv.text_centered(108, "THURSDAY 3 DECEMBER 2026", 3, RED)
    cv.text_centered(140, "Six stories from Thursday, from Washington to Asuncion",
                     2, GREY)
    cv.rect(28, 166, W - 56, 3, INK)
    cv.rect(28, 172, W - 56, 1, INK)

    # story grid: 2 columns x 3 rows
    col_w = 480
    row_h = 254
    gx, gy = 24, 184
    for idx, (tag, headline, summary, source, icon) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        bx = gx + col * (col_w + 16)
        by = gy + row * (row_h + 12)
        # block top rule and number tab
        cv.rect(bx, by, col_w, 3, RED if idx == 0 else INK)
        cv.text(bx, by + 12, str(idx + 1) + ".", 2, RED)
        cv.text(bx + 30, by + 12, tag, 2, INK)
        draw_icon(cv, icon, bx + col_w - 60, by + 8, INK, RED)
        # headline, up to 3 lines; wrap narrow so it never runs under the icon
        lines = cv.wrap(headline, 3, col_w - 36 - 64)
        hy = by + 40
        for ln in lines[:3]:
            cv.text(bx, hy, ln, 3, INK)
            hy += 24
        # summary, up to 5 lines
        sy = hy + 8
        for ln in cv.wrap(summary, 2, col_w - 36)[:5]:
            cv.text(bx, sy, ln, 2, INK)
            sy += 15
        # source line
        cv.text(bx, by + row_h - 22, source, 2, GREY)

    # footer
    cv.rect(28, 978, W - 56, 1, INK)
    cv.text_centered(988, "Sources: AP, Reuters, BBC, Copernicus",
                     2, GREY)
    return cv


# ---------------------------------------------------------------- png
def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        base = y * cv.w
        for x in range(cv.w):
            i = base + x
            raw.append(cv.px[i])
            raw.append(cv.px2[i])
            raw.append(cv.px3[i])
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    return data


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_page()
    data = encode_png(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
