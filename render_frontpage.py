#!/usr/bin/env python3
"""Render a newspaper front page summing up 5 December 2026 world news.

Champion layout: deep-blue masthead, beige paper, red accents, flat
illustrations, one clean scene per illustrated story. 3 headlines,
10 numbered cards, a schematic world map with pins 1-13, 16 briefs,
and an exclusion bar. 29 stories in total.

Deterministic: no network, no timestamps, no randomness. Running this
script twice produces byte-identical output. Pillow only, plus the
standard library.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

W, H = 1024, 1024

PAPER = (251, 247, 238)
INK = (17, 17, 17)
NAVY = (14, 30, 51)
GOLD = (201, 162, 39)
RED = (176, 42, 48)
GREY = (90, 90, 90)
LIGHT_GREY = (200, 200, 200)
BORDER = (26, 26, 26)
SEA_BLUE = (31, 78, 121)
SKY_BLUE = (191, 217, 232)
WHITE = (255, 255, 255)
JET_GREY = (51, 51, 51)
ORANGE = (230, 126, 34)
CHART_GOLD = (176, 120, 20)
GREEN = (34, 120, 60)
MAP_OCEAN = (214, 226, 235)
MAP_LAND = (185, 178, 160)
SAND = (232, 205, 160)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def serif_bold(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def sans_bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def wrap_text(text, fnt, max_width):
    """Greedy word-wrap by measured pixel width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if fnt.getlength(trial) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_text(text, font_name, start_size, min_size, max_width, max_lines):
    """Shrink font by 2pt at a time until wrapped text fits in max_lines.

    Returns (font, lines). Raises ValueError if it still does not fit
    at the minimum size.
    """
    size = start_size
    while True:
        fnt = font(font_name, size)
        lines = wrap_text(text, fnt, max_width)
        if len(lines) <= max_lines or size <= min_size:
            break
        size -= 2
    if len(lines) > max_lines:
        raise ValueError("text does not fit: %r" % text)
    return fnt, lines


def draw_lines(draw, lines, fnt, x, y, line_height, fill):
    """Draw lines top-anchored at (x, y); return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def text_height(fnt):
    ascent, descent = fnt.getmetrics()
    return ascent + descent


def draw_panel(draw, x, y, x2, y2, accent):
    draw.rectangle([x, y, x2, y2], fill=WHITE, outline=BORDER, width=2)
    draw.rectangle([x, y, x2, y + 6], fill=accent)


# ---------------------------------------------------------------------------
# Flat illustrations. Each takes (draw, x, y, w, h) for its box.
# ---------------------------------------------------------------------------

def illo_h1(draw, x, y, w, h):
    """F-16 low over blue sea, drone boat + pilot, tanker on horizon."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY_BLUE)
    sea_y = y + int(h * 0.62)
    draw.rectangle([x, sea_y, x + w, y + h], fill=SEA_BLUE)
    # Distant tanker on the horizon, right.
    draw.rectangle([x + w - 78, sea_y - 12, x + w - 18, sea_y - 2], fill=JET_GREY)
    draw.rectangle([x + w - 66, sea_y - 20, x + w - 58, sea_y - 12], fill=JET_GREY)
    draw.rectangle([x + w - 46, sea_y - 17, x + w - 40, sea_y - 12], fill=JET_GREY)
    # Fighter jet flying left to right.
    draw.polygon(
        [(x + 18, y + 26), (x + 150, y + 18), (x + 196, y + 26),
         (x + 150, y + 34), (x + 18, y + 32)], fill=JET_GREY)
    draw.polygon(
        [(x + 78, y + 28), (x + 122, y + 52), (x + 142, y + 52),
         (x + 104, y + 28)], fill=JET_GREY)
    draw.polygon([(x + 28, y + 27), (x + 40, y + 6), (x + 54, y + 27)], fill=JET_GREY)
    # Wave arcs.
    for arc_x in range(x + 8, x + w - 30, 44):
        draw.arc([arc_x, sea_y + 8, arc_x + 28, sea_y + 20],
                 start=180, end=360, fill=WHITE, width=2)
    # Uncrewed drone boat, bottom centre-right.
    bx, by = x + w - 150, y + h - 16
    draw.polygon([(bx, by), (bx + 62, by), (bx + 52, by + 10), (bx + 10, by + 10)],
                 fill=WHITE)
    draw.rectangle([bx + 2, by, bx + 60, by + 4], fill=ORANGE)
    draw.rectangle([bx + 24, by - 10, bx + 40, by], fill=WHITE)
    draw.rectangle([bx + 24, by - 10, bx + 40, by - 7], fill=ORANGE)
    # Pilot in orange life vest in the water, left of the boat.
    px, py = bx - 38, by + 2
    draw.ellipse([px, py - 6, px + 12, py + 6], fill=ORANGE)
    draw.ellipse([px + 3, py - 11, px + 9, py - 5], fill=(222, 184, 135))


