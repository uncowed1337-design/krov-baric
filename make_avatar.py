"""Profile-picture set for KROV.

    python make_avatar.py

Writes `avatar/` (svg/, png/, preview, README) from the same geometry as
`logo.svg`: one gable stroke in amber, walls with an open doorway in bone,
on warm graphite.

Two changes to the site mark, both for the avatar use case:

* the stroke goes from 4.2 to 4.6 units - at 48 px a 4.2 hairline turns to
  mush, 4.6 keeps the gable and the doorway legible;
* the mark sits at 82% of the tile instead of 78%, and the tile radius is
  21.5% instead of 20.8%. The mark stays inside the inscribed circle, so a
  platform that crops the avatar round loses only tile, never the house.

No text in the mark on purpose. A name set inside a 48 px circle is noise;
the wordmark lives in the site header where there is room for it.

Everything renders at 4x and is downsampled with a premultiplied-alpha
Lanczos pass, so the edges stay clean and the transparent exports get no
dark halo.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "avatar"
SVG_DIR = OUT / "svg"
PNG_DIR = OUT / "png"

# Palette is read off the site: style.css and logo.svg.
INK = "#14120f"
BONE = "#f2ece1"
AMBER = "#f0a34a"
AMBER_DEEP = "#a85a12"   # amber that still clears the bone ground at small sizes
SOFT = "#a89e90"

RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
SUPERSAMPLE = 4

# 48-unit geometry of the site logo.
ROOF = ((7.5, 23.5), (24.0, 7.5), (40.5, 23.5))
WALLS = (
    (13.0, 23.5), (13.0, 40.5), (20.5, 40.5), (20.5, 29.5),
    (27.5, 29.5), (27.5, 40.5), (35.0, 40.5), (35.0, 23.5),
)
STROKE = 4.6

VARIANTS = (
    dict(name="krov-primary", shape="square", bg=INK, roof=AMBER, walls=BONE,
         fill=0.82, sizes=(1024, 512, 400, 256, 128, 64),
         use="Instagram, Facebook, X, YouTube, TikTok"),
    dict(name="krov-circle", shape="circle", bg=INK, roof=AMBER, walls=BONE,
         fill=0.76, sizes=(1024, 512, 400),
         use="gde platforma ne kropuje sama"),
    dict(name="krov-light", shape="square", bg=BONE, roof=AMBER_DEEP, walls=INK,
         fill=0.82, sizes=(1024, 512, 400),
         use="svetla podloga, dokumenti, svetle teme"),
    dict(name="krov-amber", shape="square", bg=AMBER, roof=INK, walls=INK,
         fill=0.82, sizes=(1024, 512),
         use="akcenat, objave, story"),
    dict(name="krov-mark", shape="none", bg=None, roof=AMBER, walls=BONE,
         fill=1.0, sizes=(1024, 512),
         use="providno, tamna podloga"),
    dict(name="krov-mark-ink", shape="none", bg=None, roof=AMBER_DEEP, walls=INK,
         fill=1.0, sizes=(1024,),
         use="providno, svetla podloga"),
    dict(name="krov-mono-bone", shape="none", bg=None, roof=BONE, walls=BONE,
         fill=1.0, sizes=(1024,),
         use="jednobojno, tamna podloga"),
    dict(name="krov-mono-ink", shape="none", bg=None, roof=INK, walls=INK,
         fill=1.0, sizes=(1024,),
         use="jednobojno, svetla podloga"),
)


def stroke_outline(points, width):
    """Closed polygon tracing a polyline with miter joins and square caps.

    Pillow only draws round joints, the SVG uses miter, so the outline is
    built by hand. Each vertex is pushed out along the miter normal by
    w / (2 cos(a/2)); caps are pushed back along the end tangents by w / 2.
    """
    half = width / 2.0
    pts = [(float(x), float(y)) for x, y in points]

    tangents = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length == 0:
            raise ValueError("zero-length segment in stroke")
        tangents.append((dx / length, dy / length))
    normals = [(-dy, dx) for dx, dy in tangents]

    left: list[tuple[float, float]] = []
    right: list[tuple[float, float]] = []

    sx, sy = pts[0]
    dx, dy = tangents[0]
    capx, capy = sx - dx * half, sy - dy * half
    left.append((capx + normals[0][0] * half, capy + normals[0][1] * half))
    right.append((capx - normals[0][0] * half, capy - normals[0][1] * half))

    for i in range(1, len(pts) - 1):
        n1, n2 = normals[i - 1], normals[i]
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        if ml < 1e-9:                       # 180-degree turn, no miter exists
            ox, oy = n1[0] * half, n1[1] * half
        else:
            mx, my = mx / ml, my / ml
            denom = max(mx * n1[0] + my * n1[1], 0.2)   # same idea as SVG's miter limit
            ox, oy = mx * (half / denom), my * (half / denom)
        px, py = pts[i]
        left.append((px + ox, py + oy))
        right.append((px - ox, py - oy))

    ex, ey = pts[-1]
    dx, dy = tangents[-1]
    capx, capy = ex + dx * half, ey + dy * half
    left.append((capx + normals[-1][0] * half, capy + normals[-1][1] * half))
    right.append((capx - normals[-1][0] * half, capy - normals[-1][1] * half))

    return left + right[::-1]


def downsample(img: Image.Image, size: int) -> Image.Image:
    """Lanczos on premultiplied alpha: no dark fringe on transparent edges."""
    big = np.asarray(img).astype(np.float32)
    alpha = big[..., 3:4] / 255.0
    big[..., :3] *= alpha
    img = Image.fromarray(np.rint(big).clip(0, 255).astype(np.uint8), "RGBA")
    img = img.resize((size, size), RESAMPLE)

    small = np.asarray(img).astype(np.float32)
    alpha = small[..., 3:4] / 255.0
    rgb = np.where(alpha > 0.0, small[..., :3] / np.maximum(alpha, 1e-6), 0.0)
    small[..., :3] = np.clip(rgb, 0, 255)
    return Image.fromarray(np.rint(small).clip(0, 255).astype(np.uint8), "RGBA")


def render(size: int, shape: str, bg, roof, walls, fill: float) -> Image.Image:
    big = size * SUPERSAMPLE
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    if shape == "square":
        draw.rounded_rectangle((0, 0, big - 1, big - 1), radius=big * 0.215, fill=bg)
    elif shape == "circle":
        draw.ellipse((0, 0, big - 1, big - 1), fill=bg)

    scale = (big / 48.0) * fill
    centre = big / 2.0

    def place(points):
        return [(centre + (x - 24.0) * scale, centre + (y - 24.0) * scale)
                for x, y in points]

    draw.polygon(stroke_outline(place(ROOF), STROKE * scale), fill=roof)
    draw.polygon(stroke_outline(place(WALLS), STROKE * scale), fill=walls)
    return downsample(img, size)


def svg(shape: str, bg, roof, walls, fill: float) -> str:
    scale = 1024 / 48.0 * fill
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" '
        'width="1024" height="1024" role="img" aria-label="KROV">',
        "  <title>KROV</title>",
    ]
    if shape == "square":
        lines.append(f'  <rect width="1024" height="1024" rx="220" fill="{bg}"/>')
    elif shape == "circle":
        lines.append(f'  <circle cx="512" cy="512" r="512" fill="{bg}"/>')
    lines += [
        f'  <g transform="translate(512 512) scale({scale:.4f}) translate(-24 -24)" '
        f'fill="none" stroke-linecap="square" stroke-linejoin="miter">',
        f'    <path d="M7.5 23.5L24 7.5L40.5 23.5" stroke="{roof}" stroke-width="{STROKE}"/>',
        f'    <path d="M13 23.5V40.5H20.5V29.5H27.5V40.5H35V23.5" stroke="{walls}" stroke-width="{STROKE}"/>',
        "  </g>",
        "</svg>",
        "",
    ]
    return "\n".join(lines)


def label_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        ROOT / ".cache" / "IBMPlexMono-Regular.ttf",
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
    ):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def preview() -> None:
    cell_w, cell_h = 420, 470
    cols, rows, pad = 4, 2, 60
    strip_h = 150
    width = cols * cell_w + pad * 2
    height = rows * cell_h + pad * 2 + 90 + strip_h

    sheet = Image.new("RGB", (width, height), INK)
    draw = ImageDraw.Draw(sheet)
    title = label_font(26)
    name_font = label_font(19)
    note_font = label_font(15)

    draw.text((pad, pad), "KROV  /  PROFILE SET", font=title, fill=AMBER)
    draw.text((pad + 1, pad + 42), "sve varijante, 1:1", font=note_font, fill=SOFT)

    grounds = {
        "krov-primary": INK, "krov-circle": INK, "krov-light": BONE,
        "krov-amber": AMBER, "krov-mark": INK, "krov-mark-ink": BONE,
        "krov-mono-bone": INK, "krov-mono-ink": BONE,
    }
    label_colours = {
        "krov-primary": BONE, "krov-circle": BONE, "krov-light": INK,
        "krov-amber": INK, "krov-mark": BONE, "krov-mark-ink": INK,
        "krov-mono-bone": BONE, "krov-mono-ink": INK,
    }

    for i, v in enumerate(VARIANTS):
        cx = pad + (i % cols) * cell_w
        cy = pad + 90 + (i // cols) * cell_h
        cell = Image.new("RGB", (cell_w - 40, cell_w - 40), grounds[v["name"]])
        tile = render(320, v["shape"], v["bg"], v["roof"], v["walls"], v["fill"])
        cell.paste(tile, (0, 0), tile)
        sheet.paste(cell, (cx, cy))
        text = v["name"].removeprefix("krov-")
        draw.text((cx, cy + cell_w - 22), text, font=name_font, fill=label_colours[v["name"]])
        draw.text((cx, cy + cell_w + 6), v["use"], font=note_font, fill=SOFT)

    # Real-size check: the shape has to survive a 32 px avatar.
    strip_y = pad + rows * cell_h + 60
    draw.text((pad, strip_y), "1:1  ·  64 / 48 / 32 px", font=note_font, fill=SOFT)
    x = pad + 260
    for size in (64, 48, 32):
        tile = render(size, "square", INK, AMBER, BONE, 0.82)
        sheet.paste(tile, (x, strip_y - 18), tile)
        x += size + 22

    sheet.save(OUT / "_preview.png", optimize=True)
    print("wrote avatar/_preview.png")


def readme() -> None:
    rows = "\n".join(
        f'| `png/{v["name"]}-1024.png` | {v["use"]} |' for v in VARIANTS
    )
    text = f"""# KROV — profilne slike

