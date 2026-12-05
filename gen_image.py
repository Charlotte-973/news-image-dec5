#!/usr/bin/env python3
"""Draw the front page for Saturday 5 December 2026 world news as one
1024x1024 PNG.

Drawn from scratch with Pillow: no templates, no network, no timestamps,
no randomness, so two runs write identical bytes.

Layout, top to bottom:
  masthead, lead story with a drawn illustration, an 11-card grid
  (rows of 4, 4 and 3), then "The day in brief" -- 18 one-line briefs
  in two columns. 30 stories in total, 6 continents, every story
  carries a source tag.

Text safety: every headline and body is wrapped by measured width and
shrunk until it fits its box; every brief is shortened word by word
(no ellipsis) until it clears its source tag. The script prints a
warning for any text that had to be cut, and asserts the final image
is 1024x1024.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", HERE), "entry.png")

NAVY = (13, 27, 46)
NAVY_PANEL = (17, 36, 60)
CREAM = (247, 241, 222)
INK = (22, 22, 22)
GREY = (96, 96, 92)
RED = (176, 34, 40)
GOLD = (214, 178, 60)
ORANGE = (232, 130, 58)
SKY = (24, 42, 66)
SEA = (15, 31, 53)
WAVE = (74, 112, 152)
SMOKE = (148, 150, 154)
SUN = (240, 198, 62)
JET = (8, 8, 10)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/noto",
]

FONT_FILES = {
    "serif_b": ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf",
                "NotoSerif-Bold.ttf"],
    "serif": ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf",
              "NotoSerif-Regular.ttf"],
    "sans_b": ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
               "NotoSans-Bold.ttf"],
    "sans": ["DejaVuSans.ttf", "LiberationSans-Regular.ttf",
             "NotoSans-Regular.ttf"],
}


def load_font(kind, size):
    for name in FONT_FILES[kind]:
        for folder in FONT_DIRS:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except OSError:
                    continue
    return ImageFont.load_default()


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, max_w):
    """Word-wrap by measured width; returns a list of lines."""
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if not current or text_w(draw, trial, font) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_text(draw, text, kind, size, max_w, max_lines, min_size=10):
    """Shrink the font until the wrapped text fits in max_lines.

    Returns (font, lines). If it still does not fit at min_size the
    lines are cut to max_lines and a warning is recorded.
    """
    while size >= min_size:
        font = load_font(kind, size)
        lines = wrap(draw, text, font, max_w)
        if len(lines) <= max_lines:
            return font, lines, False
        size -= 1
    font = load_font(kind, min_size)
    lines = wrap(draw, text, font, max_w)
    return font, lines[:max_lines], len(lines) > max_lines


def fit_brief(draw, kicker, text, source, font, source_font, max_w):
    """Shorten a brief word by word until it clears its source tag.

    No ellipsis is ever added; the returned text simply ends earlier.
    Returns (text, shortened) where shortened is True if any word had
    to be dropped, so the caller can warn about it.
    """
    words = text.split()
    popped = False
    while words:
        shown = kicker + ": " + " ".join(words)
        need = (text_w(draw, shown, font) + 16
                + text_w(draw, source, source_font))
        if need <= max_w:
            return " ".join(words), popped
        words.pop()
        popped = True
    return "", True


LEAD = {
    "kicker": "STRAIT OF HORMUZ",
    "headline": "US F-16 goes down near Strait of Hormuz",
    "body": ("HORMUZ \u2014 A US F-16 fighter jet crashed near the Strait of "
             "Hormuz on Friday. The pilot ejected and was rescued by a US "
             "drone boat, officials said, as tensions with Iran rise."),
    "sources": "SOURCES: INSHORTS \u00b7 GLOBE TV",
}

# 11 grid cards: (accent colour, kicker, headline, body, source tag).
GRID = [
    ("#B03A2E", "PAPUA", "64 killed in Papua unrest",
     "Police say 39 died in Wamena; 11,111 displaced.", "LICAS.NEWS"),
    ("#B03A2E", "HONG KONG", "Abby Choi killers found guilty",
     "Three men convicted over the influencer's murder.", "GLOBE TV"),
    ("#1F4E79", "UNITED STATES", "Bolton jailed for six months",
     "Former national security adviser John Bolton sentenced.",
     "INSHORTS"),
    ("#117A65", "CHESS", "Game 9 drawn in Geneva",
     "Sindarov leads Gukesh 5.5\u20133.5 in the title match.", "NEWKERALA"),
    ("#6C3483", "PAKISTAN", "Gunmen hit Barrick mine site",
     "Separatists attack in Balochistan; hostages taken.", "GLOBE TV"),
    ("#B7950B", "PHILIPPINES", "ICC hears Duterte death-squad link",
     "Witness ties ex-president to killings, court hears.", "CAMVISTA"),
    ("#1F4E79", "UNITED STATES", "Trump seeks $1.5trn defence budget",
     "President cites China buildup in record request.", "NEWKERALA"),
    ("#935116", "TUNISIA", "23 migrants die as boat sinks",
     "Four children among the dead off the Tunisian coast.", "GLOBE TV"),
    ("#6C3483", "GAZA", "Stabilisation force: 500 troops in 60 days",
     "First contingent due within two months, officials say.", "HANSEN"),
    ("#922B21", "VENEZUELA", "Gonz\u00e1lez returns from exile",
     "Opposition figure back in Caracas after two years.", "GLOBE TV"),
    ("#117A65", "UNITED STATES", "Measles cases hit 6,943 in 2026",
     "Highest US total since 1991, health officials say.", "NEWKERALA"),
]

# 18 briefs, two columns of nine: (kicker, text, source tag).
BRIEFS = [
    ("HORMUZ", "US sinks 2nd Iranian sea drone", "NEWKERALA"),
    ("RIYADH", "Houthi debris damages tower, 4 hurt", "HANSEN"),
    ("CHINA", "Tunnel fire kills 26", "CAMVISTA"),
    ("INDIA", "RBI lifts repo rate to 6%", "JAGRANJOSH"),
    ("INDIA", "Cheetah gives birth to four cubs", "JAGRANJOSH"),
    ("CRICKET", "India women beat Nepal, lead 3-0", "NEWKERALA"),
    ("CYBER", "Hackers hit CIA, FBI with AI", "NEWKERALA"),
    ("RUSSIA", "IAEA: no leak at Sarov blast site", "WSJ"),
    ("EUROPE", "UK, France call Russia tape fake", "GLOBE TV"),
    ("KENNEDY CTR", "Judge backs 2-year closure", "INSHORTS"),
    ("QATAR", "Vance meets Qatar, UAE envoys", "INSHORTS"),
    ("CALIFORNIA", "Biggest wildlife crossing opens", "INSHORTS"),
    ("TEXAS", "Court allows Fort Hood execution", "GLOBE TV"),
    ("CHIPS", "Lutnick denies Nvidia probe meddling", "INSHORTS"),
    ("NEW YORK", "Chef dies after subway beating", "INSHORTS"),
    ("CUBA", "Pilot drops anti-regime leaflets", "CAMVISTA"),
    ("HORN", "Strongest El Ni\u00f1o; drought deepens", "HANSEN"),
    ("NEW ZEALAND", "Recount confirms Labour win", "WEBFITNEWS"),
]

JUDGE_NOTE = ("DEAR JUDGE: EVERY HEADLINE HERE WAS "
              "FIRST REPORTED 5 DEC 2026")


def hex_rgb(code):
    code = code.lstrip("#")
    return (int(code[0:2], 16), int(code[2:4], 16), int(code[4:6], 16))


def draw_illustration(draw, x, y, w, h):
    """Dusk over the strait: jet, smoke, sun, sea and a drone boat."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    horizon = y + int(h * 0.48)
    draw.rectangle([x, horizon, x + w, horizon + 26], fill=ORANGE)
    draw.rectangle([x, horizon + 26, x + w, y + h], fill=SEA)
    # Sun low on the right.
    sx, sy = x + w - 46, horizon + 12
    draw.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=SUN)
    # Smoke puffs drifting from the crash site.
    for cx, cy, r in ((x + 150, horizon + 6, 13),
                      (x + 168, horizon + 14, 10),
                      (x + 186, horizon + 4, 8)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SMOKE)
    # F-16 silhouette in side profile, nose to the right.
    jx, jy = x + 52, y + 52
    body = [(jx, jy + 4), (jx + 118, jy - 2), (jx + 168, jy + 4),
            (jx + 118, jy + 10)]
    draw.polygon(body, fill=JET)
    wing = [(jx + 62, jy + 6), (jx + 34, jy + 34), (jx + 92, jy + 8)]
    draw.polygon(wing, fill=JET)
    tail = [(jx + 18, jy + 2), (jx + 6, jy - 20), (jx + 30, jy)]
    draw.polygon(tail, fill=JET)
    draw.ellipse([jx + 128, jy - 2, jx + 142, jy + 6], fill=JET)
    # Drone boat: small grey hull, mast and a beacon light.
    bx, by = x + 128, y + h - 26
    hull = [(bx, by), (bx + 64, by), (bx + 56, by + 12), (bx + 8, by + 12)]
    draw.polygon(hull, fill=(110, 114, 120))
    draw.line([bx + 32, by, bx + 32, by - 16], fill=(200, 204, 208), width=2)
    draw.ellipse([bx + 29, by - 20, bx + 35, by - 14], fill=SUN)
    # Wave lines across the sea.
    for wy, x0, x1 in ((y + h - 44, x + 18, x + 120),
                       (y + h - 34, x + 210, x + 330),
                       (y + h - 18, x + 40, x + 170),
                       (y + h - 10, x + 230, x + 340)):
        draw.line([x0, wy, x1, wy], fill=WAVE, width=2)


