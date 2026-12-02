#!/usr/bin/env python3
"""tools/v9k/k4g/k4g_log.py (K4g, 2026-12-02): a crowd-gate run's summary (tools/v9k/k4f/k4f_log.py's) plus, from
tools/v9k/k4g/k4g_go.tcl's samples, ED-209's phases (ED_PH 1 coming, 2 its fight, 3 gone) and the enemies still held
in the spawner's queues: at each phase change and at each round's end (the largest waits seen in a row of samples).

usage: k4g_log.py OUT [T0 T1]
"""
import os
import subprocess
import sys


def main() -> int:
    out = sys.argv[1]
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "..", "k4f", "k4f_log.py")] + sys.argv[1:], check=True)
    rows = []
    with open(os.path.join(out, "k4f_log.txt")) as f:
        for line in f:
            p = line.split()
            if p and p[0] == "S" and "q" in p:
                i = p.index("q")
                rows.append((float(p[1]), int(p[2]), [int(x) for x in p[i + 1:i + 4]], [int(x) for x in p[i + 5:i + 8]],
                             int(p[i + 9])))
    if not rows:
        return 0
    print("ED-209's phases and the queues (t camxw | queued street, up high, field | heads' waits in ticks):")
    last = None
    for t, cam, q, w, ph in rows:
        if ph != last:
            print(f"  t {t:.1f} camera {cam}: ED_PH {ph}; queued {q}, waits {w}")
            last = ph
    peak = max(rows, key=lambda r: max(r[3]))
    print(f"the longest wait seen in a sample: {max(peak[3])} ticks at t {peak[0]:.1f} (camera {peak[1]}, ED_PH {peak[4]})")
    ends = [rows[k] for k in range(1, len(rows)) if rows[k][1] < rows[k - 1][1] - 200] + [rows[-1]]
    for t, cam, q, w, ph in ends:
        print(f"  at t {t:.1f} (a round's end or the run's): queued {q}, waits {w}, ED_PH {ph}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
