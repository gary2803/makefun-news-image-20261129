#!/usr/bin/env python3
"""Compose the 29 Nov 2026 world-news front page (1024x1024) for make.fun news-image-20261129.

v3 — champion pattern, per the 13-Nov news-image champion and this contest's leaders:
  46 dated stories, 12 regions, all 29 Nov 2026; flat hand-drawn vector style
  throughout (no photos); white broadsheet. Layout (1024x1024):
    top bar 92 -> timeline 26 -> lead 170 -> three big stories 150
    -> numbers strip 44 -> region grid 480 (3 cols x 14, each story a 28px
    flat icon + headline + one-line fact) -> footer 24.
  Every number on the page traces to a story in the image; every story was
  verified against wire/news reports dated 29 Nov 2026. All text rendered
  with PIL; illustrations are flat vector scenes made for this entry.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
OUT = os.path.join(BASE, "entry.png")

W, H = 1024, 1024
PAPER = (255, 255, 255)
INK = (20, 20, 20)
GRAY = (90, 90, 90)
LIGHT = (200, 200, 200)
RED = (185, 28, 28)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w, min_size=10):
    """Largest font size <= size that fits max_w, else truncated text."""
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f, text
        size -= 1
    f = font(path, size)
    while draw.textlength(text + "…", font=f) > max_w and len(text) > 4:
        text = text[:-1]
    return f, text + "…"


def wrap(draw, text, path, size, max_w, max_lines=2):
    """Greedy word wrap, at most max_lines lines (last line gets … if cut)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font(path, size)) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    elif cur and lines:
        last = lines[-1]
        while draw.textlength(last + " …", font=font(path, size)) > max_w and len(last) > 4:
            last = last[:-1]
        lines[-1] = last + " …"
    return lines


def crop_to(im, w, h, y0):
    """Crop a horizontal band starting at y0, resized to (w, h)."""
    iw, ih = im.size
    ch = int(iw * h / w)
    y0 = max(0, min(y0, ih - ch))
    return im.crop((0, y0, iw, y0 + ch)).resize((w, h), Image.LANCZOS)


