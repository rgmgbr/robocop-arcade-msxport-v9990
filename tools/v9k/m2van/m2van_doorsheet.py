#!/usr/bin/env python3
"""tools/v9k/m2van/m2van_doorsheet.py (m2van, 2026-12-17): the van's door corner (window x 120-255, y 90-211) of
tools/v9k/m2k/m2k_caps.py's V9990 panel (its middle third: x 536 + 2x, y 96 + 2y), x3, in rows of four, labelled.

    m2van_doorsheet.py OUT.png LABEL=CAPS_PNG [LABEL=CAPS_PNG ...]"""
import sys

from PIL import Image, ImageDraw


def main():
    out, items = sys.argv[1], sys.argv[2:]
    x0, y0, x1, y1, k = 120, 90, 256, 212, 3
    tiles = []
    for it in items:
        lab, p = it.split("=", 1)
        im = Image.open(p).convert("RGB")
        c = im.crop((536 + 2 * x0, 96 + 2 * y0, 536 + 2 * x1, 96 + 2 * y1))
        tiles.append((lab, c.resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST)))
    cols = min(4, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    tw, th = tiles[0][1].size
    sheet = Image.new("RGB", (cols * (tw + 8), rows * (th + 22)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (lab, c) in enumerate(tiles):
        x, y = (i % cols) * (tw + 8), (i // cols) * (th + 22)
        d.text((x + 4, y + 4), lab, fill=(255, 255, 255))
        sheet.paste(c, (x, y + 20))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
