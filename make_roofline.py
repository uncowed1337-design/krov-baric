"""Render the roofline band used on the page.

    python make_roofline.py

Five gables on one baseline — the five wallets — and the middle roof broken.
Two colours, one stroke weight, drawn at 2x so it stays crisp on a retina
screen. No photo, no gradient, no texture beyond a faint paper grain.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent

BG = "#14120f"
INK = "#f2ece1"
AMBER = "#f0a34a"

W, H = 3200, 900
BASE = 700
STROKE = 8
GRAIN = 0.035

BW = 260          # body width
WALL = 175        # wall height
ROOF = 135        # roof height
EAVE = 26         # overhang past the wall
GAP = 120         # space between houses


def point(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def dashed(d: ImageDraw.ImageDraw, pts, fill, width, on, off):
    """Dash a polyline that may bend: walk it, cut by arc length."""
    carry = 0.0
    draw = True
    for a, b in zip(pts, pts[1:]):
        seg = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        pos = 0.0
        while pos < seg:
            step = (on - carry) if draw else (off - carry)
            end = min(pos + step, seg)
            if draw:
                p0 = point(a, b, pos / seg)
                p1 = point(a, b, end / seg)
                d.line([p0, p1], fill=fill, width=width)
            carry += end - pos
            if carry >= (on if draw else off) - 1e-6:
                carry = 0.0
                draw = not draw
            pos = end


def roof(d: ImageDraw.ImageDraw, x: float, broken: bool) -> None:
    top = BASE - WALL
    apex_y = top - ROOF
    cx = x + BW / 2
    apex = (cx, apex_y)
    left = (x - EAVE, top)
    right = (x + BW + EAVE, top)

    # walls
    d.line([(x, top), (x, BASE)], fill=INK, width=STROKE)
    d.line([(x + BW, top), (x + BW, BASE)], fill=INK, width=STROKE)

    # door: a notch in the front wall, with a lintel across the top
    dw, dh = 62, 96
    dx = cx - dw / 2
    d.rectangle([dx, BASE - dh, dx + dw, BASE], fill=BG)
    d.line([(dx, BASE - dh), (dx + dw, BASE - dh)], fill=INK, width=STROKE)
    d.line([(dx, BASE - dh), (dx, BASE)], fill=INK, width=STROKE)
    d.line([(dx + dw, BASE - dh), (dx + dw, BASE)], fill=INK, width=STROKE)

    # roof
    if not broken:
        d.line([left, apex, right], fill=INK, width=STROKE, joint="curve")
        return

    # the break: both slopes stop short of the apex; the missing ridge is
    # drawn as a dashed amber ghost, the piece the money is meant to rebuild
    l_end = point(left, apex, 0.62)
    r_start = point(right, apex, 0.62)
    d.line([left, l_end], fill=INK, width=STROKE)
    d.line([r_start, right], fill=INK, width=STROKE)
    dashed(d, [l_end, apex, r_start], AMBER, 7, 20, 18)


def main() -> int:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    total = 5 * BW + 4 * GAP
    x0 = (W - total) / 2

    d.line([(140, BASE), (W - 140, BASE)], fill="#332e27", width=3)

    for i in range(5):
        roof(d, x0 + i * (BW + GAP), broken=(i == 2))

    # paper grain: a 3.5% blend toward neutral noise, invisible at a glance
    noise = Image.effect_noise((W, H), 26).convert("L")
    img = Image.blend(img, Image.merge("RGB", (noise, noise, noise)), GRAIN)

    out = ROOT / "roofline.png"
    img.save(out, optimize=True)
    print(f"wrote {out} {W}x{H}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
