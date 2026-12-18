#!/usr/bin/env python3
"""tools/v9k/m2lim/lim_cost.py (m2lim, 2026-12-18): the cost of map 2's bullet rule (msx/far8.asm ml_tick) on a course,
from tools/v9k/m2lim/lim_probe.txt's lines: the bullets made (F), held at their tick (H), let in later (L, with their
wait), dropped at the cap (D) or with the list full (X), in all and by shooter (F's type, direction and place; H's
record and tick tie a held bullet to its F line, L and D to its H line by its bytes).

    lim_cost.py COURSE [COURSE ...]     (each COURSE folder holds lim_probe.txt)"""
import collections
import os
import sys


def cost(path):
    F, src, held, let, wsum, wmax, drop = {}, collections.Counter(), collections.Counter(), collections.Counter(), \
        collections.Counter(), collections.Counter(), collections.Counter()
    hk = {}
    tot = collections.Counter()
    waits = []
    for ln in open(os.path.join(path, "lim_probe.txt")):
        f = ln.split()
        if not f:
            continue
        if f[0] == "F":
            key = (f[3], f[4], f[5], f[6])
            src[key] += 1
            F[(f[1], f[7])] = key
            tot["F"] += 1
        elif f[0] == "H":
            key = F.get((f[1], f[2]), ("?",))
            held[key] += 1
            hk[tuple(f[3:7])] = key
            tot["H"] += 1
        elif f[0] == "L":
            key = hk.get(tuple(f[3:7]), ("?",))
            w = int(f[7])
            let[key] += 1
            wsum[key] += w
            wmax[key] = max(wmax[key], w)
            waits.append(w)
            tot["L"] += 1
        elif f[0] == "D":
            key = hk.get(tuple(f[2:6]), ("?",))
            drop[key] += 1
            tot["D"] += 1
        elif f[0] == "X":
            key = F.get((f[1], f[2]), ("?",))
            drop[key] += 1
            tot["X"] += 1
    print(f"{path}: made {tot['F']}, held {tot['H']} ({100.0 * tot['H'] / max(tot['F'], 1):.1f} %), let in later "
          f"{tot['L']} (wait mean {sum(waits) / max(len(waits), 1):.1f}, max {max(waits) if waits else 0} ticks; "
          f"1-2 ticks: {sum(1 for w in waits if w <= 2)}), dropped {tot['D']} at the cap + {tot['X']} with the list full "
          f"({100.0 * (tot['D'] + tot['X']) / max(tot['F'], 1):.1f} % of those made)")
    for key, n in src.most_common():
        if not held[key] and not drop[key]:
            continue
        m = wsum[key] / let[key] if let[key] else 0.0
        print(f"   type {key[0]} dir {key[1]:>2} from ({key[2]}, {key[3]}): made {n}, held {held[key]}, let in "
              f"{let[key]} (mean {m:.1f}, max {wmax[key]}), dropped {drop[key]}")
    un = [k for k in held if k not in src]
    if un:
        print("   held without a made line:", sum(held[k] for k in un))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        cost(p)
