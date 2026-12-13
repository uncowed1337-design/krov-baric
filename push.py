"""Push the site to GitHub through the Git Data API.

No git binary is installed on this machine, so the commit is assembled from
blobs and pushed straight to the branch. Handles binary files (woff2, png).

    python push.py <owner/repo> <branch> <token> [message]
"""

from __future__ import annotations

import base64
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = "https://api.github.com"

SKIP_DIRS = {".git", "__pycache__", ".cache", ".vercel", "node_modules"}
SKIP_FILES = {".DS_Store"}


def call(url: str, token: str, method: str = "GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "authorization": f"token {token}",
            "accept": "application/vnd.github+json",
            "user-agent": "krov-push",
            "content-type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:400]
        raise SystemExit(f"{method} {url} -> {e.code}: {detail}")


def seed_empty_repo(repo: str, branch: str, token: str) -> str:
    """An empty repo has no git objects, so the blobs endpoint refuses.

    Writing one file through the Contents API creates the first commit and
    gives the tree API something to hang from. Returns the new tip.
    """
    readme = ROOT / "README.md"
    payload = {
        "message": "seed",
        "content": base64.b64encode(readme.read_bytes()).decode(),
        "branch": branch,
    }
    try:
        res = call(f"{API}/repos/{repo}/contents/README.md", token, "PUT", payload)
        print(f"seeded with README.md, commit {res['commit']['sha']}")
        return res["commit"]["sha"]
    except SystemExit as e:
        if "422" not in str(e) and "409" not in str(e):
            raise
        ref = call(f"{API}/repos/{repo}/git/ref/heads/{branch}", token)
        return ref["object"]["sha"]


def collect() -> list[tuple[str, Path]]:
    out = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.name in SKIP_FILES:
            continue
        out.append((rel.as_posix(), p))
    return out


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    repo, branch, token = sys.argv[1], sys.argv[2], sys.argv[3]
    message = sys.argv[4] if len(sys.argv) > 4 else "KROV — krov nad glavom za Barič"

    files = collect()
    print(f"{len(files)} files")

    # start from the current tip when the branch already exists
    parent = None
    try:
        ref = call(f"{API}/repos/{repo}/git/ref/heads/{branch}", token)
        parent = ref["object"]["sha"]
        print(f"existing tip {parent}")
    except SystemExit:
        print("empty repository: seeding the first commit")
        parent = seed_empty_repo(repo, branch, token)

    blobs = []
    for rel, path in files:
        raw = path.read_bytes()
        b = call(
            f"{API}/repos/{repo}/git/blobs",
            token,
            "POST",
            {
                "content": base64.b64encode(raw).decode(),
                "encoding": "base64",
            },
        )
        blobs.append(
            {
                "path": rel,
                "mode": "100755" if path.suffix in (".sh",) else "100644",
                "type": "blob",
                "sha": b["sha"],
            }
        )
        print(f"  blob {rel} ({len(raw)} bytes)")

    tree = call(
        f"{API}/repos/{repo}/git/trees", token, "POST", {"tree": blobs}
    )
    print(f"tree {tree['sha']}")

    commit_payload = {"message": message, "tree": tree["sha"]}
    if parent:
        commit_payload["parents"] = [parent]
    commit = call(f"{API}/repos/{repo}/git/commits", token, "POST", commit_payload)
    print(f"commit {commit['sha']}")

    if parent:
        call(
            f"{API}/repos/{repo}/git/refs/heads/{branch}",
            token,
            "PATCH",
            {"sha": commit["sha"], "force": False},
        )
    else:
        call(
            f"{API}/repos/{repo}/git/refs",
            token,
            "POST",
            {"ref": f"refs/heads/{branch}", "sha": commit["sha"]},
        )
    print(f"pushed to {repo}@{branch}")


if __name__ == "__main__":
    main()
