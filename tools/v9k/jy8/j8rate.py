#!/usr/bin/env python3
"""j8rate.py (jy8, 2026-12-18): round 4's pictures and ticks a second by place, from a course's own log.

    j8rate.py RUN...

RUN: a run of tools/v9k/jy4/j4run.tcl with the pilot (j4.bin: every picture's time; r4_log.txt: every tick's time and camera). A line a run:
pictures a second / ticks a second in each place (the seconds spent there), then the 5 seconds with the fewest pictures and where."""
import struct
import sys
from pathlib import Path

PLACES = (("the start", lambda x, y: x < 700 and y > 480), ("the presses", lambda x, y: 700 <= x < 1060 and y > 480),
          ("to the lift", lambda x, y: x >= 1060 and y > 480), ("the lift", lambda x, y: x < 1500), ("up the street", lambda x, y: x < 1790),
          ("the arena", lambda x, y: True))


def shown(path):
    raw, at, out = Path(path).read_bytes(), 0, []
    while at < len(raw):
        n, k, t0, t1 = struct.unpack_from("<Hidd", raw, at + 4)
        out.append(t1)
        at += 26 + k
    return out


def main(argv):
    for run in argv[1:]:
        ticks = []
        for ln in (Path(run) / "r4_log.txt").read_text().splitlines():
            w = ln.split()
            if w and w[0] == "T" and len(w) > 11:
                ticks.append((float(w[2]), int(w[10]) + 256, int(w[11])))
        pics = [t for t in shown(Path(run) / "j4.bin") if ticks[0][0] <= t <= ticks[-1][0]]
        tot = {n: [0.0, 0, 0] for n, _ in PLACES}
        k = 0
        for (t, x, y), (u, _, _) in zip(ticks, ticks[1:]):
            q = tot[next(n for n, f in PLACES if f(x, y))]
            if u - t < 0.5:                                 # (a death's window, a change of screen: not the play's pace)
                q[0] += u - t
                q[1] += 1
                while k < len(pics) and pics[k] < t:
                    k += 1
                while k < len(pics) and pics[k] < u:
                    q[2] += 1
                    k += 1
        held = [(a[0], b[0]) for a, b in zip(ticks, ticks[1:]) if b[0] - a[0] >= 0.5]
        best = min(((sum(1 for p in pics if t <= p < t + 5), t, x, y, sum(1 for q in ticks if t <= q[0] < t + 5)) for t, x, y in ticks[::10]
                    if t + 5 <= ticks[-1][0] and not any(a < t + 5 and b > t for a, b in held)), default=None)
        print(f"{run.rstrip('/').split('/')[-1]}: " + "; ".join(f"{n} {p / s:.1f} / {k / s:.1f} ({s:.0f} s)" for n, (s, k, p) in tot.items() if s > 1)
              + (f"; the fewest in 5 s: {best[0] / 5:.1f} / {best[4] / 5:.1f} from camera {best[2]}, {best[3]}" if best else ""))


if __name__ == "__main__":
    main(sys.argv)
