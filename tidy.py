"""Keep exactly one public address: the production domain.

Vercel mints a hash URL per deployment and two slug aliases per project. Only
`krov-baric.vercel.app` should resolve. This points the production alias at the
newest ready deployment, deletes the slug aliases and every older deployment,
then prints what is left.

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
DOMAIN = "krov-baric.vercel.app"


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

    deps = call("/v6/deployments", token,
                query=dict(q, projectId=pid, limit=20)).get("deployments", [])
    deps.sort(key=lambda d: d.get("created", 0), reverse=True)
    if not deps:
        raise SystemExit("no deployments")
    newest = deps[0]
    print(f"newest: {newest['url']} ({newest['readyState']})")
    if newest["readyState"] != "READY":
        raise SystemExit("newest is not ready, nothing touched")

    if not dry:
        call(f"/v2/deployments/{newest['uid']}/aliases", token, "POST",
             {"alias": DOMAIN}, q)
    print(f"alias {DOMAIN} -> newest")

    for a in call("/v4/aliases", token, query=dict(q, limit=100)).get("aliases", []):
        name = a.get("alias") or a.get("name") or ""
        if not name.startswith(PROJECT) or name == DOMAIN:
            continue
        if dry:
            print(f"  alias {name}: would delete")
            continue
        out = call(f"/v2/aliases/{a['uid']}", token, "DELETE", query=q)
        print(f"  alias {name}: {out.get('_error') or 'deleted'}")

    for d in deps[1:]:
        if dry:
            print(f"  deployment {d['url']}: would delete")
            continue
        out = call(f"/v13/deployments/{d['uid']}", token, "DELETE", query=q)
        print(f"  deployment {d['url']}: {out.get('_error') or 'deleted'}")

    left = call("/v6/deployments", token,
                query=dict(q, projectId=pid, limit=20)).get("deployments", [])
    names = [a.get("alias") or a.get("name") for a in
             call("/v4/aliases", token, query=dict(q, limit=100)).get("aliases", [])
             if (a.get("alias") or a.get("name") or "").startswith(PROJECT)]
    print("deployments:", [d["url"] for d in left])
    print("aliases    :", names)


if __name__ == "__main__":
    main()
