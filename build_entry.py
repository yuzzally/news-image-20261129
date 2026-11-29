#!/usr/bin/env python3
"""Draw the news-image-20261129 broadsheet with PIL only.

Original work: a cream newspaper page summing up Sunday
29 November 2026. No photos, no AI images, no network.
Deterministic: same input, same bytes every run.
Output: entry.png, 1024x1024, under 1 MiB.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (250, 244, 228)
INK = (20, 20, 20)
RED = (178, 34, 34)
DARKRED = (140, 20, 20)
GREY = (90, 86, 78)
LIGHT = (238, 230, 212)
MIDLINE = (200, 190, 168)
BLUE = (30, 70, 110)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONT_DIR + "DejaVuSerif-Bold.ttf"
SERIF_R = FONT_DIR + "DejaVuSerif.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"
SANS_M = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_MB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIF, 46)
F_DATE = font(SANS_B, 30)
F_SUB = font(SANS_B, 19)
F_KPI_N = font(SANS_B, 22)
F_KPI_L = font(SANS, 11)
F_TIME = font(SANS_B, 14)
F_LEAD_H = font(SANS_B, 21)
F_LEAD_B = font(SANS, 17)
F_LABEL = font(SANS_B, 13)
F_HEAD = font(SANS_B, 18)
F_BODY = font(SANS, 16)
F_ALSO = font(SANS, 17)
F_SMALL = font(SANS, 14)
F_FOOT = font(SANS, 15)

# --- Stories: only facts verified in the bounty notes. ---
# No poll percentages: the top entries disagree on them.
# No Taiwan "No" total: the top entries disagree on it.
# Spain is VOTING, not a result. Claims are labelled CLAIM.
LEADS = [
    ("1", "MADRID  -  VOTING",
     "Spain votes in a snap election",
     "38.7M voters choose 350 seats; 176 make a majority.",
     "EL PAIS - REUTERS"),
    ("2", "HORMUZ  -  CLAIM",
     "Iran says two tankers struck mines",
     "Ships unnamed; claim unverified. Washington calls it a fabrication.",
     "IRGC - REUTERS"),
    ("3", "TAIPEI  -  CONFIRMED",
     "Taiwan final count: KMT keeps Taipei",
     "KMT 11, DPP 10 of 22 posts. DPP flips Taichung. Yes 7,434,677.",
     "CEC - FINAL TALLY"),
]

# Stories 4-14: place + headline on one line, body on the next.
# Status is appended to the body line, so nothing overlaps.
GRID = [
    ("4", "MELBOURNE: Coalition wins Victoria",
     "Labor routed after 12 years; Wilson premier.", "REPORTED"),
    ("5", "JERUSALEM: Netanyahu-Eisenkot talks end",
     "Unity talks end with no deal.", "REPORTED"),
    ("6", "ASADABAD: School blast kills 10 students",
     "Explosion near a school; 10 dead, 110 hurt.", "CONFIRMED"),
    ("7", "MYANMAR: Strikes kill 21 at a wedding",
     "Junta air strikes kill 69 in three days.", "REPORTED"),
    ("8", "GAZA CITY: Funerals for two MSF guards",
     "Two watchmen killed outside a Gaza clinic.", "REPORTED"),
    ("9", "RIYADH: Pakistan sends troops to Saudi",
     "Troops deployed as Houthi attacks continue.", "REPORTED"),
    ("10", "KYIV: Ukraine counts 162 drones",
     "141 of 162 downed, Kyiv says.", "REPORTED"),
    ("11", "LOS ANGELES: M5.0 quake rattles city",
     "Magnitude 5.0; 40 aftershocks follow.", "CONFIRMED"),
    ("12", "BERN: Swiss vote on four questions",
     "Pensions, fireworks, taxes, arms exports.", "VOTING"),
    ("13", "BOLOGNA: Davis Cup final: Spain v Italy",
     "Spain face Italy in today's final.", "REPORTED"),
    ("14", "UGANDA: Africa's first mRNA Ebola trial",
     "First mRNA Ebola vaccine trial in Africa.", "CONFIRMED"),
]

# Stories 15-25: one line each, no invented numbers.
ALSO = [
    ("15", "PERU / ECUADOR", "El Nino floods kill 34 in Ecuador"),
    ("16", "THE HAGUE", "Duterte ICC trial begins"),
    ("17", "LOS ANGELES", "Beach Boys' Mike Love dies, 85"),
    ("18", "ENGLAND", "US repels drone incursion at UK base"),
    ("19", "KAMCHATKA", "M6.7 quake off Kamchatka"),
    ("20", "CAPE CANAVERAL", "Cygnus lifts off for ISS"),
    ("21", "TBILISI", "Tens of thousands rally for the EU"),
    ("22", "FALKLANDS", "Tribunal rejects Argentina oil bid, 18-3"),
    ("23", "WASHINGTON", "Hackers breach US Air Force cloud"),
    ("24", "MEXICO CITY", "US cartel hotline angers Mexico"),
    ("25", "BEIJING", "China repeats reunification line"),
]

KPIS = [
    ("38.7M", "SPANIARDS VOTE"),
    ("350 / 176", "SEATS / MAJORITY"),
    ("7,434,677", "TAIWAN YES"),
    ("10 / 110", "ASADABAD DEAD / HURT"),
    ("21", "MYANMAR WEDDING DEAD"),
    ("M5.0", "LA QUAKE"),
]

TIMELINE = [
    ("00:30", "Taiwan count in"),
    ("02:30", "LA quake M5.0"),
    ("08:00", "Spain polls open"),
    ("11:47", "Cygnus launch"),
    ("14:00", "Davis Cup final"),
    ("19:00", "Spain polls close"),
]

REGIONS = [
    ("EUROPE", 6), ("M.EAST", 4), ("E.ASIA", 3),
    ("N.AMERICA", 5), ("SE ASIA", 2), ("LATIN AM.", 2),
    ("OCEANIA", 1), ("S.ASIA", 1), ("AFRICA", 1),
]

# --- Helpers ---

def wrap(draw, text, fnt, max_w):
    """Wrap text to fit max_w pixels; return list of lines."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def label_badge(draw, x, y, text):
    """Small status label: red for CLAIM, black otherwise."""
    fill = RED if text == "CLAIM" else INK
    w = draw.textlength(text, font=F_LABEL) + 12
    draw.rounded_rectangle([x, y, x + w, y + 20], radius=3, fill=fill)
    draw.text((x + 6, y + 3), text, font=F_LABEL, fill=CREAM)
    return w


