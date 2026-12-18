#!/usr/bin/env python3
"""Two ROM images compared bank by bank (jy2): the banks that differ, how many bytes and where, and the banks that are
empty in each (all 00h or FFh).

usage: bankdiff.py A.rom B.rom [--max N]   (N: the places listed a bank, 8)"""
import sys
from pathlib import Path


def main(argv):
    m = 8
    if "--max" in argv:
        i = argv.index("--max")
        m = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    a, b = (Path(p).read_bytes() for p in argv[1:3])
    if len(a) != len(b):
        print(f"sizes differ: {len(a)} {len(b)}")
        return 1
    n, same = 0x2000, 0
    empty = lambda d: not any(v not in (0, 255) for v in d)
    ea, eb = [], []
    for k in range(len(a) // n):
        x, y = a[k * n:(k + 1) * n], b[k * n:(k + 1) * n]
        if empty(x):
            ea.append(k)
        if empty(y):
            eb.append(k)
        if x == y:
            same += 1
            continue
        d = [i for i in range(n) if x[i] != y[i]]
        print(f"bank {k}: {len(d)} bytes, {d[0]:04X}h-{d[-1]:04X}h: "
              + " ".join(f"{i:04X}:{x[i]:02X}>{y[i]:02X}" for i in d[:m]) + (" ..." if len(d) > m else "")
              + (" (empty now)" if empty(y) else ""))
    print(f"{same} banks equal; empty in A {ea}; empty in B {eb}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
