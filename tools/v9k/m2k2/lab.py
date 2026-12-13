#!/usr/bin/env python3
"""tools/v9k/m2k2/lab.py (m2k2): a far bank's labels by address. Usage: lab.py FILE.labels LO HI [NAME...]
Prints the labels whose value lies in [LO, HI] (hex), sorted; with NAMEs, only those (and their values)."""
import sys
def load(p):
    d = {}
    for ln in open(p):
        if ':\tequ $' in ln:
            n, v = ln.split(':\tequ $')
            d[n.strip()] = int(v.strip(), 16)
    return d
if __name__ == "__main__":
    d = load(sys.argv[1]); lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16)
    names = sys.argv[4:]
    for n, v in sorted(d.items(), key=lambda t: (t[1], t[0])):
        if (names and n in names) or (not names and lo <= v <= hi):
            print(f"{v:04X} {n}")
