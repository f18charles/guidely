"""Uploads every file in data/sample-docs/ to a running Guidely backend.

Run this once before `python -m eval.benchmark` on a fresh clone / empty
index, so the benchmark's expected documents are actually indexed.

Since document upload is admin-only, this script logs in (registering a
fresh admin account if none exists yet -- the first user ever registered
automatically becomes admin) before uploading.

Usage:
    cd backend
    python -m eval.seed_docs
    # or, to use an existing admin account:
    python -m eval.seed_docs --username myadmin --password mypassword
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import httpx

SAMPLE_DOCS_DIR = Path(__file__).parent.parent / "data" / "sample-docs"


def get_auth_token(client: httpx.Client, username: str, password: str) -> str:
    """Logs in, registering a new account first if that username doesn't
    exist yet. On a fresh DB, this becomes the bootstrap admin."""
    resp = client.post("/auth/login", json={"username": username, "password": password}, timeout=10.0)
    if resp.status_code == 200:
        return resp.json()["access_token"]

    resp = client.post("/auth/register", json={"username": username, "password": password}, timeout=10.0)
    if resp.status_code == 200:
        body = resp.json()
        print(f"Registered new '{body['user']['role']}' account '{username}' for this run.")
        return body["access_token"]

    print(f"Could not authenticate as '{username}': HTTP {resp.status_code} {resp.text[:200]}", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--username", default="eval-admin")
    parser.add_argument("--password", default="eval-admin-password-1")
    args = parser.parse_args()

    files = sorted(p for p in SAMPLE_DOCS_DIR.iterdir() if p.is_file() and p.name != ".keep")
    if not files:
        print(f"No sample docs found in {SAMPLE_DOCS_DIR}", file=sys.stderr)
        return 1

    with httpx.Client(base_url=args.base_url) as client:
        try:
            client.get("/health", timeout=5.0).raise_for_status()
        except httpx.HTTPError as e:
            print(f"Cannot reach backend at {args.base_url} ({e}). Is uvicorn running?", file=sys.stderr)
            return 1

        token = get_auth_token(client, args.username, args.password)
        headers = {"Authorization": f"Bearer {token}"}

        for path in files:
            with open(path, "rb") as fh:
                resp = client.post(
                    "/documents/upload",
                    files={"file": (path.name, fh)},
                    headers=headers,
                    timeout=60.0,
                )
            if resp.status_code == 200:
                body = resp.json()
                print(f"indexed  {path.name:35s} chunks={body['chunks']}")
            elif resp.status_code == 403:
                print(f"FAILED   {path.name:35s} HTTP 403: '{args.username}' is not an admin. Use --username/--password for an admin account.")
            else:
                print(f"FAILED   {path.name:35s} HTTP {resp.status_code}: {resp.text[:200]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
