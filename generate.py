"""Render THE WORLD TODAY, the front page for Friday 27 November 2026.

Draws a 1024x1024 newspaper front page with Pillow and DejaVu fonts:
masthead, UTC timeline, numbers bar, region bar, 3 leads with scenes,
10 illustrated stories, a world map with numbered pins, 23 briefs and a
DATE CHECK footer. 36 stories in all, every one first reported on
27 November 2026.

Run:  python3 generate.py            (writes entry.png next to itself)
The program is deterministic: same input, same bytes.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_MONO_B = lambda s: font("DejaVuSansMono-Bold.ttf", s)
F_MONO = lambda s: font("DejaVuSansMono.ttf", s)


# ---------------------------------------------------------------- palette
def C(hexcode):
    n = int(hexcode, 16)
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


PAPER = C("f6f1e5")
PAPER_DARK = C("ece4d0")
INK = C("191919")
NAVY = C("101840")
NAVY_SOFT = C("1c2a5e")
RED = C("a81e1e")
GOLD = C("b8860b")
GOLD_LT = C("e8b820")
GREY = C("6b675c")
LINE = C("b9b2a0")
SEA = C("b7d3e6")
LAND = C("e6dcc2")
LAND_LINE = C("9a8f74")
WHITE = C("ffffff")
BLACK = C("000000")

REGION_COLORS = {
    "Europe": C("1f4e9c"),
    "Middle East": C("0e7c7b"),
    "North America": C("a81e1e"),
    "Asia-Pacific": C("c85a17"),
    "Africa": C("2e7d32"),
    "Latin America": C("6a3fa0"),
    "Culture & Tech": C("8e2a6e"),
}

# ---------------------------------------------------------------- data
# Every story: number, region, headline, deck (2 lines max), source, scene.
LEADS = [
    dict(n=1, region="Europe",
         title="EU SUMMIT FAILS ON \u20ac45BN UKRAINE LOAN",
         deck="Leaders leave Brussels split over the 2028-34 budget and a "
              "fresh Kyiv loan.",
         why="Why it matters: Kyiv's funding hangs on a split bloc.",
         src="AP", scene="eu"),
    dict(n=2, region="Middle East",
         title="US STOPS 2ND SHIP BREACHING BLOCKADE",
         deck="A Palau-flagged ship is stopped in the Gulf of Oman as the "
              "Iran blockade is enforced.",
         why="Why it matters: the blockade is enforced ship by ship.",
         src="US MILITARY", scene="ship"),
    dict(n=3, region="Culture & Tech",
         title="GTA VI: $3.8BN IN A DAY, BIGGEST LAUNCH EVER",
         deck="Rockstar's sequel shatters entertainment records on day one, "
              "dwarfing film openings.",
         why="Why it matters: no launch has ever opened this big.",
         src="TAKE-TWO / REPORTS", scene="gta"),
]

ILLUSTRATED = [
    dict(n=4, region="Middle East",
         title="DRONE STRIKE IN KUWAIT KILLS TWO ITALIANS",
         deck="Technicians die at an air-defence site; Rome and Kuwait City "
              "blame Iran, which denies it.",
         src="REUTERS", scene="kuwait"),
    dict(n=5, region="Europe",
         title="ZELENSKYY: PUTIN \u201cCAN'T BE A FRIEND\u201d",
         deck="President tells the BBC US delays on Patriot missiles are "
              "costing lives; Kyiv offers a Black Sea ceasefire.",
         src="BBC", scene="zelenskyy"),
    dict(n=6, region="Culture & Tech",
         title="FCC CLEARS SPACEX'S 1M ORBITAL DATA CENTRES",
         deck="Starmind would put up to a million AI data centres in orbit "
              "by 2040.",
         src="FCC", scene="starmind"),
    dict(n=7, region="North America",
         title="TRUMP PROPOSES TARIFFS ON 14 PARTNERS",
         deck="China, Japan and the EU among targets as Washington cites "
              "unfair trade practices.",
         src="WHITE HOUSE", scene="tariffs"),
    dict(n=8, region="North America",
         title="THANKSGIVING STORMS CUT POWER TO THOUSANDS",
         deck="Homes on both US coasts still dark on Friday after a "
              "holiday-week battering.",
         src="AP", scene="storm"),
    dict(n=9, region="Africa",
         title="CONGO EBOLA OUTBREAK PASSES 12,000 CASES",
         deck="5,900 dead in the second-largest outbreak on record, centred "
              "on Ituri.",
         src="WHO", scene="ebola"),
    dict(n=10, region="Africa",
         title="KENYA CULT LEADER GUILTY OVER 123 DEATHS",
         deck="Paul Mackenzie convicted of manslaughter in the Malindi "
              "starvation cult case.",
         src="AP", scene="mackenzie"),
    dict(n=11, region="Europe",
         title="SPAIN VOTES SUNDAY AS RIGHT LEADS POLLS",
         deck="Snap election: conservatives ahead as Sanchez trails in the "
              "final surveys.",
         src="POLLS", scene="spain"),
    dict(n=12, region="Asia-Pacific",
         title="NVIDIA HALTS AI SERVER SHIPMENTS TO SE ASIA",
         deck="Dell and Super Micro told to pause after a new US export rule.",
         src="REPORTS", scene="nvidia"),
    dict(n=13, region="Asia-Pacific",
         title="NZ COALITION LOSES ITS MAJORITY",
         deck="Final results leave Luxon one seat short; a deal with the "
              "Opportunity Party is now needed.",
         src="ELECTORAL COMMISSION", scene="nz"),
]

# One line each, kept short enough to fit a 325 px column at 10 pt.
BRIEFS = [
    (14, "ECB picks Hernandez de Cos to succeed Lagarde (ECB)"),
    (15, "Canada court upholds Quebec symbols ban (Supreme Court)"),
    (16, "S&P cuts France outlook to negative (S&P)"),
    (17, "Shanghai shares jump 3.74%; world stocks rise (markets)"),
    (18, "Oil posts first weekly gain in November (markets)"),
    (19, "Kim tours nuclear plants, urges tactical nukes (KCNA)"),
    (20, "Trump calls GDP data \u2018fake\u2019, seeks probe (White House)"),
    (21, "House blocks impeachment bid against Hegseth (US House)"),
    (22, "Depardieu to stand trial on 2018 rape charge (Paris court)"),
    (23, "King Charles begins Caribbean tour (Palace)"),
    (24, "Taiwan votes Saturday in local polls (Taipei)"),
    (25, "Myanmar refuses some ICJ measures (Naypyidaw)"),
    (26, "Lula picks Trabuco Cappi as finance minister (Planalto)"),
    (27, "Fourteen dead on migrant boat off Canaries (Spain)"),
    (28, "Russian flotilla for Libya turns back (sources)"),
    (29, "UN names 16 hunger hotspots as aid runs short (UN)"),
    (30, "US Army fields first hypersonic battery (US Army)"),
    (31, "Putin commissions sub Perm, first for Zircon (Kremlin)"),
    (32, "Hackers breach US Air Force Cloud One (Reuters)"),
    (33, "Israeli strikes kill four in Gaza (Gaza)"),
    (34, "Mexico slams DEA tip line as interference (Mexico City)"),
    (35, "Erdogan ratifies Mecca defence pact (Ankara)"),
    (36, "Russian sabotage incidents rise across Europe (EU)"),
]

TIMELINE = [
    ("02:00", "EU summit ends, no deal"),
    ("07:00", "Shanghai closes +3.74%"),
    ("11:00", "US stops blockade-runner"),
    ("14:00", "Zelenskyy BBC interview"),
    ("17:00", "GTA VI $3.8bn reported"),
    ("21:00", "House blocks Hegseth vote"),
]

NUMBERS = [
    ("$3.8bn", "GTA VI day-one sales"),
    ("\u20ac45bn", "Ukraine loan undecided"),
    ("12,000", "Ebola cases in Congo"),
    ("123", "deaths in cult verdict"),
    ("+3.74%", "Shanghai stocks"),
    ("14", "tariff target partners"),
]

REGIONS = [
    ("Europe", 9), ("North America", 8), ("Asia-Pacific", 6),
    ("Middle East", 4), ("Africa", 4), ("Latin America", 3),
    ("Culture & Tech", 2),
]

DATE_CHECK = (
    "DATE CHECK \u2014 LEFT OUT: Norse Atlantic halts flights (Thu 26 Nov) \u00b7 "
    "Trump invites Putin to G20 (Thu 26 Nov) \u00b7 ICJ Myanmar ruling (19 Nov).  "
    "CARRIED: Kuwait strike (Thu 26 Nov) \u2014 first reported Fri 27 Nov.  "
    "NOT YET: Spain votes Sun 29 Nov \u00b7 Taiwan votes Sat 28 Nov."
)

# Map pins for stories 1-13: (number, lon, lat).
PINS = [
    (1, 4.3, 50.8), (2, 58.0, 24.5), (3, -80.2, 25.8), (4, 47.9, 29.4),
    (5, 30.5, 50.4), (6, -97.2, 25.9), (7, -77.0, 38.9), (8, -122.0, 37.0),
    (9, 30.0, 2.0), (10, 40.1, -3.2), (11, -3.7, 40.4), (12, 103.8, 1.35),
    (13, 174.8, -41.3),
]


# ---------------------------------------------------------------- helpers
def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, leading=None):
    """Draw lines of text; returns the y just below the block."""
    lh = leading if leading is not None else int(fnt.size * 1.25)
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def fit_text(d, x, y, text, fnt, max_w, fill):
    """Draw text, shrinking the font until it fits max_w (min 8 pt)."""
    size = fnt.size
    while size > 8 and fnt.getlength(text) > max_w:
        size -= 1
        fnt = font("DejaVuSans.ttf", size)
    d.text((x, y), text, font=fnt, fill=fill)
    return size


def hline(d, x0, x1, y, fill=INK, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def vline(d, x, y0, y1, fill=INK, width=1):
    d.line([(x, y0), (x, y1)], fill=fill, width=width)


def star(d, cx, cy, r, fill):
    """Five-point star centred on (cx, cy)."""
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def tag(d, x, y, text, fill):
    """Small filled source tag; returns its right edge."""
    fnt = F_SANS_B(9)
    tw = fnt.getlength(text)
    d.rectangle([x, y, x + tw + 10, y + 14], fill=fill)
    d.text((x + 5, y + 2), text, font=fnt, fill=WHITE)
    return x + tw + 10


def region_chip(d, x, y, region, num):
    """Numbered region chip; returns its right edge."""
    col = REGION_COLORS[region]
    fnt = F_SANS_B(10)
    label = "%d %s" % (num, region.upper())
    tw = fnt.getlength(label)
    d.rounded_rectangle([x, y, x + tw + 14, y + 17], radius=8, fill=col)
    d.text((x + 7, y + 3), label, font=fnt, fill=WHITE)
    return x + tw + 14


# ---------------------------------------------------------------- scenes
# Each scene draws one story's picture inside the box (x, y, w, h).
# No scene is reused for two stories.

def scene_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("1f4e9c"))
    cx, cy, r = x + w // 2, y + h // 2 + 6, min(w, h) // 2 - 14
    import math
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        star(d, cx + r * math.cos(ang), cy + r * math.sin(ang), 7, GOLD_LT)
    d.rectangle([x + w // 2 - 34, y + h - 26, x + w // 2 + 34, y + h - 8],
                fill=C("7a5c00"))
    d.text((x + w // 2 - 30, y + h - 25), "\u20ac45bn",
           font=F_SANS_B(13), fill=WHITE)


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("9fc6dd"))
    for i in range(4):
        yy = y + h - 8 - i * max(4, h // 10)
        d.line([(x, yy), (x + w, yy)], fill=C("6fa8c8"), width=2)
    # Tanker hull.
    top = y + int(h * 0.52)
    bot = y + int(h * 0.88)
    d.polygon([(x + 12, top), (x + w - 14, top),
               (x + w - 26, bot), (x + 24, bot)], fill=C("5a3b2e"))
    d.rectangle([x + w // 2 - 8, y + int(h * 0.30), x + w // 2 + 22, top],
                fill=C("8a6d5a"))
    d.rectangle([x + w // 2 + 4, y + int(h * 0.14), x + w // 2 + 10,
                 y + int(h * 0.30)], fill=C("3a3a3a"))
    # Grey patrol hull crossing in front.
    d.polygon([(x + w - 96, y + int(h * 0.72)), (x + w - 10, y + int(h * 0.72)),
               (x + w - 18, y + int(h * 0.92)), (x + w - 88, y + int(h * 0.92))],
              fill=C("4a4a4a"))
    d.text((x + 8, y + 4), "GULF OF OMAN", font=F_SANS_B(max(9, h // 8)),
           fill=NAVY)


def scene_gta(d, x, y, w, h):
    # Vice City sunset: orange to pink gradient with palms and skyline.
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(255 - 60 * t)
        g = int(140 - 40 * t)
        b = int(60 + 90 * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    sr = max(6, int(h * 0.24))
    d.ellipse([x + w // 2 - sr, y + int(h * 0.16) - sr,
               x + w // 2 + sr, y + int(h * 0.16) + sr], fill=C("ffe08a"))
    base = y + int(h * 0.78)
    d.rectangle([x, base, x + w, y + h], fill=C("2a1a2e"))
    for bx, bh in [(0.02, 0.18), (0.10, 0.26), (0.18, 0.14), (0.78, 0.22),
                   (0.88, 0.16)]:
        d.rectangle([x + int(w * bx), base - int(h * bh),
                     x + int(w * bx) + max(8, w // 16), base],
                    fill=C("2a1a2e"))
    # Palm silhouettes.
    for px in (x + int(w * 0.05), x + int(w * 0.95)):
        top = base - int(h * 0.34)
        d.line([(px, base), (px, top)], fill=C("1a0f1e"), width=3)
        for dx, dy in [(-12, -8), (12, -8), (-10, 2), (10, 2)]:
            d.line([(px, top), (px + dx, top + dy)], fill=C("1a0f1e"),
                   width=2)
    d.text((x + 8, y + 4), "$3.8bn", font=F_SANS_B(max(11, h // 6)),
           fill=WHITE)


def scene_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("d9c39a"))
    d.rectangle([x, y + int(h * 0.82), x + w, y + h], fill=C("b89a68"))
    # Radar dish on a mast.
    cx = x + w // 2
    d.line([(cx, y + int(h * 0.82)), (cx, y + int(h * 0.42))],
           fill=C("5a5a5a"), width=4)
    r = max(8, int(w * 0.13))
    d.pieslice([cx - r, y + int(h * 0.42) - r, cx + r, y + int(h * 0.42) + r],
               200, 340, fill=C("8a8a8a"))
    # Drone quad silhouette in the sky.
    dx, dy = x + int(w * 0.78), y + int(h * 0.22)
    d.ellipse([dx - 22, dy - 6, dx + 22, dy + 6], fill=C("333333"))
    for ox in (-20, 20):
        d.ellipse([dx + ox - 6, dy - 8, dx + ox + 6, dy + 4],
                  outline=C("333333"), width=2)
    d.text((x + 8, y + 4), "KUWAIT", font=F_SANS_B(max(9, h // 8)),
           fill=C("5a3b1e"))


def scene_zelenskyy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h // 2], fill=C("2a6fc2"))
    d.rectangle([x, y + h // 2, x + w, y + h], fill=C("f2c200"))
    cx = x + w // 2
    mr = max(5, int(h * 0.11))
    d.rectangle([cx - 2, y + int(h * 0.30), cx + 2, y + int(h * 0.78)],
                fill=C("333333"))
    d.ellipse([cx - mr, y + int(h * 0.08), cx + mr, y + int(h * 0.08) + 2 * mr],
              fill=C("333333"), outline=C("666666"), width=2)
    d.text((x + 8, y + h - int(h * 0.20)), "\u201cCAN'T BE A FRIEND\u201d",
           font=F_SANS_B(max(9, h // 8)), fill=NAVY)


def scene_starmind(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("0b1026"))
    import random
    rnd = random.Random(27)
    for _ in range(26):
        sx, sy = x + rnd.randint(2, w - 2), y + rnd.randint(2, max(3, h - 12))
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # Constellation of satellite nodes.
    fracs = [(0.10, 0.28), (0.27, 0.18), (0.48, 0.32), (0.67, 0.20),
             (0.86, 0.34), (0.34, 0.56), (0.58, 0.62), (0.78, 0.52)]
    pts = [(x + int(fx * w), y + int(fy * h)) for fx, fy in fracs]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=C("7fa8d8"), width=1)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=GOLD_LT,
                  outline=WHITE)
    d.pieslice([x - 30, y + int(h * 0.72), x + w + 30, y + h], 180, 360,
               fill=C("2a6fc2"))
    d.text((x + 8, y + h - max(12, int(h * 0.20))),
           "1,000,000 IN ORBIT BY 2040", font=F_SANS_B(max(8, h // 9)),
           fill=WHITE)


def scene_tariffs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("e8e0cc"))
    d.rectangle([x, y + int(h * 0.86), x + w, y + h], fill=C("7fa8c8"))
    cols = [C("a81e1e"), C("1f4e9c"), C("c85a17"), C("2e7d32")]
    cw, chh = int(w * 0.21), max(6, int(h * 0.18))
    for row in range(3):
        for col in range(4):
            cx = x + 8 + col * (cw + 4)
            cy = y + int(h * 0.86) - (row + 1) * (chh + 2)
            d.rectangle([cx, cy, cx + cw, cy + chh],
                        fill=cols[(row + col) % 4])
            d.line([(cx, cy), (cx + cw, cy)], fill=WHITE, width=1)
    d.text((x + w - 44, y + 2), "14%", font=F_SANS_B(max(12, h // 5)),
           fill=RED)


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("3a3f4a"))
    d.ellipse([x + int(w * 0.06), y + int(h * 0.06),
               x + int(w * 0.44), y + int(h * 0.38)], fill=C("22252c"))
    d.ellipse([x + int(w * 0.32), y + int(h * 0.16),
               x + int(w * 0.68), y + int(h * 0.44)], fill=C("2e323c"))
    for rx in range(x + 10, x + w - 6, 14):
        d.line([(rx, y + int(h * 0.52)), (rx - 6, y + int(h * 0.72))],
               fill=C("9fc6dd"), width=2)
    # Leaning power pole.
    d.line([(x + int(w * 0.82), y + h - 4), (x + int(w * 0.75), y + int(h * 0.34))],
           fill=C("1a1a1a"), width=4)
    d.line([(x + int(w * 0.68), y + int(h * 0.44)),
            (x + int(w * 0.82), y + int(h * 0.38))], fill=C("1a1a1a"),
           width=3)
    d.text((x + 8, y + h - max(12, int(h * 0.22))), "NO POWER",
           font=F_SANS_B(max(9, h // 8)), fill=WHITE)


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("f2e8d8"))
    fracs = [0.14, 0.24, 0.34, 0.50, 0.68]
    bw = max(8, int(w * 0.11))
    for i, f in enumerate(fracs):
        bh = int(h * f)
        bx = x + 12 + i * (bw + 8)
        d.rectangle([bx, y + int(h * 0.86) - bh, bx + bw, y + int(h * 0.86)],
                    fill=C("a81e1e"))
    d.line([(x + 10, y + int(h * 0.86)), (x + w - 8, y + int(h * 0.86))],
           fill=INK, width=1)
    d.text((x + 8, y + 4), "12,000 CASES", font=F_SANS_B(max(9, h // 7)),
           fill=RED)


def scene_mackenzie(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("e8e0cc"))
    d.polygon([(x + 10, y + int(h * 0.24)), (x + w // 2, y + int(h * 0.04)),
               (x + w - 10, y + int(h * 0.24))], fill=C("8a7f66"))
    for cx in (x + int(w * 0.13), x + w // 2 - 6, x + int(w * 0.80)):
        d.rectangle([cx, y + int(h * 0.26), cx + 12, y + int(h * 0.78)],
                    fill=C("f6f1e5"), outline=C("8a7f66"))
    d.rectangle([x + 8, y + int(h * 0.78), x + w - 8, y + int(h * 0.88)],
                fill=C("8a7f66"))
    # Gavel.
    d.line([(x + int(w * 0.72), y + int(h * 0.66)),
            (x + int(w * 0.90), y + int(h * 0.46))], fill=C("5a3b2e"), width=4)
    d.rectangle([x + int(w * 0.70), y + int(h * 0.60),
                 x + int(w * 0.79), y + int(h * 0.70)], fill=C("5a3b2e"))
    d.text((x + 8, y + h - max(11, int(h * 0.18))), "GUILTY \u2014 123 DEATHS",
           font=F_SANS_B(max(8, h // 9)), fill=INK)


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("aa151b"))
    d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3], fill=C("f1bf00"))
    bw = max(20, int(w * 0.26))
    d.rectangle([x + w // 2 - bw // 2, y + int(h * 0.58),
                 x + w // 2 + bw // 2, y + int(h * 0.92)],
                fill=C("e8e0cc"), outline=INK)
    d.rectangle([x + w // 2 - bw // 4, y + int(h * 0.44),
                 x + w // 2 + bw // 4, y + int(h * 0.58)],
                fill=WHITE, outline=INK)
    d.text((x + 8, y + 4), "VOTES SUNDAY", font=F_SANS_B(max(9, h // 8)),
           fill=WHITE)


def scene_nvidia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("0e2a12"))
    cx, cy = x + w // 2, y + int(h * 0.42)
    s = max(8, int(min(w, h) * 0.26))
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=C("1f7a33"),
                outline=GOLD_LT, width=2)
    pin = max(3, int(h * 0.07))
    for i in range(5):
        xx = cx - s + 4 + i * max(4, (2 * s - 8) // 4)
        d.line([(xx, cy - s - pin), (xx, cy - s)], fill=GOLD_LT, width=2)
        d.line([(xx, cy + s), (xx, cy + s + pin)], fill=GOLD_LT, width=2)
    fnt = F_SANS_B(max(9, s))
    tw = fnt.getlength("AI")
    d.text((cx - tw / 2, cy - s // 2), "AI", font=fnt, fill=WHITE)
    d.text((x + 8, y + h - max(12, int(h * 0.20))), "PAUSED",
           font=F_SANS_B(max(9, h // 7)), fill=RED)


def scene_nz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=C("b7d3e6"))
    # Beehive tower: four stacked tiers, wider toward the base.
    bx = x + w // 2
    base = y + int(h * 0.82)
    tier_h = max(4, int(h * 0.13))
    for i, wf in enumerate((0.17, 0.20, 0.23, 0.26)):
        wd = int(w * wf)
        yy = base - i * tier_h
        d.rectangle([bx - wd // 2, yy - tier_h + 2, bx + wd // 2, yy + 2],
                    fill=C("f6f1e5"), outline=C("8a7f66"))
    d.rectangle([x + 8, base, x + w - 8, y + int(h * 0.92)],
                fill=C("2e7d32"))
    star(d, x + 16, y + int(h * 0.16), 6, RED)
    star(d, x + w - 16, y + int(h * 0.30), 5, RED)
    d.text((x + 8, y + 4), "WELLINGTON", font=F_SANS_B(max(8, h // 9)),
           fill=NAVY)


SCENES = {
    "eu": scene_eu, "ship": scene_ship, "gta": scene_gta,
    "kuwait": scene_kuwait, "zelenskyy": scene_zelenskyy,
    "starmind": scene_starmind, "tariffs": scene_tariffs,
    "storm": scene_storm, "ebola": scene_ebola,
    "mackenzie": scene_mackenzie, "spain": scene_spain,
    "nvidia": scene_nvidia, "nz": scene_nz,
}


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 80), (-85, 79),
     (-75, 73), (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-81, 25), (-90, 21), (-97, 16), (-92, 14), (-83, 9), (-80, 8),
     (-85, 12), (-90, 14), (-97, 16), (-105, 20), (-112, 24), (-120, 32),
     (-124, 40), (-125, 49), (-135, 58), (-150, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-32, 68), (-25, 74), (-35, 78), (-55, 80),
     (-65, 76)],
    [(-80, 10), (-75, 5), (-68, 2), (-60, 0), (-52, -4), (-44, -8),
     (-35, -10), (-38, -18), (-42, -26), (-48, -30), (-56, -36),
     (-64, -42), (-68, -50), (-70, -54), (-74, -44), (-73, -34),
     (-72, -22), (-78, -12), (-80, -4)],
    [(-18, 15), (-16, 22), (-10, 30), (-5, 35), (2, 37), (10, 37),
     (18, 33), (25, 32), (32, 31), (35, 28), (38, 20), (43, 12),
     (51, 11), (48, 4), (42, -2), (40, -10), (36, -18), (32, -26),
     (28, -33), (20, -35), (16, -28), (13, -18), (12, -8), (9, 4),
     (4, 6), (-4, 5), (-10, 6), (-16, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (6, 53),
     (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 60),
     (30, 62), (34, 66), (40, 68), (44, 68), (48, 66), (44, 60),
     (40, 56), (38, 52), (36, 48), (32, 46), (28, 44), (24, 40),
     (22, 38), (18, 40), (14, 42), (10, 44), (6, 43), (0, 40),
     (-4, 37)],
    [(30, 62), (40, 68), (55, 69), (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (150, 59), (142, 50), (138, 44), (130, 42), (127, 38), (122, 32),
     (118, 26), (110, 20), (106, 10), (100, 8), (97, 12), (92, 18),
     (88, 22), (82, 16), (78, 8), (74, 12), (70, 20), (64, 25),
     (58, 26), (54, 28), (50, 30), (46, 30), (42, 28), (38, 32),
     (35, 36), (30, 36)],
    [(113, -22), (114, -30), (118, -34), (126, -32), (132, -32),
     (138, -35), (144, -38), (150, -37), (153, -28), (150, -22),
     (146, -19), (142, -11), (136, -12), (130, -13), (124, -14),
     (118, -20)],
    [(128, 31), (130, 33), (132, 34), (136, 35), (139, 37), (141, 40),
     (142, 44), (140, 42), (136, 38), (132, 35), (130, 32)],
]


def draw_map(d, x, y, w, h):
    """Stylised world map with numbered pins for stories 1-13."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    # Graticule.
    for gx in range(x, x + w + 1, w // 12):
        d.line([(gx, y), (gx, y + h)], fill=C("9dbfd6"), width=1)
    for gy in range(y, y + h + 1, h // 4):
        d.line([(x, gy), (x + w, gy)], fill=C("9dbfd6"), width=1)

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (90.0 - lat) / 180.0 * h
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # Equator.
    ey = y + h // 2
    d.line([(x, ey), (x + w, ey)], fill=C("8fb0c8"), width=1)
    # Pins.
    fnt = F_SANS_B(9)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        tw = fnt.getlength(str(num))
        d.text((px - tw / 2, py - 6), str(num), font=fnt, fill=WHITE)


# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 80], fill=NAVY)
    d.text((16, 6), "THE WORLD TODAY", font=F_SERIF_B(44), fill=WHITE)
    d.text((W - 16 - F_SANS_B(13).getlength("FRIDAY EDITION"),
            16), "FRIDAY EDITION", font=F_SANS_B(13), fill=GOLD_LT)
    sub = ("FRIDAY 27 NOVEMBER 2026  \u00b7  36 STORIES  \u00b7  7 REGIONS  "
           "\u00b7  12 FIELDS  \u00b7  ALL FIRST REPORTED TODAY")
    d.text((16, 56), sub, font=F_SANS_B(13), fill=C("c8d2ea"))
    hline(d, 0, W, 80, fill=GOLD, width=3)


def draw_timeline(d):
    y = 88
    d.text((16, y), "THE DAY IN UTC", font=F_SANS_B(12), fill=NAVY)
    d.text((W - 16 - F_SANS(11).getlength("times UTC, as reported"),
            y + 1), "times UTC, as reported", font=F_SANS(11), fill=GREY)
    y0 = y + 34
    hline(d, 30, W - 30, y0, fill=LINE, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 90 + i * (W - 180) // (n - 1)
        d.ellipse([cx - 5, y0 - 5, cx + 5, y0 + 5], fill=RED,
                  outline=WHITE, width=1)
        fnt = F_MONO_B(11)
        tw = fnt.getlength(t)
        d.text((cx - tw / 2, y0 - 16), t, font=fnt, fill=NAVY)
        fnt2 = F_SANS(10)
        lines = wrap(label, fnt2, 150)
        lx = max(16, min(cx - 75, W - 16 - 150))
        text_block(d, lx, y0 + 8, lines[:1], fnt2, INK, leading=12)
    return y0 + 22


def draw_numbers(d, y):
    d.text((16, y), "THE DAY IN NUMBERS", font=F_SANS_B(12), fill=NAVY)
    y += 18
    cell_w = (W - 32) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 16 + i * cell_w
        d.rectangle([x + 2, y, x + cell_w - 2, y + 40], fill=PAPER_DARK)
        d.text((x + 8, y + 3), num, font=F_SANS_B(17),
               fill=RED if i % 2 == 0 else NAVY)
        fit_text(d, x + 8, y + 24, label, F_SANS(10), cell_w - 16, INK)
    return y + 40


def draw_regions(d, y):
    x = 16
    for name, count in REGIONS:
        x = region_chip(d, x, y, name, count) + 8
    return y + 17


def draw_leads(d, y):
    col_w, gap = 320, 16
    bottom = y
    for i, s in enumerate(LEADS):
        x = 16 + i * (col_w + gap)
        col = REGION_COLORS[s["region"]]
        d.rectangle([x, y, x + col_w, y + 3], fill=col)
        SCENES[s["scene"]](d, x, y + 8, col_w, 96)
        yy = y + 110
        # Number + region tag row.
        tag(d, x, yy, "LEAD %d" % s["n"], col)
        d.text((x + 52, yy + 2), s["region"].upper(), font=F_SANS_B(9),
               fill=GREY)
        yy += 18
        lines = wrap(s["title"], F_SERIF_B(19), col_w)
        yy = text_block(d, x, yy, lines[:3], F_SERIF_B(19), INK, leading=22)
        yy += 4
        lines = wrap(s["deck"], F_SANS(12), col_w)
        yy = text_block(d, x, yy, lines[:3], F_SANS(12), INK, leading=15)
        yy += 3
        lines = wrap(s["why"], F_SERIF(11), col_w)
        yy = text_block(d, x, yy, lines[:2], F_SERIF(11), NAVY, leading=14)
        d.text((x, yy + 2), "SOURCE: " + s["src"], font=F_SANS_B(9),
               fill=GREY)
        bottom = max(bottom, yy + 14)
    return bottom


def draw_grid(d, y):
    d.text((16, y), "THE DAY IN TEN MORE PICTURES",
           font=F_SANS_B(12), fill=NAVY)
    y += 18
    cell_w, cell_h, gap = 194, 84, 4
    for i, s in enumerate(ILLUSTRATED):
        row, col = divmod(i, 5)
        x = 16 + col * (cell_w + gap)
        yy = y + row * (cell_h + gap)
        colr = REGION_COLORS[s["region"]]
        d.rectangle([x, yy, x + cell_w, yy + 2], fill=colr)
        SCENES[s["scene"]](d, x, yy + 4, cell_w, 40)
        ty = yy + 48
        d.text((x, ty), "%d. " % s["n"], font=F_SANS_B(11), fill=RED)
        lines = wrap(s["title"], F_SANS_B(11), cell_w - 22)
        text_block(d, x + 20, ty, lines[:2], F_SANS_B(11), INK, leading=13)
        d.text((x, yy + cell_h - 11), s["src"], font=F_SANS(9), fill=GREY)
    return y + 2 * cell_h + gap


def draw_map_section(d, y):
    d.text((16, y), "STORY LOCATOR \u2014 THE WORLD AT A GLANCE",
           font=F_SANS_B(12), fill=NAVY)
    y += 18
    map_w, map_h = 640, 110
    draw_map(d, 16, y, map_w, map_h)
    # Right column: how to read + how sure (kept inside the map height).
    x = 16 + map_w + 16
    w = W - 16 - x
    d.text((x, y), "HOW TO READ", font=F_SANS_B(11), fill=NAVY)
    tips = ["1  Read the three leads, then the ten pictures.",
            "2  Pins on the map match the story numbers.",
            "3  Briefs 14\u201336 complete the day."]
    yy = text_block(d, x, y + 16, tips, F_SANS(10), INK, leading=13)
    yy += 4
    d.text((x, yy), "HOW SURE", font=F_SANS_B(11), fill=NAVY)
    yy += 16
    legend = [(("CONFIRMED", "2+ outlets"), ("OFFICIAL", "official record")),
              (("REPORTED", "one outlet"), ("CLAIM", "one side's claim"))]
    for left, right in legend:
        for xx, off, (name, meaning) in ((x, 70, left), (x + 160, 64, right)):
            d.text((xx, yy), name, font=F_SANS_B(10), fill=RED)
            d.text((xx + off, yy), meaning, font=F_SANS(10), fill=INK)
        yy += 13
    return y + map_h


def draw_briefs(d, y):
    d.text((16, y), "ALSO ON FRIDAY \u2014 BRIEFS 14\u201336",
           font=F_SANS_B(12), fill=NAVY)
    y += 20
    col_w = (W - 32) // 3
    for i, (num, text) in enumerate(BRIEFS):
        col, row = divmod(i, 8)
        x = 16 + col * col_w
        yy = y + row * 13
        d.text((x, yy), "%d." % num, font=F_SANS_B(10), fill=RED)
        fit_text(d, x + 24, yy, text, F_SANS(10), col_w - 28, INK)
    return y + 8 * 13


def draw_footer(d, y):
    hline(d, 16, W - 16, y, fill=LINE, width=1)
    lines = wrap(DATE_CHECK, F_SANS(10), W - 32)
    text_block(d, 16, y + 6, lines, F_SANS(10), INK, leading=13)
    d.text((16, H - 14), "THE WORLD TODAY \u00b7 FRIDAY 27 NOVEMBER 2026 \u00b7 "
           "SOURCES: AP, BBC, REUTERS, WHO, FCC, ECB AND OFFICIAL RECORDS",
           font=F_SANS(8), fill=GREY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_timeline(d)
    y = draw_numbers(d, y + 6)
    y = draw_regions(d, y + 6)
    y = draw_leads(d, y + 8)
    y = draw_grid(d, y + 6)
    y = draw_map_section(d, y + 6)
    y = draw_briefs(d, y + 6)
    draw_footer(d, y + 4)
    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    os.chmod(out, 0o644)
    size = os.path.getsize(out)
    print("wrote", out, size, "bytes", img.size)
    assert size <= 1048576, "entry.png over 1 MiB"
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "too large"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
