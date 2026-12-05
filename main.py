#!/usr/bin/env python3
"""Entrypoint for news-image-20261205.

Copies entry.png (kept beside this file) to $MAKEFUN_OUTPUT_DIR
(default /output), after checking it really is a PNG. Stdlib only,
no network, fully deterministic: the same bytes every run.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = SRC.read_bytes()
    if data[:8] != PNG_MAGIC:
        print("error: entry.png is not a PNG file", file=sys.stderr)
        return 1
    dst = out_dir / "entry.png"
    dst.write_bytes(data)
    os.chmod(dst, 0o644)
    # Completeness check: the copy must be whole and non-empty.
    copied = dst.stat().st_size
    if copied == 0 or copied != len(data):
        print(f"error: incomplete copy ({copied} of {len(data)} bytes)",
              file=sys.stderr)
        return 1
    print(f"wrote {dst} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
