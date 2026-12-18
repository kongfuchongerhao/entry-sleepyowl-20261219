#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

The picture beside this file (entry.png, 1024x1024) is the entry: a
tiny owl in a cafe apron, one eye half-shut and feathers ruffled,
pouring steamed milk into a ceramic mug to reveal a hilariously
crooked heart. No text -- the frozen moment has to land at a glance.

This program copies entry.png to /output/entry.png and reports on
stderr if the picture ever drifts past the gate limits (PNG,
<=1 MiB, <=1024x1024).
"""

# Entrypoint: ship the picture, guard the gate limits.
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def png_size(data: bytes):
    """(width, height) from a PNG IHDR chunk, or None if not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = SOURCE.read_bytes()
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)
    if dest.stat().st_size != len(data):
        print("copy truncated: output size differs from entry.png", file=sys.stderr)
        return 1

    problems = []
    if len(data) > MAX_BYTES:
        problems.append(f"entry.png is {len(data)} bytes (max {MAX_BYTES})")
    size = png_size(data)
    if size is None:
        problems.append("entry.png is not a readable PNG")
    elif size[0] > MAX_SIDE or size[1] > MAX_SIDE:
        problems.append(f"entry.png is {size[0]}x{size[1]} (max {MAX_SIDE}x{MAX_SIDE})")
    for problem in problems:
        print(f"picture cap: {problem}", file=sys.stderr)
    if not problems:
        print(f"entry.png: {len(data)} bytes, {size[0]}x{size[1]}, within gate limits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