Generisano sa `python make_avatar.py`. Geometrija je ista kao u `logo.svg`;
potez je podebljan sa 4.2 na 4.6 da bi ostao čitljiv na 48 px, a znak je
uvećan na 82% pločice tako da preživi kružni krop.

| fajl | upotreba |
|---|---|
{rows}

`svg/` sadrži iste varijante kao vektor, za štampu i za svaku buduću veličinu.
`_preview.png` je pregled svih varijanti i provera na 64, 48 i 32 px.

Boje: ink `#14120f`, bone `#f2ece1`, amber `#f0a34a`, deep amber `#a85a12`
(amber potamnjen da drži kontrast na bone podlozi).
"""
    (OUT / "README.md").write_text(text, encoding="utf-8", newline="\n")
    print("wrote avatar/README.md")


def main() -> int:
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    for v in VARIANTS:
        (SVG_DIR / f'{v["name"]}.svg').write_text(
            svg(v["shape"], v["bg"], v["roof"], v["walls"], v["fill"]),
            encoding="utf-8",
            newline="\n",
        )
        print(f'svg  {v["name"]}.svg')

        for size in v["sizes"]:
            tile = render(size, v["shape"], v["bg"], v["roof"], v["walls"], v["fill"])
            tile.save(PNG_DIR / f'{v["name"]}-{size}.png', optimize=True)
            print(f'png  {v["name"]}-{size}.png')

    preview()
    readme()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
