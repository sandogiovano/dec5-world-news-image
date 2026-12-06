#!/usr/bin/env python3
"""World news of Saturday 5 December 2026, summed up in one image.

Entry for the make.fun bounty "Sum up 5 December's world news in one image"
(https://make.fun/bounty/news-image-20261205).

The program writes one image to /output/entry.png. It is fully deterministic:
it composites the bundled editorial illustrations in assets/ (fixed files, no
network) and draws all text with Pillow from the story data below (no random
numbers, no timestamps), so two runs write identical bytes. If Pillow or a
scalable font is unavailable in the run environment, it falls back to copying
the bundled image byte for byte, which is the same picture.

Style: modern minimalist Swiss editorial — white / light grey / orange /
black. 37 stories, every one dated Saturday 5 December 2026 and sourced.
13 pictured stories with detailed warm amber-orange editorial illustrations,
24 more listed, a world map with numbered pins, a confidence legend
(OFFICIAL / CONFIRMED / REPORTED / CLAIM) and a DATE CHECK footer proving
every story is really 5 December news. The map and the list sections sit on
black panels with white text.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except Exception:  # pragma: no cover - Pillow missing in the run env
    Image = None

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"  # bundled fallback: the same picture
ASSETS = HERE / "assets"     # panel-01.png .. panel-13.png (bundled)
OUTPUT = Path("/output/entry.png")

MAX_BYTES = 1_048_576  # bounty cap: image at most 1 MiB
MAX_SIDE = 1_024  # bounty cap: image at most 1024 by 1024 pixels
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
WHITE = (255, 255, 255)
PANEL = (241, 241, 238)      # light warm grey
PANEL_LINE = (216, 216, 210)
INK = (17, 17, 17)           # near black
BLACK_PANEL = (17, 17, 17)   # black sections: map + list
ON_BLACK = (178, 178, 172)   # muted light grey text on black
BODY = (51, 51, 51)
MUTED = (107, 107, 102)
ORANGE = (255, 77, 0)
ORANGE_DK = (230, 62, 0)
ORANGE_MAP = (240, 90, 10)   # continents on the black map
ORANGE_MAP_LINE = (190, 58, 0)
GREY_MID = (138, 138, 132)

# ---------------------------------------------------------------- fonts
_LIB = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
_DJV = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"


def _font(size: int, bold: bool = False):
    """Liberation Sans first (Helvetica metrics), DejaVu as fallback."""
    cands = [
        _LIB % ("Bold" if bold else "Regular"),
        _DJV % ("-Bold" if bold else ""),
    ]
    for path in cands:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    raise RuntimeError("no scalable font found")


def _wrap(d: ImageDraw.ImageDraw, text: str, font, max_w: int):
    """Greedy word wrap to a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- data
# Pictured stories 1-13: (num, location, headline, body, source, confidence)
PICTURED = [
    (1, "KYIV", "Russia hits Kyiv and Dnipro dam",
     "Missiles kill 12+ across Ukraine overnight.",
     "Reuters", "CONFIRMED"),
    (2, "STRAIT OF HORMUZ", "Iran: US jet shot down its own F-16",
     "Tehran claims a US F-16 downed the jet.",
     "Iran military", "CLAIM"),
    (3, "REKO DIQ, PAKISTAN", "Gunmen kill 8, seize hostages at mine",
     "Militants storm the camp; 2 Australians held.",
     "Reuters", "CONFIRMED"),
    (4, "FUJIAN, CHINA", "Tunnel truck fire kills 26",
     "Blaze in a tunnel; state media report 26 dead.",
     "Chinese state media", "OFFICIAL"),
    (5, "DOHA", "MI6 chief warns of \u2018catastrophic\u2019 AI risks",
     "Metreweli urges West\u2013China cooperation in Doha.",
     "MI6", "OFFICIAL"),
    (6, "WASHINGTON", "Trump names Waltz press secretary",
     "UN ambassador Mike Waltz starts on 1 January.",
     "White House", "OFFICIAL"),
    (7, "FORT HOOD, TEXAS", "Army executes Nidal Hasan by firing squad",
     "Fort Hood shooter put to death on Saturday.",
     "US Army", "OFFICIAL"),
    (8, "BEIRUT", "Hezbollah protests \u2018acts of war\u2019: PM",
     "PM condemns protests; 80 troops, staff hurt.",
     "Lebanon PM", "CONFIRMED"),
    (9, "ABU DHABI", "Hadjar takes first F1 pole",
     "Hadjar fastest in qualifying at season finale.",
     "F1", "CONFIRMED"),
    (10, "SPACE", "China\u2019s Tianwen-2 samples an asteroid",
     "Probe samples Kamo\u2019oalewa; return due in 2027.",
     "CNSA", "OFFICIAL"),
    (11, "ZAMBIA", "HIV drug arrives at ~$40 a year",
     "Generic lenacapavir, ~100% effective, arrives.",
     "Global Fund", "CONFIRMED"),
    (12, "GAZA", "Rains flood 12 displacement camps",
     "Storms swamp tents housing over 4,000 people.",
     "aid groups", "CONFIRMED"),
    (13, "FROSINONE", "Inter fight back from 3\u20130 down to draw 4\u20134",
     "Champions recover at promoted Frosinone in a Serie A classic.",
     "Serie A", "CONFIRMED"),
]

