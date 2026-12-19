#!/usr/bin/env python3
"""The times of j7time.tcl: each stretch's mean and worst over the pictures of a run (jy7). j7time.py RUN/time.txt [PH]"""
import sys
from collections import defaultdict

rows = []
for ln in open(sys.argv[1]):
    p = ln.split()
    rows.append((float(p[0]), int(p[2]), int(p[4]), dict(zip(p[5::2], map(float, p[6::2])))))
ph = int(sys.argv[2]) if len(sys.argv) > 2 else 2
rows = [r for r in rows if r[1] == ph]
acc = defaultdict(list)
for t, _, k, d in rows:
    for n, v in d.items():
        acc[n].append(v)
    acc["PICTURE"].append(sum(v for n, v in d.items() if n not in ("tick", "pic")))
for n, v in acc.items():
    v = sorted(v)
    print(f"{n:8s} mean {sum(v) / len(v):6.2f}  median {v[len(v) // 2]:6.2f}  95 % {v[int(.95 * len(v))]:6.2f}  worst {v[-1]:6.2f}")
d = rows[-1][0] - rows[0][0]
print(len(rows), "pictures in", round(d, 1), "s:", round(len(rows) / d, 1), "a second; the rules' ticks", round((rows[-1][2] - rows[0][2]) / d, 1), "a second")
