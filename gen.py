"""news-26-b51-numbers: render entry.png (1024x1024, 50 stories).
Layout V49: masthead + DATE CHECK; ALSO 3 cols FIRST; map strip full-width
with PIN INDEX right; cards 2x5; 3 hero bands stacked at BOTTOM (art left 25%,
text middle, stat bar bottom-right); timeline + footer.
Render with: python3 gen.py  (PIL, build-time only; main.py is stdlib-only).
"""
import hashlib
import math
import os
import re

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (11, 31, 58)
NAVY2 = (18, 48, 86)
RED = (178, 34, 34)
RED2 = (200, 60, 50)
GOLD = (176, 132, 8)
GOLD_BG = (247, 239, 210)
INK = (17, 17, 17)
GREY = (90, 90, 90)
LINE = (180, 180, 180)
SEA = (207, 227, 238)
LAND = (233, 220, 195)
WHITE = (255, 255, 255)
GREEN = (46, 125, 50)

ASSERTS = []


def check(cond, msg):
    ASSERTS.append((bool(cond), msg))
    if not cond:
        raise AssertionError(msg)


def f(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)


def text_w(d, s, font):
    return d.textlength(s, font=font)


def wrap(d, text, font, width, max_lines=None, label=""):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            check(d.textlength(cur, font=font) <= width,
                  "single word too wide %s: %r" % (label, cur))
    if cur:
        lines.append(cur)
    if max_lines is not None:
        check(len(lines) <= max_lines,
              "wrap overflow %s: %d lines: %r" % (label, len(lines), lines))
    return lines


def words_of(s):
    toks = re.findall(r"[a-z][a-z\-']+", s.lower())
    return set(t for t in toks if len(t) >= 4)


# ---------------------------------------------------------------- content
HEROES = [
    {
        "kicker": "NEW YORK  \u00b7  [C]",
        "head": "MACY'S 100TH PARADE POSTPONED \u2014 FIRST EVER FOR WEATHER",
        "deck": "Thanksgiving parade in New York delayed to Sat 28 Nov, 08:30 ET; "
                "high winds ground the giant balloons. Philadelphia's parade, the "
                "oldest in the US, is cancelled too.",
        "why": "WHY IT MATTERS: A century-old Thanksgiving ritual stops for weather "
               "for the first time, showing how one storm can halt a national "
               "tradition watched by millions.",
        "stat": "100TH EDITION  \u00b7  FIRST WEATHER DELAY EVER",
        "art": "macys",
    },
    {
        "kicker": "STRAIT OF HORMUZ  \u00b7  [CL]",
        "head": "IRGC CLAIMS TWO TANKERS HIT BY MINES IN STRAIT OF HORMUZ",
        "deck": "Iran says a supertanker carrying over 2 million barrels exploded "
                "and burned near Khasab; the claim is unverified, but UKMTO logged "
                "a blast near a tanker off Dubai.",
        "why": "WHY IT MATTERS: The claim puts the world's busiest oil chokepoint "
               "at the centre of the Iran war, and oil prices jumped on fears of "
               "a wider closure.",
        "stat": "2M BARRELS  \u00b7  2 TANKERS CLAIMED HIT",
        "art": "tanker",
    },
    {
        "kicker": "GLOBAL MARKETS  \u00b7  [C]",
        "head": "TRUMP TARIFFS: MARKETS REBOUND AS SALVO LOOKS MILDER",
        "deck": "Europe and Asia rise after the US plan for 14 partners spares "
                "existing July duties; Wall Street is shut for Thanksgiving, "
                "futures edge up.",
        "why": "WHY IT MATTERS: The rebound signals investors read the new duties "
               "as a negotiating lever, not a fresh trade shock, easing fears of "
               "a global slowdown.",
        "stat": "14 PARTNERS  \u00b7  CHINA 20%  \u00b7  EU 15%",
        "art": "chart",
    },
]