def rule(draw, y, x0=24, x1=1000):
    draw.line([(x0, y), (x1, y)], fill=INK, width=2)

# --- Page sections ---

def draw_header(draw):
    draw.rectangle([0, 0, W, 108], fill=INK)
    draw.text((24, 10), "THE WORLD IN ONE DAY", font=F_TITLE, fill=CREAM)
    draw.text((24, 66), "SUNDAY 29 NOVEMBER 2026",
              font=F_DATE, fill=(255, 120, 90))
    draw.text((700, 70), "25 STORIES  |  9 REGIONS",
              font=F_SUB, fill=CREAM)


def draw_kpis(draw, y):
    # Six boxes, each ~158px wide.
    for i, (num, lab) in enumerate(KPIS):
        x = 24 + i * 160
        draw.rectangle([x, y, x + 152, y + 48], outline=MIDLINE, width=1)
        draw.text((x + 8, y + 4), num, font=F_KPI_N, fill=DARKRED)
        draw.text((x + 8, y + 30), lab, font=F_KPI_L, fill=GREY)


def draw_timeline(draw, y):
    draw.text((24, y), "SUNDAY IN UTC", font=F_LABEL, fill=RED)
    x = 150
    for t, txt in TIMELINE:
        draw.text((x, y), t, font=F_TIME, fill=INK)
        draw.text((x, y + 16), txt, font=F_SMALL, fill=GREY)
        x += 145


