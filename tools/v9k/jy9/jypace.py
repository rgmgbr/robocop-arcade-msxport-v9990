#!/usr/bin/env python3
"""jypace.py (jy9, 2026-12-18): the fight's pace: ticks and pictures a second, the slowest second and the slowest five, beside the arcade's.

  jypace.py RUN [RUN ...]       a run's folder: r4_log.txt's T lines (tools/v9k/jy2/r4pilot.tcl: the tick, its time) and the recordings
                                f1.jyb ... (the pictures: frames in a row that are the same count once)
  jypace.py --arcade NAME ...   the same ticks of MAME's runs (tools/v9k/jy1/jycom.py), from the boss point's tick on
From the vehicles' coming (ED_PH 2) to the last one's going; a window slides by a tenth of a second."""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jylook as L  # noqa: E402


def worst(ev, t0, t1, w):
    ev = np.asarray([e for e in ev if t0 <= e <= t1])
    best = None
    for a in np.arange(t0, t1 - w, 0.1):
        n = int(((ev >= a) & (ev < a + w)).sum())
        if best is None or n < best[0]:
            best = (n, a)
    return (best[0] / w, best[1]) if best else (0, 0)


def flow(run):
    """the fight's two ends from jysnd.txt's F lines"""
    a = b = None
    gone = 0
    for ln in open(run / "jysnd.txt"):
        p = ln.split()
        if len(p) > 6 and p[3] == "F":
            if p[4] == "ED_PH" and p[6] == "2" and a is None:
                a = float(p[0])
            if p[4] in ("on0", "on1") and p[6] == "3" and a:
                gone += 1
                if gone == 2:
                    b = float(p[0])
    return a, b


def main(argv):
    if argv[1] == "--arcade":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy1"))
        import jycom as J
        for n in argv[2:]:
            tr = J.Run(n).trace
            on = [t for t, x in tr.items() if any(o["type"] == 0x22 for o in x["objs"].values())]
            ev = [tr[t]["time"] for t in sorted(on)]
            t0, t1 = ev[0], ev[-1]
            print(f"{n}: {t1 - t0:.1f} s with the vehicles, {len(ev) / (t1 - t0):.1f} ticks a second; the slowest second {worst(ev, t0, t1, 1)[0]:.0f}, "
                  f"the slowest five {worst(ev, t0, t1, 5)[0]:.1f}")
        return 0
    for r in argv[1:]:
        run = Path(r)
        a, b = flow(run)
        tk = [float(m[1]) for m in (re.match(r"T \d+ ([\d.]+) ", ln) for ln in open(run / "r4_log.txt")) if m]
        pics = [x[0] for x in L.pictures(str(run))[0]]
        b = min(b or 1e9, max(pics), max(tk))
        n = sum(a <= t <= b for t in tk)
        m = sum(a <= t <= b for t in pics)
        w1, w5 = worst(tk, a, b, 1), worst(tk, a, b, 5)
        p1, p5 = worst(pics, a, b, 1), worst(pics, a, b, 5)
        print(f"{run.name}: {b - a:.1f} s of the fight: {n / (b - a):.1f} ticks, {m / (b - a):.1f} pictures a second; the slowest second {w1[0]:.0f} ticks ({w1[1]:.1f} s), "
              f"{p1[0]:.0f} pictures ({p1[1]:.1f} s); the slowest five {w5[0]:.1f} and {p5[0]:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
