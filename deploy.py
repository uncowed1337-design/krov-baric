"""Create, configure and deploy the Vercel project from the GitHub repo.

    $env:VERCEL_TOKEN = "..."          # never hardcode it here
    python deploy.py <token> <team-id> <repo> <project-name>

Uses the REST API directly: no CLI, no login round trip. Prints the
deployment URL and the project's production alias when it is ready.
The Etherscan key comes from the environment, same as the function does.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.vercel.com"
ETHERSCAN_KEY = os.environ.get("ETHERSCAN_API_KEY", "")


def call(path: str, token: str, method: str = "GET", payload=None, query=None, ok404=False):
    url = API + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "authorization": f"Bearer {token}",
            "content-type": "application/json",
            "user-agent": "krov-deploy",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        if ok404 and e.code == 404:
            return {}
        raise SystemExit(f"{method} {path} -> {e.code}: {detail[:500]}")


def main() -> None:
    if len(sys.argv) < 5:
        raise SystemExit(__doc__)
    token, team, repo, name = sys.argv[1:5]
    q = {"teamId": team}

    # 1. project, linked to the GitHub repo so every push redeploys
    existing = call(f"/v9/projects/{name}", token, query=q, ok404=True)
    if existing.get("id"):
        project = existing
        print(f"project exists: {project['id']}")
    else:
        project = call(
            "/v11/projects",
            token,
            "POST",
            {
                "name": name,
                "framework": None,
                "gitRepository": {"type": "github", "repo": repo},
            },
            q,
        )
        print(f"project created: {project['id']}")

    pid = project["id"]

    # 2. env var for the Ethereum leg of the donation counter
    try:
        call(
            f"/v10/projects/{pid}/env",
            token,
            "POST",
            {
                "key": "ETHERSCAN_API_KEY",
                "value": ETHERSCAN_KEY,
                "type": "encrypted",
                "target": ["production", "preview", "development"],
            },
            q,
        )
        print("env ETHERSCAN_API_KEY set")
    except SystemExit as e:
        if "ENV_CONFLICT" in str(e) or "already exists" in str(e):
            print("env ETHERSCAN_API_KEY already present")
        else:
            print(f"env: {e}")

    # 3. deploy the current HEAD of the linked branch
    dep = call(
        "/v13/deployments",
        token,
        "POST",
        {
            "name": name,
            "project": pid,
            "target": "production",
            "gitSource": {
                "type": "github",
                "repoId": project["link"]["repoId"],
                "ref": project.get("link", {}).get("productionBranch") or "main",
            },
        },
        q,
    )
    print(f"deployment {dep['id']} queued")

    # 4. wait for it
    for _ in range(60):
        time.sleep(5)
        d = call(f"/v13/deployments/{dep['id']}", token, query=q)
        state = d.get("readyState") or d.get("status")
        print(f"  {state}")
        if state in ("READY", "ERROR", "CANCELED"):
            break

    if state != "READY":
        raise SystemExit(f"deployment ended {state}")

    print(f"url: https://{d['url']}")

    # 5. production alias
    try:
        aliases = call(f"/v4/projects/{pid}/domains", token, query=q)
        for a in aliases.get("domains", []):
            print(f"alias: https://{a['name']}")
    except SystemExit as e:
        print(f"aliases: {e}")


if __name__ == "__main__":
    main()
