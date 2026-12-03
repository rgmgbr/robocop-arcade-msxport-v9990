#!/usr/bin/env python3
"""TM3J: an io.txt trace's V9990 rules: R#6's values, P#0 reads, P#2 accesses, the registers written per command."""
import sys, collections
r6 = collections.Counter(); p0r = 0; p0r_t = []; p2 = 0; cmds = 0; bad = 0; badex = []; since = set(); first6 = None
for ln in open(sys.argv[1]):
    if not ln.startswith("A "): continue
    p = ln.split(); port = int(p[5]); d = p[4]; n = int(p[3]); key = p[7]
    if port == 96 and d == "r": p0r += n; p0r_t.append(float(p[1]))
    if port == 98: p2 += n
    if port == 99 and d == "w" and key.startswith("R"):
        r = int(key[1:])
        if r == 6:
            r6[int(p[9])] += 1; r6[int(p[10])] += 0
            if first6 is None: first6 = (float(p[1]), int(p[9]))
        if 32 <= r <= 51: since.add(r)
        if r == 52:
            cmds += 1
            if len(since) != 20:
                bad += 1
                if len(badex) < 5: badex.append((p[1], sorted(set(range(32, 52)) - since)))
            since = set()
print(f"R#6 values {dict(r6)} (first {first6}); P#0 reads {p0r} at {['%.3f' % t for t in p0r_t[:4]]}; P#2 accesses {p2}; "
      f"commands {cmds}, without all 21 registers {bad} {badex}")
