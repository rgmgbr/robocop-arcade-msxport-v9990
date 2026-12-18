#!/usr/bin/env python3
"""tools/v9k/m2brw/brwcmp.py (m2brw, 2026-12-17): a build's shutter frames against the base's, dump for dump.

    brwcmp.py BASE.npz NEW.npz [--re REGEX]   (~/.venvs/msxports python)

Both files: tools/v9k/m2dth/dthdiff.py --npz's pictures (256 x 212, the port's true raster) of the same course, so
that a dump's name is the same frame in both. One line a dump present in both: its name, time, the rows wholly black
in the base (closed) and in the new build, the base's closed rows that are not wholly black in the new one ("leak": a
pixel of the play or a sprite's piece on a closed row), the new build's closed rows that the base shows open ("early"),
the pixels that differ in the rows both show open, and the streets' darkest brown, (25, 16, 0) as rendered, over the
open rows' pixels (as tools/v9k/m2brn/brnsheet.py's share) in the base and in the new build. Then each group's (the
names' tag after the number: dop, dth, ...) totals: dumps, leaks, early rows, and the brown share's mean and range over
the dumps with closed rows and open rows (a shutter's frames)."""
import re
import sys

import numpy as np

BROWN = np.array([25, 16, 0], dtype=np.uint8)


def load(p):
    z = np.load(p)
    return z["pics"], [str(n) for n in z["names"]], z["t"]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    rx = re.compile(argv[argv.index("--re") + 1] if "--re" in argv else ".")
    bp, bn, bt = load(argv[1])
    np_, nn, nt = load(argv[2])
    bi = {n: i for i, n in enumerate(bn)}
    groups = {}
    for j, n in enumerate(nn):
        if n not in bi or not rx.search(n):
            continue
        a, b = bp[bi[n]], np_[j]
        ca = ~np.any(a.reshape(a.shape[0], -1) != 0, axis=1)
        cb = ~np.any(b.reshape(b.shape[0], -1) != 0, axis=1)
        leak = int((ca & ~cb).sum())
        early = int((cb & ~ca).sum())
        both = ~ca & ~cb
        dif = int(np.any(a[both] != b[both], axis=-1).sum())
        def share(p, c):
            o = ~c
            m = int(o.sum()) * p.shape[1]
            return 100.0 * int(np.all(p[o] == BROWN, axis=-1).sum()) / m if m else 0.0
        sa, sb = share(a, ca), share(b, cb)
        print(f"{n} {nt[j]:.4f} closed {int(ca.sum())} {int(cb.sum())} leak {leak} early {early} diff {dif} "
              f"brown {sa:.2f} {sb:.2f}")
        g = n.split("_", 1)[1] if "_" in n else n
        s = groups.setdefault(g, [0, 0, 0, [], []])
        s[0] += 1
        s[1] += leak
        s[2] += early
        if 0 < cb.sum() < cb.size:
            s[3].append(sb)
        if 0 < ca.sum() < ca.size:
            s[4].append(sa)
    for g, s in sorted(groups.items()):
        def rng(v):
            return f"{np.mean(v):.2f} ({min(v):.2f}-{max(v):.2f}, {len(v)} frames)" if v else "-"
        print(f"group {g}: dumps {s[0]}, leak rows {s[1]}, early rows {s[2]}, new brown {rng(s[3])}, base brown {rng(s[4])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