CARDS = [
    ("GAZA", "[C]", "ISRAEL KILLS HAMAS EDUCATION CHIEF",
     "Abu Nada and wife killed in Deir al-Balah; 9 dead overnight.",
     "9 KILLED \u00b7 3RD NIGHT"),
    ("KYIV", "[C]", "BALLISTIC STRIKE HITS KYIV MALL",
     "Ballistic strike hits Desnianskyi mall; 7 hurt, 113 drones overnight.",
     "7 HURT \u00b7 113 DRONES"),
    ("BOGOR", "[C]", "BOGOR MINE FLOOD: 13 DEAD",
     "Illegal gold mine floods; 13 dead, 13 missing 100m underground.",
     "13 DEAD \u00b7 13 MISSING"),
    ("JERUSALEM", "[C]", "JUDGE URGES NETANYAHU CHARGE DROPPED",
     "Judge urges prosecutors to drop the bribery charge, Case 4000.",
     "CASE 4000 \u00b7 DROP URGED"),
    ("PYONGYANG", "[C]", "KIM TOURS NUCLEAR PLANT, URGES NUKES",
     "Kim tours nuclear plant, urges wider use of tactical nukes.",
     "TACTICAL NUKES PUSH"),
    ("WASHINGTON", "[CL]", "FCC CLEARS 1M SPACEX SATELLITES",
     "FCC clears SpaceX Starmind: 1m orbital data satellites.",
     "1M SATELLITES \u00b7 NOV 25"),
    ("LONDON", "[C]", "UK MIGRATION FALLS TO 77,000",
     "Net migration falls to 77,000, lowest since 1997.",
     "77,000 \u00b7 LOWEST SINCE 1997"),
    ("MOSCOW", "[C]", "RUSSIA PASSES RECORD MILITARY BUDGET",
     "Russia approves record post-Soviet military budget.",
     "RECORD MILITARY BUDGET"),
    ("BANGKOK", "[C]", "BANGKOK OIL DEPOT BLAST HURTS 7",
     "Blast at Bangkok oil depot injures 7; fire out in ~30 min.",
     "7 HURT \u00b7 FIRE OUT ~30 MIN"),
    ("COLOGNE", "[C]", "2 IRAQIS HELD OVER SYNAGOGUE PLOT",
     "Two Iraqis held over March synagogue attack plot.",
     "2 HELD \u00b7 COLOGNE + HEIDELBERG"),
]

ALSO = [
    "Eisenkot seals first Israel coalition deal [C]",
    "Merz warns Russia aims beyond Ukraine [C]",
    "UK on alert over drone threat to airbases [C]",
    "Norse Atlantic halts flights, warns of collapse [C]",
    "Poundland in administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m over harmful posts [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky; he declines [C]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
    "Estonia decides to close its border [C]",
    "Copernicus: longest stretch above 2\u00b0C warming [C]",
    "Nvidia halts AI server shipments to 4 nations [C]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Balloons inflated Wed, then deflated for good [C]",
    "NBC to air 2025 parade rerun on Thursday [C]",
    "Mamdani to miss Saturday over foot surgery [C]",
    "NYC bars balloons over 23 mph sustained wind [C]",
    "Warning 222-26: explosion 50 nm off Dubai [C]",
    "Warning 223-26: ship struck 18 nm east of Khasab [C]",
    "Saudi defences down 2 missiles bound for Riyadh [C]",
    "Houthis claim Ras Tanura refinery strike, 25 Nov [CL]",
    "Gold $3,572/oz, down 8% in a month [C]",
    "S&P and Nasdaq futures up 0.5% on Thanksgiving [C]",
    "Nvidia falls 3.91% to $149.30 [C]",
    "Nvidia $2.3tn below its October peak [C]",
    "Dow up 0.33% on Wednesday as Wall St split [C]",
    "Tariff hearings set 25 Jan; rollout Feb/Mar [C]",
    "Indonesia faces 18% US levy in new salvo [C]",
    "OPEC+ meets 29 Nov on 2027 output [C]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Couple, 37 and 38, killed in Kharkiv flat [C]",
    "Ukraine drones hit Savasleyka; 5 jets damaged [C]",
    "Subkhankulovo burns, 1,300 km inside Russia [R]",
    "Cargo ship near Odesa reportedly hit [R]",
    "Iran war enters day 272 [C]",
    "Hernandez de Cos named next ECB president [C]",
    "Musk pledges 2 SpaceX shares per US child, $18bn [CL]",
]

DATE_L1 = ("DATE CHECK \u2014 All stories are from Thursday 26 November 2026 "
            "unless noted.")