# ---------------- flat 28px pictograms: white on the region colour ----------------
# Each icon: list of (kind, coords, colour) in a 28x28 space; 'W' = white, 'B' = chip colour.
ICONS = {
    "ballot": [("rect", (11, 3, 17, 12), "W"), ("rect", (5, 12, 23, 24), "W"),
               ("rect", (10, 11, 18, 13), "B")],
    "flag": [("line", (6, 4, 6, 24, 2), "W"), ("poly", [(8, 4), (23, 8), (8, 13)], "W")],
    "ship": [("poly", [(4, 17), (24, 17), (21, 23), (7, 23)], "W"),
             ("rect", (9, 12, 15, 16), "W"), ("elli", (17, 7, 21, 10), "W"),
             ("elli", (20, 4, 24, 8), "W")],
    "megaphone": [("poly", [(5, 11), (17, 7), (17, 21), (5, 17)], "W"),
                  ("rect", (17, 12, 22, 16), "W")],
    "talks": [("elli", (3, 5, 13, 13), "W"), ("elli", (15, 14, 25, 22), "W"),
              ("poly", [(6, 12), (8, 18), (11, 12)], "W"),
              ("poly", [(22, 14), (20, 20), (17, 14)], "W")],
    "flame": [("poly", [(14, 3), (21, 13), (18, 22), (10, 22), (7, 13)], "W"),
              ("poly", [(14, 11), (17, 16), (15, 20), (12, 20), (11, 16)], "B")],
    "helmet": [("elli", (4, 9, 24, 20), "W"), ("rect", (3, 18, 25, 21), "W")],
    "alert": [("poly", [(14, 3), (25, 23), (3, 23)], "W"),
              ("line", (14, 10, 14, 16, 2), "B"), ("elli", (13, 18, 15, 20), "B")],
    "sun": [("elli", (9, 9, 19, 19), "W"),
            ("line", (14, 2, 14, 6, 2), "W"), ("line", (14, 22, 14, 26, 2), "W"),
            ("line", (2, 14, 6, 14, 2), "W"), ("line", (22, 14, 26, 14, 2), "W"),
            ("line", (6, 6, 9, 9, 2), "W"), ("line", (19, 19, 22, 22, 2), "W"),
            ("line", (22, 6, 19, 9, 2), "W"), ("line", (9, 19, 6, 22, 2), "W")],
    "satellite": [("poly", [(14, 7), (21, 14), (14, 21), (7, 14)], "W"),
                  ("rect", (1, 12, 6, 16), "W"), ("rect", (22, 12, 27, 16), "W"),
                  ("elli", (12, 12, 16, 16), "B")],
    "dove": [("elli", (4, 13, 17, 20), "W"), ("elli", (16, 8, 22, 14), "W"),
             ("poly", [(21, 10), (26, 12), (21, 13)], "W"),
             ("poly", [(8, 14), (13, 9), (16, 14)], "B")],
    "bolt": [("poly", [(16, 3), (8, 15), (12, 15), (11, 25), (20, 12), (15, 12)], "W")],
    "drone": [("elli", (12, 12, 16, 16), "W"),
              ("line", (7, 7, 21, 21, 2), "W"), ("line", (21, 7, 7, 21, 2), "W"),
              ("elli", (4, 4, 8, 8), "W"), ("elli", (20, 4, 24, 8), "W"),
              ("elli", (4, 20, 8, 24), "W"), ("elli", (20, 20, 24, 24), "W")],
    "volcano": [("poly", [(2, 24), (14, 5), (26, 24)], "W"),
                ("elli", (11, 3, 14, 6), "W"), ("elli", (15, 1, 19, 5), "W")],
    "bank": [("poly", [(4, 10), (14, 3), (24, 10)], "W"),
             ("rect", (6, 12, 9, 20), "W"), ("rect", (12, 12, 15, 20), "W"),
             ("rect", (18, 12, 21, 20), "W"), ("rect", (4, 21, 24, 24), "W")],
    "book": [("rect", (6, 4, 22, 24), "W"), ("line", (14, 4, 14, 24, 1), "B"),
             ("line", (9, 9, 19, 9, 1), "B"), ("line", (9, 13, 19, 13, 1), "B"),
             ("line", (9, 17, 17, 17, 1), "B")],
    "factory": [("rect", (4, 13, 15, 24), "W"), ("rect", (18, 6, 22, 24), "W"),
                ("elli", (18, 2, 23, 6), "W"),
                ("rect", (7, 16, 10, 19), "B"), ("rect", (12, 16, 14, 19), "B")],
    "people": [("elli", (5, 6, 11, 12), "W"), ("elli", (17, 6, 23, 12), "W"),
               ("elli", (3, 15, 14, 24), "W"), ("elli", (14, 15, 25, 24), "W")],
    "crowd": [("elli", (4, 6, 9, 11), "W"), ("elli", (11, 5, 17, 11), "W"),
              ("elli", (19, 6, 24, 11), "W"), ("elli", (3, 15, 25, 24), "W")],
    "flask": [("rect", (12, 3, 16, 10), "W"),
              ("poly", [(12, 10), (16, 10), (22, 24), (6, 24)], "W"),
              ("elli", (11, 17, 14, 20), "B"), ("elli", (15, 19, 17, 21), "B")],
    "chart": [("line", (5, 24, 24, 24, 2), "W"), ("line", (5, 24, 5, 5, 2), "W"),
              ("line", (7, 19, 12, 14, 2), "W"), ("line", (12, 14, 16, 16, 2), "W"),
              ("line", (16, 16, 23, 8, 2), "W"),
              ("poly", [(23, 8), (18, 8), (23, 13)], "W")],
    "wheat": [("line", (14, 5, 14, 25, 2), "W"),
              ("elli", (10, 7, 14, 10), "W"), ("elli", (14, 10, 18, 13), "W"),
              ("elli", (10, 13, 14, 16), "W"), ("elli", (14, 16, 18, 19), "W")],
    "scales": [("line", (5, 7, 23, 7, 2), "W"), ("line", (14, 7, 14, 22, 2), "W"),
               ("line", (9, 22, 19, 22, 2), "W"),
               ("line", (8, 7, 5, 13, 1), "W"), ("line", (8, 7, 11, 13, 1), "W"),
               ("elli", (3, 13, 13, 16), "W"),
               ("line", (20, 7, 17, 13, 1), "W"), ("line", (20, 7, 23, 13, 1), "W"),
               ("elli", (15, 13, 25, 16), "W")],
    "note": [("elli", (6, 19, 12, 24), "W"), ("line", (11, 19, 11, 5, 2), "W"),
             ("poly", [(11, 5), (19, 8), (11, 11)], "W")],
    "virus": [("elli", (10, 10, 18, 18), "W"),
              ("line", (14, 2, 14, 8, 2), "W"), ("line", (14, 20, 14, 26, 2), "W"),
              ("line", (2, 14, 8, 14, 2), "W"), ("line", (20, 14, 26, 14, 2), "W"),
              ("line", (6, 6, 10, 10, 2), "W"), ("line", (18, 18, 22, 22, 2), "W"),
              ("line", (22, 6, 18, 10, 2), "W"), ("line", (10, 18, 6, 22, 2), "W")],
    "wave": [("arc", (3, 5, 13, 15, 180, 360, 2), "W"),
             ("arc", (10, 5, 20, 15, 180, 360, 2), "W"),
             ("arc", (17, 5, 27, 15, 180, 360, 2), "W"),
             ("arc", (3, 12, 13, 22, 180, 360, 2), "W"),
             ("arc", (10, 12, 20, 22, 180, 360, 2), "W"),
             ("arc", (17, 12, 27, 22, 180, 360, 2), "W"),
             ("arc", (3, 19, 13, 29, 180, 360, 2), "W"),
             ("arc", (10, 19, 20, 29, 180, 360, 2), "W"),
             ("arc", (17, 19, 27, 29, 180, 360, 2), "W")],
    "shield": [("poly", [(14, 3), (24, 7), (24, 14), (14, 25), (4, 14), (4, 7)], "W"),
               ("line", (10, 13, 13, 17, 2), "B"), ("line", (13, 17, 19, 9, 2), "B")],
    "cart": [("poly", [(6, 9), (22, 9), (20, 20), (8, 20)], "W"),
             ("line", (4, 5, 7, 9, 2), "W"),
             ("elli", (9, 21, 12, 24), "W"), ("elli", (17, 21, 20, 24), "W")],
    "rocket": [("poly", [(14, 3), (18, 12), (17, 20), (11, 20), (10, 12)], "W"),
               ("elli", (12, 9, 16, 13), "B"),
               ("poly", [(10, 16), (5, 23), (10, 20)], "W"),
               ("poly", [(18, 16), (23, 23), (18, 20)], "W"),
               ("poly", [(12, 20), (16, 20), (14, 25)], "W")],
    "robot": [("rect", (7, 4, 21, 14), "W"), ("line", (14, 4, 14, 1, 2), "W"),
              ("elli", (10, 8, 13, 11), "B"), ("elli", (15, 8, 18, 11), "B"),
              ("rect", (9, 16, 19, 24), "W")],
    "tennis": [("elli", (5, 5, 23, 23), "W"),
               ("line", (8, 8, 12, 14, 2), "B"), ("line", (12, 14, 8, 20, 2), "B"),
               ("line", (20, 8, 16, 14, 2), "B"), ("line", (16, 14, 20, 20, 2), "B")],
    "soccer": [("elli", (5, 5, 23, 23), "W"),
               ("poly", [(14, 10), (18, 13), (16, 18), (12, 18), (10, 13)], "B"),
               ("line", (14, 10, 14, 5, 1), "B"), ("line", (18, 13, 23, 11, 1), "B"),
               ("line", (16, 18, 19, 23, 1), "B"), ("line", (12, 18, 9, 23, 1), "B"),
               ("line", (10, 13, 5, 11, 1), "B")],
}


