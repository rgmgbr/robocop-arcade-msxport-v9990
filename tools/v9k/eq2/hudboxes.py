#!/usr/bin/env python3
"""The HUD's figures by themselves in a film of tools/v9k/eq2/eyes.tcl (eq2v, 2026-12-22): a digit that is wrong for a picture or two.

    hudboxes.py RUN...

look.py's flashes begin at 40 dots; a digit has some twenty. In each box of the HUD (its places are the same in every round) only the bright and the pure colours count, the figures' own; told is what one or two pictures alone show between
two states that agree and stood four pictures or more, from LEAST dots up. A bullet that flies through a box and a man's flash behind it are told as well: look at the pictures (hudboxes.py RUN --out PNG draws the first twelve,
the picture before, itself, the next). The story's white frames (31 to 36 s after a power-on) fill every box."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from film import Film, png  # noqa: E402

BOX = {"TIME": (108, 14, 152, 32), "score": (38, 3, 98, 15), "HI": (94, 0, 170, 8), "lives": (0, 0, 26, 15), "ammunition": (224, 14, 256, 32), "POWER": (68, 194, 146, 205)}
LEAST = 6


def own(p):
    """the dots of a box in the figures' kind of colour: bright, or pure"""
    p = p.astype(np.int32)
    c = np.stack([p >> 10 & 31, p >> 5 & 31, p & 31])
    return (c.max(0) - c.min(0) >= 20) | (c.min(0) >= 27)


def odd(seq, least=LEAST):
    """SEQ: (time, the box's picture) of each different picture. [(time, dots)]"""
    runs = []
    for t, p in seq:
        m = own(p)
        if runs and np.array_equal(runs[-1][0], m):
            runs[-1][2] += 1
        else:
            runs.append([m, t, 1])
    out = []
    for a, b, c in zip(runs, runs[1:], runs[2:]):
        if b[2] <= 2 and a[2] >= 4 and c[2] >= 4 and np.array_equal(a[0], c[0]):
            n = int((a[0] != b[0]).sum())
            if n >= least:
                out.append((round(b[1], 3), n))
    return out


def read(run):
    seq = {k: [] for k in BOX}
    for fr in Film(Path(run) / "ey.bin").frames(30.0, amid=False):
        if fr.fresh and fr.on:
            for k, (x0, y0, x1, y1) in BOX.items():
                seq[k].append((fr.t, fr.rgb[y0:y1, x0:x1].copy()))
    return seq


def main(argv):
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        del argv[i:i + 2]
    if not argv:
        raise SystemExit(__doc__)
    for run in argv:
        print(run)
        pics, names = [], []
        for k, l in read(run).items():
            got = odd(l)
            print(f"  {k}: {len(l)} pictures; one or two alone: {len(got)}", " ".join(f"{t:.3f} s ({n} dots)" for t, n in got[:8]))
            at = [t for t, _ in l]
            for t, _ in got[:2] if out else []:
                i = min(range(len(at)), key=lambda i: abs(at[i] - t))
                for j in (i - 1, i, min(i + 1, len(l) - 1)):
                    q = np.zeros((18, 78), l[j][1].dtype)
                    q[:l[j][1].shape[0], :l[j][1].shape[1]] = l[j][1]
                    pics.append(q)
                    names.append(f"{k} {l[j][0]:.3f}")
        if out and pics:
            png(pics, out, 3, 5, names)


if __name__ == "__main__":
    main(sys.argv[1:])
