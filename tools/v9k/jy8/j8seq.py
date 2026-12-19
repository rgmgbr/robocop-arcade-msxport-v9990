#!/usr/bin/env python3
"""j8seq.py (jy8, 2026-12-18): V9990 frames in a row (tools/v9k/jy4/burst.tcl's jb_now) as a player sees them, said in runs.

    j8seq.py FILE.jyb [--sheet OUT.png] [--from A] [--to B] [--pick A,B,...]
    j8seq.py FILE.jyb --same OTHER.jyb      the two from their last black frame before the play on: how many frames are equal, where they part

Each frame, with the memory at its first line and, when it changed, at its last one too, against the one before:
  black   nothing on the screen               same    no pixel changed
  less    some went black, nothing else       more    black ones came, nothing else
  other   anything else (the play; a text's colour; a cut to another picture)
A row of equal words is one line: the frames from and to, the word, the most pixels changed at once, the box of all of them; short rows (under
4 frames) one after another are one line, "moves" (the play, a text that is typed), unless --all. --sheet: the first and the last frame of
every line (or the frames of --pick)."""
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "jy4", "jy7")]
import fastp1 as F  # noqa: E402
import j4chk as J  # noqa: E402
from j8win import looks  # noqa: E402


def words(pics):
    """looks() a frame -> (the word, pixels changed, their box) a frame"""
    out, last = [], None
    for q in pics:
        w, n, box = "other", 0, None
        for p in q:
            if last is None:
                w = "black" if not p.any() else "first"
            else:
                d = (p != last).any(2)
                if d.any():
                    ys, xs = np.nonzero(d)
                    k = int(d.sum())
                    if k > n:
                        n, box = k, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
                    was, now = last.any(2)[d], p.any(2)[d]
                    v = "less" if was.all() and not now.any() else "more" if now.all() and not was.any() else "other"
                    w = v if w in ("same", v) or len(q) == 1 or q[0] is p else "other"
                else:
                    w = "same" if len(q) == 1 or q[0] is p else w
            last = p
        if not any(p.any() for p in q):
            w = "black"
        out.append((w, n, box))
    return out


def rows(ws):
    out = []
    for i, (w, n, b) in enumerate(ws):
        if out and out[-1][2] == w:
            r = out[-1]
            r[1], r[3] = i, max(r[3], n)
            r[4] = b if r[4] is None else r[4] if b is None else (min(r[4][0], b[0]), min(r[4][1], b[1]), max(r[4][2], b[2]), max(r[4][3], b[3]))
        else:
            out.append([i, i, w, n, b])
    return out


def brief(rs):
    out = []
    for r in rs:
        if r[1] - r[0] < 3 and r[2] not in ("black", "first") and r[3] < 25000:
            if out and out[-1][2] == "moves":
                q = out[-1]
                q[1], q[3] = r[1], max(q[3], r[3])
                q[4] = r[4] if q[4] is None else q[4] if r[4] is None else (min(q[4][0], r[4][0]), min(q[4][1], r[4][1]), max(q[4][2], r[4][2]), max(q[4][3], r[4][3]))
                continue
            r = [r[0], r[1], "moves", r[3], r[4]]
        out.append(r)
    return out


def opening(path):
    """the frames from the last black one before the window opens (the last row of black of 10 frames or more) on"""
    pics = [looks(x)[-1] for x in J.frames(path)]
    dark = [not p.any() for p in pics]
    ends = [i for i in range(10, len(pics)) if not dark[i] and all(dark[i - 10:i])]
    if not ends:
        raise SystemExit(f"{path}: no window opens there")
    return pics[:ends[-1]], pics[ends[-1]:]


def same(a, b):
    (la, pa), (lb, pb) = opening(a), opening(b)
    n = min(len(pa), len(pb))
    k = next((i for i in range(n) if (pa[i] != pb[i]).any()), n)
    kinds = lambda q: len({p.tobytes() for p in q})                                                        # noqa: E731
    print(f"{a}: {len(la)} frames before the window opens, {kinds(la)} pictures; {b}: {len(lb)}, {kinds(lb)}; the same pictures: {({p.tobytes() for p in la} == {p.tobytes() for p in lb})}")
    print(f"from the opening's first line on {k} frames of {n} are equal")
    if k < n:
        d = (pa[k] != pb[k]).any(2)
        ys, xs = np.nonzero(d)
        print(f"   frame {k}: {int(d.sum())} px differ, x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}; equal again somewhere in the next 12: "
              f"{sum(1 for i in range(k + 1, min(n, k + 13)) if any(np.array_equal(pb[i], pa[j]) for j in range(max(0, i - 3), min(len(pa), i + 4))))} of them")
    return 0 if k >= 60 else 1


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if "--same" in argv:
        return same(argv[1], argv[argv.index("--same") + 1])
    opt = {a: argv[k + 1] for k, a in enumerate(argv) if a.startswith("--") and a != "--all"}
    a, b = int(opt.get("--from", 0)), int(opt.get("--to", 10 ** 9))
    fr, pics = [], []
    for i, x in enumerate(J.frames(argv[1])):
        if a <= i <= b:
            fr.append((i, x["t"], x["segs"][0][1][8] & 0x80))
            pics.append(looks(x))
    r = rows(words(pics))
    r = r if "--all" in argv else brief(r)
    for i, j, w, n, box in r:
        off = sum(1 for k in range(i, j + 1) if not fr[k][2])
        print(f"{fr[i][0]:5d}-{fr[j][0]:<5d} {w:6s} {j - i + 1:4d} frames" + (f", at most {n} px, {box}" if n else "") + (f", display off in {off}" if off else ""))
    if "--sheet" in opt:
        pick = [int(v) - a for v in opt["--pick"].split(",")] if "--pick" in opt else sorted({k for q in r for k in (q[0], q[1])})
        F.sheet([pics[k][-1] for k in pick], [str(fr[k][0]) for k in pick], 6, opt["--sheet"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
