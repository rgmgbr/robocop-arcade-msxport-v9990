#!/usr/bin/env python3
"""r5side.py (eq2r, 2026-12-21): the V9990's own frames of a course of round 5 beside MAME's snapshots of the same ticks, for the eyes.

    r5side.py RUN MAMERUN OUT.png T [T ...] [--scale N] [--cols N]      the ticks T (MAME's; it kept a snapshot every 20)
    r5side.py RUN MAMERUN --rank N OUT.png [--scale N] [--cols N]       the N snapshots that differ the most (the HUD's lines and the 2 px of his lag left in)
    r5side.py RUN - OUT.png S [S ...]                                   the port's frames alone at these seconds
    ... --model ROM     a run without frames (no ey.bin): the picture that the rules' state asks for (nf6/c5win.py's model: the frames were found equal to it)

RUN: a course of tools/v9k/eq2/r5look.tcl by MAMERUN's keys (ey.bin, r5_log.txt). MAME's snapshot has 240 lines, its lines 28 to 239 are the port's 212
(the score, HI and TIME stand 20 lines lower on the port, POWER where it was).
The frame of tick T: the last of those that show the picture made of the pilot's line T - 1 (tools/v9k/eq2/r5vs.py)."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("eq2", "nf5", "jy4", "jy1", "jy8", "nf4", "nf6")]
from r5film import film_of  # noqa: E402
from r5vs import read_log  # noqa: E402
import j4chk  # noqa: E402

MAME = Path(os.environ.get("JY_RUNS", Path.home() / "msxports-work/v9k/nf1_runs/mame"))


def rgb8(F, fr):
    return F.to_rgb(fr.rgb)


def when(run):
    """{MAME's tick: the machine's seconds at which its picture was ready}"""
    lg = read_log(run)
    ticks = sorted(lg.T)
    times = np.array([lg.T[n]["t"] for n in ticks])
    out = {}
    for p in j4chk.pictures(Path(run) / "j4.bin"):
        i = int(np.searchsorted(times, p.t0, side="right")) - 1
        if i >= 0:
            out[ticks[i] + 1] = p.t1
    return out


def main(a):
    if len(a) < 4:
        print(__doc__)
        return 2
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d                                           # noqa: E731
    run, mr = Path(a[1]), a[2]
    F = film_of(opt("--film"))
    sc = int(opt("--scale", 2))
    pairs = []
    if mr == "-":
        out = a[3]
        secs = sorted(float(x) for x in a[4:] if x.replace(".", "", 1).isdigit())
        k = 0
        for fr in F.Film(run / "ey.bin").frames(secs[0] - 0.02, secs[-1] + 0.05):
            while k < len(secs) and fr.t >= secs[k]:
                pairs.append((None, rgb8(F, fr), f"{fr.t:.3f} s"))
                k += 1
    else:
        t1 = when(run)
        snaps = {int(p.stem[1:]): p for p in (MAME / mr / "snap").glob("t*.png")}
        if "--rank" in a:
            out, ts = a[a.index("--rank") + 2], sorted(t for t in snaps if t in t1 and t > 0)
        else:
            out, ts = a[3], [int(x) for x in a[4:] if x.isdigit()]
            ts = sorted(t for t in ts if t in t1)
        want = [(t1[t] + 2.2 / 60, t) for t in ts]                  # (ready, then the blank takes it, then it stands two frames)
        k, last = 0, None
        if "--model" in a:
            import c5win
            model = c5win.Model(run, opt("--model"))
            at = {round(q[0].t1, 6): n for n, q in model.c.done.items()}
            for t in ts:
                n = at.get(round(t1[t], 6))
                if n is None or t not in snaps:
                    continue
                w = model(n)
                pairs.append((np.asarray(Image.open(snaps[t]).convert("RGB")), (np.asarray(w).astype(int) * 255 // 31).astype(np.uint8), f"tick {t}"))
        for fr in () if "--model" in a else F.Film(run / "ey.bin").frames(want[0][0] - 0.1, want[-1][0] + 0.1):
            while k < len(want) and fr.t > want[k][0]:
                if last is not None:
                    t = want[k][1]
                    arc = np.asarray(Image.open(snaps[t]).convert("RGB")) if t in snaps else np.zeros((240, 256, 3), np.uint8)
                    pairs.append((arc, last, f"tick {t}"))
                k += 1
            last = rgb8(F, fr)
        if "--rank" in a:
            def far(p):
                d = np.abs(p[0][28:240].astype(int) - p[1].astype(int)).sum(2) > 90
                d[:50] = False
                return int(d.sum())
            rk = sorted(((far(p), p) for p in pairs), key=lambda q: -q[0])
            print(" ".join(f"{p[2][5:]}:{n}" for n, p in rk[:60]))
            pairs = [(p[0], p[1], f"{p[2]}  {n} dots far off") for n, p in rk[:int(opt("--rank"))]]
    cols = int(opt("--cols", 1 if sc > 1 else 3))
    one = 516 if mr != "-" else 256
    cw, ch = one * sc + 6, 240 * sc + 14 if mr != "-" else 212 * sc + 14
    rows = (len(pairs) + cols - 1) // cols
    im = Image.new("RGB", (cols * cw, rows * ch), (60, 0, 60))
    dr = ImageDraw.Draw(im)
    for i, (arc, ours, text) in enumerate(pairs):
        x, y = (i % cols) * cw, (i // cols) * ch
        dr.text((x + 3, y + 1), f"{run.name}: {'the arcade | the port  ' if arc is not None else ''}{text}", fill=(255, 255, 0))
        w = 0
        if arc is not None:
            im.paste(Image.fromarray(arc).resize((256 * sc, 240 * sc), 0), (x, y + 13))
            w = 260 * sc
        im.paste(Image.fromarray(ours).resize((256 * sc, 212 * sc), 0), (x + w, y + 13 + (28 * sc if arc is not None else 0)))
    im.save(out)
    print(out, im.size, len(pairs), "pictures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