DATE_L2 = ("Left out on purpose: COP31 failed 22 Nov \u00b7 Shenzhou-24 flew 25 Nov "
           "\u00b7 Cairo tanker fire, 31 dead, 25 Nov \u00b7 Cartagena hostages freed "
           "25 Nov \u00b7 UK energy +26%, 25 Nov.")
TIMELINE = ("TIMELINE \u2014 10:00 THU NYC wind warning begins \u00b7 SAT 08:30 ET "
            "parade returns \u00b7 25 JAN tariff hearings \u00b7 29 NOV OPEC+ meets "
            "\u00b7 1942\u201344 parade halted for WWII")
FOOT_L1 = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 "
           "KCNA \u00b7 FCC \u00b7 The Hill \u00b7 BILD \u00b7 Civitas Times \u00b7 "
           "10things.news")
FOOT_L2 = ("[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT "
           "\u2014 All stories 26 Nov 2026 unless noted \u00b7 Entry "
           "news-26-b51-numbers \u00b7 50 stories \u00b7 10 regions")

# Map pins: (label, lon, lat, dot-nudge dx, dy, label offset dx, dy)
PINS = [
    ("NEW YORK", -74.0, 40.7, 0, -12, -88, -4),
    ("WASHINGTON", -77.0, 38.9, 0, 14, -96, 10),
    ("LONDON", -0.1, 51.5, 0, -10, -78, 6),
    ("COLOGNE", 7.0, 50.9, -16, 20, -78, 26),
    ("KYIV", 30.5, 50.4, 0, 36, 14, 18),
    ("MOSCOW", 37.6, 55.7, 4, -10, -44, 20),
    ("JERUSALEM", 35.2, 31.8, 30, -20, 16, 54),
    ("GAZA", 34.5, 31.5, -28, 26, -64, 10),
    ("HORMUZ", 56.2, 26.2, 8, 10, 24, -24),
    ("BANGKOK", 100.5, 13.75, 0, 0, 30, -14),
    ("PYONGYANG", 125.75, 39.0, 0, -20, 20, 4),
    ("BOGOR", 106.8, -6.6, 10, 2, 20, 12),
]

# Rough continent outlines (lon, lat) — recognizable at strip size.
N_AMER = [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-85, 66), (-80, 73),
          (-75, 60), (-70, 44), (-75, 35), (-80, 26), (-85, 30), (-90, 21),
          (-97, 16), (-92, 15), (-86, 12), (-83, 9), (-79, 9), (-90, 14),
          (-97, 16), (-105, 20), (-110, 24), (-117, 33), (-122, 37), (-124, 48),
          (-130, 55), (-145, 60), (-158, 58), (-165, 60)]
S_AMER = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
          (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-66, -55),
          (-65, -45), (-62, -40), (-57, -35), (-52, -32), (-48, -28), (-41, -23),
          (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-55, 5),
          (-60, 8), (-68, 11), (-75, 10)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1),
          (12, -5), (13, -10), (12, -17), (14, -22), (16, -28), (19, -34),
          (26, -34), (32, -29), (35, -24), (40, -16), (40, -10), (42, -4),
          (46, 0), (51, 2), (51, 11), (48, 11), (44, 11), (40, 15), (38, 18),
          (37, 22), (35, 28), (33, 31), (30, 32), (22, 33), (15, 32), (11, 34),
          (10, 37), (4, 37)]
EUROPE = [(-9, 43), (-9, 37), (-6, 36), (0, 39), (3, 42), (7, 44), (10, 44),
          (12, 45), (14, 45), (16, 40), (18, 40), (19, 42), (23, 40), (23, 36),
          (26, 38), (26, 40), (30, 36), (28, 41), (27, 42), (24, 44), (22, 44),
          (19, 45), (15, 44), (13, 45), (10, 44), (8, 44), (4, 44), (0, 44),
          (-2, 44), (-2, 48), (-4, 48), (-1, 50), (0, 51), (2, 51), (4, 52),
          (7, 53), (8, 55), (8, 57), (10, 58), (12, 56), (18, 56), (21, 55),
          (24, 58), (21, 60), (18, 62), (12, 60), (10, 62), (5, 60), (5, 58),
          (-2, 57), (-5, 56), (-8, 55), (-10, 54), (-9, 51), (-6, 50), (-9, 48)]