# Listed stories 14-37: (num, headline, source, confidence)
LISTED = [
    (14, "Bolton sentenced to six months", "US court", "OFFICIAL"),
    (15, "Nvidia misses SEC filing deadline", "SEC filings", "CONFIRMED"),
    (16, "Hegseth presses Congress for $1.5T budget", "Reuters", "REPORTED"),
    (17, "Vance meets Qatar, UAE officials on Iran", "Axios", "REPORTED"),
    (18, "EU, NATO, Ukraine urge Russia to set talks date", "EU/NATO", "OFFICIAL"),
    (19, "Russia summons UK, French envoys", "Russia", "OFFICIAL"),
    (20, "Gaza force could enter within a month", "AP", "REPORTED"),
    (21, "UN chief: Israel seeks to destabilise region", "UN", "OFFICIAL"),
    (22, "Lula breaks with Mercosur rules", "AP", "CONFIRMED"),
    (23, "France to halve tourist visas for Russians", "Min. Barrot", "OFFICIAL"),
    (24, "France deports academic Andreas Malm", "France", "OFFICIAL"),
    (25, "Ghana, S. Africa near Women\u2019s World Cup", "Reuters", "CONFIRMED"),
    (26, "Machado convoy pelted with stones", "G1/CNA", "CONFIRMED"),
    (27, "Cognition raises >$3B at $78B valuation", "Cognition", "CONFIRMED"),
    (28, "Alibaba releases Qwen4 open model", "Alibaba", "OFFICIAL"),
    (29, "Black Ferns Sevens beat Australia 32\u201312", "RugbyPass", "CONFIRMED"),
    (30, "Anthropic, OpenAI boost AI safeguards", "Anthropic/OpenAI", "REPORTED"),
    (31, "Investor warns AI could end humanity", "Anthropic investor", "CLAIM"),
    (32, "Astronaut to run marathon on space station", "AP", "OFFICIAL"),
    (33, "Tiger Woods shoots 75 in Hero comeback", "PGA", "CONFIRMED"),
    (34, "Princeton researcher freed from ICE detention", "SCMP", "CONFIRMED"),
    (35, "NYC subway attack kills chef; 12-year-old among charged", "AP", "CONFIRMED"),
    (36, "Marchand breaks 400m medley WR", "World Aquatics", "CONFIRMED"),
    (37, "Man Utd beat Coventry 3\u20131 after fan delay", "Reuters", "CONFIRMED"),
]

# Saturday-in-numbers strip: (big number, label)
NUMBERS = [
    ("26", "Fujian tunnel\nfire dead"),
    ("12", "killed in Kyiv +\nDnipro strikes"),
    ("8", "killed at\nReko Diq mine"),
    ("80", "troops hurt in\nBeirut protests"),
    ("$1.5T", "Pentagon\nbudget ask"),
    ("600,000", "Russian troops killed\nsince 2022, MI6 says"),
]

# Map pins for pictured stories 1-13: (lon, lat). #10 is tracked from Wenchang.
PINS = {
    1: (30.5, 50.4), 2: (56.5, 26.5), 3: (62.0, 29.1), 4: (118.0, 26.0),
    5: (51.5, 25.3), 6: (-77.0, 38.9), 7: (-97.8, 31.1), 8: (35.5, 33.9),
    9: (54.4, 24.5), 10: (110.9, 19.6), 11: (28.3, -15.4), 12: (34.45, 31.5),
    13: (13.35, 41.6),
}
# Nudges (dx, dy in px) so the crowded Middle East pins do not overlap.
PIN_NUDGE = {2: (12, -2), 3: (4, -16), 4: (10, -8), 5: (-6, -14),
              8: (-14, 4), 9: (16, 12), 10: (-10, 8), 12: (2, 14),
              13: (-12, -10)}