def illo_h2(draw, x, y, w, h):
    """Red downward chart over a city skyline, chip at centre, jobs ticker."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    # Skyline.
    for bx, bw, bh in ((0, 42, 34), (48, 30, 52), (84, 46, 28),
                       (136, 34, 58), (176, 40, 36), (222, 32, 48),
                       (260, 40, 30)):
        draw.rectangle([x + bx, y + h - 18 - bh, x + bx + bw, y + h - 18],
                       fill=NAVY)
    draw.rectangle([x, y + h - 18, x + w, y + h], fill=(120, 110, 95))
    # Falling red chart.
    pts = [(x + 8, y + 12), (x + 70, y + 22), (x + 130, y + 16),
           (x + 190, y + 38), (x + 250, y + 52), (x + w - 8, y + 62)]
    draw.line(pts, fill=RED, width=4, joint="curve")
    for px, py in pts:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
    # Chip at centre.
    cx, cy = x + w // 2 - 16, y + 22
    draw.rectangle([cx - 5, cy + 6, cx, cy + 26], fill=CHART_GOLD)
    draw.rectangle([cx + 32, cy + 6, cx + 37, cy + 26], fill=CHART_GOLD)
    draw.rectangle([cx, cy, cx + 32, cy + 32], fill=(30, 30, 30))
    draw.rectangle([cx + 6, cy + 6, cx + 26, cy + 26], outline=CHART_GOLD, width=2)
    # Jobs ticker bar at the bottom.
    draw.rectangle([x + 8, y + h - 15, x + 118, y + h - 3], fill=RED)
    draw.text((x + 13, y + h - 14), "-6,000 JOBS", font=sans_bold(9), fill=WHITE)


def illo_h3(draw, x, y, w, h):
    """Road tunnel mouth at night, fire glow and smoke, crews outside."""
    draw.rectangle([x, y, x + w, y + h], fill=(20, 28, 48))
    # Tunnel mouth, centre-left.
    tx, ty, tw, th = x + 30, y + 10, 150, h - 26
    draw.rectangle([tx, ty, tx + tw, ty + th], fill=(70, 70, 78))
    draw.pieslice([tx + 12, ty + 6, tx + tw - 12, ty + th + 30],
                  start=180, end=360, fill=(12, 12, 14))
    draw.ellipse([tx + 45, ty + 22, tx + tw - 45, ty + th - 6], fill=ORANGE)
    draw.ellipse([tx + 62, ty + 34, tx + tw - 62, ty + th - 12], fill=(255, 200, 60))
    # Smoke drifting right.
    for sx, sy, r in ((x + 205, y + 14, 12), (x + 228, y + 26, 15),
                      (x + 252, y + 12, 11), (x + 272, y + 30, 13)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(140, 140, 145))
    # Road.
    draw.rectangle([x, ty + th, x + w, y + h], fill=(50, 50, 56))
    # Ambulance and fire truck outside, right.
    draw.rectangle([x + 205, y + h - 22, x + 245, y + h - 8], fill=WHITE)
    draw.rectangle([x + 205, y + h - 22, x + 245, y + h - 18], fill=RED)
    draw.rectangle([x + 252, y + h - 22, x + 292, y + h - 8], fill=RED)
    draw.rectangle([x + 280, y + h - 22, x + 292, y + h - 14], fill=WHITE)
    # Two firefighters, left of the tunnel.
    for fx in (x + 8, x + 20):
        draw.ellipse([fx, y + h - 18, fx + 7, y + h - 11], fill=ORANGE)
        draw.rectangle([fx + 1, y + h - 11, fx + 6, y + h - 2], fill=(40, 90, 160))


def illo_c1(draw, x, y, w, h):
    """Desert mine site, truck, mountains."""
    draw.rectangle([x, y, x + w, y + h], fill=SAND)
    draw.polygon([(x, y + h), (x + 45, y + 8), (x + 90, y + h)], fill=(150, 110, 70))
    draw.polygon([(x + 80, y + h), (x + 130, y + 16), (x + w, y + h)],
                 fill=(120, 85, 55))
    draw.rectangle([x + 18, y + h - 20, x + 78, y + h - 8], fill=(90, 60, 30))
    draw.rectangle([x + 62, y + h - 28, x + 78, y + h - 20], fill=(90, 60, 30))
    draw.ellipse([x + 26, y + h - 8, x + 34, y + h], fill=INK)
    draw.ellipse([x + 62, y + h - 8, x + 70, y + h], fill=INK)
    draw.ellipse([x + w - 22, y + 6, x + w - 8, y + 20], fill=(255, 210, 90))


def illo_c2(draw, x, y, w, h):
    """Tanker at sea with smoke, small rescue boat."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY_BLUE)
    draw.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=SEA_BLUE)
    draw.rectangle([x + 20, y + 22, x + 150, y + 36], fill=(40, 40, 48))
    draw.rectangle([x + 120, y + 10, x + 132, y + 22], fill=(40, 40, 48))
    for sx, sy, r in ((x + 126, y + 2, 6), (x + 138, y - 2, 7)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 125))
    draw.polygon([(x + 138, y + h - 12), (x + 166, y + h - 12),
                  (x + 160, y + h - 4), (x + 144, y + h - 4)], fill=WHITE)
    draw.rectangle([x + 140, y + h - 12, x + 164, y + h - 9], fill=ORANGE)


