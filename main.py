#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Caught red-pawed: the coffee did not spill itself.

One paw is still on the tipped mug, the other is raised in a
helpless little wave, and coffee paw prints trail across the
table behind a very wide-eyed orange cat. No caption is needed;
the sweat drops confess everything. This program validates the
bundled picture against the gate (1024x1024 JPEG, at most
1 MiB) with only the standard library, then emits entry.png.
"""

import os
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(ROOT, "picture.jpg")
EDGE = 1024
BYTE_CAP = 1024 * 1024
FRAME_TAGS = frozenset(
    [0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF])


def frame_dimensions(blob):
    """Pull (width, height) out of the JPEG frame header."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg lacks a JPEG start marker")
    cursor = 2
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            raise ValueError(f"marker stream broke at {cursor}")
        while cursor + 1 < len(blob) and blob[cursor + 1] == 0xFF:
            cursor += 1
        tag = blob[cursor + 1]
        if tag in FRAME_TAGS:
            height, width = struct.unpack(
                ">HH", blob[cursor + 5:cursor + 9])
            return width, height
        if tag == 0xD9:
            break
        span = struct.unpack(">H", blob[cursor + 2:cursor + 4])[0]
        cursor += 2 + span
    raise ValueError("no frame header: the JPEG is truncated")


def guilty_picture():
    """Return the artwork bytes after every gate check passes."""
    with open(ARTWORK, "rb") as handle:
        blob = handle.read()
    if len(blob) > BYTE_CAP:
        raise ValueError(f"{len(blob)} bytes exceeds the 1 MiB cap")
    if blob[-2:] != b"\xff\xd9":
        raise ValueError("picture.jpg lacks a JPEG end marker")
    size = frame_dimensions(blob)
    if size != (EDGE, EDGE):
        raise ValueError(f"picture is {size[0]}x{size[1]}, "
                         f"gate wants {EDGE}x{EDGE}")
    return blob


def destination():
    return (os.environ.get("MAKEFUN_OUTPUT_DIR")
            or os.environ.get("OUTPUT_DIR") or "/output")


def main():
    blob = guilty_picture()
    folder = destination()
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    with open(target, "wb") as handle:
        handle.write(blob)
    print(f"wrote {target}: {EDGE}x{EDGE}, {len(blob)} bytes, "
          "cat still denies everything")


if __name__ == "__main__":
    main()