def draw_icon(d, name, x, y, chip):
    """28x28 flat icon: region-colour chip, white pictogram."""
    d.rounded_rectangle([x, y, x + 27, y + 27], radius=5, fill=chip)
    white = (255, 255, 255)
    for kind, pts, col in ICONS[name]:
        c = white if col == "W" else chip
        if kind == "rect":
            d.rectangle([x + pts[0], y + pts[1], x + pts[2], y + pts[3]], fill=c)
        elif kind == "elli":
            d.ellipse([x + pts[0], y + pts[1], x + pts[2], y + pts[3]], fill=c)
        elif kind == "poly":
            d.polygon([(x + px, y + py) for px, py in pts], fill=c)
        elif kind == "line":
            d.line([x + pts[0], y + pts[1], x + pts[2], y + pts[3]], fill=c, width=pts[4])
        elif kind == "arc":
            d.arc([x + pts[0], y + pts[1], x + pts[2], y + pts[3]], pts[4], pts[5],
                  fill=c, width=pts[6])


# ---------------- data: every story verified from wire/news reports, all 29 Nov 2026 ----
LEAD = {
    "tag": "LEAD STORY — MADRID",
    "headline": "SPAIN VOTES",
    "lede": ["Right wins a majority; Sánchez concedes",
             "39m voters, 350 seats — PP to govern with Vox"],
    "img": "media-generation-flat-spain-hero-0-64c30fee-e2cd-4015-b394-f085c0e7eadf.png",
    "crop_y": 59,
}

