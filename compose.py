#!/usr/bin/env python3
"""Compose the 29 Nov 2026 world-news front page (1024x1024) for make.fun news-image-20261129.

v2 — three-tier visual hierarchy, per the user's direction:
  TIER 1 (especially major): Spain votes — one story, full-width photo banner,
    largest headline, top of the page.
  TIER 2 (major): Hormuz tankers, Taiwan count, Myanmar strikes — three stories,
    medium image panels with a bold headline + one-line caption each.
  TIER 3 (ordinary): 18 remaining dated stories in a small text grid at the bottom.
Size, position and image-vs-text all follow the tier, so the reader sees at a
glance what matters most. All text rendered with PIL; photos are AI-generated
scenes with no text baked in. All stories verified from wire/news reports,
all dated 29 Nov 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
OUT = os.path.join(BASE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 242, 232)
INK = (20, 20, 20)
GRAY = (85, 85, 85)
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


def crop_to(im, w, h, y0):
    """Crop a horizontal band starting at y0, resized to (w, h)."""
    iw, ih = im.size
    ch = int(iw * h / w)
    y0 = max(0, min(y0, ih - ch))
    return im.crop((0, y0, iw, y0 + ch)).resize((w, h), Image.LANCZOS)


# ---------------- data: every story verified from wire/news reports, all 29 Nov 2026 ----
# Tier 1: the lead story (photo banner)
LEAD = {
    "tag": "LEAD STORY — MADRID",
    "headline": "SPAIN VOTES",
    "sub": "Snap election: the right seeks an end to Sánchez's eight years — 39m voters, 350 seats",
    "img": "media-generation-spain-vote-0-6adcee2e-a615-410d-850b-19ee8f5bd1b7.webp",
    "crop_y": 620,
}

# Tier 2: three major stories with image panels
PANELS = [
    {
        "region": "MIDDLE EAST", "color": (185, 28, 28),
        "headline": "TANKERS ABLAZE IN HORMUZ",
        "caption": "Two tankers hit by mines in Hormuz",
        "img": "media-generation-hormuz-tankers-0-9432f641-12b7-4245-a9f4-f24e8830eab1.webp",
        "crop_y": 420,
    },
    {
        "region": "ASIA-PACIFIC", "color": (15, 118, 110),
        "headline": "TAIWAN FINAL COUNT",
        "caption": "KMT 11, DPP 10; nuclear vote passes",
        "img": "media-generation-taiwan-count-0-b9b1ac92-10ae-4eee-8372-fda5f22af367.webp",
        "crop_y": 150,
    },
    {
        "region": "ASIA-PACIFIC", "color": (15, 118, 110),
        "headline": "MYANMAR STRIKES KILL ~50",
        "caption": "Weekend strikes kill ~50; venue hit",
        "img": "media-generation-myanmar-strikes-0-98999168-867d-4d6d-a37a-63cdc0c48fe3.webp",
        "crop_y": 250,
    },
]

# Tier 3: remaining dated stories, small text grid (3 columns)
REGIONS = [
    ("EUROPE", (29, 78, 216), [
        ("Swiss vote on loosening arms-export rules",
         "Referendum; export curbs set to ease"),
        ("Tbilisi marks 2 years of pro-EU rallies",
         "Thousands rally in Georgia's capital"),
    ]),
    ("MIDDLE EAST", (185, 28, 28), [
        ("Netanyahu offers Eisenkot PM-first rotation",
         "Unity talks open in Tel Aviv"),
        ("Saudi strikes Houthis; missiles downed",
         "Strikes answer attacks on Riyadh"),
        ("Pakistan sends troops to Saudi Arabia",
         "Deployment under defence pact"),
    ]),
    ("UKRAINE", (194, 65, 12), [
        ("Zelenskyy offers front-line ceasefire",
         "Kyiv calls it 'a very big compromise'"),
    ]),
    ("ASIA-PACIFIC", (15, 118, 110), [
        ("Afghan school blast kills 10 pupils",
         "110 wounded in Asadabad, Kunar"),
        ("Kamchatka quake: magnitude 6.2",
         "Tremor strikes Russia's far east"),
        ("Duterte ICC trial opens in The Hague",
         "Ex-president, 81, faces charges"),
    ]),
    ("AFRICA", (21, 128, 61), [
        ("Uganda starts Africa-first Ebola trial",
         "Trial targets Bundibugyo strain"),
        ("Nigeria eyes $8tn halal economy role",
         "Abuja seeks livestock export lead"),
    ]),
    ("WORLD", (71, 85, 105), [
        ("UN expert in Mexico after entry denied",
         "Albanese barred by Costa Rica"),
    ]),
    ("AMERICAS", (124, 58, 237), [
        ("US cartel tip line angers Mexico",
         "DEA hotline called 'interference'"),
        ("El Niño floods kill 34 in Ecuador",
         "Rains flood Peru and Ecuador coasts"),
    ]),
    ("ECONOMY", (55, 65, 81), [
        ("Tribunal rejects Argentina's Sea Lion bid",
         "ITLOS votes 18–3; project goes ahead"),
        ("Holiday online sales hit $82.5bn",
         "Spending climbs despite inflation"),
    ]),
    ("SCIENCE & TECH", (67, 56, 202), [
        ("NASA sends crop rig to space station",
         "Ohalo III flies on NG-25 at 10:47 ET"),
    ]),
    ("SPORT", (22, 101, 52), [
        ("Spain reach Davis Cup final, 2-0",
         "Spain into the Davis Cup final"),
    ]),
]

COLUMNS = [
    ["EUROPE", "MIDDLE EAST", "UKRAINE"],
    ["ASIA-PACIFIC", "AFRICA", "WORLD"],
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

STATS = [
    ("39M", "Spaniards vote"),
    ("2M", "barrels ablaze"),
    ("173", "votes in Yunlin"),
    ("34", "dead in Ecuador"),
]

# map dots as fractions of the 1500x740 Robinson map
MAP_DOTS = [
    (0.465, 0.36), (0.478, 0.27), (0.557, 0.455), (0.585, 0.50),
    (0.605, 0.49), (0.545, 0.29), (0.735, 0.50), (0.695, 0.54),
    (0.635, 0.43), (0.815, 0.28), (0.55, 0.63), (0.225, 0.54),
    (0.295, 0.55), (0.265, 0.64), (0.465, 0.28),
]

# ---------------- canvas ----
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# masthead 0-58
d.rectangle([0, 0, W, 4], fill=RED)
f_title, _ = fit(d, "THE WORLD IN ONE DAY", FB, 40, 560)
d.text((16, 10), "THE WORLD IN ONE DAY", font=f_title, fill=INK)
f_date = font(FB, 25)
d.text((W - 16 - d.textlength("SUNDAY, 29 NOVEMBER 2026", font=f_date), 8),
       "SUNDAY, 29 NOVEMBER 2026", font=f_date, fill=RED)
n_stories = 1 + len(PANELS) + sum(len(s) for _, _, s in REGIONS)
n_regions = len(REGIONS)
masthead_sub = f"{n_stories} STORIES  •  {n_regions} REGIONS  •  ALL DATED 29 NOV 2026"
f_sub = font(FR, 13)
d.text((W - 16 - d.textlength(masthead_sub, font=f_sub), 38),
       masthead_sub, font=f_sub, fill=GRAY)
d.line([16, 58, W - 16, 58], fill=INK, width=2)

# timeline 64-112
d.text((16, 64), "TIMELINE — SUNDAY 29 NOV 2026  (UTC)", font=font(FB, 11), fill=GRAY)
ax_y, ax0, ax1 = 84, 16, W - 16
d.line([ax0, ax_y, ax1, ax_y], fill=(120, 120, 120), width=2)
for h in range(0, 25, 4):
    x = ax0 + (ax1 - ax0) * h / 24
    d.line([x, ax_y - 4, x, ax_y + 4], fill=(120, 120, 120), width=2)
    t = f"{h:02d}:00"
    d.text((x - d.textlength(t, font=font(FR, 9)) / 2, ax_y + 7), t,
           font=font(FR, 9), fill=GRAY)
for h, _ in TIMELINE:
    x = ax0 + (ax1 - ax0) * h / 24
    d.ellipse([x - 5, ax_y - 5, x + 5, ax_y + 5], fill=RED, outline=(255, 255, 255), width=1)
legend = "  •  ".join(f"{int(h):02d}:{round((h % 1) * 60):02d} {label}" for h, label in TIMELINE)
f_leg, legend = fit(d, legend, FR, 11, W - 32, min_size=10)
d.text((16, 98), legend, font=f_leg, fill=INK)

# ---- TIER 1: full-width photo banner 118-360 ----
hero = Image.open(os.path.join(ASSETS, LEAD["img"])).convert("RGB")
hero = crop_to(hero, W, 242, LEAD["crop_y"])
img.paste(hero, (0, 118))
# bottom gradient for text
grad = Image.new("L", (1, 110))
grad.putdata([int(255 * (i / 109) ** 1.5) for i in range(110)])
grad = grad.resize((W, 110))
black = Image.new("RGB", (W, 110), (0, 0, 0))
img.paste(black, (0, 250), grad)
d = ImageDraw.Draw(img)
d.rectangle([16, 126, 16 + d.textlength(LEAD["tag"], font=font(FB, 12)) + 16, 148], fill=RED)
d.text((24, 130), LEAD["tag"], font=font(FB, 12), fill=(255, 255, 255))
f_hero, _ = fit(d, LEAD["headline"], FB, 62, 700)
d.text((16, 258), LEAD["headline"], font=f_hero, fill=(255, 255, 255))
f_hsub, hsub = fit(d, LEAD["sub"], FR, 18, W - 32)
d.text((16, 326), hsub, font=f_hsub, fill=(255, 255, 255))

# ---- TIER 2: three image panels 368-586 ----
d.text((16, 368), "THE BIG STORIES — 29 NOV", font=font(FB, 12), fill=GRAY)
PW, GAP = 321, 14
px = [16, 16 + PW + GAP, 16 + 2 * (PW + GAP)]
for i, p in enumerate(PANELS):
    x = px[i]
    # region tag bar
    d.rectangle([x, 388, x + PW, 406], fill=p["color"])
    d.text((x + 8, 390), f"{p['region']}  ·  29 NOV", font=font(FB, 12), fill=(255, 255, 255))
    # image
    pim = Image.open(os.path.join(ASSETS, p["img"])).convert("RGB")
    pim = crop_to(pim, PW, 136, p["crop_y"])
    img.paste(pim, (x, 406))
    # headline + one-line caption
    f_ph, head = fit(d, p["headline"], FB, 17, PW, min_size=13)
    d.text((x, 546), head, font=f_ph, fill=INK)
    f_pc, cap = fit(d, p["caption"], FR, 13, PW, min_size=11)
    d.text((x, 568), cap, font=f_pc, fill=GRAY)

# ---- map band 594-678 ----
d.text((16, 594), "WHERE IT HAPPENED", font=font(FB, 11), fill=GRAY)
world = Image.open(os.path.join(ASSETS, "world-map.png")).convert("RGBA")
card = Image.new("RGB", (232, 72), (255, 255, 255))
wm = world.resize((224, 110), Image.LANCZOS)
card.paste(wm, (4, -19))
md = ImageDraw.Draw(card)
for fx, fy in MAP_DOTS:
    x, y = 4 + fx * 224, -19 + fy * 110
    md.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED, outline=(255, 255, 255), width=1)
d.rectangle([16, 606, 16 + 232, 606 + 72], outline=(180, 175, 165), width=1)
img.paste(card, (16, 606))
# stats, right of map
sx = 268
sw = (W - 16 - sx) // 4
for i, (num, lab) in enumerate(STATS):
    x0 = sx + i * sw
    d.line([x0, 614, x0, 672], fill=(200, 195, 185), width=1)
    f_num, _ = fit(d, num, FB, 26, sw - 16)
    d.text((x0 + 10, 612), num, font=f_num, fill=RED)
    f_lab, lab2 = fit(d, lab, FR, 11, sw - 20)
    d.text((x0 + 10, 644), lab2, font=f_lab, fill=INK)
    d.text((x0 + 10, 660), "29 NOV 2026", font=font(FB, 10), fill=GRAY)
d.line([16, 686, W - 16, 686], fill=(200, 195, 185), width=1)

# ---- TIER 3: small text grid 694-1004 ----
GY0 = 694
col_x = [16, 350, 684]
col_w = 322
region_map = {name: (color, stories) for name, color, stories in REGIONS}
for ci, col in enumerate(COLUMNS):
    x = col_x[ci]
    y = GY0
    for rname in col:
        color, stories = region_map[rname]
        d.rectangle([x, y, x + col_w, y + 20], fill=color)
        d.text((x + 8, y + 3), f"{rname}  ·  29 NOV", font=font(FB, 12), fill=(255, 255, 255))
        cnt = str(len(stories))
        d.text((x + col_w - 8 - d.textlength(cnt, font=font(FB, 12)), y + 3), cnt,
               font=font(FB, 12), fill=(255, 255, 255))
        y += 20 + 4
        for head, fact in stories:
            f_h, head2 = fit(d, head, FB, 15, col_w, min_size=12)
            d.text((x, y), head2, font=f_h, fill=INK)
            y += 18
            f_f, fact2 = fit(d, f"29 NOV · {fact}", FR, 11, col_w, min_size=10)
            d.text((x, y), fact2, font=f_f, fill=GRAY)
            y += 14 + 3
        y += 5

# footer
d.line([16, 1010, W - 16, 1010], fill=(200, 195, 185), width=1)
f_ft = font(FR, 10)
d.text(((W - d.textlength("Compiled from wire reports  •  Every story dated 29 November 2026", font=f_ft)) / 2, 1013),
       "Compiled from wire reports  •  Every story dated 29 November 2026", font=f_ft, fill=GRAY)

img.save(OUT, "PNG", optimize=True)
print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")
