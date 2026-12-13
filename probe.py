"""Probe every address a visitor could reach, and say what it serves."""

import re
import urllib.error
import urllib.request

URLS = [
    "https://krov-baric.vercel.app/",
    "https://krov-baric.vercel.app/en",
    "https://krov-baric.vercel.app/api/total",
    "https://krov-baric-2doy25164-krovbaric.vercel.app/",
    "https://krov-baric-krovbaric.vercel.app/",
    "https://krov-baric-git-main-krovbaric.vercel.app/",
    "https://krov-baric-1k3arwiuv-uncowed1337-design.vercel.app/",
    "https://krov-baric-uncowed1337-design.vercel.app/",
]


def check(url: str) -> None:
    req = urllib.request.Request(url, headers={"user-agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code:4}   {url}")
        return
    except Exception as e:
        print(f"ERR {type(e).__name__:10} {url}")
        return

    real = 'class="sprite"' in body or body.lstrip().startswith('{"usd"')
    auth = "Login – Vercel" in body or "vercel authentication" in body.lower()
    verdict = "SITE" if real else ("AUTH WALL" if auth else f"HTTP {status}")
    print(f"{verdict:10} {url}")


for u in URLS:
    check(u)
