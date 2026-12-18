#!/usr/bin/env python3
"""m2fin: the bullets made and dropped (D at the cap, X with the list full) inside the van's fight, from the course's
cr2_log.txt PH lines (field 3 the tick, field 5 ED_PH) (ED_PH 2 to ED_PH 3, or the course's end) and lim_probe.txt's F, D and X lines (field 2 = tick).

    vanfight.py COURSE [COURSE ...]"""
import os, re, sys
for d in sys.argv[1:]:
    ph = {}
    for ln in open(os.path.join(d, "cr2_log.txt")):
        x = ln.split()
        if len(x) > 4 and x[0] == "PH":
            ph.setdefault(int(x[4]), int(x[2]))
    a = ph.get(2)
    if a is None:
        print(d, "no van"); continue
    b = ph.get(3, 10 ** 9)
    f = dr = 0
    for ln in open(os.path.join(d, "lim_probe.txt")):
        x = ln.split()
        if len(x) < 2 or x[0] not in "FDX" or len(x[0]) != 1:
            continue
        t = int(x[1])
        if a <= t < b:
            if x[0] == "F": f += 1
            else: dr += 1
    print("%-40s van %d-%s: made %d dropped %d (%.1f %%)" % (d.split("runs/")[-1], a, b if b < 10 ** 9 else "end", f, dr,
          100.0 * dr / f if f else 0))
