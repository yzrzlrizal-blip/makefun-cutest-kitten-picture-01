#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown entry.

Reads the AI-generated kitten picture shipped in this repository
(entry.jpg: a tiny silver-grey kitten in a teacup, 1024x1024 JPEG)
and writes it to $MAKEFUN_OUTPUT_DIR/entry.png, verifying the
competition gate first: whole JPEG, exactly 1024x1024 pixels,
at most 1 MiB. Pure standard library, fully deterministic.
"""

import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576
WANT_WIDTH = 1024
WANT_HEIGHT = 1024


def here(name):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), name)


def jpeg_dimensions(data):
    """Return (width, height) of a JPEG by parsing its SOF marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: bad SOI marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[pos + 5:pos + 7])[0]
            width = struct.unpack(">H", data[pos + 7:pos + 9])[0]
            return width, height
        if marker == 0xD9:
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no SOF marker found in JPEG")


def main():
    src = here("entry.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as fh:
        data = fh.read()

    if len(data) > MAX_BYTES:
        print("gate fail: picture is %d bytes, over 1 MiB" % len(data))
        return 1
    if data[-2:] != b"\xff\xd9":
        print("gate fail: picture is not a whole JPEG (no EOI marker)")
        return 1
    width, height = jpeg_dimensions(data)
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        print("gate fail: picture is %dx%d, want 1024x1024" % (width, height))
        return 1

    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    os.chmod(out_path, 0o644)

    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        print("gate fail: output bytes differ from source")
        return 1
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        print("gate fail: output sha256 mismatch")
        return 1

    print(
        "action: wrote %s (%dx%d, %d bytes, sha256 %s)"
        % (out_path, width, height, len(data),
           hashlib.sha256(data).hexdigest())
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
