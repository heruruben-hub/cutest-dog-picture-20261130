#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — make.fun entry.

Writes the AI-generated cute dog picture (dog.png, shipped in this
repository) to /output/entry.png, byte for byte, every run.

Standard library only: no third-party packages, no network access.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dog.png")
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

MAX_BYTES = 1_048_576  # 1 MiB
MAX_DIMENSION = 1024


def check_png(path):
    """Self-check: the file is a whole PNG of <=1 MiB and <=1024x1024.

    Reads only the PNG signature and the IHDR chunk header bytes.
    Raises ValueError on any problem.
    """
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33:
        raise ValueError("file too short to be a PNG")
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file (bad signature)")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", header[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            "image is %dx%d, larger than the %dx%d gate"
            % (width, height, MAX_DIMENSION, MAX_DIMENSION)
        )
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(
            "image is %d bytes, larger than the %d-byte gate"
            % (size, MAX_BYTES)
        )
    return width, height, size


def main():
    if not os.path.isfile(SOURCE):
        print("error: %s not found" % SOURCE, file=sys.stderr)
        return 1
    width, height, size = check_png(SOURCE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT_PATH)
    # Determinism check: the output must be byte-for-byte the shipped image,
    # so the judge always sees exactly the picture in this repository.
    with open(SOURCE, "rb") as f:
        source_hash = hashlib.sha256(f.read()).hexdigest()
    with open(OUTPUT_PATH, "rb") as f:
        output_hash = hashlib.sha256(f.read()).hexdigest()
    if source_hash != output_hash:
        print("error: output differs from shipped image", file=sys.stderr)
        return 1
    out_width, out_height, out_size = check_png(OUTPUT_PATH)
    print(
        "wrote %s (%dx%d, %d bytes)"
        % (OUTPUT_PATH, out_width, out_height, out_size)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