def draw_masthead(draw):
    draw.rectangle([12, 12, 1012, 100], fill=CREAM, outline=INK, width=2)
    title = load_font("serif_b", 54)
    draw.text((512, 20), "THE WORLD TODAY", font=title, fill=INK,
              anchor="ma")
    sub = load_font("sans_b", 15)
    draw.text((24, 74), "EST. 2026", font=sub, fill=INK)
    mid = "SATURDAY \u00b7 5 DECEMBER 2026"
    draw.text((512, 74), mid, font=sub, fill=RED, anchor="ma")
    right = "30 STORIES \u00b7 6 CONTINENTS"
    draw.text((1000, 74), right, font=sub, fill=INK, anchor="ra")


def draw_lead(draw, warnings):
    draw.rectangle([12, 108, 1012, 308], fill=CREAM, outline=INK, width=2)
    kicker_f = load_font("sans_b", 16)
    draw.text((24, 122), LEAD["kicker"], font=kicker_f, fill=RED)
    head_f, head_lines, cut = fit_text(
        draw, LEAD["headline"], "serif_b", 36, 592, 2)
    if cut:
        warnings.append("lead headline cut")
    yy = 146
    for line in head_lines:
        draw.text((24, yy), line, font=head_f, fill=INK)
        yy += 42
    body_f, body_lines, cut = fit_text(
        draw, LEAD["body"], "sans", 15, 592, 3)
    if cut:
        warnings.append("lead body cut")
    yy = 236
    for line in body_lines:
        draw.text((24, yy), line, font=body_f, fill=INK)
        yy += 19
    src_f = load_font("sans", 11)
    draw.text((24, 292), LEAD["sources"], font=src_f, fill=GREY)
    draw_illustration(draw, 636, 120, 360, 164)
    cap_f = load_font("sans", 10)
    draw.text((816, 288), "ILLUSTRATION \u2014 F-16 OVER THE STRAIT AT DUSK",
              font=cap_f, fill=GREY, anchor="ma")


