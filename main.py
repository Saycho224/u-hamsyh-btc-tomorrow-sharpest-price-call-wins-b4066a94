# SPDX-License-Identifier: MIT
"""Write tomorrow's BTC price call to the make.fun output directory.

Reads the call from entry.txt next to this script, checks it against the
competition gate (UTF-8, 1-400 characters, one or two sentences, not blank),
then copies it byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.txt and verifies
the copy by comparing SHA-256 digests.
"""

import hashlib
import os
import sys
from pathlib import Path


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sentence_count(text: str) -> int:
    return sum(1 for ch in text if ch in ".!?")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.txt"
    raw = source.read_bytes()
    text = raw.decode("utf-8")
    if not text.strip():
        print("entry.txt is blank", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 400:
        print(f"entry.txt is {len(text)} chars, gate is 1-400", file=sys.stderr)
        return 1
    sentences = _sentence_count(text)
    if sentences < 1 or sentences > 2:
        print(f"entry has {sentences} sentences, gate is 1-2", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_bytes(raw)
    src_hash = _sha256(raw)
    written = target.read_bytes()
    dst_hash = _sha256(written)
    if src_hash != dst_hash:
        print("copy mismatch: source and output differ", file=sys.stderr)
        return 1
    if written.decode("utf-8") != text:
        print("copy mismatch: decoded output differs from source", file=sys.stderr)
        return 1
    print(f"wrote {target} ({len(raw)} bytes, {sentences} sentences, sha256 {dst_hash})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
