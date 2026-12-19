#!/usr/bin/env python3
"""j8pace.py (jy8, 2026-12-18): what a player sees of round 4's pace: the frames in a row of a run (tools/v9k/jy4/j4run.tcl's rows), one
after the other.

    j8pace.py RUN ROM [--v]

Each frame's picture by its number (j4chk.py holds its pixels against the model): none older than the one before, none left out; how many
frames each stayed; the camera's steps from picture to picture against the rules' own (the ticks between them: a picture of one tick after
one of two shows half the step); a tear: the memory at the frame's last line shows another picture than at its first. For each row a
line: the place, pictures and ticks a second, the longest a picture stayed, how often the frames a picture stays jump by more than one."""
import collections
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy4", "jy5")]
import fastp1 as F  # noqa: E402
import j4chk as J  # noqa: E402

FRAME = 262 * 1368 / 21477270.0


def rows(run):
    """[[frame, ...], ...]: the frames in a row; each (t, n, torn)"""
    out, last = [], None
    for x in J.frames(Path(run) / "j4.jyb"):
        torn = 0
        if x["v1"] is not x["v0"]:
            a, b = F.draw(x["v0"], x["segs"])[0], F.draw(x["v1"], x["segs"])[0]
            torn = int((a != b).any(2).sum())
        if last is None or not 0 < x["t"] - last < 1.5 * FRAME:
            out.append([])
        out[-1].append((x["t"], x["n"], torn))
        last = x["t"]
    return [r for r in out if len(r) > 8]


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    L = J.labels(argv[2])
    pics = {p.n: p for p in J.pictures(Path(argv[1]) / "j4.bin")}
    bad = 0
    for r in rows(argv[1]):
        stay = collections.OrderedDict()
        for t, n, _ in r:
            stay[n] = stay.get(n, 0) + 1
        ns = list(stay)
        old = [(a, b) for (_, a, _), (_, b, _) in zip(r, r[1:]) if (b - a & 0xFFFF) > 1]
        torn = [(i, k) for i, (_, _, k) in enumerate(r) if k]
        bad += len(old) + len(torn)
        cam = [(pics[n].w(L["cam_x"]) + 256, pics[n].w(L["cam_y"])) for n in ns if n in pics]
        tick = [pics[n].b(L["cr_tk"]) for n in ns if n in pics]
        dt = [b - a & 255 for a, b in zip(tick, tick[1:])]
        dx = [b[0] - a[0] for a, b in zip(cam, cam[1:])]
        st = list(stay.values())[1:-1]
        sec = len(r) * FRAME
        jump = sum(abs(a - b) > 1 for a, b in zip(st, st[1:]))
        back = [i for i, (d, e) in enumerate(zip(dx, dx[1:])) if d * e < 0]
        print(f"t {r[0][0]:.2f} cameras {cam[0][0]}-{cam[-1][0]}, y {cam[0][1]}-{cam[-1][1]}: {len(r)} frames, {len(ns)} pictures ({len(ns) / sec:.1f} a second, "
              f"{sum(dt) / sec:.1f} ticks); frames a picture {dict(sorted(collections.Counter(st).items()))}, its neighbour's differ by more than 1: {jump}; "
              f"ticks a picture {dict(sorted(collections.Counter(dt).items()))}; camera steps {dict(sorted(collections.Counter(dx).items()))}, there and back {len(back)}; "
              f"older or left out: {old[:4]}; torn: {torn[:4]}")
        if "--v" in argv:
            print("   ", " ".join(f"{n % 1000}:{stay[n]}:{c[0]}" for n, c in zip(ns, cam)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
