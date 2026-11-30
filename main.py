#!/usr/bin/env python3
"""Sum up 29 November 2026's world news in one image.

This program draws a one-page newspaper, "THE WORLD IN ONE DAY", for
Sunday 29 November 2026, pixel by pixel, and writes it as a PNG to
/output/entry.png. Pure standard library, no network, no files read:
the same bytes come out on every run.

The drawing uses a tiny 3x5 bitmap font defined below; every headline
and story in the image is set in it.
"""
import os
import struct
import zlib

W = 1024
H = 1024

BG = (248, 244, 233)
INK = (20, 22, 28)
WHITE = (255, 255, 255)
PAPER = (255, 255, 255)
GREY = (90, 90, 90)
DARK = (55, 55, 55)
RED = (178, 32, 32)
BLUE = (22, 64, 128)
GOLD = (196, 144, 32)
GOLD_BG = (255, 235, 200)
TEAL = (18, 110, 100)
YELLOW = (255, 205, 80)

# 3x5 glyphs, five rows of three bits, top to bottom.
FONT = {
    "A": ("010", "101", "111", "101", "101"),
    "B": ("110", "101", "110", "101", "110"),
    "C": ("011", "100", "100", "100", "011"),
    "D": ("110", "101", "101", "101", "110"),
    "E": ("111", "100", "110", "100", "111"),
    "F": ("111", "100", "110", "100", "100"),
    "G": ("011", "100", "101", "101", "011"),
    "H": ("101", "101", "111", "101", "101"),
    "I": ("111", "010", "010", "010", "111"),
    "J": ("011", "001", "001", "101", "010"),
    "K": ("101", "101", "110", "101", "101"),
    "L": ("100", "100", "100", "100", "111"),
    "M": ("101", "111", "101", "101", "101"),
    "N": ("101", "111", "111", "101", "101"),
    "O": ("010", "101", "101", "101", "010"),
    "P": ("110", "101", "110", "100", "100"),
    "Q": ("010", "101", "101", "110", "011"),
    "R": ("110", "101", "110", "101", "101"),
    "S": ("011", "100", "010", "001", "110"),
    "T": ("111", "010", "010", "010", "010"),
    "U": ("101", "101", "101", "101", "111"),
    "V": ("101", "101", "101", "101", "010"),
    "W": ("101", "101", "101", "111", "111"),
    "X": ("101", "101", "010", "101", "101"),
    "Y": ("101", "101", "010", "010", "010"),
    "Z": ("111", "001", "010", "100", "111"),
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "010", "010", "010", "010"),
    "2": ("110", "001", "010", "100", "111"),
    "3": ("110", "001", "010", "001", "110"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "110", "001", "110"),
    "6": ("011", "100", "110", "101", "010"),
    "7": ("111", "001", "001", "010", "010"),
    "8": ("010", "101", "010", "101", "010"),
    "9": ("010", "101", "011", "001", "110"),
    " ": ("000", "000", "000", "000", "000"),
    ".": ("000", "000", "000", "000", "010"),
    ",": ("000", "000", "000", "010", "100"),
    "'": ("010", "010", "000", "000", "000"),
    "-": ("000", "000", "111", "000", "000"),
    ":": ("000", "010", "000", "010", "000"),
    ";": ("000", "010", "000", "010", "100"),
    "!": ("010", "010", "010", "000", "010"),
    "?": ("110", "001", "010", "000", "010"),
    "(": ("001", "010", "010", "010", "001"),
    ")": ("100", "010", "010", "010", "100"),
    "/": ("001", "001", "010", "100", "100"),
    "+": ("000", "010", "111", "010", "000"),
    "&": ("010", "101", "010", "101", "011"),
    "*": ("000", "010", "111", "010", "000"),
}


class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(color) * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def frame(self, x, y, w, h, color, thick):
        self.rect(x, y, w, thick, color)
        self.rect(x, y + h - thick, w, thick, color)
        self.rect(x, y, thick, h, color)
        self.rect(x + w - thick, y, thick, h, color)

    # W gets a five-wide glyph of its own: two legs and a middle peak.
    WIDE_W = ("10001", "10001", "10001", "10101", "01010")

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            if ch == "W":
                glyph = self.WIDE_W
                step = 6
            else:
                glyph = FONT.get(ch, FONT[" "])
                step = 4
            for r in range(5):
                bits = glyph[r]
                for c in range(len(bits)):
                    if bits[c] == "1":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += step * scale
        return cx

    def text_w(self, s, scale):
        total = 0
        for ch in s.upper():
            total += (6 if ch == "W" else 4) * scale
        return total - scale

    def wrap(self, s, scale, max_w):
        words = s.upper().split()
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def block(self, x, y, s, scale, color, max_w, leading):
        yy = y
        for line in self.wrap(s, scale, max_w):
            self.text(x, yy, line, scale, color)
            yy += leading
        return yy


