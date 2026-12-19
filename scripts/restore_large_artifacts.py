#!/usr/bin/env python3
"""Restore large benchmark artifacts split for the GitHub API import.

Each shard contains the next consecutive byte range of one source file.
This script verifies the reconstructed Git blob SHA-1 and byte count before
writing, so it cannot silently restore corrupted or out-of-order data.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = {
    "results/aggregate/fair_benchmark_runs.csv": {
        "size": 9570055,
        "git_blob_sha1": "89cd4d9a4f4097ebbc78a6c08ad0ea5b8d485972",
        "parts": 15,
    },
    "results/feature_cache.tar.gz": {
        "size": 17851008,
        "git_blob_sha1": "c816f058867fd6532aa3b12b74427a13809e3966",
        "parts": 27,
    },
    "results/pairwise_4_12/fair_benchmark_runs.csv": {
        "size": 3171877,
        "git_blob_sha1": "d0db1cefbf27ce31937a02736cb74a7473b90442",
        "parts": 5,
    },
    "results/pairwise_6_10/fair_benchmark_runs.csv": {
        "size": 3195750,
        "git_blob_sha1": "3091bbb5c42bcad0df8b22e0e924b6abd027f01c",
        "parts": 5,
    },
}


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def restore(relative_path: str, info: dict, verify_only: bool, force: bool) -> None:
    part_prefix = ROOT / "data-shards" / relative_path
    encoded_parts = [
        part_prefix.with_name(part_prefix.name + f".part-{index:03d}").read_bytes().strip()
        for index in range(1, info["parts"] + 1)
    ]
    encoded = b"".join(encoded_parts)
    try:
        payload = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"{relative_path}: invalid base64 shard data") from exc
    if len(payload) != info["size"]:
        raise ValueError(
            f"{relative_path}: size mismatch: expected {info['size']}, got {len(payload)}"
        )
    actual_sha = git_blob_sha1(payload)
    if actual_sha != info["git_blob_sha1"]:
        raise ValueError(
            f"{relative_path}: Git blob SHA mismatch: "
            f"expected {info['git_blob_sha1']}, got {actual_sha}"
        )

    destination = ROOT / relative_path
    if destination.exists():
        existing_sha = git_blob_sha1(destination.read_bytes())
        if existing_sha == info["git_blob_sha1"]:
            print(f"OK (already restored): {relative_path}")
            return
        if not force:
            raise FileExistsError(
                f"{destination} exists with different content; use --force to replace it"
            )

    if not verify_only:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        print(f"RESTORED: {relative_path} ({len(payload):,} bytes, SHA {actual_sha})")
    else:
        print(f"VERIFIED: {relative_path} ({len(payload):,} bytes, SHA {actual_sha})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "artifacts", nargs="*", metavar="ARTIFACT",
        help="Optional artifact paths to restore; defaults to all four.",
    )
    parser.add_argument(
        "--verify-only", action="store_true",
        help="Verify selected shards without writing restored files.",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Replace an existing destination only after the reconstructed data verifies.",
    )
    args = parser.parse_args()
    selected = args.artifacts or list(ARTIFACTS)
    unknown = [path for path in selected if path not in ARTIFACTS]
    if unknown:
        parser.error("unknown artifact path(s): " + ", ".join(unknown))
    try:
        for relative_path in selected:
            restore(relative_path, ARTIFACTS[relative_path], args.verify_only, args.force)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