def illo_c3(draw, x, y, w, h):
    """City skyline at dusk, missile trail, damaged building."""
    draw.rectangle([x, y, x + w, y + h], fill=(70, 60, 110))
    draw.rectangle([x, y + h - 8, x + w, y + h], fill=(40, 40, 50))
    for bx, bw, bh in ((6, 26, 26), (38, 20, 38), (64, 30, 22),
                       (100, 24, 34), (130, 28, 26)):
        draw.rectangle([x + bx, y + h - 8 - bh, x + bx + bw, y + h - 8],
                       fill=(25, 25, 35))
    draw.line([(x + 150, y + 4), (x + 108, y + 30)], fill=WHITE, width=2)
    draw.ellipse([x + 104, y + 26, x + 112, y + 34], fill=ORANGE)
    draw.rectangle([x + 42, y + h - 26, x + 50, y + h - 20], fill=ORANGE)


def illo_c4(draw, x, y, w, h):
    """Fenced research building, warning sign, hills."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY_BLUE)
    draw.polygon([(x, y + h), (x + 40, y + 22), (x + 85, y + h)], fill=(90, 140, 80))
    draw.polygon([(x + 90, y + h), (x + 140, y + 18), (x + w, y + h)],
                 fill=(70, 120, 65))
    draw.rectangle([x + 55, y + 24, x + 125, y + h - 10], fill=(150, 150, 155))
    draw.rectangle([x + 55, y + 24, x + 125, y + 30], fill=(110, 110, 115))
    for fx in range(x + 10, x + w - 6, 14):
        draw.line([(fx, y + h - 12), (fx, y + h - 2)], fill=INK, width=2)
    draw.line([(x + 8, y + h - 10), (x + w - 8, y + h - 10)], fill=INK, width=2)
    draw.polygon([(x + 140, y + 6), (x + 152, y + 26), (x + 128, y + 26)],
                 fill=(255, 200, 0))
    draw.text((x + 137, y + 12), "!", font=sans_bold(12), fill=INK)


def illo_c5(draw, x, y, w, h):
    """Small boat on rough sea, coast in distance."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY_BLUE)
    draw.rectangle([x, y + 18, x + w, y + 26], fill=(210, 190, 150))
    draw.rectangle([x, y + 26, x + w, y + h], fill=(40, 90, 140))
    for wy in (34, 44):
        for ax in range(x + 6, x + w - 20, 34):
            draw.arc([ax, y + wy, ax + 22, y + wy + 10], start=180, end=360,
                     fill=WHITE, width=2)
    draw.polygon([(x + 70, y + 34), (x + 110, y + 34), (x + 102, y + 44),
                  (x + 78, y + 44)], fill=(90, 50, 30))
    draw.rectangle([x + 86, y + 26, x + 92, y + 34], fill=(90, 50, 30))


