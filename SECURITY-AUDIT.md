# KROV — security audit, 14 Dec 2026

**Target:** https://krov-baric.vercel.app (production alias)
**Source:** `C:\Users\pc\Documents\Default Project\krov`
**Repo:** `uncowed1337-design/krov-baric` @ `main`
**Method:** cyber-routing-brain → lanes L3 (API exploitation) + L4 (white-box audit),
primary playbook `api-security`, support `api-recon`; knowledge pack WSTG/CWE.
**Scope:** the deployed static surface, `/api/total`, and what the deployment
exposes by accident. No third-party host was tested.

## Findings

| ID | Severity | CWE | WSTG | Finding | Status |
|---|---|---|---|---|---|
| F-01 | High | CWE-540, CWE-538 | WSTG-CONF-04 | Build/deploy tooling and campaign notes served publicly | Fixed |
| F-02 | Medium | CWE-693 | WSTG-CONF-10, WSTG-CONF-12 | CSP existed only as a meta tag | Fixed |
| F-03 | Medium | CWE-400, CWE-770 | WSTG-APIT-06 | Per-client limit keyed on a client-controlled header | Fixed |
| F-04 | Low | CWE-693 | WSTG-CONF-12 | No COOP/CORP, narrow Permissions-Policy | Fixed |
| F-05 | Low | CWE-79 (adjacent) | WSTG-CLNT-01 | `viber://` share link without `rel` | Fixed |

### F-01 — Internal tooling and campaign notes were public (High)
`GET /build.py`, `/render.py`, `/tidy.py`, `/dev.py`, `/probe.py`,
`/verify_qr.py`, `/make_poster.py`, `/make_roofline.py`, `/PLAN.md` and
`/_preview` all returned **200**. `PLAN.md` is the worst: it names the campaign
this page is modelled on and describes the clone line by line. The scripts hand
over the generator, the deploy routine and the housekeeping API calls.

**Fix:** `.vercelignore` excludes every dev script, `PLAN.md`, `README.md`,
`_preview.html`, `avatar/`, `.cache/` and `__pycache__`. Only the runtime site
and `api/total.py` ship.

**Retest:** every one of those paths now returns 404, with and without a cache
buster. Verified after deploy.

### F-02 — CSP was meta-only (Medium)
`<meta http-equiv="Content-Security-Policy">` cannot carry `frame-ancestors`,
and it only starts enforcing once the parser reaches it. The page relied on it
alone, so framing and the pre-meta window were unguarded by policy.

**Fix:** the full policy is an HTTP header in `vercel.json`, plus
`frame-ancestors 'none'` and `object-src 'none'`. The meta tag stays as a
fallback with the same directives.

**Retest:** header present on `/`, `/en` and `/api/total`; meta unchanged in
both editions; no inline script or style on the page, so nothing is blocked.

### F-03 — Rate limit keyed on a header the client controls (Medium)
`/api/total` caches for 300 s, but the cache key is the whole URL: every unique
`?cb=` is a miss that reaches the function and can fan out to ten upstream APIs
(Etherscan among them).

Test: 30 requests, unique query each, rotating `X-Forwarded-For` — **30/30
returned 200**, no 429. The per-IP bucket is decorative when the IP comes from
a header.

**Fix:** two ceilings. Per-client (20 computes / 60 s) on the header address,
and an instance-wide ceiling (60 / 60 s) that does not depend on any header.
When either trips, the function serves the last known figure instead of a 429,
so a donor never sees a dead counter. 429 only when there is no figure yet.
Cache hits are never counted.

**Residual risk:** state is per warm instance, not shared. Under a cold-instance
burst the ceiling is per instance. The instance cache (300 s) is the real
absorber; the ceilings bound a runaway loop on any one instance.

### F-04 — Missing isolation headers (Low)
Added `Cross-Origin-Opener-Policy: same-origin`,
`Cross-Origin-Resource-Policy: same-origin`, and widened `Permissions-Policy`
to `usb`, `serial`, `bluetooth`, `hid`.

### F-05 — `viber://` share link without `rel` (Low)
Added `rel="noreferrer"` in both editions, matching WhatsApp and Telegram.

## Phases run (api-security playbook)

| Phase | Result |
|---|---|
| 1. Discovery | Only `/api/total` exists. No swagger/openapi, no GraphQL, no source maps, no directory listing, no `.git`, no `.env`. |
| 2. Authentication | N/A — no auth, no sessions, no tokens, no cookies. |
| 3. Authorization | N/A — one public read endpoint, no objects, no roles. |
| 4. GraphQL | N/A — no GraphQL surface. |
| 5. Input validation | `POST/PUT/PATCH/DELETE/OPTIONS` → 501. `/api/Total`, `/api/total/x`, `/API/total` → 404. `/api/total/`, `/api//total` → 308 to the canonical path. `/api/total%2f` → 200, same body. HPP, `callback=`, `format=`, `<script>` in a param: no reflection, identical 138-byte body. |
| 6. Business logic | N/A — read-only counter, no money movement, no writes. |
| 7. WebSocket | N/A — no upgrade endpoints. |
| 8. Rate-limit trust | **Finding F-03.** XFF spoofing bypasses the per-IP bucket; mitigated with the instance ceiling. |
| 9. Data exposure | Response is `{usd, wallets, prices}` only. No upstream key, no address list, no stack traces. |
| 10. Regression | Each retest below is a plain curl; none is state dependent. |

## Checked and clean

- No secrets, keys or tokens in the repo or the served tree.
- No inline script or style; the strict CSP costs nothing.
- Every `target="_blank"` carries `rel="noopener noreferrer"`.
- No external subresources, no SRI gap, no `http://` reference.
- `amounts.js` / `copy.js` write only through `textContent`; no DOM sink
  reaches user input. `{...rates, ...d.prices}` cannot pollute a prototype.
- Upstream URLs in `api/total.py` are constants; no request parameter reaches
  them, so no SSRF surface.
- No reflected input anywhere on the function's response.
- HSTS preloaded, `nosniff`, `X-Frame-Options: DENY`, referrer policy set.

## Retest

```
curl -sSI https://krov-baric.vercel.app/           # CSP, COOP, CORP, Permissions-Policy
curl -sSL  https://krov-baric.vercel.app/build.py  # 404
curl -sSL  https://krov-baric.vercel.app/PLAN.md   # 404
curl -sS   https://krov-baric.vercel.app/api/total # {"usd":..,"wallets":..,"prices":{..}}
curl -sS -X POST -o NUL -w "%{http_code}" https://krov-baric.vercel.app/api/total  # 501
```

## Open item for the owner

The GitHub repo `uncowed1337-design/krov-baric` is **public** and `PLAN.md` is
still in its history, naming the campaign this page was modelled on. The file
is gone from the current tree. Making the repo private removes the history too.
