#!/usr/bin/env python3
"""tools/v9k/m2ts2/ts2_chg.py (m2ts2, 2026-12-14): tools/v9k/m2ts/ts_chg.py's frames by time, with the opening's end
taken at FAR30's vo_store or at m2ts2's m2s_arm (FAR34: the round's opening ends at the shutter's end, the store's keys
after it), the end of the keys owed (m2st9), and the logic's ticks a second in round 2's first 5 s from READY?'s first
frame (m2pf's window: READY?, the opening, then the play), and in each second of it.

Usage: ts2_chg.py TS.TXT DIR COURSE [--mark s30|d4i] [--to N]"""
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "m2ts"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402
from ts_chg import klass  # noqa: E402


def main(argv):
    ts, d, cn = argv[0], argv[1], argv[2]
    mark = argv[argv.index("--mark") + 1] if "--mark" in argv else "s30"
    to = int(argv[argv.index("--to") + 1]) if "--to" in argv else 640
    ev = [ln.split() for ln in open(ts) if ln.split() and len(ln.split()) > 2 and ln.split()[0] in "SXKE"]
    st = {}
    for ln in open(os.path.join(d, "state.txt")):
        w = ln.split()
        if w and w[0] == "C":
            st[int(w[1])] = float(w[2])
    ns = sorted(n for n in st if n <= to)
    per = statistics.median([st[b] - st[a] for a, b in zip(ns, ns[1:]) if b == a + 1 and st[b] - st[a] < 0.02])
    t0 = None
    for w in ev:
        if mark == "s30" and w[0] == "S" and w[1] == cn and int(w[4]) >= 0:
            t0 = float(w[2])
            break
        if mark == "d4i" and w[0] == "X" and w[1] == "fl_d4i" and w[2] == cn and int(w[5]) >= 0:
            t0 = float(w[3])
            break
    fr = lambda t: round((t - t0) / per)  # noqa: E731
    lt = ty = None
    for n in ns:
        p = os.path.join(d, f"c{n:04d}")
        if not os.path.exists(p + ".v9vram"):
            continue
        k = klass(V.load(p))
        if k == "text":
            lt = st[n]
        if k == "ready" and ty is None and lt is not None:
            ty = st[n]
            break
    print(f"course {cn}: VBL {per * 1000:.3f} ms, mark ({mark}) {t0:.4f} s, READY? frame {fr(ty)} ({ty:.4f} s)")
    oe = ke = None
    ticks = []
    for w in ev:
        if w[0] == "X" and w[2] == cn and w[1] in ("vo_store", "m2s_arm", "m2st9") and float(w[3]) > ty:
            print(f"  {w[1]:9s} {float(w[3]):9.4f} s  frame {fr(float(w[3])):5d}  READY? + {fr(float(w[3])) - fr(ty)}")
            if w[1] in ("vo_store", "m2s_arm") and oe is None:
                oe = float(w[3])
            if w[1] == "m2st9" and ke is None:
                ke = float(w[3])
        if w[0] == "K" and w[1] == cn and float(w[2]) > ty:
            ticks.append(float(w[2]))
    fk = [t for t in ticks if oe is not None and t > oe]
    if fk:
        print(f"  first tick {fk[0]:9.4f} s  frame {fr(fk[0]):5d}  READY? + {fr(fk[0]) - fr(ty)}")
    n5 = sum(1 for t in ticks if t < ty + 5.0)
    per_s = [sum(1 for t in ticks if ty + s <= t < ty + s + 1.0) for s in range(5)]
    print(f"  ticks in READY?'s first 5 s: {n5} ({n5 / 5:.2f} a second); by second {per_s}")
    if ke is not None:
        print(f"  the keys owed done at {ke:.4f} s: READY? + {ke - ty:.3f} s, first tick + {ke - fk[0]:.3f} s"
              f" ({sum(1 for t in fk if t < ke)} ticks)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
