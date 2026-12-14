# KROV — security audit, 14 Dec 2026

Target: https://krov-baric.vercel.app (production), source in this folder.
Scope: the deployed surface only — static pages, `/api/total`, and what the
deployment exposes by accident. No third-party hosts were tested.

## Findings and what changed

### F-01 — Internal tooling and campaign notes were served publicly (High)
`GET /build.py`, `/render.py`, `/tidy.py`, `/dev.py`, `/probe.py`,
`/verify_qr.py`, `/make_poster.py`, `/make_roofline.py`, `/PLAN.md` and
`/_preview` all returned 200 on production. `PLAN.md` is the worst of them: it
names the campaign this page is modelled on and describes the clone line by
line. The rest hand an attacker the whole generator, the deploy routine and the
housekeeping script.

Fix: `.vercelignore` now excludes every dev script, `PLAN.md`, `README.md`,
`_preview.html`, `avatar/`, `.cache/` and `__pycache__`. Only the runtime site
and `api/total.py` ship.

Note: the GitHub repo `uncowed1337-design/krov-baric` is public and still holds
`PLAN.md` in its history. Move the repo to private if that history matters.

### F-02 — CSP existed only as a meta tag (Medium)
`<meta http-equiv="Content-Security-Policy">` cannot carry `frame-ancestors`,
and it starts enforcing only after the parser reaches it. The page leaned on it
alone.

Fix: the full policy is now an HTTP header in `vercel.json`, with
`frame-ancestors 'none'` and `object-src 'none'` added. The meta tag stays as a
fallback with the same directives, so the two cannot disagree.

### F-03 — `/api/total` could be driven without limit (Medium)
The CDN caches the response for five minutes, but the cache key is the full
URL: `?cb=<random>` is a miss every time and lands on the function, which fans
out to ten upstream APIs — Etherscan among them. A short loop burns the API
quota and the function invocations.

Fix: per-client limit on *computes* (20 per 60 s, fixed window, swept so the
map cannot grow), `429` + `Retry-After`. Cache hits are never counted, so normal
traffic sees nothing.

### F-04 — Missing isolation headers (Low)
Added `Cross-Origin-Opener-Policy: same-origin` and
`Cross-Origin-Resource-Policy: same-origin`, widened `Permissions-Policy` to
cover usb/serial/bluetooth/hid.

### F-05 — `viber://` share link had no `rel` (Low)
Added `rel="noreferrer"` to both language editions, matching the other share
targets.

## Checked and clean
- No secrets, keys or tokens in the repo or the served tree.
- No inline script or style; the strict CSP costs nothing.
- Every `target="_blank"` already carries `rel="noopener noreferrer"`.
- No external subresources, no SRI gaps, no `http://` references.
- `amounts.js` / `copy.js` write only with `textContent`; no DOM sink reaches
  user input.
- Upstream calls in `api/total.py` are fixed URLs; no request parameter reaches
  them, so no SSRF surface.
- `POST`/`TRACE` on the function are rejected by the stdlib handler.
- No directory listing, no `.git`, no `.env`, no `__pycache__` on the wire.

## Verify after deploy
```
curl -sSI https://krov-baric.vercel.app/build.py      # expect 404
curl -sSI https://krov-baric.vercel.app/PLAN.md       # expect 404
curl -sSI https://krov-baric.vercel.app/ | findstr /i "content-security-policy cross-origin"
curl -sS  https://krov-baric.vercel.app/api/total     # expect the counter JSON
```
