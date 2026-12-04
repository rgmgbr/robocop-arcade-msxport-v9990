#!/usr/bin/env python3
"""M1J: an OPL4 FM address write (port C4h or C6h) followed by another address write before its data (C5h or C7h): the
pair was cut (the data then goes to the register addressed last). Counts and times in a walk's io.txt.  fmorph.py RUNDIR..."""
import sys, os
for d in sys.argv[1:]:
    last, orph = None, []
    for ln in open(os.path.join(d, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A' or p[4] != 'w': continue
        port = int(p[5])
        if port not in (196, 197, 198, 199): continue
        if port in (196, 198):
            if last and last[0] in (196, 198): orph.append((float(last[1]), last[0], last[2], float(p[1]) - float(last[1])))
            last = (port, p[1], p[9])
        else: last = (port, p[1], p[9])
    print('%s: cut pairs %d: %s' % (os.path.basename(d), len(orph), ['%.4f port %d addr %s gap %.2f ms' % (t, pt, a, g * 1000) for t, pt, a, g in orph[:12]]))