ASIA = [(32, 36), (35, 42), (42, 46), (48, 47), (52, 45), (55, 40), (58, 38),
        (60, 26), (66, 24), (72, 20), (77, 8), (80, 12), (85, 18), (89, 22),
        (92, 21), (95, 16), (99, 10), (103, 2), (105, 9), (108, 12), (109, 18),
        (114, 22), (118, 25), (121, 28), (122, 32), (127, 35), (130, 38),
        (132, 43), (135, 44), (138, 46), (141, 50), (142, 55), (140, 60),
        (136, 66), (130, 70), (125, 72), (120, 73), (110, 74), (100, 76),
        (90, 75), (80, 73), (70, 72), (60, 69), (55, 68), (50, 68), (45, 66),
        (40, 64), (35, 60), (32, 55), (30, 50), (28, 45), (30, 40)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
CONTINENTS = [N_AMER, S_AMER, AFRICA, EUROPE, ASIA, AUSTRALIA]


# ---------------------------------------------------------------- art scenes
def art_macys(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(135, 190, 230))
    d.rectangle([x0, y0 + h - 26, x0 + w, y0 + h], fill=(70, 70, 78))
    for bx, bh, bw in [(0, 46, 30), (34, 60, 26), (64, 40, 30), (98, 56, 26),
                       (128, 44, 30), (162, 62, 26), (192, 48, 30),
                       (226, 58, 26)]:
        d.rectangle([x0 + bx, y0 + h - 26 - bh, x0 + bx + bw, y0 + h - 26],
                    fill=(52, 52, 60))
    d.ellipse([x0 + 30, y0 + 8, x0 + 110, y0 + 52], fill=(200, 40, 40))
    d.ellipse([x0 + 120, y0 + 16, x0 + 190, y0 + 56], fill=(40, 80, 180))
    d.ellipse([x0 + 78, y0 + 34, x0 + 150, y0 + 74], fill=(240, 200, 60))
    d.line([x0 + 70, y0 + 52, x0 + 70, y0 + h - 26], fill=(60, 60, 60), width=2)
    d.line([x0 + 155, y0 + 56, x0 + 155, y0 + h - 26], fill=(60, 60, 60), width=2)
    d.line([x0 + 115, y0 + 74, x0 + 115, y0 + h - 26], fill=(60, 60, 60), width=2)


def art_tanker(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(30, 38, 52))
    d.rectangle([x0, y0 + h - 30, x0 + w, y0 + h], fill=(16, 42, 66))
    for wx in range(x0 + 6, x0 + w, 26):
        d.arc([wx, y0 + h - 38, wx + 22, y0 + h - 16], 180, 360,
              fill=(90, 140, 180), width=2)
    d.rectangle([x0 + 28, y0 + h - 62, x0 + 200, y0 + h - 32], fill=(12, 12, 14))
    d.rectangle([x0 + 150, y0 + h - 88, x0 + 196, y0 + h - 62],
                fill=(40, 40, 46))
    d.rectangle([x0 + 158, y0 + h - 96, x0 + 188, y0 + h - 88],
                fill=(60, 60, 66))
    for fx, fr in [(x0 + 52, 16), (x0 + 82, 22), (x0 + 116, 18)]:
        d.ellipse([fx - fr, y0 + h - 96 - fr, fx + fr, y0 + h - 62],
                  fill=(230, 120, 30))
        d.ellipse([fx - fr // 2, y0 + h - 88 - fr // 2, fx + fr // 2,
                   y0 + h - 62], fill=(250, 200, 60))
    d.ellipse([x0 + 216, y0 + 12, x0 + 232, y0 + 28], fill=(120, 120, 120))
    d.ellipse([x0 + 222, y0 + 18, x0 + 226, y0 + 22], fill=(60, 60, 60))


def art_chart(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(232, 245, 233))
    for gy in range(y0 + 16, y0 + h - 8, 18):
        d.line([x0 + 8, gy, x0 + w - 8, gy], fill=(200, 220, 200), width=1)
    pts = [(x0 + 14, y0 + h - 30), (x0 + 50, y0 + h - 52), (x0 + 86, y0 + h - 44),
           (x0 + 122, y0 + h - 70), (x0 + 158, y0 + h - 62), (x0 + 194, y0 + h - 88),
           (x0 + 230, y0 + h - 96)]
    d.line(pts, fill=(46, 125, 50), width=4)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(27, 94, 32))
    d.rectangle([x0 + 16, y0 + h - 22, x0 + 76, y0 + h - 8], fill=(150, 90, 60))
    d.rectangle([x0 + 84, y0 + h - 22, x0 + 144, y0 + h - 8], fill=(90, 110, 150))
    d.rectangle([x0 + 152, y0 + h - 22, x0 + 212, y0 + h - 8], fill=(120, 120, 120))


