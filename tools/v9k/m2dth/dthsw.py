#!/usr/bin/env python3
"""tools/v9k/m2dth/dthsw.py (m2dth, 2026-12-17): tools/v9k/m2dth/dth_probe.tcl's probe.txt as display lines.

    dthsw.py PROBE.txt [--names a,b,...]

The V9990's VIs come every 262 lines of 1,368 master ticks (21,477,270 Hz: 16.68796 ms; openMSX 22 V9990.cc, m2dr): each
event is placed against the true VI before it, extrapolated from the last VI whose dispatcher entry came on time (the
interrupts on: within 0.05 ms of the period's grid), so that a VI taken late (DI) does not move the grid. One line an
event: its name, time, the ms after the VI, the frame line after the VI, and the display line it falls on (display line
0 is 50 lines after the VI; "blank" before it, "past" after line 211)."""
import sys

P = 262 * 1368 / 21477270.0
L = 1368 / 21477270.0


def main(argv):
    names = None
    if "--names" in argv:
        names = set(argv[argv.index("--names") + 1].split(","))
    vis, ev = [], []
    for ln in open(argv[1]):
        w = ln.split()
        if not w:
            continue
        if w[0] == "V":
            vis.append(float(w[1]))
        elif w[0] == "S":
            ev.append((float(w[2]), w[1] + (":" + w[3] if len(w) > 3 else "")))
    # anchors: VIs on the grid of their predecessor (within 0.05 ms)
    good = []
    for i, t in enumerate(vis):
        if i and abs(((t - vis[i - 1]) / P) - round((t - vis[i - 1]) / P)) * P < 5e-5:
            good.append(t)
    gi = 0
    for t, n in sorted(ev):
        if names and n.split(":")[0] not in names:
            continue
        while gi + 1 < len(good) and good[gi + 1] <= t:
            gi += 1
        if not good or good[0] > t:
            print(f"{n} {t:.6f} no anchor")
            continue
        a = good[gi]
        k = int((t - a) // P)
        v = a + k * P
        dt = t - v
        line = dt / L
        dl = line - 50
        where = "blank" if dl < 0 else ("past" if dl >= 212 else f"display line {dl:.0f}")
        print(f"{n} {t:.6f} vi {v:.6f} +{dt*1000:.3f} ms line {line:.1f} {where}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
