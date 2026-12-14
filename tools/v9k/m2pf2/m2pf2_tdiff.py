#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_tdiff.py (m2pf2, 2026-12-13): two map 2 courses' m2c_log.txt T lines by tick, the fields that
differ (1-based, tools/v9k/m2c/m2c_pilot.tcl's order: 10 camx, 11 camxw, 17 von, 18 vx, 19 vhp, 20 vnp ...), and the
other lines (R, Q, N, G, H, S, M, F, E ...) that one has and the other has not, times masked.

    m2pf2_tdiff.py COURSE_A COURSE_B [--skip 11] [--max 12]"""
import re
import sys

FLT = re.compile(r"^-?\d+\.\d+$")


def load(c):
    t, o = {}, []
    for ln in open(f"{c}/m2c_log.txt"):
        w = ["t" if FLT.match(x) else x for x in ln.split()]
        if not w:
            continue
        if w[0] == "T":
            t[int(w[1])] = w
        else:
            o.append(" ".join(w))
    return t, o


def main():
    a, b = sys.argv[1], sys.argv[2]
    skip = {11}
    mx = 12
    if "--skip" in sys.argv:
        skip = {int(x) for x in sys.argv[sys.argv.index("--skip") + 1].split(",")}
    if "--max" in sys.argv:
        mx = int(sys.argv[sys.argv.index("--max") + 1])
    ta, oa = load(a)
    tb, ob = load(b)
    k = 0
    for n in sorted(set(ta) | set(tb)):
        wa, wb = ta.get(n), tb.get(n)
        if wa is None or wb is None:
            print(f"tick {n}: only in {'B' if wa is None else 'A'}")
            k += 1
        else:
            d = [(i + 1, wa[i], wb[i]) for i in range(min(len(wa), len(wb))) if wa[i] != wb[i] and i + 1 not in skip]
            if d:
                print(f"tick {n}: " + " ".join(f"f{i}:{x}/{y}" for i, x, y in d))
                k += 1
        if k >= mx:
            break
    sa, sb = set(oa), set(ob)
    print(f"other lines: {len(oa)} / {len(ob)}; only in A {len(sa - sb)}, only in B {len(sb - sa)}")
    for x in sorted(sa - sb)[:mx]:
        print("  A only:", x)
    for x in sorted(sb - sa)[:mx]:
        print("  B only:", x)


if __name__ == "__main__":
    main()