def illo_c6(draw, x, y, w, h):
    """Ballot box and voting queue, sun, flag colours."""
    draw.rectangle([x, y, x + w, y + h], fill=(250, 235, 190))
    draw.ellipse([x + w - 28, y + 4, x + w - 10, y + 22], fill=(255, 210, 90))
    draw.rectangle([x + 62, y + 24, x + 112, y + h - 8], fill=(40, 90, 160))
    draw.rectangle([x + 62, y + 24, x + 112, y + 30], fill=(30, 70, 130))
    draw.rectangle([x + 82, y + 26, x + 92, y + 29], fill=WHITE)
    for px, py, c in ((x + 18, y + h - 22, RED), (x + 34, y + h - 22, GREEN),
                      (x + 128, y + h - 22, RED), (x + 144, y + h - 22, GREEN)):
        draw.ellipse([px, py - 9, px + 9, py], fill=(222, 184, 135))
        draw.rectangle([px + 1, py, px + 8, y + h - 8], fill=c)
    draw.rectangle([x + 8, y + 6, x + 34, y + 10], fill=RED)
    draw.rectangle([x + 8, y + 10, x + 34, y + 14], fill=(40, 90, 160))
    draw.rectangle([x + 8, y + 14, x + 34, y + 18], fill=GREEN)


def illo_c7(draw, x, y, w, h):
    """Podium with microphones, skyline, warning symbol."""
    draw.rectangle([x, y, x + w, y + h], fill=(200, 205, 215))
    for bx, bw, bh in ((4, 22, 18), (30, 18, 26), (140, 22, 20), (164, 14, 14)):
        draw.rectangle([x + bx, y + 22 - bh + 8, x + bx + bw, y + 30],
                       fill=(90, 100, 120))
    draw.polygon([(x + 62, y + 28), (x + 112, y + 28), (x + 118, y + h - 6),
                  (x + 56, y + h - 6)], fill=(120, 80, 40))
    draw.line([(x + 78, y + 28), (x + 74, y + 14)], fill=INK, width=2)
    draw.line([(x + 96, y + 28), (x + 100, y + 14)], fill=INK, width=2)
    draw.ellipse([x + 70, y + 10, x + 78, y + 18], fill=INK)
    draw.ellipse([x + 96, y + 10, x + 104, y + 18], fill=INK)
    draw.polygon([(x + 128, y + 34), (x + 140, y + 50), (x + 116, y + 50)],
                 fill=(255, 200, 0))
    draw.text((x + 125, y + 38), "!", font=sans_bold(11), fill=INK)


def illo_c8(draw, x, y, w, h):
    """Gold coin with B falling down a red chart."""
    draw.rectangle([x, y, x + w, y + h], fill=WHITE)
    pts = [(x + 6, y + 8), (x + 50, y + 16), (x + 95, y + 12),
           (x + 135, y + 32), (x + w - 6, y + 46)]
    draw.line(pts, fill=RED, width=3, joint="curve")
    draw.ellipse([x + 58, y + 18, x + 102, y + 54], fill=CHART_GOLD)
    draw.ellipse([x + 64, y + 24, x + 96, y + 48], outline=(120, 80, 10), width=2)
    draw.text((x + 74, y + 24), "B", font=serif_bold(20), fill=(120, 80, 10))
    draw.polygon([(x + 118, y + 40), (x + 130, y + 40), (x + 124, y + 52)],
                 fill=RED)


def illo_c9(draw, x, y, w, h):
    """Town street, smoke, police line."""
    draw.rectangle([x, y, x + w, y + h], fill=(220, 215, 200))
    draw.rectangle([x + 8, y + 10, x + 60, y + 34], fill=(140, 130, 120))
    draw.rectangle([x + 70, y + 16, x + 120, y + 34], fill=(160, 150, 140))
    for sx, sy, r in ((x + 140, y + 10, 10), (x + 156, y + 18, 12), (x + 130, y + 22, 8)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 125))
    draw.rectangle([x, y + 34, x + w, y + h], fill=(90, 90, 95))
    for px in range(x + 12, x + w - 20, 26):
        draw.ellipse([px, y + 28, px + 8, y + 36], fill=(222, 184, 135))
        draw.rectangle([px + 1, y + 36, px + 7, y + h - 6], fill=(30, 60, 140))