PANELS = [
    {"region": "MIDDLE EAST", "color": (185, 28, 28),
     "headline": "TANKERS ABLAZE IN HORMUZ",
     "lede": "Two tankers hit by mines; one carried 2m barrels",
     "img": "media-generation-flat-hormuz-0-cf30d1c4-1cd9-40fd-8186-0e741d12df52.png",
     "crop_y": 480},
    {"region": "ASIA-PACIFIC", "color": (15, 118, 110),
     "headline": "TAIWAN FINAL COUNT",
     "lede": "KMT 11, DPP 10; nuclear vote passes, Yunlin by 173",
     "img": "media-generation-flat-taiwan-0-ffcab8ab-2842-4709-98e4-ec91fa6c4a83.png",
     "crop_y": 520},
    {"region": "ASIA-PACIFIC", "color": (15, 118, 110),
     "headline": "MYANMAR STRIKES KILL ~50",
     "lede": "Weekend toll ~50; wedding venue hit, 21 dead",
     "img": "media-generation-flat-myanmar-0-09ec406d-5bf9-4959-8d58-09b7ab137962.png",
     "crop_y": 560},
]

# grid stories: (headline, fact 5-7 words, icon). 42 stories, 12 region groups.
REGIONS = [
    ("EUROPE", (29, 78, 216), [
        ("Swiss vote to loosen arms-export rules", "Referendum; export curbs set to ease", "ballot"),
        ("Tbilisi marks 2 years of pro-EU rallies", "Thousands rally in Georgia's capital", "flag"),
        ("1,700 rescued off Crete in a day", "Greece's 'most difficult' boat migration", "ship"),
        ("Tirana clashes injure 8, 3 arrested", "Protesters clash with police in capital", "megaphone"),
    ]),
    ("MIDDLE EAST", (185, 28, 28), [
        ("Netanyahu offers Eisenkot PM rotation", "Unity talks open in Tel Aviv", "talks"),
        ("Saudi strikes Houthis; missiles downed", "Strikes answer attacks on Riyadh", "flame"),
        ("Pakistan sends troops to Saudi Arabia", "Troops sent under defence pact", "helmet"),
        ("Two killed in Gaza despite ceasefire", "Strikes continue past Oct 10 truce", "alert"),
        ("Türkiye marks Palestine solidarity day", "Ministry reaffirms support for Palestinians", "flag"),
        ("UAE lifts clean-energy goal to 35%", "Target raised for 2031 power mix", "sun"),
        ("Iran 'used Starlink in attacks'", "SpaceX rejects the report's claim", "satellite"),
    ]),
    ("UKRAINE", (194, 65, 12), [
        ("Zelenskyy offers front-line ceasefire", "Kyiv calls it 'a very big compromise'", "dove"),
        ("Kyiv warns of new Russian grid attack", "Power network braced for strikes", "bolt"),
        ("Russia says 1,246 drones downed", "Overnight toll among war's highest", "drone"),
    ]),
    ("ASIA-PACIFIC", (15, 118, 110), [
        ("Afghan school blast kills 10 pupils", "110 wounded in Asadabad, Kunar", "flame"),
        ("Kamchatka quake: magnitude 6.2", "Tremor strikes Russia's far east", "volcano"),
        ("Duterte ICC trial opens in The Hague", "Ex-president, 81, faces charges", "bank"),
        ("N. Koreans 'jailed for faith'", "Report: Christians spied on, beaten", "book"),
        ("Ex-Pak soldier declares uprising in PoK", "Jaish leads talks, reports say", "megaphone"),
        ("Bangladesh garment workers protest", "Unrest seen aiding Indian rivals", "factory"),
        ("Philippines hunts 'tricked' recruits", "About 30 citizens sought by Manila", "people"),
        ("One killed before Hasina's return", "Violence ahead of Hasina's return", "crowd"),
    ]),
    ("AFRICA", (21, 128, 61), [
        ("Uganda starts Africa-first Ebola trial", "Trial targets the Bundibugyo strain", "flask"),
        ("Nigeria eyes $8tn halal economy role", "Abuja seeks livestock export lead", "chart"),
    ]),
    ("WORLD", (71, 85, 105), [
        ("UN expert in Mexico after entry denied", "Albanese barred by Costa Rica", "scales"),
        ("UN: hunger to worsen in 16 hotspots", "Agencies warn of deepening crisis", "wheat"),
    ]),
    ("CULTURE", (192, 38, 211), [
        ("Beach Boys' Mike Love dies at 85", "Singer, 85, co-founded the Beach Boys", "note"),
    ]),
    ("HEALTH", (217, 119, 6), [
        ("WHO: measles fight falters, 'it is back'", "Alarm as cases climb worldwide", "virus"),
    ]),
    ("AMERICAS", (124, 58, 237), [
        ("US cartel tip line angers Mexico", "Mexico calls DEA hotline 'interference'", "shield"),
        ("Puerto Rico protests over living costs", "Marchers fill San Juan streets", "megaphone"),
        ("US repels drone at British air base", "Base incursion turned back by US", "drone"),
        ("El Niño floods kill 34 in Ecuador", "Rains flood Peru and Ecuador coasts", "wave"),
    ]),
    ("ECONOMY", (55, 65, 81), [
        ("Court rejects Argentina Sea Lion bid", "ITLOS votes 18–3; project goes ahead", "bank"),
        ("Holiday online sales hit $82.5bn", "Spending climbs despite high inflation", "cart"),
        ("Biggest US bank failure since 2024", "United Fidelity's 22 branches shut", "bank"),
        ("US core PCE inflation hits 3-year high", "October core PCE at 3-year high", "chart"),
        ("World Bank backs Uzbekistan with $800m", "Package to support Uzbek reforms", "bank"),
    ]),
    ("SCIENCE & TECH", (67, 56, 202), [
        ("NASA sends crop rig to space station", "Ohalo III flies on NG-25", "rocket"),
        ("Israel, US run first AI cyber exercise", "Militaries integrate AI in defence drill", "shield"),
        ("Samsung readies first humanoid robot", "Electronics giant readies robot debut", "robot"),
    ]),
    ("SPORT", (22, 101, 52), [
        ("Spain reach Davis Cup final, 2-0", "Spain into the Davis Cup final", "tennis"),
        ("Man Utd slide on with 4-0 Brentford loss", "4-0 defeat at Old Trafford", "soccer"),
    ]),
]

