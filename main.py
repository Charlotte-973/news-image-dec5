#!/usr/bin/env python3
"""Entry point for the news-image-20261205 entry.

Runs the front-page generator in this same directory. The generator
writes entry.png straight into MAKEFUN_OUTPUT_DIR when that variable
is set (the grader's read-only run); otherwise it writes beside the
script, and this entry point copies it into the output directory
(default "out"). Standard library only, no network, so the bytes are
identical either way.
"""

import os
import runpy
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    runpy.run_path(os.path.join(HERE, "gen_image.py"), run_name="__main__")
    dest = os.path.join(out_dir, "entry.png")
    src = os.path.join(HERE, "entry.png")
    if os.path.abspath(src) == os.path.abspath(dest):
        return
    if os.path.exists(src):
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(src, dest)
    elif not os.path.exists(dest):
        raise FileNotFoundError(dest)


if __name__ == "__main__":
    main()
