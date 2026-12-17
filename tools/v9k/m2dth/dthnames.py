#!/usr/bin/env python3
"""tools/v9k/m2dth/dthnames.py (m2dth, 2026-12-17): the closing's first frame (m2_dshow) against the beam.

    dthnames.py PROBE.txt [...]

After each m2_dshow in tools/v9k/m2dth/dth_probe.tcl's probe.txt (with the m2dn1 site: the row loop of m2_dnam's
entries, B and IFF logged): the switch (m2_rad), then D's 27 rows (row k = 27 - B shown from display line k * 8: D's
rows are the window's from its top), each done when the next starts (the last 0.33 ms after its start: 32 names, 64 OUTs, the DI rows' own spacing).
A row is late when it is done after the beam's first line of it. One line a closing: the time, the switch's ms after
the VI, the rows written with the interrupts off, the last of them done (ms after the VI), the late rows."""
import sys

L = 1368 / 21477270.0
D0 = 50 * L
ROW = 0.33e-3


def main(argv):
    for path in argv[1:]:
        vis, ev = [], []
        for ln in open(path):
            w = ln.split()
            if not w:
                continue
            if w[0] == "V":
                vis.append(float(w[1]))
            elif w[0] == "S" and w[1] in ("m2_dshow", "m2_rad", "m2dn1"):
                ev.append((float(w[2]), w[1], w[3:]))
        vis.sort()
        armed, cur, out = False, None, []
        for t, n, x in ev:
            if n == "m2_dshow":
                armed = True
            elif n == "m2_rad" and armed:
                armed = False
                vi = max((v for v in vis if v <= t), default=t)
                cur = [t, vi, []]
                out.append(cur)
            elif n == "m2dn1" and cur is not None and len(cur[2]) < 27 and t - cur[0] < 0.03:
                cur[2].append((t, int(x[0]), x[1] if len(x) > 1 else "?"))
        for t, vi, rows in out:
            late, di, last = [], 0, 0.0
            for j, (tr, b, iff) in enumerate(rows):
                k = 27 - b
                done = (rows[j + 1][0] if j + 1 < len(rows) else tr + ROW) - vi
                if iff in ("0", "0x00", "00"):
                    di += 1
                    last = done
                if done > D0 + 8 * k * L:
                    late.append("%d(+%.2f ms)" % (k, (tr - vi) * 1e3))
            print("%s %.6f switch +%.3f ms rows %d off %d (done +%.2f ms) late %s" % (
                path.split("/")[-3], t, (t - vi) * 1e3, len(rows), di, last * 1e3, " ".join(late) or "none"))


if __name__ == "__main__":
    main(sys.argv)
