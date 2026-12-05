#!/usr/bin/env python3
"""Entry point for the news-image-20261205 entry.

Runs the front-page generator in this same directory, then copies the
resulting entry.png into the output directory named by
MAKEFUN_OUTPUT_DIR (default "out"). Standard library only, no network,
so the copied bytes are identical to the generated ones.
"""

import os
import runpy
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    runpy.run_path(os.path.join(HERE, "gen_image.py"), run_name="__main__")
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