ART = {"macys": art_macys, "tanker": art_tanker, "chart": art_chart}


# ---------------------------------------------------------------- validation
def validate_content(d):
    check(len(HEROES) == 3, "heroes == 3")
    check(len(CARDS) == 10, "cards == 10")
    check(len(ALSO) == 37, "also == 37")
    check(len(HEROES) + len(CARDS) + len(ALSO) == 50, "total == 50")
    blob = " ".join([h["head"] + " " + h["deck"] + " " + h["why"]
                     for h in HEROES])
    blob += " " + " ".join(c[2] + " " + c[3] for c in CARDS)
    low = blob.lower()
    check("third senior" not in low, "no third-senior in hero/card")
    check("bangchak" not in low, "no bangchak in hero/card")
    check(blob.lower().count("philadelphia") == 1, "philadelphia exactly 1x")
    check("grandmaster of politics" in " ".join(ALSO).lower(),
          "kushner quote exact")
    check("significant figure" not in " ".join(ALSO).lower(),
          "no wrong kushner quote")
    hero_stats = " ".join(h["stat"] for h in HEROES)
    for bad in ["+1.6%", "$93.8", "100TH"]:
        check(bad not in " ".join(ALSO), "hero stat %s not in ALSO" % bad)
    check("ras tanura" in " ".join(ALSO).lower(), "ras tanura present 1x")
    check(" ".join(ALSO).lower().count("ras tanura") == 1,
          "ras tanura exactly 1x in ALSO")
    # duplicate scan: >=3 distinctive words shared = flag
    hero_words = [words_of(h["head"] + " " + h["deck"]) for h in HEROES]
    card_words = [words_of(c[2] + " " + c[3]) for c in CARDS]
    flags = []
    for i, a in enumerate(ALSO):
        aw = words_of(a)
        for j, hw in enumerate(hero_words):
            sh = aw & hw
            if len(sh) >= 3:
                flags.append("ALSO %d vs HERO %d: %s" % (i + 1, j + 1, sorted(sh)))
        for j, cw in enumerate(card_words):
            sh = aw & cw
            if len(sh) >= 3:
                flags.append("ALSO %d vs CARD %d: %s" % (i + 1, j + 1, sorted(sh)))
    for i in range(len(ALSO)):
        for j in range(i + 1, len(ALSO)):
            sh = words_of(ALSO[i]) & words_of(ALSO[j])
            if len(sh) >= 3:
                flags.append("ALSO %d vs ALSO %d: %s" % (i + 1, j + 1, sorted(sh)))
    check(not flags, "dup scan flags: %s" % "; ".join(flags))
    for h in HEROES:
        check(h["why"].startswith("WHY IT MATTERS:"),
              "why label: %r" % h["why"][:30])
        check(h["why"].endswith("."), "why ends with period")
        check(h["kicker"].endswith("[C]") or h["kicker"].endswith("[CL]"),
              "hero tag present")
    check(HEROES[0]["kicker"].endswith("[C]"), "macys tag [C]")
    check(HEROES[1]["kicker"].endswith("[CL]"), "hormuz tag [CL]")
    check(HEROES[2]["kicker"].endswith("[C]"), "tariff tag [C]")
    for c in CARDS:
        check(c[1] in ("[C]", "[R]", "[CL]"), "card tag %r" % (c[1],))
    check(CARDS[5][1] == "[CL]", "fcc card [CL] (25 nov event)")
    check(CARDS[8][0] == "BANGKOK", "card 9 city bangkok")


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    validate_content(d)

    # --- masthead 0..54
    d.rectangle([0, 0, W, 54], fill=NAVY)
    d.text((12, 8), "THE WORLD IN ONE DAY", font=f(30, True), fill=WHITE)
    d.text((W - 12, 8), "THURSDAY 26 NOVEMBER 2026", font=f(13, True),
           fill=(255, 214, 90), anchor="ra")
    d.text((W - 12, 30), "50 STORIES  \u00b7  10 REGIONS", font=f(11, True),
           fill=WHITE, anchor="ra")

    # --- DATE CHECK 54..92
    d.rectangle([0, 54, W, 92], fill=GOLD_BG)
    d.line([0, 54, W, 54], fill=GOLD, width=2)
    d.line([0, 92, W, 92], fill=GOLD, width=2)
    check(text_w(d, DATE_L1, f(13, True)) <= W - 24, "date L1 fits")
    check(text_w(d, DATE_L2, f(11)) <= W - 24, "date L2 fits: %.1f" %
          text_w(d, DATE_L2, f(11)))
    d.text((12, 57), DATE_L1, font=f(13, True), fill=NAVY)
    d.text((12, 74), DATE_L2, font=f(11), fill=INK)

    # --- ALSO header 92..108
    d.text((12, 94), "ALSO IN THE NEWS  \u2014  37 MORE STORIES", font=f(14, True),
           fill=NAVY)
    leg = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"
    d.text((W - 12, 96), leg, font=f(9, True), fill=GREY, anchor="ra")
    check(text_w(d, leg, f(9, True)) <= 560, "legend fits")

    # --- ALSO 3 cols, 108..277 (13 rows x 13px)
    col_x = [12, 353, 694]
    col_w = 318
    also_font = f(10)
    num_font = f(10, True)
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    check([len(c) for c in cols] == [13, 12, 12], "also col counts")
    for ci, items in enumerate(cols):
        for ri, item in enumerate(items):
            n = sum(len(c) for c in cols[:ci]) + ri + 1
            y = 110 + ri * 13
            num = "%02d " % n
            nw = text_w(d, num, num_font)
            iw = text_w(d, item, also_font)
            check(nw + iw <= col_w,
                  "ALSO %d too wide %.1f: %r" % (n, nw + iw, item))
            d.text((col_x[ci], y), num, font=num_font, fill=RED)
            d.text((col_x[ci] + nw, y), item, font=also_font, fill=INK)
    also_bottom = 110 + 12 * 13 + 10
    check(also_bottom <= 277, "also bottom %d" % also_bottom)

    return img, d