def illo_c10(draw, x, y, w, h):
    """Courthouse steps, columns, flag."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    draw.polygon([(x + 45, y + 8), (x + 129, y + 8), (x + 87, y + 20)],
                 fill=(220, 220, 220))
    for cx in (52, 80, 108):
        draw.rectangle([x + cx, y + 20, x + cx + 10, y + h - 14], fill=WHITE)
    draw.rectangle([x, y + h - 14, x + w, y + h - 10], fill=LIGHT_GREY)
    draw.rectangle([x, y + h - 10, x + w, y + h - 6], fill=(170, 170, 170))
    draw.rectangle([x, y + h - 6, x + w, y + h], fill=(140, 140, 140))
    draw.line([(x + w - 18, y + 6), (x + w - 18, y + 26)], fill=WHITE, width=2)
    draw.rectangle([x + w - 18, y + 6, x + w - 4, y + 13], fill=RED)


ILLUSTRATIONS = {
    "h1": illo_h1, "h2": illo_h2, "h3": illo_h3,
    "c1": illo_c1, "c2": illo_c2, "c3": illo_c3, "c4": illo_c4,
    "c5": illo_c5, "c6": illo_c6, "c7": illo_c7, "c8": illo_c8,
    "c9": illo_c9, "c10": illo_c10,
}


# ---------------------------------------------------------------------------
# Content. Standfirsts / WHY lines are shortened to fit their boxes; the
# facts are exactly as supplied, nothing invented.
# ---------------------------------------------------------------------------

HEADLINES = [
    {
        "tag": "STRAIT OF HORMUZ",
        "headline": "F-16 Goes Down over the Strait, Pilot Rescued",
        "standfirst": (
            "F-16 down near the Strait; pilot ejected, picked up by an "
            "unmanned drone boat off Oman."
        ),
        "why": "Second time this drone boat has rescued US personnel.",
        "source": "Source: Wall Street Journal / US Central Command",
        "illo": "h1",
    },
    {
        "tag": "MARKETS",
        "headline": "US Jobs Shock and Nvidia Slide Send Markets Down",
        "standfirst": (
            "US jobs fell in November; Nvidia slid on a late filing, "
            "citing \u201csignificant weaknesses\u201d."
        ),
        "why": (
            "Nasdaq \u22122.37% to 24,186.78; S&P 500 \u22121.47%; "
            "unemployment 4.0%."
        ),
        "source": "Source: US Bureau of Labor Statistics via Reuters",
        "illo": "h2",
    },
    {
        "tag": "CHINA",
        "headline": "26 Killed in Fujian Highway Tunnel Fire",
        "standfirst": (
            "Truck fire in Fujian\u2019s 2,400m Jikeng Tunnel; 58 vehicles "
            "trapped, incl. a bus; out 5:25am."
        ),
        "why": "26 dead (22 at the scene, 4 in hospital), 10 injured.",
        "source": "Source: CCTV / Xinhua via Reuters",
        "illo": "h3",
    },
]

CARDS = [
    {"num": 1, "tag": "PAKISTAN", "headline": "Militants Storm Reko Diq Mine, Seize Hostages",
     "standfirst": "5 killed, 14 hurt, 950+ rescued", "source": "Source: AP", "illo": "c1"},
    {"num": 2, "tag": "GULF OF OMAN", "headline": "Three Tankers Hit off UAE Coast in Two Days",
     "standfirst": "3 tankers hit; 3 hurt, 33 crew safe", "source": "Source: UKMTO via Reuters", "illo": "c2"},
    {"num": 3, "tag": "KYIV", "headline": "New Russian Missile Attack on Kyiv Kills Two",
     "standfirst": "2 killed, at least 11 wounded", "source": "Source: Al Jazeera", "illo": "c3"},
    {"num": 4, "tag": "RUSSIA", "headline": "Blast at Sarov Nuclear Centre Kills Five",
     "standfirst": "5 killed; radiation levels normal", "source": "Source: Reuters", "illo": "c4"},
    {"num": 5, "tag": "TUNISIA", "headline": "23 Migrants, Including 4 Children, Die off Tunisia",
     "standfirst": "23 dead, 15 rescued off Tunisia", "source": "Source: Reuters", "illo": "c5"},
    {"num": 6, "tag": "THE GAMBIA", "headline": "Gambia Votes as Barrow Seeks Third Term",
     "standfirst": "1,146,474 voters; 6 challengers", "source": "Source: Al Jazeera", "illo": "c6"},
    {"num": 7, "tag": "LONDON/DOHA", "headline": "MI6 Chief Warns of AI Peril and Russian Escalation",
     "standfirst": "AI peril warning; 1.6M casualties", "source": "Source: Reuters", "illo": "c7"},
    {"num": 8, "tag": "CRYPTO", "headline": "Bitcoin Crashes Below $50,000",
     "standfirst": "Close $45,194, \u221212.18% in 24h", "source": "Source: AFP", "illo": "c8"},
    {"num": 9, "tag": "PAPUA", "headline": "Papua Riots Toll Put at 62 Dead",
     "standfirst": "62 dead, 69 hurt; 11,111 evacuated", "source": "Source: Reuters", "illo": "c9"},
    {"num": 10, "tag": "WASHINGTON", "headline": "John Bolton Sentenced to Six Months in Prison",
     "standfirst": "6 months, $2.25M fine for Bolton", "source": "Source: CNN", "illo": "c10"},
]

NUMBERS = [
    ("\u22126,000", "US jobs lost Nov (exp +90,000)"),
    ("\u22122.37%", "Nasdaq close 24,186.78"),
    ("$45,194", "Bitcoin close, \u221212.18% / 24h"),
    ("26 dead", "Fujian tunnel fire"),
    ("62 dead", "Papua riots"),
    ("1.6M", "Russian casualties (MI6)"),
]

BRIEFS = [
    "Waltz named press secretary; starts 1 Jan 2027 (Reuters)",
    "Lagarde to chair WEF from March 2027, aged 70 (Reuters)",
    "Eisenkot vows a government next week (Reuters)",
    "Houthi missile hits Saudi Red Sea port pier (SPA)",
    "Leaflets dropped over Havana by Canadian pilot (AP)",
    "Court clears Fort Hood execution, 1pm CT (USA Today)",
    "Huang: 138\u00d7 \u201cdon\u2019t recall\u201d, 122\u00d7 \u201cdon\u2019t know\u201d (Al Jazeera)",
    "Fake Macron\u2013Burnham call denounced as crude fake (CNN)",
    "ICE agent shoots man in San Antonio (Reuters)",
    "India raises rates to 6%, 2nd hike since Oct (Moneycontrol)",
    "Japan scrambles jets near Senkakus (Japan Times)",
    "UN food agency seeks $2.99bn for 80m people (FAO)",
    "Wembanyama\u2019s 40 lifts Spurs past Dallas 129\u2013122 (AP)",
    "Russia expands five military sites near Finland (Reuters)",
    "OECD cuts Argentina growth to 0.8% (Horizon)",
    "Girl who died crossing Channel was 11, Turkish (BBC)",
]

EXCLUSION = (
    "EXCLUDED \u00b7 NOT 5 DEC: Kyiv Oasis mall attack (4 Dec) \u00b7 "
    "Warren Buffett dies (1 Dec) \u00b7 Denmark\u2013France nuclear pact (3 Dec)"
)

# Map pins: cards keep their numbers 1-10; headlines are 11 (H1), 12 (H2), 13 (H3).
MAP_PINS = [
    (1, 372, 810), (2, 330, 845), (3, 278, 782), (4, 315, 780),
    (5, 262, 818), (6, 238, 845), (7, 248, 778), (8, 105, 830),
    (9, 445, 875), (10, 100, 795), (11, 352, 830), (12, 115, 810),
    (13, 410, 815),
]


# ---------------------------------------------------------------------------
# Layout sections.
# ---------------------------------------------------------------------------

def draw_numbers(draw):
    x, y, x2, y2 = 20, 100, 1004, 154
    draw.rectangle([x, y, x2, y2], fill=WHITE, outline=BORDER, width=2)
    draw.text((28, 103), "SATURDAY IN NUMBERS", font=sans_bold(13), fill=RED)
    cell_w, gap = 154, 8
    for i, (value, label) in enumerate(NUMBERS):
        cx = 28 + i * (cell_w + gap)
        if i:
            draw.line([(cx - 4, 122), (cx - 4, 150)], fill=LIGHT_GREY, width=1)
        vfnt, vlines = fit_text(value, "DejaVuSans-Bold.ttf", 17, 14, cell_w, 1)
        draw_lines(draw, vlines, vfnt, cx, 119, 20, INK)
        lfnt, llines = fit_text(label, "DejaVuSans.ttf", 10, 8, cell_w, 1)
        draw_lines(draw, llines, lfnt, cx, 140, 11, GREY)


def draw_headline(draw, x0, y0, story):
    pw, ph = 320, 250
    draw_panel(draw, x0, y0, x0 + pw, y0 + ph, RED)
    ILLUSTRATIONS[story["illo"]](draw, x0 + 10, y0 + 8, pw - 20, 80)
    draw.rectangle([x0 + 10, y0 + 8, x0 + pw - 10, y0 + 88],
                   outline=BORDER, width=1)

    # Tag row: red tag left, green CONFIRMED badge right.
    ty = y0 + 93
    draw.text((x0 + 10, ty), story["tag"], font=sans_bold(12), fill=RED)
    badge = "\u2713 CONFIRMED"
    bfnt = sans_bold(10)
    bw = int(bfnt.getlength(badge)) + 14
    bx2 = x0 + pw - 10
    bx = bx2 - bw
    draw.rounded_rectangle([bx, ty - 1, bx2, ty + 16], radius=8, fill=GREEN)
    draw.text((bx + 7, ty + 1), badge, font=bfnt, fill=WHITE)

    inner = pw - 20
    hfnt, hlines = fit_text(story["headline"], "DejaVuSerif-Bold.ttf",
                            24, 19, inner, 2)
    hy = y0 + 112
    line_h = int(round(hfnt.size * 1.12))
    hy_end = draw_lines(draw, hlines, hfnt, x0 + 10, hy, line_h, INK)

    sfnt, slines = fit_text(story["standfirst"], "DejaVuSans.ttf",
                            12, 11, inner, 2)
    sline_h = int(round(sfnt.size * 1.25))
    sy_end = draw_lines(draw, slines, sfnt, x0 + 10, hy_end + 3, sline_h, INK)

    wfnt, wlines = fit_text("WHY IT MATTERS: " + story["why"],
                            "DejaVuSans-Bold.ttf", 11, 10, inner, 2)
    wline_h = int(round(wfnt.size * 1.27))
    wy_end = draw_lines(draw, wlines, wfnt, x0 + 10, sy_end + 3, wline_h, RED)

    srcfnt, srclines = fit_text(story["source"], "DejaVuSans.ttf",
                                9, 8, inner, 1)
    send = draw_lines(draw, srclines, srcfnt, x0 + 10, wy_end + 3,
                      int(round(srcfnt.size * 1.2)), GREY)
    if send > y0 + ph - 4:
        raise ValueError("headline text overflows its panel: %r"
                         % story["headline"])


def draw_headlines(draw):
    for i, story in enumerate(HEADLINES):
        draw_headline(draw, 20 + i * (320 + 12), 160, story)


def draw_card(draw, x0, y0, story):
    pw, ph = 190, 150
    draw_panel(draw, x0, y0, x0 + pw, y0 + ph, RED)
    tag = "%d \u00b7 %s" % (story["num"], story["tag"])
    tfnt, tlines = fit_text(tag, "DejaVuSans-Bold.ttf", 11, 9, pw - 16, 1)
    draw_lines(draw, tlines, tfnt, x0 + 8, y0 + 7, 13, RED)
    ILLUSTRATIONS[story["illo"]](draw, x0 + 8, y0 + 23, pw - 16, 55)
    draw.rectangle([x0 + 8, y0 + 23, x0 + pw - 8, y0 + 78],
                   outline=BORDER, width=1)

    inner = pw - 16
    hfnt, hlines = fit_text(story["headline"], "DejaVuSerif-Bold.ttf",
                            14, 11, inner, 2)
    hy = y0 + 82
    line_h = int(round(hfnt.size * 1.12))
    hy_end = draw_lines(draw, hlines, hfnt, x0 + 8, hy, line_h, INK)

    sfnt, slines = fit_text(story["standfirst"], "DejaVuSans.ttf",
                            10, 9, inner, 1)
    sy_end = draw_lines(draw, slines, sfnt, x0 + 8, hy_end + 3,
                        int(round(sfnt.size * 1.2)), INK)

    srcfnt, srclines = fit_text(story["source"], "DejaVuSans.ttf",
                                9, 8, inner, 1)
    send = draw_lines(draw, srclines, srcfnt, x0 + 8, sy_end + 4,
                      int(round(srcfnt.size * 1.2)), GREY)
    if send > y0 + ph - 4:
        raise ValueError("card text overflows its panel: %r" % story["headline"])


def draw_cards(draw):
    for row in range(2):
        for col in range(5):
            story = CARDS[row * 5 + col]
            draw_card(draw, 20 + col * (190 + 8), 418 + row * (150 + 8), story)


def draw_map(draw):
    x, y, x2, y2 = 20, 734, 500, 960
    draw_panel(draw, x, y, x2, y2, SEA_BLUE)
    draw.text((32, 742), "WORLD MAP \u2014 PINS 1\u201313",
              font=sans_bold(13), fill=RED)
    cap = "1\u201310 cards \u00b7 11\u201313 headlines"
    draw.text((x2 - 12, 744), cap, font=sans(9), fill=GREY, anchor="ra")
    # Ocean.
    draw.rectangle([30, 764, 490, 952], fill=MAP_OCEAN, outline=BORDER, width=1)
    # Rough continent blobs.
    draw.ellipse([55, 775, 165, 835], fill=MAP_LAND)    # North America
    draw.ellipse([170, 768, 195, 785], fill=MAP_LAND)   # Greenland
    draw.ellipse([120, 845, 175, 925], fill=MAP_LAND)   # South America
    draw.ellipse([245, 772, 300, 800], fill=MAP_LAND)   # Europe
    draw.ellipse([240, 805, 300, 875], fill=MAP_LAND)   # Africa
    draw.ellipse([305, 770, 430, 835], fill=MAP_LAND)   # Asia
    draw.ellipse([415, 840, 445, 860], fill=MAP_LAND)   # SE Asia islands
    draw.ellipse([420, 885, 470, 915], fill=MAP_LAND)   # Australia
    # Numbered pins.
    pfnt = sans_bold(9)
    for num, px, py in MAP_PINS:
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=WHITE, width=1)
        draw.text((px, py), str(num), font=pfnt, fill=WHITE, anchor="mm")


def draw_briefs(draw):
    x, y, x2, y2 = 512, 734, 1004, 960
    draw_panel(draw, x, y, x2, y2, RED)
    draw.text((524, 742), "ALSO ON SATURDAY 5 DECEMBER",
              font=sans_bold(13), fill=RED)
    col_w, gap = 148, 12
    splits = [BRIEFS[0:6], BRIEFS[6:11], BRIEFS[11:16]]
    for ci, group in enumerate(splits):
        cx = 524 + ci * (col_w + gap)
        by = 766
        for bi, text in enumerate(group):
            num = sum(len(g) for g in splits[:ci]) + bi + 1
            draw.text((cx, by), str(num), font=sans_bold(10), fill=RED)
            bfnt, blines = fit_text(text, "DejaVuSans.ttf", 10, 8,
                                    col_w - 15, 2)
            bline_h = int(round(bfnt.size * 1.3))
            by = draw_lines(draw, blines, bfnt, cx + 15, by,
                            bline_h, INK)
            by += 10
        if by > y2 - 4:
            raise ValueError("briefs overflow their panel in column %d" % ci)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead.
    draw.rectangle([0, 0, W - 1, 92], fill=NAVY)
    title_font = serif_bold(52)
    draw.text(
        (W // 2, 10),
        "THE WORLD IN ONE IMAGE",
        font=title_font,
        fill=WHITE,
        anchor="ma",
    )
    date_font = sans_bold(21)
    draw.text(
        (W // 2, 62),
        "S A T U R D A Y   5   D E C E M B E R   2 0 2 6",
        font=date_font,
        fill=GOLD,
        anchor="ma",
    )
    draw.rectangle([0, 92, W - 1, 96], fill=GOLD)

    draw_numbers(draw)
    draw_headlines(draw)
    draw_cards(draw)
    draw_map(draw)
    draw_briefs(draw)

    # Exclusion bar.
    draw.rectangle([20, 968, 1004, 996], fill=RED)
    efnt, elines = fit_text(EXCLUSION, "DejaVuSans-Bold.ttf", 14, 11, 964, 1)
    draw.text((W // 2, 975), elines[0], font=efnt, fill=WHITE, anchor="ma")

    # Footer.
    footer_font = sans(15)
    draw.text(
        (W // 2, 1003),
        "29 STORIES  \u2022  ONE DAY  \u2022  5 DECEMBER 2026",
        font=footer_font,
        fill=GREY,
        anchor="ma",
    )

    # Pillow's PNG encoder writes no timestamp or metadata chunks, so
    # identical pixels always encode to identical bytes — that is what
    # makes repeated runs byte-identical.
    img.save(OUT_PATH, format="PNG")

    with open(OUT_PATH, "rb") as f:
        data = f.read()
    digest = hashlib.sha256(data).hexdigest()
    print("entry.png: %d bytes" % len(data))
    print("sha256: %s" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
