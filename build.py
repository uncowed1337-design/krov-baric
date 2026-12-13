"""Build step for the KROV site.

Generates:
  - the inline QR sprite injected into index.html and sr/index.html
    (replaces the <!--QR-SPRITE--> marker, idempotent)
  - og.png, the social card

Run:  python build.py
Requires: qrcode, pillow
"""

from __future__ import annotations

import io
import re
import sys
import urllib.request
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_M

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"

# address -> (sprite id, payload encoded in the QR, human label)
CODES: dict[str, tuple[str, str, str]] = {
    "sol": (
        "qr-sol",
        "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6",
        "QR code to send SOL, USDC or USDT on Solana",
    ),
    "evm": (
        "qr-evm",
        "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B",
        "QR code to send on Ethereum or BNB Chain",
    ),
    "tron": (
        "qr-tron",
        "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE",
        "QR code to send USDT on Tron",
    ),
    "btc": (
        "qr-btc",
        "bitcoin:bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w",
        "QR code to send Bitcoin",
    ),
}

INK = "#14120f"


def qr_path(payload: str) -> tuple[int, str]:
    """Return (viewbox size, path data) with one rect-run per scanline run."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=1,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)

    runs: list[str] = []
    for y, row in enumerate(matrix):
        x = 0
        while x < n:
            if not row[x]:
                x += 1
                continue
            start = x
            while x < n and row[x]:
                x += 1
            runs.append(f"M{start} {y}h{x - start}v1h-{x - start}z")
    return n, "".join(runs)


def sprite() -> str:
    symbols = []
    for key, (sid, payload, label) in CODES.items():
        n, d = qr_path(payload)
        symbols.append(
            f'<symbol id="{sid}" viewBox="0 0 {n} {n}">'
            f'<rect width="{n}" height="{n}" fill="#fff"/>'
            f'<path fill="{INK}" d="{d}"/>'
            f"</symbol>"
        )
        print(f"  {key}: {n}x{n} modules (with border), {len(d)} bytes")
    return '<svg class="sprite" aria-hidden="true" focusable="false" width="0" height="0">' + "".join(symbols) + "</svg>"


def fetch(url: str, name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / name
    if not dest.exists():
        print(f"  fetch {name}")
        with urllib.request.urlopen(url, timeout=60) as r:
            dest.write_bytes(r.read())
    return dest


def og_card() -> None:
    from PIL import Image, ImageDraw, ImageFont

    serif = fetch(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/instrumentserif/InstrumentSerif-Regular.ttf",
        "InstrumentSerif-Regular.ttf",
    )
    mono = fetch(
        "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Regular.ttf",
        "IBMPlexMono-Regular.ttf",
    )

    W, H = 1200, 630
    bg, ink, soft, line, amber = "#14120f", "#f2ece1", "#a89e90", "#322d27", "#f0a34a"
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    f_big = ImageFont.truetype(str(serif), 104)
    f_mid = ImageFont.truetype(str(serif), 52)
    f_small = ImageFont.truetype(str(mono), 22)
    f_tiny = ImageFont.truetype(str(mono), 18)

    m = 80
    d.text((m, 62), "KROV", font=f_small, fill=amber)
    d.line([(m, 104), (W - m, 104)], fill=line, width=1)

    d.text((m, 150), "Krov nad glavom", font=f_big, fill=ink)
    d.text((m, 258), "za Barič", font=f_big, fill=ink)

    d.text((m, 400), "Kripto donacije za porodice bez krova.", font=f_mid, fill=soft)

    d.line([(m, 500), (W - m, 500)], fill=line, width=1)
    d.text((m, 524), "5 mreža  ·  SOL  ETH  BNB  TRON  BTC", font=f_small, fill=soft)
    d.text((W - m - 108, 524), "Barič, SRB", font=f_tiny, fill=amber)

    img.save(ROOT / "og.png", optimize=True)
    print(f"  og.png {W}x{H}")


def inject(marker: str, payload: str, files: list[Path]) -> None:
    for f in files:
        text = f.read_text(encoding="utf-8")
        if marker not in text:
            # already built: swap the existing sprite block for the fresh one
            text, count = re.subn(
                r'<svg class="sprite".*?</svg>', lambda _: payload, text, count=1, flags=re.S
            )
            if count == 0:
                print(f"  !! {f.name}: no marker and no sprite found", file=sys.stderr)
                continue
        else:
            text = text.replace(marker, payload, 1)
        f.write_text(text, encoding="utf-8")
        print(f"  wrote {f.relative_to(ROOT)}")


def main() -> int:
    print("qr sprite:")
    block = sprite()

    print("og card:")
    og_card()

    print("inject:")
    inject("<!--QR-SPRITE-->", block, [ROOT / "index.html", ROOT / "en" / "index.html"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
