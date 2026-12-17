#!/usr/bin/env python3
"""tools/v9k/m2dth/dthsheet.py (m2dth, 2026-12-17): a contact sheet from dthdiff.py's --npz pictures.

    dthsheet.py PICS.npz OUT.png [--from I] [--to J] [--step K] [--cols N] [--scale S] [--title TEXT]
    (~/.venvs/msxports python)

The pictures I to J (inclusive, every K-th), each with its dump name, index and frame time above it."""
import sys

import numpy as np
from PIL import Image, ImageDraw


def opt(argv, name, default):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    z = np.load(argv[1])
    pics, names, t = z["pics"], z["names"], z["t"]
    i0 = int(opt(argv, "--from", "0"))
    i1 = min(int(opt(argv, "--to", str(len(pics) - 1))), len(pics) - 1)
    step = int(opt(argv, "--step", "1"))
    cols = int(opt(argv, "--cols", "8"))
    sc = int(opt(argv, "--scale", "1"))
    title = opt(argv, "--title", "")
    idx = list(range(i0, i1 + 1, step))
    h, w = pics.shape[1] * sc, pics.shape[2] * sc
    lab, top = 12, (14 if title else 0)
    rows = (len(idx) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 4), top + rows * (h + lab + 4)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    if title:
        dr.text((2, 1), title, fill=(0, 0, 0))
    for k, i in enumerate(idx):
        x, y = (k % cols) * (w + 4), top + (k // cols) * (h + lab + 4)
        sheet.paste(Image.fromarray(pics[i]).resize((w, h), Image.NEAREST), (x, y + lab))
        dr.text((x + 1, y), f"{i} {names[i]} {t[i]:.3f}", fill=(0, 0, 0))
    sheet.save(argv[2])
    print(argv[2], len(idx))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
