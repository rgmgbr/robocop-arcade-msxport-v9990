#!/usr/bin/env python3
"""The fight's explosions, how each was shown (step jy9): jyexp.py RUNDIR [...] [--list]

From tools/v9k/jy9/jyexp.tcl's log. Whole: shown from its first picture to its last. Late: no room as it began, shown from its third to fifth
frame on. Never: not shown. Taken off: shown, then not (a line passed 16 under it). By place: the claws that burst, the street (grenades), the
rest (the vehicles' deaths)."""
import sys
from collections import Counter
from pathlib import Path


def read(run):
    """[(x, y, [(time, state, frame, entries)])]"""
    live, out = {}, []
    for ln in (Path(run) / "jyexp.txt").read_text().splitlines():
        p = ln.split()
        t, here = float(p[0]), set()
        if t < 20 or any(int(st) > 3 for st in p[2::6]):        # (the machine's start: no fight's bytes yet)
            continue
        for i in range(1, len(p), 6):
            k, st, fr, n, x, y = map(int, p[i:i + 6])
            here.add(k)
            e = live.get(k)
            if e is None or fr < e[2][-1][2] or (x, y) != e[:2] or t - e[2][-1][0] > 0.4:
                e = live[k] = (x, y, [])
                out.append(e)
            e[2].append((t, st, fr, n))
        for k in set(live) - here:
            del live[k]
    return out


def how(e):
    seen = [st for t, st, fr, n in e[2]]
    if 1 not in seen:
        return "never"
    i = seen.index(1)
    if any(s != 1 for s in seen[i:]):
        return "taken off"
    return "late" if i else "whole"


def place(e):
    return "claws" if 560 <= e[1] <= 572 else "street" if e[1] >= 600 else "vehicles"


def main(argv):
    for run in [a for a in argv[1:] if not a.startswith("--")]:
        ex = read(run)
        tab = Counter((place(e), how(e)) for e in ex)
        print(f"{Path(run).name}: {len(ex)} explosions; " + "; ".join(
            f"{p}: " + ", ".join(f"{tab[p, h]} {h}" for h in ("whole", "late", "taken off", "never") if tab[p, h]) for p in ("claws", "street", "vehicles")))
        if "--list" in argv:
            for e in ex:
                if how(e) != "whole" or place(e) == "claws":
                    print(f"   {e[2][0][0]:9.3f} s ({e[0]}, {e[1]}) {place(e)}, {how(e)}: " + " ".join(f"{fr}{'.+-x'[st]}" for t, st, fr, n in e[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