def panel(cv, x, y, w, h, color, kicker, headline, body):
    cv.rect(x, y, w, h, PAPER)
    cv.frame(x, y, w, h, color, 3)
    cv.rect(x, y, w, 34, color)
    cv.text(x + 10, y + 8, kicker, 3, WHITE)
    yy = cv.block(x + 10, y + 48, headline, 4, INK, w - 20, 26)
    cv.block(x + 10, yy + 4, body, 3, DARK, w - 20, 19)


def draw():
    cv = Canvas(W, H, BG)
    # Masthead
    cv.rect(0, 0, W, 118, INK)
    cv.text(30, 18, "THE WORLD IN ONE DAY", 10, WHITE)
    cv.text(32, 82, "SUNDAY 29 NOVEMBER 2026 - WORLD NEWS, IN ONE IMAGE",
            3, YELLOW)
    cv.rect(0, 118, W, 8, RED)
    # Lead story: Spain
    cv.text(28, 140, "SPAIN SWINGS RIGHT", 9, RED)
    cv.block(28, 196,
             "PM PEDRO SANCHEZ CONCEDES DEFEAT AS THE PEOPLE'S PARTY "
             "AND VOX ADVANCE. TRUMP HAILS THE RESULT, AND EUROPE "
             "LOSES ITS LOUDEST LEFT-WING LEADER.",
             3, INK, 640, 21)
    cv.rect(700, 136, 296, 150, GOLD_BG)
    cv.frame(700, 136, 296, 150, GOLD, 3)
    cv.text(722, 150, "MADRID", 3, GOLD)
    cv.text(722, 178, "PP + VOX", 6, INK)
    cv.text(722, 218, "WIN THE ELECTION", 3, INK)
    cv.text(722, 244, "SANCHEZ: A SAD NIGHT", 3, GREY)
    # Story panels
    panel(cv, 28, 300, 472, 168, BLUE, "GAZA",
          "ISRAEL APPROVES FOREIGN FORCE FOR GAZA",
          "AN INTERNATIONAL STABILISATION FORCE IS APPROVED TO "
          "ENTER GAZA TO DISARM HAMAS IN A PILOT ENTRY.")
    panel(cv, 524, 300, 472, 168, RED, "YEMEN * RED SEA",
          "SAUDI COALITION AND HOUTHIS TRADE STRIKES",
          "STRIKES HIT YEMEN'S RAS ISA PORT. PAKISTAN PLEDGES "
          "TROOPS TO SUPPORT SAUDI ARABIA AS FIGHTING FLARES.")
    panel(cv, 28, 484, 472, 168, TEAL, "IRAN * STARLINK * HORMUZ",
          "IRAN USED STARLINK AGAINST US FORCES",
          "REPORTS ENRAGE MUSK. THE PENTAGON DISPUTES THE CLAIM "
          "AS TEHRAN WEIGHS BREAKING THE US BLOCKADE.")
    panel(cv, 524, 484, 472, 168, BLUE, "UKRAINE",
          "ZELENSKYY READY FOR A CEASEFIRE",
          "KYIV SAYS IT IS READY FOR A CEASEFIRE ALONG THE "
          "CURRENT FRONT LINE, AN OPENING AFTER YEARS OF WAR.")
    panel(cv, 28, 668, 472, 150, GOLD, "SHENZHEN * GREAT POWERS",
          "XI-TRUMP-PUTIN TALKS HAILED",
          "SCHOLARS PRAISE THE PEACE DIVIDEND FROM GREAT-POWER "
          "TALKS IN SHENZHEN AND HOPES FOR A NEW ORDER.")
    panel(cv, 524, 668, 472, 150, TEAL, "EUROPE * MIGRATION",
          "1,700 RESCUED OFF CRETE",
          "GREECE'S COASTGUARD RESCUES 1,700 PEOPLE IN A DOZEN "
          "OPERATIONS AS CRETE FACES ITS HARDEST SURGE.")
    panel(cv, 28, 834, 472, 124, GREY, "SWITZERLAND",
          "VOTERS EASE ARMS CURBS",
          "NEUTRAL SWITZERLAND VOTES TO LOOSEN ITS "
          "WEAPONS-EXPORT RULES.")
    panel(cv, 524, 834, 472, 124, GREY, "PHILIPPINES * ASIA",
          "TRICKED INTO RUSSIAN ARMY",
          "MANILA HUNTS FOR 30 CITIZENS ALLEGEDLY LURED "
          "INTO RUSSIA'S ARMY.")
    # Footer
    cv.rect(0, 962, W, 62, INK)
    cv.text(28, 972,
            "ALSO: OPEC+ DEADLOCK * WINTER STORMS * MIKE LOVE OF "
            "THE BEACH BOYS DIES AT 85", 3, WHITE)
    cv.text(28, 996,
            "ONE DAY. NINE REGIONS. THE STORIES THE WORLD WOKE "
            "UP TO ON 29 NOVEMBER 2026.", 2, (200, 200, 200))
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        start = yy * stride
        raw += cv.px[start:start + stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = encode_png(draw())
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.png")
        with open(out_path, "wb") as f:
            f.write(data)
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.png")
        with open(out_path, "wb") as f:
            f.write(data)
    print(f"wrote {out_path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
