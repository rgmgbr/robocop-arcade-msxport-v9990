#!/usr/bin/env python3
"""tools/v9k/m2apt/apt_ana.py (m2apt, 2026-12-18): where map 2's street records come in, from tools/v9k/m2apt/apt_probe.tcl's
apt_probe.txt, beside MAME's place for the same record.

Usage: apt_ana.py [--mame TIMELINE] [--all] COURSE_DIR...  (each COURSE_DIR holds apt_probe.txt)
For every street record (queue 0) that came back from apart (an A line: v9g_full's read with the queue full, or g_bkf's
newest moved apart for the bike) or whose queue entry came at another tick than its read (g_join), and with --all every
street record made: its read (tick, the port's camera), apart and joined, the stamp it came with and the camera of its read
(its first stamp), the tick it came, the camera then, its x on the view (dx = x - (camera + 256): the view's left edge 0,
its right edge 256), its dx 1, 4 and 8 ticks later (the first is its first picture's), and MAME's dx at its spawn
(timeline.txt: x - the camera's x). "edge" is yes when it came beyond the view's edge it walks in from (dx >= 256 or
dx <= -1) and then moved towards the view; "in" when it came inside the view (0 <= dx < 256)."""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path


def mame_places(p):
    d = {}
    if not p:
        return d
    for ln in Path(p).read_text().splitlines():
        m = re.search(r"\tspawn\trecord (\d+) \(\$[0-9A-F]+\) \$([0-9A-F]+) v(\d+) at \((-?\d+), (-?\d+)\).*camera \((-?\d+), (-?\d+)\)", ln)
        if m:
            r = int(m.group(1))
            if r not in d:
                d[r] = (int(ln.split("\t")[0]), int(m.group(4)) - int(m.group(6)))
    return d


def course(path, mame, every):
    R, A, Q, K, C = {}, defaultdict(list), defaultdict(list), {}, {}
    X = defaultdict(dict)
    for ln in Path(path, "apt_probe.txt").read_text().splitlines():
        f = ln.split()
        if not f:
            continue
        k = f[0]
        if k == "R":
            R.setdefault(int(f[3]), (int(f[1]), int(f[4])))
        elif k == "A":
            A[int(f[3])].append((int(f[1]), f[4], int(f[5]), int(f[6]) if len(f) > 6 else None))
        elif k == "Q":
            if int(f[4]) == 0:
                Q[int(f[3])].append((int(f[1]), int(f[6])))
        elif k == "K":
            r = int(f[3])
            if not r & 128:
                K.setdefault(r, (int(f[1]), int(f[4]), int(f[5])))
        elif k == "C":
            r = int(f[3])
            if not r & 128 and r not in C:
                C[r] = dict(n=int(f[1]), slot=int(f[4]), ty=f[5], var=int(f[6]), act=int(f[7]), x=int(f[8]),
                            y=int(f[9]), cam=int(f[10]), dx=int(f[11]))
        elif k == "X":
            n, r, dx = int(f[1]), int(f[2]), int(f[3])
            if not r & 128 and n not in X[r]:
                X[r][n] = dx
    rows = []
    for r in sorted(set(Q) | set(A)):
        if r not in R:
            continue
        back = bool(A.get(r)) or len(Q.get(r, [])) > 1 or (Q.get(r) and Q[r][0][0] != R[r][0])
        if not back and not every:
            continue
        rows.append((r, back))
    out = []
    for r, back in rows:
        rn, rc = R[r]
        ap = ",".join(f"{n}{'b' if h == 'bkf' else 'f'}" for n, h, c, s in A.get(r, [])) or "-"
        jq = ",".join(f"{n}@{c}" for n, c in Q.get(r, [])) or "-"
        k = K.get(r)
        c = C.get(r)
        mm = mame.get(r)
        if c:
            xs = X.get(r, {})
            n0 = c["n"]
            seq = [xs.get(n0 + d) for d in (1, 4, 8)]
            dx = c["dx"]
            if 0 <= dx < 256:
                how = "in"
            else:
                nxt = next((v for v in seq if v is not None), None)
                toward = nxt is not None and ((dx >= 256 and nxt < dx) or (dx < 0 and nxt > dx))
                how = "edge" if toward else "edge?"
            made = f"{n0} {c['cam']:5d} {c['ty']} v{c['var']} x {c['x']:5d} dx {dx:4d} then " + \
                   "/".join("-" if v is None else str(v) for v in seq) + f" {how}"
        else:
            made = "never made"
        st = f"stamp {k[1]:5d}" if k else "stamp     -"
        chg = "" if not k else ("" if k[1] == rc else f" (+{k[1] - rc})")
        ms = f"MAME {mm[1]:4d} (tick {mm[0]})" if mm else "MAME -"
        out.append(f"rec {r:3d} {'back' if back else 'once'} read {rn:5d} cam {rc:5d} apart {ap:12s} queued {jq:18s} "
                   f"{st}{chg:7s} made {made}; {ms}")
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mame")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("dirs", nargs="+")
    a = ap.parse_args(argv[1:])
    mame = mame_places(a.mame)
    for d in a.dirs:
        print(f"== {d}")
        for ln in course(d, mame, a.all):
            print(ln)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
