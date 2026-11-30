#!/usr/bin/env python3
"""Draw the news-image-20261129 v2 broadsheet with PIL only.

Original work: a cream newspaper page summing up Sunday
29 November 2026. No photos, no AI images, no network.
Deterministic: same input, same bytes every run.
Output: entry.png, 1024x1024, under 1 MiB.

v2 vs v1: 48 stories (was 25), 12 regions (was 9), three drawn
scenes in the lead panels, results now in for Spain, Switzerland
and the Davis Cup (v1 drew them as still voting / still to play).
Every story was checked against news reported on 29 Nov 2026;
contested numbers are either dropped or labelled CLAIM.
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
SKY = (190, 215, 230)
SEA = (70, 110, 150)
SAND = (222, 208, 180)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"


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
F_HEAD = font(SANS_B, 17)
F_BODY = font(SANS, 15)
F_ALSO = font(SANS, 14)
F_SMALL = font(SANS, 13)
F_FOOT = font(SANS, 14)
F_REG = font(SANS_B, 11)

# --- Stories ---
# LEADS: (num, meta, headline, body). Status lives in the meta line.
LEADS = [
    ("1", "MADRID  -  CONFIRMED",
     "Spain swings right: PP and Vox win majority",
     "PP 134, Vox 52, PSOE 116; bloc 186. Sanchez concedes."),
    ("2", "HORMUZ  -  CLAIM",
     "Iran says two tankers struck mines",
     "Ships unnamed; claim unverified. Washington calls it a fabrication."),
    ("3", "TAIPEI  -  CONFIRMED",
     "Taiwan: KMT holds Taipei",
     "Yes 7,434,677; voters end nuclear-free policy."),
]

# GRID stories 4-19: (num, headline, body, status)
GRID = [
    ("4", "MELBOURNE: Coalition wins Victoria",
     "Labor routed after 12 years; Wilson premier.", "REPORTED"),
    ("5", "JERUSALEM: Netanyahu-Eisenkot talks end",
     "Unity talks end with no deal.", "REPORTED"),
    ("6", "ASADABAD: School blast kills 7 students",
     "Blast near a school; 7 dead, 90+ hurt.", "CONFIRMED"),
    ("7", "MYANMAR: Air raids kill at least 70",
     "Strikes hit a wedding; children among dead.", "REPORTED"),
    ("8", "GAZA CITY: First foreign peacekeepers",
     "Israel OKs pilot Gaza force deployment.", "REPORTED"),
    ("9", "RIYADH: Pakistan sends troops to Saudi",
     "Troops deployed as Houthi attacks continue.", "REPORTED"),
    ("10", "KYIV: Russia fires 162 drones",
     "74 jet-powered, Kyiv says; at least 4 killed.", "REPORTED"),
    ("11", "LOS ANGELES: M5.0 quake rattles city",
     "Magnitude 5.0; 40 aftershocks follow.", "CONFIRMED"),
    ("12", "BERN: Swiss vote on four questions",
     "Fireworks yes 59.8%; arms eased 54.3%.", "CONFIRMED"),
    ("13", "BOLOGNA: Italy win 4th Davis Cup in a row",
     "Italy beat Spain 2-1; doubles decide it.", "CONFIRMED"),
    ("14", "UGANDA: Africa's first mRNA Ebola trial",
     "First mRNA Ebola vaccine trial in Africa.", "CONFIRMED"),
    ("15", "ABU DHABI: Artemis win SailGP Grand Final",
     "Swedes take $2m title in debut season.", "CONFIRMED"),
    ("16", "ASTANA: Kazakhstan votes in snap poll",
     "Local council vote; turnout 58.6%.", "REPORTED"),
    ("17", "GENEVA: Gukesh-Sindarov draw again",
     "4th straight draw in world chess title match.", "REPORTED"),
    ("18", "CRETE: 2,000 migrants reach island",
     "By boat since Friday; 1,000+ rescued.", "REPORTED"),
    ("19", "WASHINGTON: Hackers breach USAF cloud",
     "Cloud One breach reported; scope unclear.", "REPORTED"),
]

# ALSO stories 20-48: (num, place, headline). One short line each.
ALSO = [
    ("20", "LIMA", "El Nino floods kill 34 in Ecuador"),
    ("21", "THE HAGUE", "Duterte ICC trial begins"),
    ("22", "LA", "Beach Boys' Mike Love dies, 85"),
    ("23", "ENGLAND", "US troops repel drone swarm"),
    ("24", "KAMCHATKA", "M6.7 quake off Kamchatka"),
    ("25", "CAPE CANAVERAL", "Cygnus lifts off for ISS"),
    ("26", "TBILISI", "Thousands rally for the EU"),
    ("27", "FALKLANDS", "Argentina oil bid fails, 18-3"),
    ("28", "MEXICO", "US cartel hotline angers Mexico"),
    ("29", "BEIJING", "China repeats reunification line"),
    ("30", "TEHRAN", "Rial passes 3m to the dollar"),
    ("31", "BAGHDAD", "Iraq restarts Kirkuk pipeline"),
    ("32", "ISTANBUL", "Thousands rally vs poverty"),
    ("33", "KHARTOUM", "Drones kill 14 in Kordofan"),
    ("34", "JUBA", "S. Sudan enrols voters for first poll"),
    ("35", "TAIPEI", "DPP flips Taichung in local vote"),
    ("36", "WASHINGTON", "Bitcoin ETFs lose $5.5bn"),
    ("37", "GENEVA", "Measles deaths hit historic low"),
    ("38", "WASHINGTON", "Two jets collide at airport"),
    ("39", "WASHINGTON", "Army fields Dark Eagle"),
    ("40", "TASHKENT", "Uzbek gas output down 16%"),
    ("41", "BEIJING", "Pakistan astronaut returns"),
    ("42", "SEATTLE", "Amazon strike in 20 countries"),
    ("43", "OSLO", "Norse Atlantic files Chapter 11"),
    ("44", "SANA'A", "Houthis vow to hit Saudi ports"),
    ("45", "WASHINGTON", "SpaceX denies Starlink"),
    ("46", "BERLIN", "Black ice alert on Advent"),
    ("47", "SYDNEY", "Bondi hero wins bravery award"),
    ("48", "KYIV", "Ukraine hits Russian oil sites"),
]

KPIS = [
    ("186", "SPAIN RIGHT-BLOC SEATS"),
    ("~80%", "SPAIN TURNOUT, RECORD"),
    ("7,434,677", "TAIWAN YES"),
    ("70+", "MYANMAR RAID DEAD"),
    ("59.8%", "SWISS FIREWORKS YES"),
    ("2,000", "MIGRANTS REACH CRETE"),
]

TIMELINE = [
    ("00:30", "Taiwan count"),
    ("02:30", "LA quake M5.0"),
    ("08:00", "Spain votes"),
    ("11:47", "Cygnus lifts off"),
    ("14:55", "Swiss results"),
    ("15:44", "Kazakh vote"),
    ("19:00", "Spain closes"),
    ("22:00", "Italy win Cup"),
]

REGIONS = [
    ("EUROPE", 10), ("E. EUROPE", 3), ("M. EAST", 8), ("E. ASIA", 4),
    ("S. ASIA", 3), ("SE ASIA", 2), ("C. ASIA", 2), ("OCEANIA", 2),
    ("N. AMERICA", 8), ("LATIN AM.", 1), ("S. AMERICA", 2), ("AFRICA", 3),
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


def rule(draw, y, x0=24, x1=1000):
    draw.line([(x0, y), (x1, y)], fill=INK, width=2)


# --- Drawn scenes (simple geometric drawings, no text) ---

def scene_spain(draw, x, y, w, h):
    # Ballot box under a red-yellow-red stripe, ballot going in.
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + h - 12, x + w, y + h], fill=SAND)
    # Flag stripe across the top.
    draw.rectangle([x, y, x + w, y + 5], fill=RED)
    draw.rectangle([x, y + 5, x + w, y + 10], fill=(255, 210, 60))
    draw.rectangle([x, y + 10, x + w, y + 15], fill=RED)
    # Ballot box.
    bx, by = x + w // 2 - 34, y + h - 34
    draw.rectangle([bx, by, bx + 68, y + h - 12], fill=INK)
    draw.rectangle([bx - 4, by - 6, bx + 72, by], fill=INK)
    # Ballot paper sliding into the slot.
    draw.polygon([(bx + 18, by - 6), (bx + 44, by - 6),
                  (bx + 50, by - 26), (bx + 24, by - 26)], fill=CREAM)
    draw.line([(bx + 24, by - 20), (bx + 44, by - 20)], fill=RED, width=2)
    draw.line([(bx + 24, by - 15), (bx + 40, by - 15)], fill=GREY, width=2)
    # Sun.
    draw.ellipse([x + 14, y + 20, x + 30, y + 36], fill=(255, 210, 60))


def scene_hormuz(draw, x, y, w, h):
    # Tanker on a blue strait, a spiked mine beside it, smoke above.
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + h * 2 // 3, x + w, y + h], fill=SEA)
    # Smoke plume.
    for cx, cy, r in [(x + 200, y + 10, 9), (x + 212, y + 16, 11),
                      (x + 224, y + 8, 8)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 120, 120))
    # Tanker hull and superstructure.
    hx, hy = x + 20, y + h - 26
    draw.polygon([(hx, hy), (hx + 190, hy), (hx + 178, hy + 14),
                  (hx + 12, hy + 14)], fill=(40, 40, 40))
    draw.rectangle([hx + 140, hy - 14, hx + 178, hy], fill=CREAM)
    draw.rectangle([hx + 150, hy - 22, hx + 162, hy - 14], fill=RED)
    # Spiked mine in the water ahead of the ship.
    mx, my = x + w - 52, y + h - 16
    draw.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=INK)
    for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12),
                   (-9, -9), (9, -9), (-9, 9), (9, 9)]:
        draw.line([(mx, my), (mx + dx, my + dy)], fill=INK, width=2)
    # Wake lines.
    draw.line([(hx, hy + 18), (hx + 60, hy + 18)], fill=CREAM, width=2)
    draw.line([(hx + 80, hy + 22), (hx + 130, hy + 22)], fill=CREAM, width=2)


def scene_taiwan(draw, x, y, w, h):
    # Ballot box with a blue canton and white sun, checked ballot.
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + h - 12, x + w, y + h], fill=SAND)
    # Blue canton with white sun (top-left corner of the panel).
    draw.rectangle([x + 12, y + 8, x + 52, y + 40], fill=BLUE)
    draw.ellipse([x + 24, y + 16, x + 40, y + 32], fill=CREAM)
    for a in range(0, 360, 30):
        import math
        r1, r2 = 10, 14
        cx, cy = x + 32, y + 24
        x1 = cx + r1 * math.cos(math.radians(a))
        y1 = cy + r1 * math.sin(math.radians(a))
        x2 = cx + r2 * math.cos(math.radians(a))
        y2 = cy + r2 * math.sin(math.radians(a))
        draw.line([(x1, y1), (x2, y2)], fill=CREAM, width=2)
    # Ballot box.
    bx, by = x + w // 2 - 10, y + h - 34
    draw.rectangle([bx, by, bx + 68, y + h - 12], fill=INK)
    draw.rectangle([bx - 4, by - 6, bx + 72, by], fill=INK)
    # Checked ballot paper.
    draw.polygon([(bx + 18, by - 6), (bx + 44, by - 6),
                  (bx + 50, by - 26), (bx + 24, by - 26)], fill=CREAM)
    draw.line([(bx + 26, by - 16), (bx + 32, by - 10),
               (bx + 44, by - 24)], fill=(30, 120, 50), width=3)


SCENES = [scene_spain, scene_hormuz, scene_taiwan]

# --- Page sections ---


def draw_header(draw):
    draw.rectangle([0, 0, W, 104], fill=INK)
    draw.text((24, 8), "THE WORLD IN ONE DAY", font=F_TITLE, fill=CREAM)
    draw.text((24, 62), "SUNDAY 29 NOVEMBER 2026",
              font=F_DATE, fill=(255, 120, 90))
    draw.text((700, 66), "48 STORIES  |  12 REGIONS",
              font=F_SUB, fill=CREAM)


def draw_kpis(draw, y):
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
        x += 104


def draw_leads(draw, y):
    # Three columns, each ~308px wide, box 176 tall, scene on top.
    for i, (num, meta, head, body) in enumerate(LEADS):
        x = 24 + i * 324
        draw.rectangle([x, y, x + 308, y + 176], outline=MIDLINE, width=1)
        SCENES[i](draw, x + 8, y + 8, 292, 48)
        draw.text((x + 10, y + 62), num + "  " + meta,
                  font=F_LABEL, fill=RED)
        head_lines = wrap(draw, head, F_LEAD_H, 288)[:2]
        for j, line in enumerate(head_lines):
            draw.text((x + 10, y + 82 + j * 23), line,
                      font=F_LEAD_H, fill=INK)
        body_lines = wrap(draw, body, F_LEAD_B, 288)[:2]
        for j, line in enumerate(body_lines):
            draw.text((x + 10, y + 130 + j * 20), line,
                      font=F_LEAD_B, fill=INK)


def draw_regions(draw, y):
    parts = []
    for name, n in REGIONS:
        parts.append("%s %d" % (name, n))
    text = " · ".join(parts)
    draw.text((24, y), text, font=F_REG, fill=INK)


def draw_grid(draw, y):
    # Stories 4-19 in two columns, 8 rows, 40px each.
    # Line 1: number + headline. Line 2: body + status in red.
    for idx, (num, head, body, status) in enumerate(GRID):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 492
        yy = y + row * 40
        draw.text((x, yy), num + ". " + head, font=F_HEAD, fill=INK)
        bw = draw.textlength(body, font=F_BODY)
        draw.text((x + 30, yy + 20), body, font=F_BODY, fill=INK)
        draw.text((x + 30 + bw + 8, yy + 20), "- " + status,
                  font=F_BODY, fill=RED)


def draw_also(draw, y):
    draw.text((24, y), "ALSO ON SUNDAY 29 NOVEMBER 2026",
              font=F_LABEL, fill=RED)
    for idx, (num, place, head) in enumerate(ALSO):
        col = idx % 3
        row = idx // 3
        x = 24 + col * 328
        yy = y + 24 + row * 20
        draw.text((x, yy), num + ". " + place + " - " + head,
                  font=F_ALSO, fill=INK)


def draw_footer(draw, y):
    rule(draw, y)
    lines = [
        "DATE CHECK: Every story happened or was first reported on "
        "Sunday 29 November 2026.",
        "Spain's result is the near-final count; the Hormuz mine claim is "
        "unverified; drone totals are claims. Drawings, not photographs.",
    ]
    for i, line in enumerate(lines):
        draw.text((24, y + 6 + i * 18), line, font=F_FOOT, fill=INK)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_kpis(draw, 112)
    draw_timeline(draw, 166)
    rule(draw, 206)
    draw_leads(draw, 212)
    # LEADS occupy 212 + 176 = 388.
    rule(draw, 394)
    draw_regions(draw, 400)
    draw_grid(draw, 422)
    # GRID occupies 422 + 8*40 = 742.
    draw_also(draw, 750)
    # ALSO occupies 750 + 24 + 10*20 = 974.
    draw_footer(draw, 980)
    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
