"""Uploads every file in data/sample-docs/ to a running Guidely backend.

Run this once before `python -m eval.benchmark` on a fresh clone / empty
index, so the benchmark's expected documents are actually indexed.

Usage:
    cd backend
    python -m eval.seed_docs
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import httpx

SAMPLE_DOCS_DIR = Path(__file__).parent.parent / "data" / "sample-docs"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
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

        for path in files:
            with open(path, "rb") as fh:
                resp = client.post(
                    "/documents/upload",
                    files={"file": (path.name, fh)},
                    timeout=60.0,
                )
            if resp.status_code == 200:
                body = resp.json()
                print(f"indexed  {path.name:35s} chunks={body['chunks']}")
            else:
                print(f"FAILED   {path.name:35s} HTTP {resp.status_code}: {resp.text[:200]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