# ---------------------------------------------------------------- map/cards/heroes
MAP_X0, MAP_X1 = 12, 772
MAP_Y0, MAP_Y1 = 305, 389
MAP_TOP, MAP_BOT = 283, 389
LON0, LON1 = -168.0, 192.0
LAT0, LAT1 = 72.0, -56.0


def lon_x(lon):
    return MAP_X0 + (lon - LON0) / (LON1 - LON0) * (MAP_X1 - MAP_X0)


def lat_y(lat):
    return MAP_Y0 + (LAT0 - lat) / (LAT0 - LAT1) * (MAP_Y1 - MAP_Y0)


def rect_dist(cx, cy, box):
    dx = max(box[0] - cx, 0, cx - box[2])
    dy = max(box[1] - cy, 0, cy - box[3])
    return math.hypot(dx, dy)


def draw_map(d):
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=SEA)
    for poly in CONTINENTS:
        pts = [(lon_x(lo), lat_y(la)) for lo, la in poly]
        d.polygon(pts, fill=LAND)
    # header band drawn AFTER land polygons (lesson b31/b41)
    d.rectangle([MAP_X0, MAP_TOP, MAP_X1, 305], fill=NAVY)
    d.text((MAP_X0 + 8, MAP_TOP + 4), "WHERE IT HAPPENED  \u00b7  12 PINS",
           font=f(13, True), fill=WHITE)
    d.text((MAP_X1 - 8, MAP_TOP + 6), "RED DOT = STORY SITE", font=f(9, True),
           fill=(255, 214, 90), anchor="ra")
    dots, boxes = [], []
    lab_font = f(9, True)
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        cx = lon_x(lon) + ndx
        cy = lat_y(lat) + ndy
        lx, ly = cx + ldx, cy + ldy
        w = text_w(d, name, lab_font)
        box = (lx - 2, ly - 2, lx + w + 2, ly + 10)
        dots.append((cx, cy))
        boxes.append(box)
    # asserts: dot-dot, dot-in-label, dot-circle to label box
    for i in range(12):
        for j in range(i + 1, 12):
            dist = math.hypot(dots[i][0] - dots[j][0], dots[i][1] - dots[j][1])
            check(dist >= 18, "dot-dot %d-%d %.1f" % (i + 1, j + 1, dist))
    for i in range(12):
        for j in range(12):
            cx, cy = dots[i]
            b = boxes[j]
            check(not (b[0] <= cx <= b[2] and b[1] <= cy <= b[3]),
                  "dot %d inside label box %d" % (i + 1, j + 1))
            rd = rect_dist(cx, cy, b)
            check(rd >= 17, "dot %d circle to label %d: %.1f" %
                  (i + 1, j + 1, rd))
    for i in range(12):
        for j in range(i + 1, 12):
            a, b = boxes[i], boxes[j]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            check(not (ox > 0 and oy > 0),
                  "label boxes overlap %d-%d (ox %.1f oy %.1f)" %
                  (i + 1, j + 1, ox, oy))
    # draw leader lines, dots, labels
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        cx, cy = dots[i - 1]
        lx, ly = cx + ldx, cy + ldy
        d.line([cx, cy, lx + 4, ly + 4], fill=(120, 120, 120), width=1)
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        cx, cy = dots[i - 1]
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=WHITE, width=1)
        num = str(i)
        nw = text_w(d, num, f(8, True))
        d.text((cx - nw / 2, cy - 5), num, font=f(8, True), fill=WHITE)
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        cx, cy = dots[i - 1]
        lx, ly = cx + ldx, cy + ldy
        d.rectangle([lx - 2, ly - 2, lx + text_w(d, name, lab_font) + 2,
                     ly + 10], fill=(255, 255, 255))
        d.text((lx, ly), name, font=lab_font, fill=NAVY)
    # PIN INDEX panel right of map
    d.rectangle([776, MAP_TOP, 1012, MAP_BOT], fill=(234, 240, 247),
                outline=NAVY, width=1)
    d.text((784, MAP_TOP + 4), "PIN INDEX", font=f(9, True), fill=NAVY)
    idx_font = f(9)
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        col = 0 if i <= 6 else 1
        row = (i - 1) % 6
        x = 784 + col * 118
        y = MAP_TOP + 20 + row * 11
        d.text((x, y), "%d %s" % (i, name), font=idx_font, fill=INK)
    return dots, boxes


