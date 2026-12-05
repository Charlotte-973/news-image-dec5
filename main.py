"""Copy the pre-rendered entry.png to the grader output directory.

Stdlib only: the grader image may not have Pillow installed, so this
script never imports PIL and never runs the generator. It only copies
the PNG that is already committed next to this file.
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"

    try:
        data = source.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {source}: {exc}", file=sys.stderr)
        return 1

    if len(data) == 0 or data[:8] != PNG_MAGIC:
        print("error: entry.png is missing or is not a PNG file", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.png"
        target.write_bytes(data)
        os.chmod(target, 0o644)
    except OSError as exc:
        print(f"error: cannot write output: {exc}", file=sys.stderr)
        return 1

    try:
        size = target.stat().st_size
    except OSError as exc:
        print(f"error: cannot stat output: {exc}", file=sys.stderr)
        return 1

    if size != len(data) or size == 0:
        print(
            f"error: output size {size} does not match source size {len(data)}",
            file=sys.stderr,
        )
        return 1

    print(f"wrote {size} bytes to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
