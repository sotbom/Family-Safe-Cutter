"""
Make the app icon (icon.ico) and a preview picture.

Standard library only (zlib, struct). The app does not run this file.
Run it by hand when the logo must change:

    python tools/make_icon.py            # writes icon.ico and tools/icon-preview.png
    python tools/make_icon.py OUT_DIR    # writes both files into OUT_DIR

The mark: a green bar (the video timeline) with a red section
cut out of the middle (the bad part that the app removes).
Colors are the theme colors from FamilySafeCutter.py.
"""

import os
import struct
import sys
import zlib

SIZES = (16, 24, 32, 48, 64, 128, 256)

# Theme colors (same values as the top of FamilySafeCutter.py).
BG = (0x08, 0x0C, 0x0A)
BORDER = (0x1E, 0x39, 0x28)
GREEN = (0x39, 0xFF, 0x88)
RED = (0xFF, 0x52, 0x64)

SUPERSAMPLE = 8


def inside_round_rect(x, y, x0, y0, x1, y1, radius):

    """True when point (x, y) is inside the rounded rectangle."""

    if not (x0 <= x <= x1 and y0 <= y <= y1):
        return False

    cx = min(max(x, x0 + radius), x1 - radius)
    cy = min(max(y, y0 + radius), y1 - radius)

    return (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2


def shape_color(u, v):

    """
    Color (r, g, b, a) of the logo at the point (u, v),
    where u and v go from 0 to 1.
    """

    # Red cut: taller than the bar, in the middle.
    if inside_round_rect(u, v, 0.415, 0.30, 0.585, 0.70, 0.03):
        return RED + (255,)

    # Green timeline: left and right of the cut, with a gap.
    if inside_round_rect(u, v, 0.10, 0.415, 0.365, 0.585, 0.04):
        return GREEN + (255,)

    if inside_round_rect(u, v, 0.635, 0.415, 0.90, 0.585, 0.04):
        return GREEN + (255,)

    # Dark tile with a thin border.
    if inside_round_rect(u, v, 0.0, 0.0, 1.0, 1.0, 0.20):

        if inside_round_rect(u, v, 0.035, 0.035, 0.965, 0.965, 0.17):
            return BG + (255,)

        return BORDER + (255,)

    return (0, 0, 0, 0)


def render(size):

    """RGBA pixel rows for one icon size (anti-aliased)."""

    rows = []
    step = 1.0 / (size * SUPERSAMPLE)

    for py in range(size):

        row = bytearray()

        for px in range(size):

            r = g = b = a = 0

            for sy in range(SUPERSAMPLE):
                for sx in range(SUPERSAMPLE):

                    u = (px * SUPERSAMPLE + sx + 0.5) * step
                    v = (py * SUPERSAMPLE + sy + 0.5) * step

                    cr, cg, cb, ca = shape_color(u, v)

                    r += cr * ca
                    g += cg * ca
                    b += cb * ca
                    a += ca

            if a:
                row += bytes((r // a, g // a, b // a,
                              a // (SUPERSAMPLE * SUPERSAMPLE)))
            else:
                row += bytes(4)

        rows.append(bytes(row))

    return rows


def png_bytes(rows):

    """Encode RGBA rows as a PNG file."""

    height = len(rows)
    width = len(rows[0]) // 4

    def chunk(kind, data):

        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    raw = b"".join(b"\x00" + row for row in rows)

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def ico_bytes(images):

    """ICO file with one PNG entry per size. images: {size: png}."""

    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    data = b""

    for size, png in sorted(images.items()):

        dim = 0 if size >= 256 else size

        entries += struct.pack(
            "<BBBBHHII", dim, dim, 0, 0, 1, 32, len(png), offset
        )

        offset += len(png)
        data += png

    return header + entries + data


def preview_rows(rendered):

    """All sizes side by side on a dark strip, plus 16 px at 4x."""

    gap = 16
    big16 = [
        b"".join(row[i:i + 4] * 4 for i in range(0, len(row), 4))
        for row in rendered[16]
        for _ in range(4)
    ]

    items = [rendered[s] for s in SIZES] + [big16]
    height = max(len(rows) for rows in items) + 2 * gap
    width = sum(len(rows) for rows in items) + gap * (len(items) + 1)
    panel = bytes((0x14, 0x1C, 0x17, 255))
    canvas = [bytearray(panel * width) for _ in range(height)]

    x = gap

    for rows in items:

        size = len(rows)
        y0 = height - gap - size

        for y, row in enumerate(rows):
            for px in range(size):

                src = row[px * 4:px * 4 + 4]
                alpha = src[3] / 255.0
                at = (x + px) * 4
                dst = canvas[y0 + y]

                for c in range(3):
                    dst[at + c] = round(src[c] * alpha + dst[at + c] * (1 - alpha))

        x += size + gap

    return [bytes(row) for row in canvas]


def main():

    here = os.path.dirname(os.path.abspath(__file__))

    if len(sys.argv) > 1:
        ico_path = os.path.join(sys.argv[1], "icon.ico")
        preview_path = os.path.join(sys.argv[1], "icon-preview.png")
    else:
        ico_path = os.path.join(here, os.pardir, "icon.ico")
        preview_path = os.path.join(here, "icon-preview.png")

    rendered = {size: render(size) for size in SIZES}
    images = {size: png_bytes(rows) for size, rows in rendered.items()}

    with open(ico_path, "wb") as handle:
        handle.write(ico_bytes(images))

    with open(preview_path, "wb") as handle:
        handle.write(png_bytes(preview_rows(rendered)))

    print("Wrote", os.path.normpath(ico_path))
    print("Wrote", os.path.normpath(preview_path))


if __name__ == "__main__":
    main()