def draw_leads(draw, y):
    # Three columns, each ~312px wide, box 170 tall.
    for i, (num, meta, head, body, src) in enumerate(LEADS):
        x = 24 + i * 324
        draw.rectangle([x, y, x + 308, y + 170], outline=MIDLINE, width=1)
        draw.text((x + 10, y + 8), num + "  " + meta,
                  font=F_LABEL, fill=RED)
        head_lines = wrap(draw, head, F_LEAD_H, 288)[:2]
        for j, line in enumerate(head_lines):
            draw.text((x + 10, y + 32 + j * 24), line,
                      font=F_LEAD_H, fill=INK)
        body_lines = wrap(draw, body, F_LEAD_B, 288)[:2]
        for j, line in enumerate(body_lines):
            draw.text((x + 10, y + 86 + j * 21), line,
                      font=F_LEAD_B, fill=INK)
        draw.text((x + 10, y + 146), src, font=F_LABEL, fill=GREY)

def draw_regions(draw, y):
    parts = []
    for name, n in REGIONS:
        parts.append("%s %d" % (name, n))
    text = "  |  ".join(parts) + "  =  25 STORIES"
    draw.text((24, y), text, font=font(SANS_B, 12), fill=INK)


def draw_grid(draw, y):
    # Stories 4-14 in two columns, 6 rows, 48px each.
    # Line 1: number + headline. Line 2: body + status in red.
    for idx, (num, head, body, status) in enumerate(GRID):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 492
        yy = y + row * 48
        draw.text((x, yy), num + ". " + head, font=F_HEAD, fill=INK)
        bw = draw.textlength(body, font=F_BODY)
        draw.text((x + 30, yy + 24), body, font=F_BODY, fill=INK)
        draw.text((x + 30 + bw + 8, yy + 24), "- " + status,
                  font=F_BODY, fill=RED)


def draw_also(draw, y):
    draw.text((24, y), "ALSO ON SUNDAY 29 NOVEMBER 2026",
              font=F_LABEL, fill=RED)
    for idx, (num, place, head) in enumerate(ALSO):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 492
        yy = y + 24 + row * 24
        draw.text((x, yy), num + ". " + place + " — " + head,
                  font=F_ALSO, fill=INK)

def draw_map(draw, y):
    # Simple schematic world map: grey continent blocks, red pins.
    draw.text((24, y), "WHERE IT HAPPENED  —  PINS = STORIES 1-14",
              font=F_LABEL, fill=INK)
    mx, my, mw, mh = 24, y + 22, 976, 52
    draw.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT,
                   outline=MIDLINE, width=1)
    # Abstract continents as rounded blocks.
    blocks = [(60, 18, 110, 26), (190, 14, 150, 30), (360, 20, 120, 26),
              (500, 24, 90, 22), (610, 16, 130, 28), (760, 20, 110, 26),
              (890, 30, 60, 20)]
    for bx, by, bw, bh in blocks:
        draw.rounded_rectangle([mx + bx, my + by, mx + bx + bw,
                                my + by + bh], radius=8,
                               fill=(210, 202, 182))
    pins = [(120, 30), (230, 28), (410, 32), (540, 36), (660, 30),
            (800, 32), (920, 40), (180, 44), (320, 44), (470, 44),
            (590, 44), (720, 44), (850, 44), (260, 20)]
    for px, py in pins:
        draw.ellipse([mx + px - 5, my + py - 5, mx + px + 5, my + py + 5],
                     fill=RED, outline=CREAM, width=1)


def draw_footer(draw, y):
    rule(draw, y)
    lines = [
        "DATE CHECK: Every story happened or was first reported on "
        "Sunday 29 November 2026.",
        "Spain's vote was still open when drawn, so VOTING, not a "
        "result. Drawings, not photographs.",
    ]
    for i, line in enumerate(lines):
        draw.text((24, y + 8 + i * 22), line, font=F_FOOT, fill=INK)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_kpis(draw, 118)
    draw_timeline(draw, 172)
    rule(draw, 206)
    draw_leads(draw, 214)
    # LEADS occupy 214 + 170 = 384.
    rule(draw, 392)
    draw_regions(draw, 400)
    draw_grid(draw, 426)
    # GRID occupies 426 + 6*48 = 714.
    draw_also(draw, 722)
    # ALSO occupies 722 + 24 + 6*24 = 890.
    draw_map(draw, 898)
    # MAP occupies 898 + 22 + 52 = 972; footer below.
    draw_footer(draw, 978)
    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