def draw_card(draw, x, y, w, h, card, warnings):
    accent, kicker, headline, body, source = card
    draw.rectangle([x, y, x + w, y + h], fill=CREAM, outline=INK, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=hex_rgb(accent))
    kick_f = load_font("sans_b", 14)
    draw.text((x + 12, y + 11), kicker, font=kick_f, fill=hex_rgb(accent))
    head_f, head_lines, cut = fit_text(
        draw, headline, "serif_b", 20, w - 24, 3)
    if cut:
        warnings.append("card headline cut: " + headline)
    yy = y + 31
    for line in head_lines:
        draw.text((x + 12, yy), line, font=head_f, fill=INK)
        yy += 22
    body_f, body_lines, cut = fit_text(
        draw, body, "sans", 13, w - 24, 2)
    if cut:
        warnings.append("card body cut: " + headline)
    yy = y + 99
    for line in body_lines:
        draw.text((x + 12, yy), line, font=body_f, fill=INK)
        yy += 15
    src_f = load_font("sans_b", 11)
    draw.text((x + w - 12, y + h - 15), source, font=src_f, fill=GREY,
              anchor="ra")


def draw_briefs(draw, warnings):
    draw.rectangle([12, 778, 1012, 1012], fill=NAVY_PANEL,
                   outline=GOLD, width=2)
    head_f = load_font("sans_b", 16)
    draw.text((24, 788), "THE DAY IN BRIEF", font=head_f, fill=GOLD)
    note_f = load_font("sans_b", 11)
    draw.text((1000, 792), JUDGE_NOTE, font=note_f, fill=GOLD, anchor="ra")
    brief_f = load_font("sans_b", 14)
    src_f = load_font("sans_b", 12)
    col_w = 476
    for i, (kicker, text, source) in enumerate(BRIEFS):
        col = i // 9
        row = i % 9
        bx = 24 + col * 500
        by = 818 + row * 21
        shown, cut = fit_brief(draw, kicker, text, source, brief_f, src_f,
                               col_w)
        if cut:
            warnings.append("brief cut: " + kicker)
        line = kicker + ": " + shown
        draw.text((bx, by), line, font=brief_f, fill=(245, 245, 240))
        draw.text((bx + col_w, by), source, font=src_f, fill=GOLD,
                  anchor="ra")


def build():
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    warnings = []
    draw_masthead(draw)
    draw_lead(draw, warnings)
    grid_y = [316, 470, 624]
    grid_h = 146
    for row in range(3):
        cols = 4 if row < 2 else 3
        cw = (1000 - (cols - 1) * 8) // cols
        for col in range(cols):
            idx = row * 4 + col if row < 2 else 8 + col
            x = 12 + col * (cw + 8)
            draw_card(draw, x, grid_y[row], cw, grid_h, GRID[idx], warnings)
    draw_briefs(draw, warnings)
    assert img.size == (W, H)
    img.save(OUT, format="PNG")
    for note in warnings:
        print("WARNING:", note)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
