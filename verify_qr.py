"""Verify the QR codes in both pages decode to the right payloads.

Renders each <symbol> out of the inline sprite, decodes it with OpenCV, and
compares against the expected address. Run after build.py.
"""

from __future__ import annotations

import io
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent

EXPECTED = {
    "qr-sol": "DsRqf5YAJau1Ju5NL84eFFvNt354PHjy7gxPDo4BRXa6",
    "qr-evm": "0xFCFA9Fa671724B10aB958424B4fF3aBbCbDbb19B",
    "qr-tron": "TKGq4daeEBQTzcYzUdJjfn9UUVreN1EMzE",
    "qr-btc": "bitcoin:bc1qe32advjetsy6700qc89tr3e5xezjasmceqjn3w",
}


def render(symbol: str, modules: int, path_d: str, scale: int = 12) -> np.ndarray:
    """Draw the symbol's path into a bitmap at the given module scale."""
    img = np.full((modules * scale, modules * scale), 255, np.uint8)
    for m in re.finditer(r"M(\d+) (\d+)h(\d+)v(\d+)h-(\d+)z", path_d):
        x, y, w, h = (int(g) for g in m.groups()[:4])
        img[y * scale : (y + h) * scale, x * scale : (x + w) * scale] = 0
    return img


def main() -> int:
    html = io.open(ROOT / "index.html", encoding="utf-8").read()
    sprite = re.search(r'<svg class="sprite".*?</svg>', html, re.S)
    if not sprite:
        print("no sprite found")
        return 1

    detector = cv2.QRCodeDetector()
    failures = 0

    for sym in re.finditer(
        r'<symbol id="(qr-[a-z]+)" viewBox="0 0 (\d+) \2">.*?<path fill="[^"]*" d="([^"]+)"/>',
        sprite.group(0),
        re.S,
    ):
        sid, size, d = sym.group(1), int(sym.group(2)), sym.group(3)
        img = render(sid, size, d)
        text, _pts, _straight = detector.detectAndDecode(img)
        want = EXPECTED[sid]
        ok = text == want
        failures += 0 if ok else 1
        print(f"{sid:8} {size}x{size}  {'OK ' if ok else 'FAIL'}  {text or '(nothing decoded)'}")
        if not ok:
            print(f"         expected: {want}")

    for name in ("index.html", "en/index.html"):
        page = io.open(ROOT / name, encoding="utf-8").read()
        uses = set(re.findall(r'<use href="#(qr-[a-z]+)"', page))
        missing = set(EXPECTED) - uses
        extra = uses - set(EXPECTED)
        print(f"{name}: {len(uses)} codes used"
              + (f", missing {sorted(missing)}" if missing else "")
              + (f", unknown {sorted(extra)}" if extra else ""))

    print("FAILURES:", failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
