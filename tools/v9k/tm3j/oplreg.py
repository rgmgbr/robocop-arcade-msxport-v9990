#!/usr/bin/env python3
"""TM3J: the OPL4's data-register write sequences of two io.txt traces (tools/v9k/tm3a/tm3a_io.tcl), per register.
A record collapses n writes of one key in one beam region into (first, last): the middle values are unknown and match
anything. oplreg.py A_IO B_IO -> per register: counts; the first position where known values disagree, with times."""
import sys, pickle, os
def load(path):
    pk = path + ".opl.pkl"
    if os.path.exists(pk): return pickle.load(open(pk, "rb"))
    R = {}
    for ln in open(path):
        if not ln.startswith("A "): continue
        p = ln.split()
        if p[4] != "w": continue
        port = int(p[5])
        if port not in (197, 199, 127): continue
        key = p[7]; n = int(p[3]); t0 = float(p[1]); t1 = float(p[2]); v0 = int(p[9]); v1 = int(p[10]); pc = int(p[6])
        L = R.setdefault(key, [])
        if n == 1: L.append((t0, v0, pc))
        else:
            L.append((t0, v0, pc))
            for i in range(n - 2): L.append((t0 + (t1 - t0) * (i + 1) / (n - 1), None, pc))
            L.append((t1, v1, pc))
    pickle.dump(R, open(pk, "wb"))
    return R
A, B = load(sys.argv[1]), load(sys.argv[2])
keys = sorted(set(A) | set(B))
same = 0; diff = []
for k in keys:
    a, b = A.get(k, []), B.get(k, [])
    bad = None
    for i in range(min(len(a), len(b))):
        if a[i][1] is not None and b[i][1] is not None and a[i][1] != b[i][1]: bad = i; break
    if bad is None and len(a) == len(b): same += 1
    else: diff.append((k, len(a), len(b), bad))
print(f"registers {len(keys)}: {same} alike, {len(diff)} differ")
for k, na, nb, bad in diff:
    a, b = A.get(k, []), B.get(k, [])
    print(f"{k}: counts {na} {nb}; first disagreement at {bad}")
    if bad is not None:
        for j in range(max(0, bad - 2), min(bad + 3, na, nb)):
            print(f"   {j}: A {a[j][0]:.5f} {a[j][1]} pc {a[j][2]:04X} | B {b[j][0]:.5f} {b[j][1]} pc {b[j][2]:04X}")
    else:
        j = min(na, nb) - 1
        print(f"   last common {j}: A {a[j][0]:.5f} | B {b[j][0]:.5f}; extra:", (a[j+1:j+3] if na > nb else b[j+1:j+3]))
