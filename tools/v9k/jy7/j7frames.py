#!/usr/bin/env python3
"""Frames of the screen in a row (tools/v9k/jy7/j7.tcl ::j7_frames), looked at one by one (step jy7).

    j7frames.py RUNDIR NAME [--sheet OUT.png] [--cols C] [--scale S] [--from K] [--to K]

Prints for each frame: its state, the pixels that differ from the frame before it (and their box), the palette's bytes written while a
line was drawn ("bad"), the VRAM bytes written in its lines, and how many sprites a line holds at most. The sheet shows the frames.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bn2"))
import shot as S  # noqa: E402


def opt(argv, k, d, f=int):
    return f(argv[argv.index(k) + 1]) if k in argv else d


def main(argv):
    run, name = Path(argv[1]), argv[2]
    fs = sorted(run.glob(f"{name}_f*.v9bands"))
    last, tiles = None, []
    a, b = opt(argv, "--from", 0), opt(argv, "--to", 10 ** 6)
    for f in fs:
        p = str(f)[:-len(".v9bands")]
        k = int(p[-3:])
        if not a <= k <= b:
            continue
        pic, notes = S.frame(p)
        st = Path(p + ".v9state").read_text().strip() if Path(p + ".v9state").exists() else ""
        diff = ""
        if last is not None:
            d = (pic != last).any(2)
            if d.any():
                ys, xs = np.nonzero(d)
                diff = f"{int(d.sum())} px x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}"
            else:
                diff = "same"
        last = pic
        print(f"{k:3d} {st} | {diff} | bad {notes.get('bad')} vram {notes.get('vram')} {notes.get('info')}")
        im = Image.fromarray((pic * 255 // 31).astype(np.uint8))
        sc = opt(argv, "--scale", 2)
        im = im.resize((256 * sc, 212 * sc), Image.NEAREST)
        t = Image.new("RGB", (im.width, im.height + 12))
        t.paste(im, (0, 0))
        ImageDraw.Draw(t).text((2, im.height), f"{name} {k}: {diff}", fill=(255, 255, 0))
        tiles.append(t)
    if "--sheet" in argv and tiles:
        cols = opt(argv, "--cols", 4)
        w, h = tiles[0].size
        rows = (len(tiles) + cols - 1) // cols
        sh = Image.new("RGB", (cols * (w + 4), rows * (h + 4)), (60, 60, 60))
        for i, t in enumerate(tiles):
            sh.paste(t, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        out = opt(argv, "--sheet", "", str)
        sh.save(out)
        print(out, sh.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
