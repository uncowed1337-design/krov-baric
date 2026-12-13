"""Local preview server. Serves the static site and answers /api/total.

    python dev.py            # http://127.0.0.1:8000
    python dev.py 3000

Not deployed — Vercel serves the static files and runs api/total.py itself.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_total():
    spec = importlib.util.spec_from_file_location("total", ROOT / "api" / "total.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def do_GET(self) -> None:  # noqa: N802
        if self.path.split("?")[0].rstrip("/") == "/api/total":
            total = load_total()
            payload = json.dumps(total.body()).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("cache-control", "no-store")
            self.send_header("content-length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s\n" % (fmt % args))


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as httpd:
        print(f"http://127.0.0.1:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