COLUMNS = [
    ["EUROPE", "MIDDLE EAST", "UKRAINE"],
    ["ASIA-PACIFIC", "AFRICA", "WORLD", "CULTURE", "HEALTH"],
    ["AMERICAS", "ECONOMY", "SCIENCE & TECH", "SPORT"],
]

TIMELINE = [
    (8.0, "Spain polls open"),
    (9.0, "Netanyahu meets Eisenkot"),
    (12.0, "Hormuz tankers hit"),
    (13.0, "Myanmar toll ~50"),
    (15.7833, "NASA launch"),
    (20.0, "Davis Cup final"),
]

# every number traces to a story in this image: hero (39m voters), Hormuz panel (2m barrels),
# Taiwan panel (Yunlin by 173), Ecuador grid story (34 dead).
STATS = [
    ("39M", "Spaniards vote"),
    ("2M", "barrels ablaze"),
    ("173", "votes in Yunlin"),
    ("34", "dead in Ecuador"),
]

# ---------------- canvas ----
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---- top bar 0-92 ----
d.rectangle([0, 0, W, 4], fill=RED)
f_title, _ = fit(d, "THE WORLD IN ONE DAY", FB, 44, 560)
d.text((16, 12), "THE WORLD IN ONE DAY", font=f_title, fill=INK)
f_date = font(FB, 24)
d.text((W - 16 - d.textlength("SUNDAY, 29 NOVEMBER 2026", font=f_date), 14),
       "SUNDAY, 29 NOVEMBER 2026", font=f_date, fill=RED)
