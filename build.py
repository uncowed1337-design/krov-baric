"""Build step: QR sprite + OG card.

Each QR encodes the same URI the button next to it uses, so scanning and
tapping lead to the same place. The sprite is injected into both pages at the
marker render.py leaves behind.

    python build.py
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

SOL = "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6"
EVM = "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B"
TRON = "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE"
BTC = "bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w"

SPL_USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SPL_USDT = "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"
ERC_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ERC_USDT = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
BEP_USDT = "0x55d398326f99059fF775485246999027B3197955"

# id -> payload
CODES: dict[str, str] = {
    "qr-sol-1": f"solana:{SOL}?label=KROV",
    "qr-sol-2": f"solana:{SOL}?spl-token={SPL_USDC}&label=KROV",
    "qr-sol-3": f"solana:{SOL}?spl-token={SPL_USDT}&label=KROV",
    "qr-eth-1": f"ethereum:{EVM}@1",
    "qr-eth-2": f"ethereum:{ERC_USDC}@1/transfer?address={EVM}",
    "qr-eth-3": f"ethereum:{ERC_USDT}@1/transfer?address={EVM}",
    "qr-bnb-1": f"ethereum:{BEP_USDT}@56/transfer?address={EVM}",
    "qr-tron-1": f"tron:{TRON}",
    "qr-btc-1": f"bitcoin:{BTC}?label=KROV",
}

INK = "#14120f"


def qr_path(payload: str) -> tuple[int, str]:
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=1, border=4)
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
    out = []
    for sid, payload in CODES.items():
        n, d = qr_path(payload)
        out.append(
            f'<symbol id="{sid}" viewBox="0 0 {n} {n}">'
            f'<rect width="{n}" height="{n}" fill="#fff"/>'
            f'<path fill="{INK}" d="{d}"/></symbol>'
        )
        print(f"  {sid}: {n}x{n}")
    return (
        '<svg class="sprite" aria-hidden="true" focusable="false" width="0" height="0">'
        + "".join(out)
        + "</svg>"
    )


def fetch(url: str, name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / name
    if not dest.exists():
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
    f_mid = ImageFont.truetype(str(serif), 48)
    f_small = ImageFont.truetype(str(mono), 22)
    f_tiny = ImageFont.truetype(str(mono), 18)

    m = 80
    d.text((m, 62), "KROV", font=f_small, fill=amber)
    d.line([(m, 104), (W - m, 104)], fill=line, width=1)
    d.text((m, 150), "Krov nad glavom", font=f_big, fill=ink)
    d.text((m, 258), "za Barič", font=f_big, fill=ink)
    d.text((m, 400), "Do 76.000 € za 40 krovova.", font=f_mid, fill=soft)
    d.line([(m, 500), (W - m, 500)], fill=line, width=1)
    d.text((m, 524), "SOL  ETH  BNB  TRON  BTC", font=f_small, fill=soft)
    d.text((W - m - 108, 524), "Barič, SRB", font=f_tiny, fill=amber)

    img.save(ROOT / "og.png", optimize=True)
    print(f"  og.png {W}x{H}")


def inject(marker: str, payload: str, files: list[Path]) -> None:
    for f in files:
        text = io.open(f, encoding="utf-8").read()
        if marker in text:
            text = text.replace(marker, payload, 1)
        else:
            text, count = re.subn(
                r'<svg class="sprite".*?</svg>', lambda _: payload, text, count=1, flags=re.S
            )
            if count == 0:
                print(f"  !! {f.name}: no marker and no sprite", file=sys.stderr)
                continue
        io.open(f, "w", encoding="utf-8", newline="\n").write(text)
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
