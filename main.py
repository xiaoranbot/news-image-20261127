"""Run the news-image-20261127 entry.

The front page for Friday 27 November 2026 is rendered ahead of time by
generate.py (Pillow + DejaVu, deterministic) and stored as entry.png.
This program only places that file where the harness collects it:
$MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png when the variable
is unset. Standard library only, no network, same bytes every run.
"""

import os
import shutil
import sys
from pathlib import Path


def entry_image():
    """The rendered front page shipped in this repository."""
    return Path(__file__).resolve().parent / "entry.png"


def output_dir():
    """The harness output directory, created if it is missing."""
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    path = Path(raw)
    path.mkdir(parents=True, exist_ok=True)
    return path


def main():
    src = entry_image()
    if not src.is_file():
        print("missing entry image:", src, file=sys.stderr)
        return 1
    dst = output_dir() / "entry.png"
    shutil.copyfile(src, dst)
    dst.chmod(0o644)
    if dst.stat().st_size != src.stat().st_size:
        print("copy size mismatch:", dst, file=sys.stderr)
        return 1
    print("wrote", dst, dst.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
