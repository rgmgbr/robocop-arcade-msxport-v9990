#!/usr/bin/env python3
"""tools/v9k/m2dth/dthrows.py (m2dth, 2026-12-17): m2_dclv's rows against the beam at each opening's end.

    dthrows.py PROBE.txt [...]

For each m2_dclv in tools/v9k/m2dth/dth_probe.tcl's probe.txt, the m2_drz rows after it (row C, the start time), the
k-th row of the run taken as shown from display line 8k (conservative: the run's first row at the view's top), each
row done when the next one starts (an interrupt in a row, after m2_wadr's EI, holds its writes; the last 0.29 ms after
its start: 64 OUTs, m2dth's measure). A row is late when it is done after the beam's first line
of it (display line 0 is 3.185 ms after the VI; 0.0637 ms a line). One line an opening: the time, m2_dclv's ms after
the VI, the rows, and the late ones with the lines the beam had shown of each."""
import sys

P = 262 * 1368 / 21477270.0
L = 1368 / 21477270.0
D0 = 50 * L


def runs(path):
    vis, ev = [], []
    for ln in open(path):
        w = ln.split()
        if not w:
            continue
        if w[0] == "V":
            vis.append(float(w[1]))
        elif w[0] == "S" and w[1] in ("m2_dclv", "m2_drz", "m2_drzd", "m2_dcle"):
            ev.append((float(w[2]), w[1], int(w[3]) if len(w) > 3 else None))
    vis.sort()
    out = []
    cur = None
    for t, n, c in ev:
        if n == "m2_dclv":
            vi = max((v for v in vis if v <= t), default=None)
            cur = [t, vi, []]
            out.append(cur)
        elif n in ("m2_drz", "m2_drzd") and cur is not None and t - cur[0] < 0.03:
            cur[2].append((t, c))
    return out


def main(argv):
    for path in argv[1:]:
        for t, vi, rows in runs(path):
            late = []
            for k, (tr, c) in enumerate(rows):
                if rows and rows[0][1] > 28 and c < rows[0][1]:
                    continue            # above the view's top (rows 28 to the first's - 1): not shown
                # done when the next row starts (an interrupt taken in a row, after its address, holds its writes)
                done = (rows[k + 1][0] if k + 1 < len(rows) else tr + 0.29e-3) - vi
                shown = D0 + 8 * k * L
                if done > shown:
                    late.append("%d(+%.2f ms, %d lines)" % (c, (tr - vi) * 1e3, min(8, int((done - shown) / L) + 1)))
            print("%s %.6f +%.3f ms rows %d first %s late %s" % (path.split("/")[-3], t, (t - vi) * 1e3, len(rows),
                  rows[0][1] if rows else "-", " ".join(late) if late else "none"))


if __name__ == "__main__":
    main(sys.argv)