DATE_CHECK = (
    "All 37 stories happened or were first reported on Saturday 5 December 2026 "
    "(UTC); each names its source. Left out as other days\u2019 news: US jobs "
    "\u22126,000 (Fri 4) \u00b7 Sarov blast, 5 killed (Thu night) \u00b7 Papua toll 62 "
    "(Fri 4) \u00b7 Yoon 23 years (Fri 4) \u00b7 Sydney heatwave (Fri 4) \u00b7 WEF "
    "picks Lagarde (Fri 4) \u00b7 Gonz\u00e1lez returns (Fri 4) \u00b7 El Ni\u00f1o "
    "strongest since 1950 (Thu 3) \u00b7 Bitcoin \u221214% (Thu 3). Carried over: "
    "F-16 crash (Fri 4) \u2014 only Iran\u2019s Sat claim is new here."
)

# ---------------------------------------------------------------- badges
_BADGE = {
    "OFFICIAL": (INK, WHITE, None),
    "CONFIRMED": (ORANGE, WHITE, None),
    "REPORTED": (GREY_MID, WHITE, None),
    "CLAIM": (WHITE, ORANGE_DK, ORANGE),
}


def _badge(d, x, y, label, h=13):
    """Confidence badge; returns its width. Anchored at top-right x."""
    fill, fg, outline = _BADGE[label]
    f = _font(9, bold=True)
    tw = d.textlength(label, font=f)
    w = int(tw + 10)
    x0 = x - w
    d.rounded_rectangle([x0, y, x, y + h], radius=2, fill=fill,
                        outline=outline, width=1 if outline else 0)
    d.text((x0 + 5, y + 2), label, font=f, fill=fg)
    return w


# ---------------------------------------------------------------- illustrations
# Bundled editorial illustrations (assets/panel-NN.jpg): warm amber/orange
# drawings, one per pictured story. They are centre-cropped to the panel
# slot with ImageOps.fit — deterministic for fixed input files.
_PANEL_CACHE = {}


def _panel_image(num: int, w: int, h: int):
    """The bundled illustration for story num, fitted to (w, h)."""
    if num not in _PANEL_CACHE:
        path = ASSETS / f"panel-{num:02d}.jpg"
        _PANEL_CACHE[num] = Image.open(path).convert("RGB")
    return ImageOps.fit(_PANEL_CACHE[num], (w, h), method=Image.LANCZOS)


# ---------------------------------------------------------------- world map
# Simplified continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-170, 70), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 25), (-85, 20), (-90, 15),
     (-95, 18), (-105, 20), (-110, 25), (-120, 35), (-125, 45), (-130, 55),
     (-150, 60), (-165, 60)],
    [(-45, 60), (-30, 68), (-20, 70), (-25, 76), (-45, 76), (-55, 70)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-45, -25), (-55, -35), (-65, -45), (-70, -55), (-73, -50), (-72, -35),
     (-70, -20), (-75, -15), (-80, -5), (-80, 5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
     (15, -28), (12, -18), (9, -5), (13, 5), (9, 5), (-8, 5), (-13, 8),
     (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (20, 54), (24, 58), (28, 60), (30, 62), (30, 70), (20, 70),
     (12, 70), (5, 60), (5, 58), (-5, 50), (-10, 44)],
    [(30, 36), (35, 42), (40, 45), (45, 50), (50, 55), (60, 60), (70, 70),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 65), (170, 60), (162, 55), (155, 50),
     (150, 45), (142, 40), (135, 35), (130, 32), (127, 35), (122, 38),
     (120, 30), (115, 22), (110, 20), (105, 10), (100, 8), (98, 12),
     (95, 16), (90, 22), (85, 20), (80, 15), (77, 8), (75, 15), (70, 20),
     (65, 25), (60, 25), (55, 28), (50, 30), (45, 30), (40, 32), (35, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -35), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20), (113, -22)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -4), (120, 0),
     (125, 2), (130, -2), (135, -4), (140, -8), (138, -6), (130, 0),
     (120, 5), (110, 5), (100, 7)],
]

