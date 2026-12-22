#!/usr/bin/env python3
"""r5film.py (eq2r, 2026-12-21): every frame that the V9990 shows of a course of round 5 beside the picture that the rules' state asks for: a tear, a line of
another picture, a cell that is not there, a wrong colour in one frame alone.

    r5film.py RUN ROM [--from S] [--to S] [--sheet DIR] [--pics N] [--spoil N] [--film FILE.py]

RUN: a course of tools/v9k/eq2/r5look.tcl with ::lk_eyes (ey.bin, every frame's memory, registers and palette by lines: step eq2v's tools/v9k/eq2/eyes.tcl; j4.bin,
every picture's state); ROM: the build's prefix. FILE.py: step eq2v's film.py, which draws ey.bin (default: beside this file, then ~/msxports-work/v9k/eq2r_runs/v9k/eq2).
A frame of the play (no window, no death, no round's end) must be, dot for dot, the model's drawing of the last picture that was ready at its blank (or of the one before
or behind it); a picture must not go back, nor stand for more than --hold frames (6). --spoil N: a line of every Nth frame is put 1 dot to the right: each must be told.
--sheet DIR: the first frames of each kind of fault: the frame | the picture asked for | where."""
import collections
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
import c5win  # noqa: E402


def film_of(path):
    at = [Path(path)] if path else [Path(__file__).with_name("film.py"), Path.home() / "msxports-work/v9k/eq2r_runs/v9k/eq2/film.py"]
    p = next(q for q in at if q.exists())
    sp = importlib.util.spec_from_file_location("film", p)
    m = importlib.util.module_from_spec(sp)
    sys.modules["film"] = m
    sp.loader.exec_module(m)
    return m


def main(a):
    if len(a) < 3:
        print(__doc__)
        return 2
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d                                           # noqa: E731
    F = film_of(opt("--film"))
    run, rom = Path(a[1]), a[2]
    model = c5win.Model(run, rom)
    c = model.c
    L = c.L
    kept = collections.OrderedDict()

    def want(n):
        if n not in kept:
            if n not in c.done:
                return None
            kept[n] = model(n)
            while len(kept) > 6:
                kept.popitem(last=False)
        return kept[n]
    ns = sorted(c.done)
    t1 = np.array([c.done[n][0].t1 for n in ns])
    lo, hi, hold = float(opt("--from", 0)), float(opt("--to", 1e9)), int(opt("--hold", 6))
    spoil = int(opt("--spoil", 0))
    seen = good = near = 0
    faults, held, back, shown = [], [], [], []
    was, count, tcount = None, 0, 0.0
    skipped = collections.Counter()
    k = 0
    for fr in F.Film(run / "ey.bin").frames(max(lo, float(t1[0])), min(hi, float(t1[-1]) + 0.1)):
        s = fr.s
        if s["map"] != 3 or s["round"] != 5:
            skipped["another round"] += 1
            continue
        if s["hold"] or s["flow"] or not fr.on:
            skipped["a window, the round's end, no display"] += 1
            was = None
            continue
        i = int(np.searchsorted(t1, fr.t - 50 * F.LINE)) - 1
        if i < 1 or i + 1 >= len(ns):
            continue
        ps = [c.done[ns[j]][0] for j in (i - 1, i, i + 1)]
        if any(p.b(L["V9_HOLD"]) or p.b(L["flow"]) for p in ps):
            skipped["beside a window"] += 1
            was = None
            continue
        rgb = fr.rgb.astype(int)
        real = np.stack([rgb >> 10, (rgb >> 5) & 31, rgb & 31], -1)
        k += 1
        if spoil and k % spoil == 0:
            real = real.copy()
            real[100] = np.roll(real[100], 1, 0)
        seen += 1
        best = None
        for j in (i, i + 1, i - 1):
            w = want(ns[j])
            if w is None:
                continue
            d = (real != w).any(2)
            for x, y in c.letters[ns[j]]:
                d[y:y + 16, x:x + 16] = False
            q = int(d.sum())
            if best is None or q < best[0]:
                best = (q, ns[j], w, d)
            if not q:
                break
        if best is None:
            continue
        q, n, w, d = best
        if q:
            faults.append((fr.t, n, q, real, w, d))
        else:
            good += 1
            near += n != ns[i]
            if was is not None and n < was:
                back.append((fr.t, was, n))
            if n == was:
                count += 1
            else:
                if was is not None and count > hold:
                    held.append((tcount, was, count))
                was, count, tcount = n, 1, fr.t
        shown.append(n)
    print(f"{run}: {seen} frames of the play, {good} the picture asked for in every dot ({near} of them the one beside it by the clock), {len(faults)} not; "
          f"gone back {len(back)}; stood for more than {hold} frames {len(held)}; left out {dict(skipped)}")
    eps = []
    for f in faults:
        if eps and f[0] - eps[-1][-1][0] < 0.05:
            eps[-1].append(f)
        else:
            eps.append([f])
    for e in eps[:40]:
        b = max(e, key=lambda f: f[2])
        ys, xs = np.nonzero(b[5])
        print(f"  {e[0][0]:.3f} s: {len(e)} frames, the most {b[2]} dots in picture {b[1]}, lines {ys.min()}-{ys.max()}, columns {xs.min()}-{xs.max()}")
    for t, x, y in back[:10]:
        print(f"  back at {t:.3f} s: {x} then {y}")
    for t, n, q in sorted(held, key=lambda h: -h[2])[:12]:
        print(f"  picture {n} stood {q} frames from {t:.3f} s on")
    if opt("--sheet"):
        from PIL import Image, ImageDraw
        out = Path(opt("--sheet"))
        out.mkdir(parents=True, exist_ok=True)
        for i, e in enumerate(eps[:int(opt("--pics", 12))]):
            t, n, q, real, w, d = max(e, key=lambda f: f[2])
            row = np.concatenate([real, np.full((212, 4, 3), 31), w, np.full((212, 4, 3), 31), np.where(d[..., None], np.array([31, 0, 31]), w // 3)], 1)
            im = Image.fromarray(np.repeat(np.repeat((row * 255 // 31).astype(np.uint8), 2, 0), 2, 1))
            w_ = Image.new("RGB", (im.width, im.height + 16), (40, 0, 40))
            w_.paste(im, (0, 16))
            ImageDraw.Draw(w_).text((4, 2), f"the frame | the picture asked for | where   {run.name} {t:.3f} s picture {n}: {q} dots, {len(e)} frames", fill=(255, 255, 255))
            w_.save(out / f"{i:02d}_{t:07.3f}.png")
    return 1 if faults or back else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
