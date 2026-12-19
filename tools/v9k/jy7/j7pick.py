#!/usr/bin/env python3
"""Chosen frames of a run's bursts as the screen shows them (step jy7), a frame's memory at a time.

    j7pick.py RUNDIR OUT.png [--cols C] [--scale S] [--crop X0,Y0,X1,Y1] NAME:K NAME:A-B[/STEP] ...

NAME: a burst RUNDIR/NAME.jyb (tools/v9k/jy4/burst.tcl). Each frame in its own colours line by line, the sprites by the chip's rule of 16.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import j7frm as R  # noqa: E402

F = R.F


def pick(run, want):
    """{(name, frame): its 212 x 256 x 3 picture, 8 bits}, reading each burst once."""
    out = {}
    for name in dict.fromkeys(n for n, _ in want):
        ks = {k for n, k in want if n == name}
        for i, x in enumerate(R.frames(Path(run) / f"{name}.jyb")):
            if i in ks:
                if not x["segs"][0][1][8] & 0x80 and x["v1"] is not x["v0"]:
                    x["v0"] = x["v1"]
                p, _ = F.draw(x["v0"], x["segs"])
                out[name, i] = (p * 255 // 31).astype(np.uint8)
            if i > max(ks):
                break
    return out


def main(argv):
    run, out = argv[1], argv[2]
    cols, sc, crop, want = 4, 2, None, []
    a = argv[3:]
    while a:
        q = a.pop(0)
        if q == "--cols":
            cols = int(a.pop(0))
        elif q == "--scale":
            sc = int(a.pop(0))
        elif q == "--crop":
            crop = [int(v) for v in a.pop(0).split(",")]
        else:
            n, k = q.split(":")
            k, _, st = k.partition("/")
            lo, _, hi = k.partition("-")
            want += [(n, i) for i in range(int(lo), int(hi or lo) + 1, int(st or 1))]
    got = pick(run, want)
    x0, y0, x1, y1 = crop or (0, 0, 256, 212)
    w, h = (x1 - x0) * sc + 4, (y1 - y0) * sc + 14
    im = Image.new("RGB", (w * cols, h * -(-len(want) // cols)), (70, 0, 70))
    d = ImageDraw.Draw(im)
    for i, q in enumerate(want):
        if q not in got:
            continue
        x, y = i % cols * w, i // cols * h
        p = got[q][y0:y1, x0:x1]
        im.paste(Image.fromarray(p).resize((p.shape[1] * sc, p.shape[0] * sc), Image.NEAREST), (x, y))
        d.text((x + 2, y + h - 13), f"{q[0]}:{q[1]}", fill=(255, 255, 255))
    im.save(out)
    print(out, im.size, len(got), "of", len(want))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
