#!/usr/bin/env python3
"""Restore publicly downloadable G9 corpus fixtures and verify SHA-256 hashes."""

import base64
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

MANIFEST = Path(__file__).resolve().parent.parent / "tests" / "g9_corpus_manifest.json"
DEFAULT_OUT = Path(__file__).resolve().parent.parent / "test_corpus"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    ok = True
    for item in manifest["fixtures"]:
        name = item["filename"]
        dst = out_dir / name
        if not item.get("auto_download"):
            status = "PRESENT" if dst.exists() else "MANUAL_RESTORE_REQUIRED"
            print(f"[{status}] {name} ({item['category']})")
            continue

        if dst.exists() and item.get("sha256"):
            cur = sha256_bytes(dst.read_bytes())
            if cur == item["sha256"]:
                print(f"[OK_CACHED] {name} sha256={cur[:16]}...")
                continue

        print(f"[DOWNLOADING] {name} from {item['url']}")
        req = urllib.request.Request(item["url"], headers={"User-Agent": "curl/8.7.1"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        data = base64.b64decode(raw) if item.get("encoding") == "base64" else raw
        actual_sha = sha256_bytes(data)

        if item.get("size_bytes") and len(data) != item["size_bytes"]:
            print(f"[FAIL_SIZE] {name}: expected {item['size_bytes']}, got {len(data)}")
            ok = False
            continue
        if item.get("sha256") and actual_sha != item["sha256"]:
            print(f"[FAIL_HASH] {name}: expected {item['sha256']}, got {actual_sha}")
            ok = False
            continue

        dst.write_bytes(data)
        print(f"[OK] {name} size={len(data)} sha256={actual_sha[:16]}...")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
