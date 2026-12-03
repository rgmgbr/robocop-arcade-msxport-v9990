#!/usr/bin/env python3
"""tools/v9k/k4j/k4j_sum.py (K4j, 2026-12-03): a tools/v9k/k4j/k4j_go.tcl run's ED-209 and line summary.

    k4j_sum.py OUT [OUT ...]

From OUT/k4i_pics.txt ("t tick most line" every picture): the pictures, those with a line over 16 and the most.
From OUT/k4j_ed.txt: each arrival ("A": the ticks waited, the case 1 the backlog's end or 2 the cap, the queues), the
phases written ("P": ED_PH 1 the arrival, 2 the fight, 3 gone, 4 the stage's clear, with the time), bm_on's writes ("B":
their values and PCs, those while ED_PH is 0 after the camera's end flagged), et_wait's entries ("T") and the PCs that
wrote g_edw..g_edk ("W").
"""
import os
import sys


def main(argv):
    for out in argv[1:]:
        name = os.path.basename(out.rstrip("/"))
        pics = over = most = 0
        pp = os.path.join(out, "k4i_pics.txt")
        if os.path.exists(pp):
            for line in open(pp):
                p = line.split()
                if len(p) >= 3:
                    pics += 1
                    m = int(p[2])
                    most = max(most, m)
                    over += m > 16
        print(f"{name}: {pics} pictures, {over} with a line over 16 (most {most})")
        ep = os.path.join(out, "k4j_ed.txt")
        if not os.path.exists(ep):
            print("  (no k4j_ed.txt)")
            continue
        ph, cams, bvals, ws, ts = [], [], {}, [], []
        for line in open(ep):
            p = line.split()
            if not p:
                continue
            if p[0] == "A":
                print(f"  arrival decided t {float(p[1]):.1f} tick {p[2]} camxw {p[3]}: waited {p[4]} ticks, case "
                      f"{'the backlog' if p[5] == '1' else 'the cap' if p[5] == '2' else p[5]}, queues {p[6:9]}")
            elif p[0] == "P":
                ph.append(f"{p[4]}@{float(p[1]):.1f}")
            elif p[0] == "B":
                bvals.setdefault(p[4], set()).add(p[5])
            elif p[0] == "T":
                ts.append(f"{p[4]}@{float(p[1]):.1f}")
            elif p[0] == "W":
                ws.append(p[4])
        print("  ED_PH written: " + " ".join(ph))
        print("  bm_on written (value: PCs): " + "; ".join(f"{v}: {' '.join(sorted(s))}" for v, s in sorted(bvals.items())))
        print("  et_wait entered (n@t): " + " ".join(ts))
        print("  g_edw..g_edk written from: " + " ".join(ws))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
