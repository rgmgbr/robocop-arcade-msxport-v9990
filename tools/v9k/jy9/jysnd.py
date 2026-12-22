#!/usr/bin/env python3
"""jysnd.py (jy9, 2026-12-18): every sound command of a run of round 4 on the port beside the arcade's (a MAME run of step jy1),
command by command and tick by tick.

  python3 -I tools/v9k/jy9/jysnd.py OUT RUN [--off 1] [--from A] [--to B] [--tol 2] [--show N] [--skip CC,CC] [--end]

OUT: a run's folder (jysnd.txt of tools/v9k/jy9/jysnd.tcl; without one, the S lines of r4_log.txt: the requests alone);
RUN: the MAME run whose keys it played (tools/v9k/jy5/r4sync.tcl: the port's tick n is MAME's n + 1, --off).
By command: how many the arcade sends and the port asks, how many at the same tick, within --tol ticks, missing, extra; then
the first of each that differ. --end: the ticks counted from the last vehicle's blow (the arcade's $03-$4C-$3B-$31: the end's
order whatever the fight's length). The port's tune numbers and its codes 50h on are turned into the arcade's commands."""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "jy1"), str(Path(__file__).resolve().parent.parent.parent)]
import jycom  # noqa: E402
import msxmusic  # noqa: E402

PSEUDO = [0x0A, 0x0F, 0x10, 0x0A, 0x14, 0x28, 0x11, 0x14, 0x0A, 0x14, 0, 0, 0x30, 0, 0, 0, 0x07, 0x18, 0x09, 0x0A]
TUNES = [c & 0xFF for c in msxmusic.MUSIC + msxmusic.MUSIC_MAPS + msxmusic.MUSIC_V9K]
JINGLE = 11                                         # with an OPL: the clear's $3B, which the sound's bank itself asks for (ok_jg); without one the arrest's $31 (HW62)
LEVEL = set(range(0xC0, 0xE0))                      # the music's level: the port's fade is one request


def port(out):
    """(tick, command, full, vbl) of the requests, and the events the sound bank logged"""
    q, ev = [], []
    f = Path(out) / "jysnd.txt"
    if not f.exists():
        for ln in open(Path(out) / "r4_log.txt"):
            if ln.startswith("S "):
                v = ln.split()
                q.append((int(v[1]), int(v[2], 16), 0, 0))
    else:
        for ln in open(f):
            v = ln.split()
            if v[3] == "Q":
                q.append((int(v[1]), int(v[4], 16), int(v[5]), int(v[2])))
            elif v[3] == "M":
                m = int(v[4], 16)
                if v[5][0] in "89" and m == JINGLE:
                    continue                        # (ok_jg: the jingle handed on, $3B already counted)
                q.append((int(v[1]), {0xFE: 0xC2, 0xFF: 0x01}.get(m, TUNES[m - 1] if m <= len(TUNES) else m), 0, int(v[2])))
            else:
                ev.append((float(v[0]), int(v[1]), int(v[2]), v[3:]))
    r = []
    for t, c, full, vb in q:
        if 0x50 <= c < 0x64:
            c = PSEUDO[c - 0x50]
        if c:
            r.append((t, c, full, vb))
    return r, ev


def mame(run):
    r, what = [], {}
    for ln in open(jycom.RUNS / run / "timeline.txt"):
        p = ln.rstrip("\n").split("\t")
        if len(p) < 5 or p[3] != "sound":
            continue
        m = re.match(r"\$(\w\w)\s*(.*?)\s*\(by ([^)]+)\)", p[4])
        if not m:
            continue
        c = int(m[1], 16)
        if c in LEVEL and c != 0xC2:
            continue
        what[c] = m[2] or what.get(c, "")
        r.append((int(p[0]), c, m[3], int(p[1])))
    return r, what


def pair(a, b, tol):
    """each of a with the nearest of b still free, within tol, the nearest first"""
    c = sorted((abs(x - y), i, j) for i, x in enumerate(a) for j, y in enumerate(b) if abs(x - y) <= tol)
    ia, ib, out = set(), set(), []
    for d, i, j in c:
        if i not in ia and j not in ib:
            ia.add(i)
            ib.add(j)
            out.append((i, j, b[j] - a[i]))
    return out, [i for i in range(len(a)) if i not in ia], [j for j in range(len(b)) if j not in ib]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("run")
    ap.add_argument("--off", type=int, default=1)
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int, default=10 ** 6)
    ap.add_argument("--tol", type=int, default=2)
    ap.add_argument("--show", type=int, default=12)
    ap.add_argument("--skip", default="")
    ap.add_argument("--at0", type=int, default=0)
    ap.add_argument("--am0", type=int, default=0)
    z = ap.parse_args()
    skip = {int(x, 16) for x in z.skip.split(",") if x}
    p, ev = port(z.out)
    m, what = mame(z.run)
    p = [(t + z.off - z.at0 if not z.at0 else t - z.at0, c, f, v) for t, c, f, v in p]
    m = [(t - z.am0, c, by, fr) for t, c, by, fr in m]
    last = max([t for t, *_ in p] or [0])
    b = min(z.b, last)
    p = [e for e in p if z.a <= e[0] <= b and e[1] not in skip]
    m = [e for e in m if z.a <= e[0] <= b and e[1] not in skip]
    print(f"{z.out} beside {z.run}, ticks {z.a}-{b}: the arcade sends {len(m)}, the port asks {len(p)}; {sum(e[2] for e in p)} asked with the ring full")
    worst = []
    for c in sorted({e[1] for e in p} | {e[1] for e in m}):
        a1 = [e[0] for e in m if e[1] == c]
        b1 = [e[0] for e in p if e[1] == c]
        ok, mi, ex = pair(a1, b1, z.tol)
        same = sum(1 for *_, d in ok if d == 0)
        print(f"  ${c:02X} {what.get(c, '(never in this run of the arcade)'):55.55} arcade {len(a1):4d} port {len(b1):4d}: same tick {same:4d}, within {z.tol} {len(ok) - same:3d}, missing {len(mi):3d}, extra {len(ex):3d}"
              + (f"; missing at {[a1[i] for i in mi][:z.show]}" if mi else "") + (f"; extra at {[b1[j] for j in ex][:z.show]}" if ex else ""))
        worst += [(a1[i], c, "missing") for i in mi] + [(b1[j], c, "extra") for j in ex]
    worst.sort()
    print("  the first that differ: " + ", ".join(f"{t} ${c:02X} {w}" for t, c, w in worst[:3 * z.show]))
    if ev:
        take = collections.Counter()
        cut = collections.Counter()
        for _, _, _, v in ev:
            if v[0] == "P":
                take[v[1]] += 1
                if v[3] == "1" or v[3] == "4":
                    cut[f"{v[2]} by {v[1]}"] += 1
            elif v[0] == "V":
                take["voice " + v[1]] += 1
        print("  the slot taken by: " + ", ".join(f"{k} {n}" for k, n in sorted(take.items())))
        print("  cut while it played (the commonest): " + ", ".join(f"{k} {n}" for k, n in cut.most_common(10)))


if __name__ == "__main__":
    main()
