"""Render the share poster: 4:5, the site's palette and type.

    python make_poster.py

Writes share-poster.png at 2160x2700 (4:5 at 2x). Type is the same trio the
page uses, so the poster and the page cannot drift apart: Instrument Serif for
the display line, IBM Plex Mono for the small print. The roof monogram is drawn
from the same two-stroke geometry as logo.svg.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"

BG = "#14120f"
INK = "#f2ece1"
SOFT = "#a89e90"
LINE = "#322d27"
AMBER = "#f0a34a"

W, H = 2160, 2700
M = 168

FONTS = {
    "serif": ("InstrumentSerif-Regular.ttf",
              "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentserif/InstrumentSerif-Regular.ttf"),
    "italic": ("InstrumentSerif-Italic.ttf",
               "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentserif/InstrumentSerif-Italic.ttf"),
    "mono": ("IBMPlexMono-Regular.ttf",
             "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Regular.ttf"),
}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    file, url = FONTS[name]
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / file
    if not dest.exists():
        with urllib.request.urlopen(url, timeout=60) as r:
            dest.write_bytes(r.read())
    return ImageFont.truetype(str(dest), size)


def tracked(d: ImageDraw.ImageDraw, xy, text, f, fill, spacing):
    """Monospaced caps with manual tracking; PIL has no letter-spacing."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing
    return x


def roof(d: ImageDraw.ImageDraw, x: float, y: float, s: float):
    """The monogram: gable over walls, open doorway. Same as logo.svg."""
    w = max(3, round(s * 0.094))
    # gable
    d.line([(x, y + s * 0.44), (x + s / 2, y)], fill=AMBER, width=w)
    d.line([(x + s / 2, y), (x + s, y + s * 0.44)], fill=AMBER, width=w)
    # walls
    d.line([(x + s * 0.135, y + s * 0.44), (x + s * 0.135, y + s * 0.83)], fill=INK, width=w)
    d.line([(x + s * 0.865, y + s * 0.44), (x + s * 0.865, y + s * 0.83)], fill=INK, width=w)
    d.line([(x + s * 0.135, y + s * 0.83), (x + s * 0.865, y + s * 0.83)], fill=INK, width=w)
    # door: gap in the wall, drawn in the background colour
    d.rectangle(
        [x + s * 0.40, y + s * 0.60, x + s * 0.60, y + s * 0.83],
        fill=BG,
    )
    d.line([(x + s * 0.40, y + s * 0.60), (x + s * 0.60, y + s * 0.60)], fill=INK, width=w)
    d.line([(x + s * 0.40, y + s * 0.60), (x + s * 0.40, y + s * 0.83)], fill=INK, width=w)
    d.line([(x + s * 0.60, y + s * 0.60), (x + s * 0.60, y + s * 0.83)], fill=INK, width=w)


def main() -> int:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_serif = font("serif", 236)
    f_italic = font("italic", 236)
    f_body = font("serif", 76)
    f_mono = font("mono", 40)
    f_mono_s = font("mono", 30)
    f_mono_xs = font("mono", 27)

    # ---- header -----------------------------------------------------------
    roof(d, M, 138, 108)
    tracked(d, (M + 150, 176), "KROV", f_mono, INK, 9)
    place = "BARIČ · SRBIJA"
    wplace = sum(d.textlength(c, font=f_mono_s) + 4 for c in place) - 4
    tracked(d, (W - M - wplace, 180), place, f_mono_s, SOFT, 4)
    d.line([(M, 306), (W - M, 306)], fill=LINE, width=2)

    # ---- headline ---------------------------------------------------------
    d.text((M - 6, 400), "Krov nad glavom", font=f_serif, fill=INK)
    d.text((M - 4, 700), "za Barič", font=f_italic, fill=AMBER)

    # ---- amber rule -------------------------------------------------------
    d.line([(M, 1054), (M + 168, 1054)], fill=AMBER, width=8)

    # ---- the line that carries the ask ------------------------------------
    d.text((M, 1130), "Stotine kuća su bez krova i bez grejanja.", font=f_body, fill=SOFT)
    d.text((M, 1232), "Radovi ne mogu da čekaju proleće.", font=f_body, fill=SOFT)

    # ---- the three figures ------------------------------------------------
    f_stat = font("serif", 150)
    stats = (
        ("STRADALIH", "14"),
        ("POVREĐENIH", "1.772"),
        ("EVAKUISANO", "6.610"),
    )
    for i, (label, value) in enumerate(stats):
        x = M + i * 624
        d.line([(x, 1606), (x + 300, 1606)], fill=LINE, width=2)
        tracked(d, (x, 1648), label, f_mono_xs, SOFT, 4)
        d.text((x - 4, 1700), value, font=f_stat, fill=INK)

    # ---- footer -----------------------------------------------------------
    d.line([(M, 2300), (W - M, 2300)], fill=LINE, width=2)
    tracked(d, (M, 2360), "KROV-BARIC.VERCEL.APP", f_mono, AMBER, 6)
    tracked(d, (M, 2452), "SOL · ETH · BNB · TRON · BTC", f_mono_s, SOFT, 4)
    right = "PET NOVČANIKA · BEZ POSREDNIKA"
    wright = sum(d.textlength(c, font=f_mono_xs) + 3 for c in right) - 3
    tracked(d, (W - M - wright, 2458), right, f_mono_xs, SOFT, 3)

    out = ROOT / "share-poster.png"
    img.save(out, optimize=True)
    print(f"wrote {out} {W}x{H}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