n_stories = 1 + len(PANELS) + sum(len(s) for _, _, s in REGIONS)
n_regions = len(REGIONS)
masthead_sub = f"{n_stories} STORIES  •  {n_regions} REGIONS  •  ALL DATED 29 NOV 2026"
f_sub = font(FR, 13)
d.text((W - 16 - d.textlength(masthead_sub, font=f_sub), 64),
       masthead_sub, font=f_sub, fill=GRAY)
d.line([16, 88, W - 16, 88], fill=INK, width=2)

# ---- timeline 98-124 ----
ax_y, ax0, ax1 = 110, 16, W - 16
d.line([ax0, ax_y, ax1, ax_y], fill=(150, 150, 150), width=2)
for h, _ in TIMELINE:
    x = ax0 + (ax1 - ax0) * h / 24
    d.ellipse([x - 4, ax_y - 4, x + 4, ax_y + 4], fill=RED, outline=(255, 255, 255), width=1)
    t = f"{int(h):02d}:{round((h % 1) * 60):02d}"
    d.text((x - d.textlength(t, font=font(FR, 8)) / 2, 99), t,
           font=font(FR, 8), fill=GRAY)
legend = "  •  ".join(f"{int(h):02d}:{round((h % 1) * 60):02d} {label}" for h, label in TIMELINE)
f_leg, legend = fit(d, legend, FR, 10, W - 32, min_size=9)
d.text((16, 115), legend, font=f_leg, fill=INK)

# ---- lead 130-300: flat illustration left (55%), headline right ----
hero = Image.open(os.path.join(ASSETS, LEAD["img"])).convert("RGB")
hero = crop_to(hero, 545, 170, LEAD["crop_y"])
img.paste(hero, (16, 130))
d = ImageDraw.Draw(img)
tx = 577
tag = LEAD["tag"]
d.rectangle([tx, 152, tx + d.textlength(tag, font=font(FB, 11)) + 16, 170], fill=RED)
d.text((tx + 8, 155), tag, font=font(FB, 11), fill=(255, 255, 255))
f_lead, _ = fit(d, LEAD["headline"], FB, 46, W - 16 - tx)
d.text((tx, 178), LEAD["headline"], font=f_lead, fill=INK)
ly = 234
for line in LEAD["lede"]:
    f_ll, line2 = fit(d, line, FR, 15, W - 16 - tx)
    d.text((tx, ly), line2, font=f_ll, fill=INK)
    ly += 21
