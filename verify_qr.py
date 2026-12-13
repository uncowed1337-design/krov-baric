"""Decode every QR in the sprite and check it against the intended payload.

Renders each <symbol> to a bitmap with OpenCV and decodes it, so a typo in a
transfer URI is caught before it ships.
"""

from __future__ import annotations

import io
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent

SOL = "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6"
EVM = "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B"
TRON = "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE"
BTC = "bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w"
SPL_USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
SPL_USDT = "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB"
ERC_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ERC_USDT = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
BEP_USDT = "0x55d398326f99059fF775485246999027B3197955"

EXPECTED = {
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


def render(modules: int, path_d: str, scale: int = 12) -> np.ndarray:
    img = np.full((modules * scale, modules * scale), 255, np.uint8)
    for m in re.finditer(r"M(\d+) (\d+)h(\d+)v(\d+)h-(\d+)z", path_d):
        x, y, w, h = (int(g) for g in m.groups()[:4])
        img[y * scale:(y + h) * scale, x * scale:(x + w) * scale] = 0
    return img


def norm(s: str) -> str:
    return urllib_unquote(s or "")


def urllib_unquote(s: str) -> str:
    from urllib.parse import unquote

    return unquote(s)


def main() -> int:
    html = io.open(ROOT / "index.html", encoding="utf-8").read()
    sprite = re.search(r'<svg class="sprite".*?</svg>', html, re.S)
    if not sprite:
        print("no sprite")
        return 1

    det = cv2.QRCodeDetector()
    bad = 0

    for m in re.finditer(
        r'<symbol id="(qr-[a-z0-9-]+)" viewBox="0 0 (\d+) \2">.*?<path fill="[^"]*" d="([^"]+)"/>',
        sprite.group(0),
        re.S,
    ):
        sid, size, d = m.group(1), int(m.group(2)), m.group(3)
        text, _p, _s = det.detectAndDecode(render(size, d))
        got = norm(text)
        want = EXPECTED[sid]
        ok = got == want
        bad += 0 if ok else 1
        print(f"{sid:10} {size}x{size} {'OK  ' if ok else 'FAIL'} {got or '(nothing)'}")
        if not ok:
            print(f"{'':10} expected {want}")

    for name in ("index.html", "en/index.html"):
        page = io.open(ROOT / name, encoding="utf-8").read()
        used = set(re.findall(r'<use href="#(qr-[a-z0-9-]+)"', page))
        missing = set(EXPECTED) - used
        print(f"{name}: {len(used)} codes" + (f", MISSING {sorted(missing)}" if missing else ""))

    print("failures:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
