#!/usr/bin/env python3
"""tools/v9k/m2brn/brnload.py (m2brn, 2026-12-17): the shutters' frames' load from a probe lane's probe file.

    brnload.py PROBE.txt [SITE ...]   (default sites: m2ro5 vop1)

PROBE.txt: tools/v9k/m2dth/dth_lane.tcl's probe file (V lines: the V9990's VIs; S lines: the probed sites), with the
shutters' frame loops probed through ::dp_extra (m2brn's: m2ro5, FAR34's m2_rows loop head before its frame wait, and
vop1, FAR30's vo_phase loop head before vo_frame). Each hit is the end of a frame's work, so its time after the VI
before it is that frame's busy time. One block a shutter (hits closer than 0.5 s): its hits, the VIs between hits
(1 = on time, 2 = the frame's work passed the next VI: a frame late, 0 = two frames' rows in one: caught up), the
busy times (+ marks a hit after a skipped VI) and their mean and maximum over the frames on time. An opening's
two phases (vo_phase called twice: C = 91, then 90) show one step of 2 at their joint, hit 30: not a late frame."""
import bisect
import sys


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    sites = argv[2:] or ["m2ro5", "vop1"]
    V, S = [], []
    for line in open(argv[1]):
        p = line.split()
        if p and p[0] == "V":
            V.append(float(p[1]))
        elif p and p[0] == "S":
            S.append((p[1], float(p[2])))
    if len(V) > 1:
        d = sorted((V[i + 1] - V[i]) * 1000 for i in range(len(V) - 1))
        print(f"VIs {len(V)}, period median {d[len(d) // 2]:.3f} ms")
    for site in sites:
        hits = [t for n, t in S if n == site]
        runs, cur = [], []
        for t in hits:
            if cur and t - cur[-1] > 0.5:
                runs.append(cur)
                cur = []
            cur.append(t)
        if cur:
            runs.append(cur)
        for r in runs:
            idx = [bisect.bisect_right(V, t) - 1 for t in r]
            steps = [idx[i + 1] - idx[i] for i in range(len(r) - 1)]
            busy = [(t - V[i]) * 1000 for t, i in zip(r, idx)]
            marks = ["%s%.1f" % ("+" * (steps[k - 1] - 1) if k and steps[k - 1] > 1 else
                                 ("=" if k and steps[k - 1] == 0 else ""), b) for k, b in enumerate(busy)]
            ok = [b for k, b in enumerate(busy[1:], 1) if steps[k - 1] == 1]
            hist = {s: steps.count(s) for s in sorted(set(steps))}
            print(f"{site} {r[0]:.3f} s: {len(r)} hits over {idx[-1] - idx[0]} VIs, steps {hist}, on-time frames' busy"
                  f" mean {sum(ok) / max(len(ok), 1):.2f} ms, max {max(ok, default=0):.2f} ms,"
                  f" over 15 ms {sum(1 for b in ok if b > 15)}")
            print("  " + " ".join(marks))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