# ---------------------------------------------------------------- layout
def build() -> "Image.Image":
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    f_title = _font(50, bold=True)
    f_kicker = _font(13, bold=True)
    f_sub = _font(12)
    f_num_big = _font(26, bold=True)
    f_num_lab = _font(10)
    f_loc = _font(11, bold=True)
    f_head = _font(14, bold=True)
    f_body = _font(11)
    f_src = _font(10)
    f_sec = _font(12, bold=True)
    f_sec_sub = _font(10)
    f_list = _font(10)
    f_list_b = _font(10, bold=True)
    f_foot = _font(10)
    f_foot_b = _font(10, bold=True)
    f_pin = _font(9, bold=True)
    f_big37 = _font(44, bold=True)

    # ---- masthead
    d.text((24, 14), "THE WORLD IN ONE DAY \u00b7 EVERY STORY DATED AND SOURCED",
           font=f_kicker, fill=ORANGE_DK)
    d.text((1000, 14), "37 STORIES", font=f_kicker, fill=INK, anchor="ra")
    d.text((24, 32), "Saturday 5 December 2026", font=f_title, fill=INK)
    d.text((762, 32), "37", font=f_big37, fill=ORANGE)
    d.text((812, 42), "stories", font=_font(16, bold=True), fill=INK)
    d.text((762, 78), "6 CONTINENTS \u00b7 13 PICTURED", font=_font(11, bold=True),
           fill=INK)
    d.text((24, 86),
           "Hormuz claim \u00b7 Kyiv strikes \u00b7 Reko Diq siege \u00b7 Fujian fire kills 26 \u00b7 Waltz to White House",
           font=f_sub, fill=MUTED)
    d.rectangle([24, 100, 1000, 103], fill=ORANGE)

    # ---- Saturday in numbers
    y0 = 110
    cell_w = 976 / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 24 + i * cell_w
        if i:
            d.line([cx, y0 + 6, cx, y0 + 46], fill=PANEL_LINE, width=1)
        d.text((cx + 12, y0 + 2), num, font=f_num_big, fill=ORANGE)
        for j, line in enumerate(lab.split("\n")):
            d.text((cx + 12, y0 + 30 + j * 11), line, font=f_num_lab,
                   fill=BODY)

    # ---- pictured grid: 3 cols x 4 rows (stories 1-12), 318x134 panels
    pw, ph, gap = 318, 134, 8
    gx0, gy0 = 24, 170
    for idx, story in enumerate(PICTURED[:12]):
        num, loc, head, body, src, conf = story
        col, row = idx % 3, idx // 3
        px = gx0 + col * (pw + gap)
        py = gy0 + row * (ph + gap)
        d.rectangle([px, py, px + pw, py + ph], fill=PANEL,
                    outline=PANEL_LINE, width=1)
        img.paste(_panel_image(num, pw - 2, 57), (px + 1, py + 1))
        # location row: number chip + location + badge
        d.rectangle([px + 8, py + 61, px + 24, py + 74], fill=ORANGE)
        d.text((px + 16, py + 63), str(num), font=_font(10, bold=True),
               fill=WHITE, anchor="ma")
        d.text((px + 28, py + 63), loc, font=f_loc, fill=INK)
        _badge(d, px + pw - 8, py + 62, conf)
        # headline (max 2 lines) + body (1 line) + source
        lines = _wrap(d, head, f_head, pw - 16)[:2]
        for j, line in enumerate(lines):
            d.text((px + 8, py + 78 + j * 14), line, font=f_head, fill=INK)
        d.text((px + 8, py + 110), body, font=f_body, fill=BODY)
        d.text((px + 8, py + 122), f"Sat 5 Dec \u00b7 {src}",
               font=f_src, fill=MUTED)

    # ---- pictured story 13: wide panel
    wx0, wy0, ww, wh = 24, 738, 976, 50
    num, loc, head, body, src, conf = PICTURED[12]
    d.rectangle([wx0, wy0, wx0 + ww, wy0 + wh], fill=PANEL,
                outline=PANEL_LINE, width=1)
    img.paste(_panel_image(13, 150, wh - 2), (wx0 + 1, wy0 + 1))
    d.rectangle([wx0 + 158, wy0 + 8, wx0 + 174, wy0 + 22], fill=ORANGE)
    d.text((wx0 + 166, wy0 + 10), "13", font=_font(10, bold=True),
           fill=WHITE, anchor="ma")
    d.text((wx0 + 178, wy0 + 10), f"{loc} \u2014 {head}", font=f_head, fill=INK)
    _badge(d, wx0 + ww - 8, wy0 + 9, conf)
    d.text((wx0 + 178, wy0 + 30),
           f"{body}  Sat 5 Dec \u00b7 {src}", font=f_body, fill=BODY)

    # ---- bottom section (black panels): map (left) + list (right)
    by0, by1 = 796, 958
    # map panel
    d.rectangle([24, by0, 330, by1], fill=BLACK_PANEL,
                outline=(45, 45, 45), width=1)
    d.text((32, by0 + 6), "WHERE IT HAPPENED", font=f_sec, fill=WHITE)
    d.text((322, by0 + 7), "pins 1\u201313", font=f_sec_sub, fill=ON_BLACK,
           anchor="ra")
    mx0, my0, mx1, my1 = 30, by0 + 28, 324, by1 - 22
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 78.0, -58.0

    def proj(lon, lat):
        return (mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0),
                my0 + (lat0 - lat) / (lat0 - lat1) * (my1 - my0))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=ORANGE_MAP, outline=ORANGE_MAP_LINE)
    for num, (lon, lat) in PINS.items():
        tx, ty = proj(lon, lat)
        dx, dy = PIN_NUDGE.get(num, (0, 0))
        px, py = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            d.line([tx, ty, px, py], fill=ON_BLACK, width=1)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=ORANGE,
                  outline=WHITE, width=1)
        d.text((px, py - 5), str(num), font=f_pin, fill=WHITE, anchor="ma")
    d.text((177, by1 - 14), "pins 1\u201313 \u00b7 #10 tracked from Wenchang, China",
           font=_font(9), fill=ON_BLACK, anchor="ma")

    # list panel
    d.rectangle([340, by0, 1000, by1], fill=BLACK_PANEL,
                outline=(45, 45, 45), width=1)
    d.text((348, by0 + 6), "ALSO ON SATURDAY 5 DECEMBER", font=f_sec,
           fill=WHITE)
    d.text((992, by0 + 7), "24 more stories \u2014 source in brackets",
           font=f_sec_sub, fill=ON_BLACK, anchor="ra")
    col_x = (348, 678)
    for i, (num, head, src, conf) in enumerate(LISTED):
        col, row = i // 12, i % 12
        lx = col_x[col]
        ly = by0 + 28 + row * 11
        d.text((lx, ly), str(num), font=f_list_b, fill=ORANGE)
        d.text((lx + 22, ly), head, font=f_list, fill=WHITE)
        tw = d.textlength(head, font=f_list)
        d.text((lx + 22 + tw + 4, ly), f"({src})", font=f_list, fill=ON_BLACK)

    # ---- footer: confidence legend + date check
    fy = 966
    d.text((24, fy), "HOW SURE", font=f_foot_b, fill=INK)
    lx = 84
    for label, expl in (("OFFICIAL", "an authority\u2019s own word"),
                        ("CONFIRMED", "two or more outlets"),
                        ("REPORTED", "one outlet"),
                        ("CLAIM", "one side, unverified")):
        fill, fg, outline = _BADGE[label]
        d.rectangle([lx, fy + 1, lx + 9, fy + 10], fill=fill,
                    outline=outline, width=1 if outline else 0)
        lx += 13
        d.text((lx, fy), label, font=f_foot_b, fill=INK)
        lx += d.textlength(label, font=f_foot_b) + 4
        d.text((lx, fy), expl, font=f_foot, fill=MUTED)
        lx += d.textlength(expl, font=f_foot) + 12
    d.text((1000, fy), "Pictures are drawings, not photos.", font=f_foot,
           fill=MUTED, anchor="ra")
    d.text((24, fy + 16), "DATE CHECK", font=f_foot_b, fill=ORANGE_DK)
    lines = _wrap(d, DATE_CHECK, f_foot, 976 - 92)
    for j, line in enumerate(lines):
        d.text((116, fy + 16 + j * 13), line, font=f_foot, fill=BODY)

    return img


def _png_dimensions(path: Path) -> tuple[int, int]:
    """Read width and height from a PNG file's IHDR chunk (stdlib only)."""
    with path.open("rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG file")
    return (int.from_bytes(header[16:20], "big"),
            int.from_bytes(header[20:24], "big"))


def _validate(path: Path) -> tuple[int, int, int, str]:
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise SystemExit(f"output is {size} bytes, over the 1 MiB cap")
    width, height = _png_dimensions(path)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"output is {width}x{height}, over the 1024x1024 cap")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return size, width, height, digest


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    drawn = False
    if Image is not None:
        try:
            build().save(OUTPUT, format="PNG", optimize=True,
                         compress_level=9)
            drawn = True
        except Exception as exc:  # fall back to the bundled picture
            print(f"draw failed ({exc}); copying bundled image")
    if not drawn:
        shutil.copyfile(SOURCE, OUTPUT)
    size, width, height, digest = _validate(OUTPUT)
    print(f"wrote {OUTPUT} ({size} bytes, {width}x{height}, sha256 {digest})")


if __name__ == "__main__":
    main()
