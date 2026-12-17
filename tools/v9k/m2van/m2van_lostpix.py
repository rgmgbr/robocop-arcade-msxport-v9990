#!/usr/bin/env python3
"""tools/v9k/m2van/m2van_lostpix.py (m2van, 2026-12-17): picture dumps (tools/v9k/m2pf3/lane_pic.tcl's spkNNNNN)
rendered as the V9990 shows them (tools/v9990screen.py: 16 sprites a line) and with no line limit: the visible pixels
the 16-a-line rule took away, counted, and a sheet of a window corner (M2VAN_BOX x0,y0,x1,y1,scale; default the van's
door, 120,90,256,212,3) with those pixels in red.

    m2van_lostpix.py DUMPDIR OUT.png PIC [PIC ...]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def rgb(d, n):
    V.SPRITES_A_LINE = n
    try:
        return (np.array(V.render(d)[0], dtype=np.int32) * 255 // 31).astype(np.uint8)
    finally:
        V.SPRITES_A_LINE = 16


def main():
    dd, out, pics = sys.argv[1], sys.argv[2], sys.argv[3:]
    x0, y0, x1, y1, k = [int(v) for v in os.environ.get("M2VAN_BOX", "120,90,256,212,3").split(",")]
    tiles = []
    for p in pics:
        a = rgb(V.load(os.path.join(dd, p)), 16)
        b = rgb(V.load(os.path.join(dd, p)), 128)
        diff = np.any(a != b, axis=-1)
        ys, xs = np.nonzero(diff)
        box = "-" if not len(ys) else "x %d-%d y %d-%d" % (xs.min(), xs.max(), ys.min(), ys.max())
        print(p, "lost pixels", int(diff.sum()), box)
        m = a.copy()
        m[diff] = (255, 0, 0)
        c = Image.fromarray(m[y0:y1, x0:x1]).resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST)
        tiles.append(("%s: %d lost" % (p, int(diff.sum())), c))
    cols = min(4, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    tw, th = tiles[0][1].size
    sheet = Image.new("RGB", (cols * (tw + 8), rows * (th + 22)), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    for i, (lab, c) in enumerate(tiles):
        x, y = (i % cols) * (tw + 8), (i // cols) * (th + 22)
        dr.text((x + 4, y + 4), lab, fill=(255, 255, 255))
        sheet.paste(c, (x, y + 20))
    sheet.save(out)


if __name__ == "__main__":
    main()
