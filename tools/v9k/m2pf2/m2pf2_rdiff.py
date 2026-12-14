#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_rdiff.py (m2pf2, 2026-12-13): two builds' page 3 RAM dumps by tick (tools/v9k/m2pf2/m2pf2_dump.tcl:
DIR/tNNNNN.bin, C000h-FFFFh at each tick's start): for each tick, the differing addresses (runs), named by the build's
labels when a label lies at or below them within 64 bytes.

    m2pf2_rdiff.py DIR_A DIR_B LABELS [--ignore LO-HI ...] [--max N]"""
import os
import re
import sys


def labels(f):
    out = []
    for ln in open(f):
        m = re.match(r"^(\w+):\s+equ \$([0-9A-Fa-f]+)", ln)
        if m:
            v = int(m.group(2), 16)
            if 0xC000 <= v <= 0xFFFF:
                out.append((v, m.group(1)))
    return sorted(out)


def name(lab, a):
    best = None
    for v, n in lab:
        if v <= a:
            best = (v, n)
        else:
            break
    return f"{best[1]}+{a - best[0]}" if best and a - best[0] < 64 else ""


def main():
    da, db, lf = sys.argv[1:4]
    ign = []
    mx = 20
    for i, x in enumerate(sys.argv):
        if x == "--ignore":
            lo, hi = sys.argv[i + 1].split("-")
            ign.append((int(lo, 16), int(hi, 16)))
        if x == "--max":
            mx = int(sys.argv[i + 1])
    lab = labels(lf)
    k = 0
    for f in sorted(os.listdir(da)):
        if not f.endswith(".bin") or not os.path.exists(os.path.join(db, f)):
            continue
        a = open(os.path.join(da, f), "rb").read()
        b = open(os.path.join(db, f), "rb").read()
        runs = []
        i = 0
        while i < len(a):
            if a[i] != b[i] and not any(lo <= 0xC000 + i <= hi for lo, hi in ign):
                j = i
                while j + 1 < len(a) and a[j + 1] != b[j + 1]:
                    j += 1
                runs.append((0xC000 + i, j - i + 1, a[i], b[i]))
                i = j + 1
            else:
                i += 1
        if runs:
            print(f"{f}: " + "; ".join(f"{x:04X}+{n} {name(lab, x)} {p:02X}/{q:02X}" for x, n, p, q in runs[:10]))
            k += 1
            if k >= mx:
                break
    if k == 0:
        print("no difference outside the ignored ranges")


if __name__ == "__main__":
    main()