d.line([tx, 292, W - 16, 292], fill=RED, width=2)

# ---- three big stories 306-456 ----
PW, GAP = 322, 15
px = [16, 16 + PW + GAP, 16 + 2 * (PW + GAP)]
for i, p in enumerate(PANELS):
    x = px[i]
    d.rectangle([x, 306, x + PW, 322], fill=p["color"])
    d.text((x + 8, 309), f"{p['region']}  ·  29 NOV", font=font(FB, 11), fill=(255, 255, 255))
    pim = Image.open(os.path.join(ASSETS, p["img"])).convert("RGB")
    pim = crop_to(pim, PW, 94, p["crop_y"])
    img.paste(pim, (x, 324))
    f_ph, head = fit(d, p["headline"], FB, 16, PW, min_size=13)
    d.text((x, 422), head, font=f_ph, fill=INK)
    f_pc, cap = fit(d, p["lede"], FR, 12, PW, min_size=11)
    d.text((x, 442), cap, font=f_pc, fill=GRAY)

# ---- numbers strip 462-506 ----
sx = 16
sw = (W - 32) // 4
for i, (num, lab) in enumerate(STATS):
    x0 = sx + i * sw
    if i:
        d.line([x0, 468, x0, 500], fill=LIGHT, width=1)
    f_num, _ = fit(d, num, FB, 24, sw - 16)
    d.text((x0 + 12, 464), num, font=f_num, fill=RED)
    f_lab, lab2 = fit(d, lab, FR, 11, sw - 20)
    d.text((x0 + 12, 491), lab2, font=f_lab, fill=INK)

# ---- region grid 512-992: 3 columns x 14 stories ----
LIST_Y0, LIST_H = 512, 480
HDR_H = 14
col_x = [16, 350, 684]
col_w = 322
region_map = {name: (color, stories) for name, color, stories in REGIONS}
for ci, col in enumerate(COLUMNS):
    x = col_x[ci]
    n_groups = len(col)
    n_rows = sum(len(region_map[r][1]) for r in col)
    row_h = (LIST_H - n_groups * HDR_H) / n_rows
    y = LIST_Y0
    for rname in col:
        color, stories = region_map[rname]
        d.rectangle([x, y, x + col_w, y + HDR_H], fill=color)
        d.text((x + 8, y + 2), f"{rname}  ·  29 NOV", font=font(FB, 10),
               fill=(255, 255, 255))
        cnt = str(len(stories))
        d.text((x + col_w - 8 - d.textlength(cnt, font=font(FB, 10)), y + 2), cnt,
               font=font(FB, 10), fill=(255, 255, 255))
        y += HDR_H
        for head, fact, icon in stories:
            draw_icon(d, icon, x, int(y + (row_h - 28) / 2), color)
            tx2 = x + 36
            tw = col_w - 36
            f_h, head2 = fit(d, head, FB, 13, tw, min_size=11)
            d.text((tx2, y + 1), head2, font=f_h, fill=INK)
            f_f, fact2 = fit(d, fact, FR, 11, tw, min_size=10)
            d.text((tx2, y + 16), fact2, font=f_f, fill=GRAY)
            y += row_h

# ---- footer 1000-1024 ----
d.line([16, 1000, W - 16, 1000], fill=LIGHT, width=1)
f_ft = font(FR, 10)
d.text(((W - d.textlength("Compiled from wire reports  •  Every story dated 29 November 2026",
                          font=f_ft)) / 2, 1007),
       "Compiled from wire reports  •  Every story dated 29 November 2026",
       font=f_ft, fill=GRAY)

img.save(OUT, "PNG", optimize=True)
print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")
print("stories:", n_stories, "regions:", n_regions)
