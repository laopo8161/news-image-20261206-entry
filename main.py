#!/usr/bin/env python3
"""news-image-20261206 entrypoint (Python 3.13, standard library only).

The entry is the picture next to this file, entry.png: a 1024x1024
infographic summing up Sunday 6 December 2026. This script copies
that picture to the grader's output directory, /output/entry.png
(or $MAKEFUN_OUTPUT_DIR for a local run), and checks it against the
gate: a PNG of at most 1 MiB and at most 1024 by 1024 pixels. Copying
one fixed file means both grading runs write identical bytes.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os, shutil, struct, sys

SIZE_LIMIT = 1 << 20
WIDTH_LIMIT = 1024
HEIGHT_LIMIT = 1024
MAGIC = b"\x89PNG\r\n\x1a\n"


def png_size(path):
    """Width and height from a PNG IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 29 or head[:8] != MAGIC or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(base, "entry.png")
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")

    shutil.copyfile(source, target)

    size = os.path.getsize(target)
    dims = png_size(target)
    faults = []
    if size > SIZE_LIMIT:
        faults.append("entry.png is %d bytes, over the %d-byte cap"
                      % (size, SIZE_LIMIT))
    if dims is None:
        faults.append("entry.png is not a PNG file")
    elif dims[0] > WIDTH_LIMIT or dims[1] > HEIGHT_LIMIT:
        faults.append("entry.png is %dx%d, over the %dx%d cap"
                      % (dims[0], dims[1], WIDTH_LIMIT, HEIGHT_LIMIT))
    if faults:
        sys.stderr.write("entry rejected:\n")
        for fault in faults:
            sys.stderr.write("  - %s\n" % fault)
        return 1
    sys.stdout.write("wrote %s (%d bytes, %dx%d)\n"
                     % (target, size, dims[0], dims[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
