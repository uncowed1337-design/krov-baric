"""Keep exactly one public address for the project.

Vercel creates three kinds of hostname for every push:

  krov-baric.vercel.app                                  the production domain
  <project>-<hash>-<slug>.vercel.app                     per-deployment URL
  <project>-<slug>.vercel.app, <project>-git-main-<slug> auto project aliases

Only the first should be reachable. This script deletes the auto aliases and
every deployment except the newest one, then leaves the production alias
pointing at that deployment. Run it after a push that triggered a rebuild.

    $env:VERCEL_TOKEN = "..."
    python tidy.py <token> <team-id> <project-id> [--dry]
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.vercel.com"
PROJECT = "krov-baric"
PRODUCTION_DOMAIN = "krov-baric.vercel.app"


def call(path, token, method="GET", payload=None, query=None):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "authorization": f"Bearer {token}",
            "content-type": "application/json",
            "user-agent": "krov-tidy",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_detail": e.read().decode(errors="replace")[:200]}


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    token, team, pid = sys.argv[1:4]
    dry = "--dry" in sys.argv
    q = {"teamId": team}

    # 1. every deployment of this project, newest first
    deps = call("/v6/deployments", token,
                query=dict(q, projectId=pid, limit=20)).get("deployments", [])
    deps.sort(key=lambda d: d.get("created", 0), reverse=True)
    if not deps:
        raise SystemExit("no deployments found")
    newest = deps[0]
    print(f"newest: {newest['url']} ({newest['readyState']})")

    if newest["readyState"] != "READY":
        raise SystemExit("newest deployment is not ready; not touching anything")

    # 2. production domain must point at the newest build
    if not dry:
        call(f"/v2/deployments/{newest['uid']}/aliases", token, "POST",
             {"alias": PRODUCTION_DOMAIN}, q)
    print(f"alias {PRODUCTION_DOMAIN} -> {newest['url']}")

    # 3. drop the auto aliases that carry the slug
    for a in call("/v4/aliases", token, query=dict(q, limit=100)).get("aliases", []):
        name = a.get("alias") or a.get("name") or ""
        if not name.startswith(PROJECT) or name == PRODUCTION_DOMAIN:
            continue
        if dry:
            print(f"  alias {name}: would delete")
            continue
        out = call(f"/v2/aliases/{a['uid']}", token, "DELETE", query=q)
        print(f"  alias {name}: {out.get('_error') or 'deleted'}")

    # 4. drop every older deployment, so its hash URL stops resolving
    for d in deps[1:]:
        if dry:
            print(f"  deployment {d['url']}: would delete")
            continue
        out = call(f"/v13/deployments/{d['uid']}", token, "DELETE", query=q)
        print(f"  deployment {d['url']}: {out.get('_error') or 'deleted'}")

    left = call("/v6/deployments", token,
                query=dict(q, projectId=pid, limit=20)).get("deployments", [])
    print("remaining deployments:", [d["url"] for d in left])
    names = [a.get("alias") or a.get("name") for a in
             call("/v4/aliases", token, query=dict(q, limit=100)).get("aliases", [])
             if (a.get("alias") or a.get("name") or "").startswith(PROJECT)]
    print("remaining aliases    :", names)


if __name__ == "__main__":
    main()
