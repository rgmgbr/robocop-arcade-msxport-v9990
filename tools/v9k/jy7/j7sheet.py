#!/usr/bin/env python3
"""Sheets of the running fight's pictures (step jy7): the V9990's memory as it shows it, beside the model's when asked.

    j7sheet.py RUNDIR OUT.png [--only K ...] [--from K --to K --step N] [--cols C] [--scale S] [--model] [--hud]

Each picture is made from the dump (tools/v9k/jy7/j7cmp.py Shot) with the 16-a-line rule, in the colours the model gives each line
(the palette's swaps down the screen are the interrupt's: the dump holds one moment's). Under it: its number, the tick.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import j7cmp as J  # noqa: E402

V = J.P.V


def opt(argv, k, d=None, f=int):
    return f(argv[argv.index(k) + 1]) if k in argv else d


def main(argv):
    run, out = Path(argv[1]), argv[2]
    d = J.P.Data()
    files = sorted(run.glob("p*.j7"))
    ks = [int(f.stem[1:]) for f in files]
    if "--only" in argv:
        want = []
        for a in argv[argv.index("--only") + 1:]:
            if a.startswith("--"):
                break
            want.append(int(a))
        ks = [k for k in want if k in ks]
    else:
        ks = [k for k in ks if opt(argv, "--from", 0) <= k <= opt(argv, "--to", 10 ** 9)][::opt(argv, "--step", 1)]
    cols, sc = opt(argv, "--cols", 4), opt(argv, "--scale", 2)
    tiles = []
    for k in ks:
        s = J.Shot(str(run / f"p{k:05d}"))
        st, *_ = J.state(s, d)
        hud = s.st["hud"][0]
        ent, cnt, own = s.picture(0 if "--hud" in argv else hud, 16)
        banks = d.colours(st)
        rgb = V.shown(banks[np.arange(J.H)[:, None], ent]).astype(np.uint8)
        ims = [rgb]
        if "--model" in argv:
            ims.append(np.array(d.draw(st, hud=False).rgb))
        im = np.concatenate(ims, 1)
        im = Image.fromarray(im).resize((im.shape[1] * sc, im.shape[0] * sc), Image.NEAREST)
        t = Image.new("RGB", (im.width, im.height + 12))
        t.paste(im, (0, 0))
        ImageDraw.Draw(t).text((2, im.height), f"p{k} t{s.st['t'][0]} mv{s.st['m7_mv'][0]} md{s.st['m7_md0'][0]}{s.st['m7_md1'][0]} max {cnt.max()}", fill=(255, 255, 0))
        tiles.append(t)
    if not tiles:
        print("nothing")
        return 1
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (w + 4), rows * (h + 4)), (60, 60, 60))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    sh.save(out)
    print(out, sh.size, len(tiles))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
