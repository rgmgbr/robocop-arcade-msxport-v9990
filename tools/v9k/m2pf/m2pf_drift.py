#!/usr/bin/env python3
"""tools/v9k/m2pf/m2pf_drift.py (m2pf, 2026-12-13): where two runs of an m2c course part, tick by tick.

    m2pf_drift.py COURSE_A COURSE_B

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (m2c_log.txt's T lines: "T n t keys x y st aim close camx camxw
camy edph vqset vqt exj von vx vhp vnp energy lives cyh nw ne"). Prints the first tick at which each field differs
(the time t apart), the first tick at which any logic field differs (camxw and cyh, the renderer's and the camera
hold's, apart), and the two runs' FL_CLEAR ticks and times."""
import sys

NAMES = "keys x y st aim close camx camxw camy edph vqset vqt exj von vx vhp vnp energy lives cyh nw ne".split()


def load(c):
    t, f = {}, None
    for ln in open(f"{c}/m2c_log.txt"):
        w = ln.split()
        if w and w[0] == "T" and len(w) >= 4:
            t[int(w[1])] = (float(w[2]), w[3:])
        elif w and w[0] == "F" and f is None and len(w) > 2 and w[2] == "1":
            f = int(w[1])
    return t, f


a, fa = load(sys.argv[1])
b, fb = load(sys.argv[2])
first = {}
logic = None
for n in sorted(set(a) & set(b)):
    va, vb = a[n][1], b[n][1]
    for i, (x, y) in enumerate(zip(va, vb)):
        nm = NAMES[i] if i < len(NAMES) else f"f{i}"
        if x != y and nm not in first:
            first[nm] = (n, x, y)
        if x != y and nm not in ("camxw", "cyh") and logic is None:
            logic = (n, nm, x, y)
print("first tick each field differs:", {k: v for k, v in sorted(first.items(), key=lambda kv: kv[1][0])})
print("first logic difference:", logic)
print(f"FL_CLEAR: A {fa} ({a.get(fa, (0,))[0]:.3f} s), B {fb} ({b.get(fb, (0,))[0]:.3f} s)")
if logic:
    n = logic[0]
    print(f"times at tick {n}: A {a[n][0]:.4f} B {b[n][0]:.4f}")
