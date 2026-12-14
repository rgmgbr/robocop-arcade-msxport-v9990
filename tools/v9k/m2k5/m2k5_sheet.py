#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_sheet.py (m2k5, 2026-12-13): side-by-side sheets of MAME's frames and the V9990's dumps.
    m2k5_sheet.py OUT.png X0 Y0 X1 Y1 SCALE ROW...      (~/.venvs/msxports python; from the clone's root)
Each ROW is LABEL|ITEM|ITEM|...: an ITEM ending in .png is a MAME snapshot (its window: the arcade's lines 28-239,
layout A), any other an rg_dump9 prefix, drawn on its true raster when PREFIX.v9pw exists (tools/v9k/m2j4/
m2j4_raster.py), else from its bands (tools/v9990screen.py). Both as they are (no brightness change on either side:
MAME's 8 bits, the V9990's 5 bits as v * 255 / 31). Every item cropped to the window's X0 Y0 X1 Y1 and scaled by
SCALE; the row's label above it."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2j4_raster as TR  # noqa: E402
import v9990screen as V  # noqa: E402


def item(spec):
    if spec.endswith(".png"):
        return np.asarray(Image.open(spec).convert("RGB").crop((0, 28, 256, 240)), dtype=np.uint8)
    d = TR.load_true(spec) if Path(spec + ".v9pw").exists() else V.load(spec)
    return TR.pic(d)


def main(argv):
    if len(argv) < 8:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    out = argv[1]
    x0, y0, x1, y1, sc = (int(v) for v in argv[2:7])
    rows = []
    for r in argv[7:]:
        f = r.split("|")
        parts = [item(s)[y0:y1, x0:x1] for s in f[1:]]
        gap = np.full((y1 - y0, 3, 3), 255, np.uint8)
        row = parts[0]
        for p in parts[1:]:
            row = np.concatenate([row, gap, p], 1)
        img = Image.fromarray(row).resize((sc * row.shape[1], sc * row.shape[0]), Image.NEAREST)
        lab = Image.new("RGB", (img.width, 14), (0, 0, 0))
        ImageDraw.Draw(lab).text((2, 1), f[0], fill=(255, 255, 255))
        rows += [lab, img]
    w = max(r.width for r in rows)
    sheet = Image.new("RGB", (w, sum(r.height for r in rows)), (0, 0, 0))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.save(out)
    print(out, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
