#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. — make.fun entry.

Copies the committed fridge picture (fridge.png) to /output/entry.png
using only the Python standard library, so it runs in the grader's
sandbox (python3.13, no Pillow, no network, read-only repo).

The joke, readable in two seconds: at exactly 3 a.m. one brave egg in
a red bandana rappels out of the carton on a spaghetti-noodle rope,
bindle on its back, while the other eggs cheer it on and the milk
carton guard — police cap and all — snores through the whole escape.

Gate: /output/entry.png must be a whole PNG or JPEG, at most
1,048,576 bytes and at most 1024x1024 pixels.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "fridge.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk (stdlib only)."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (no IHDR chunk)")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", header[16:26])
    if bit_depth not in (1, 2, 4, 8, 16):
        raise ValueError(f"unsupported PNG bit depth: {bit_depth}")
    if color_type not in (0, 2, 3, 4, 6):
        raise ValueError(f"unsupported PNG colour type: {color_type}")
    return width, height


def validate(path):
    """Check the entry image against the gate; return (width, height, size)."""
    width, height = png_dimensions(path)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(
            f"image is {width}x{height}, over the {MAX_DIM}x{MAX_DIM} limit"
        )
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"image is {size} bytes, over the {MAX_BYTES} byte limit")
    if size == 0:
        raise ValueError("image is empty")
    return width, height, size


def main():
    if not os.path.isfile(SOURCE):
        print(f"error: entry image not found: {SOURCE}", file=sys.stderr)
        return 1
    try:
        width, height, size = validate(SOURCE)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    # Confirm the copy landed whole before claiming success.
    out_width, out_height, out_size = validate(OUTPUT)
    if (out_width, out_height, out_size) != (width, height, size):
        print("error: copied entry does not match the source image", file=sys.stderr)
        return 1
    print(f"Wrote {OUTPUT} ({width}x{height}, {size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