def draw_cards(d):
    xs = [12, 214, 415, 617, 818]
    cw, ch = 194, 88
    rows_y = [395, 483]
    for idx, (city, tag, head, deck, stat) in enumerate(CARDS):
        r, c = divmod(idx, 5)
        x0, y0 = xs[c], rows_y[r]
        d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=WHITE, outline=LINE,
                    width=1)
        d.rectangle([x0, y0, x0 + cw, y0 + 15], fill=NAVY)
        lab = "%s  %s" % (city, tag)
        check(text_w(d, lab, f(10, True)) <= cw - 10, "card label %s" % city)
        d.text((x0 + 6, y0 + 2), lab, font=f(10, True), fill=WHITE)
        hl = wrap(d, head, f(11, True), cw - 12, max_lines=2,
                  label="card head %s" % city)
        hy = y0 + 17
        for li, ln in enumerate(hl):
            d.text((x0 + 6, hy + li * 13), ln, font=f(11, True), fill=INK)
        dl = wrap(d, deck, f(10), cw - 12, max_lines=2,
                  label="card deck %s" % city)
        dy = y0 + 45
        for li, ln in enumerate(dl):
            d.text((x0 + 6, dy + li * 12), ln, font=f(10), fill=INK)
        deck_bottom = dy + len(dl) * 12
        stat_top = y0 + 72
        check(deck_bottom + 3 <= stat_top,
              "card %s deck/stat gap %d" % (city, stat_top - deck_bottom))
        d.rectangle([x0, stat_top, x0 + cw, y0 + ch], fill=RED)
        check(text_w(d, stat, f(9, True)) <= cw - 8, "card stat %s" % city)
        d.text((x0 + 6, stat_top + 3), stat, font=f(9, True), fill=WHITE)


