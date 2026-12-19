#!/usr/bin/env python3
"""Dawn Shift, Heart Leaning Left.

A tiny, sleepy owl barista in a teal cafe apron stands on tiptoe on a
stool at dawn, one eye half-shut and feathers ruffled, carefully pouring
steamed milk into an oversized ceramic mug. The latte art that surfaces
is a hilariously crooked heart: one lobe huge, the other shrivelled,
its point kicked sideways toward the rim.

The picture ships in this repository as artwork.png; this program checks
it against the competition gate and writes it to /output/entry.png.
"""

import os
import struct
import sys

TITLE = "Dawn Shift, Heart Leaning Left"
MAX_BYTES = 1_048_576  # 1 MiB gate cap
MAX_SIDE = 1024        # gate cap for width and height
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def entry_picture() -> str:
    """The picture shipped beside this program in the repository."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "artwork.png")


def output_path() -> str:
    """Where the grader expects the picture; overridable for local runs."""
    return os.environ.get("ENTRY_OUTPUT", "/output/entry.png")


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG's IHDR chunk, stdlib only."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("artwork.png is not a whole PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("artwork.png has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(data: bytes) -> tuple[int, int]:
    """Hold the picture to the gate: whole PNG, caps on bytes and sides."""
    width, height = png_dimensions(data)
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB cap")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"picture is {width}x{height}, over the 1024 cap")
    if width == 0 or height == 0:
        raise ValueError("picture has an empty side")
    return width, height


def write_atomically(target: str, data: bytes) -> None:
    """Write via a neighbouring temp file so the output is never partial."""
    folder = os.path.dirname(os.path.abspath(target))
    os.makedirs(folder, exist_ok=True)
    temp = os.path.join(folder, ".entry.png.tmp")
    with open(temp, "wb") as handle:
        handle.write(data)
    os.replace(temp, target)


def main() -> int:
    with open(entry_picture(), "rb") as handle:
        data = handle.read()
    width, height = check_gate(data)
    target = output_path()
    write_atomically(target, data)
    print(
        f"{TITLE}: wrote {target} "
        f"({width}x{height} PNG, {len(data)} bytes)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