def draw_heroes(d):
    band_y = [577, 701, 825]
    band_h = 124
    for hi, hero in enumerate(HEROES):
        y0 = band_y[hi]
        y1 = y0 + band_h
        # art layer, clamped to its own box (lesson: art never escapes)
        layer = Image.new("RGB", (256, band_h), WHITE)
        ld = ImageDraw.Draw(layer)
        ART[hero["art"]](ld, 0, 0, 256, band_h)
        img.paste(layer, (12, y0))
        d.rectangle([12, y0, 268, y1], outline=NAVY, width=1)
        d.rectangle([268, y0, 1012, y1], outline=LINE, width=1)
        tx = 280
        tw_ = 490
        d.text((tx, y0 + 6), hero["kicker"], font=f(11, True), fill=RED)
        check(text_w(d, hero["head"], f(13, True)) <= tw_,
              "hero head %d fits: %.1f" % (hi + 1,
                                           text_w(d, hero["head"], f(13, True))))
        d.text((tx, y0 + 21), hero["head"], font=f(13, True), fill=INK)
        dl = wrap(d, hero["deck"], f(10), tw_, max_lines=2,
                  label="hero deck %d" % (hi + 1))
        for li, ln in enumerate(dl):
            d.text((tx, y0 + 40 + li * 12), ln, font=f(10), fill=INK)
        wl = wrap(d, hero["why"], f(10), tw_, max_lines=2,
                  label="hero why %d" % (hi + 1))
        why_top = y0 + 67
        for li, ln in enumerate(wl):
            d.text((tx, why_top + li * 12), ln, font=f(10), fill=NAVY)
        why_bottom = why_top + len(wl) * 12
        stat_top = y1 - 20
        check(stat_top - why_bottom >= 6,
              "hero %d why/stat gap %d" % (hi + 1, stat_top - why_bottom))
        d.rectangle([280, stat_top, 1012, y1], fill=NAVY)
        check(text_w(d, hero["stat"], f(12, True)) <= 732 - 16,
              "hero stat %d fits" % (hi + 1))
        d.text((292, stat_top + 3), hero["stat"], font=f(12, True),
               fill=(255, 214, 90))


def draw_bottom(d):
    check(text_w(d, TIMELINE, f(10, True)) <= W - 24,
          "timeline fits: %.1f" % text_w(d, TIMELINE, f(10, True)))
    d.rectangle([0, 955, W, 977], fill=(238, 238, 238))
    d.text((12, 960), TIMELINE, font=f(10, True), fill=INK)
    d.rectangle([0, 977, W, H], fill=NAVY)
    check(text_w(d, FOOT_L1, f(9)) <= W - 24, "foot L1 fits: %.1f" %
          text_w(d, FOOT_L1, f(9)))
    check(text_w(d, FOOT_L2, f(9)) <= W - 24, "foot L2 fits: %.1f" %
          text_w(d, FOOT_L2, f(9)))
    d.text((12, 983), FOOT_L1, font=f(9), fill=WHITE)
    d.text((12, 1000), FOOT_L2, font=f(9), fill=(255, 214, 90))


def pixel_verify(img):
    px = img.load()
    # map header band must be solid navy (no land beige inside it)
    beige = 0
    for y in range(MAP_TOP + 2, 303):
        for x in range(MAP_X0 + 2, MAP_X1 - 2):
            r, g, b = px[x, y]
            if abs(r - 233) < 12 and abs(g - 220) < 12 and abs(b - 195) < 12:
                beige += 1
    check(beige == 0, "map header has %d beige px" % beige)
    # every pin dot must contain red pixels
    for i, (name, lon, lat, ndx, ndy, ldx, ldy) in enumerate(PINS, 1):
        cx, cy = int(lon_x(lon) + ndx), int(lat_y(lat) + ndy)
        reds = 0
        for yy in range(cy - 8, cy + 9):
            for xx in range(cx - 8, cx + 9):
                r, g, b = px[xx, yy]
                if r > 150 and g < 80 and b < 80:
                    reds += 1
        check(reds >= 20, "pin %d dot red px %d" % (i, reds))


def main():
    global img
    img, d = render()
    dots, boxes = draw_map(d)
    draw_cards(d)
    draw_heroes(d)
    draw_bottom(d)
    pixel_verify(img)
    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    print("saved %s  %d bytes  %s" % (OUT, len(data), img.size))
    print("sha256 %s" % sha)
    print("asserts passed: %d" % len(ASSERTS))
    print("stories: %d (heroes %d + cards %d + also %d)" %
          (len(HEROES) + len(CARDS) + len(ALSO), len(HEROES), len(CARDS),
           len(ALSO)))


if __name__ == "__main__":
    main()
