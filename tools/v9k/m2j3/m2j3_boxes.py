#!/usr/bin/env python3
"""tools/v9k/m2j3/m2j3_boxes.py (m2j3, 2026-12-13): item 5, D's timing: the port's shots near the cab window (lab "S n slot code dx dy", dx/dy from the window's centre
(vn_x-52, 671)) against the window box (half 4 x 16) with the port's boxes (weapon 0's kinds: codes 19-21 -> across
(0,0,6,2)) and with the arcade's weapon 1 boxes ($CB0E -> $CB96: dir 3 (2,-3,4,8),(-2,4,4,8); dir 4 (2,2,8,4);
dir 5 (2,-3,4,4),(-2,2,4,4)). One hit a tick (the first live shot found)."""
import sys
from collections import defaultdict
PORT = {19: [(0, 0, 6, 2)], 20: [(0, 0, 6, 2)], 21: [(0, 0, 6, 2)]}
ARC = {19: [(2, -3, 4, 8), (-2, 4, 4, 8)], 20: [(2, 2, 8, 4)], 21: [(2, -3, 4, 4), (-2, 2, 4, 4)]}
def over(tab, code, dx, dy):
    return any(abs(dx + bx) < 4 + w and abs(dy + by) < 16 + h for bx, by, w, h in tab.get(code, []))
S = defaultdict(list); H = []
for l in open(sys.argv[1]):
    p = l.split()
    if p[0] == 'S': S[int(p[1])].append((int(p[2]), int(p[3]), int(p[4]), int(p[5])))
    elif p[0] == "H" and int(p[1]) > 1268 and int(p[2]) < 12: H.append(int(p[1]))
port_pred = [n for n in sorted(S) if any(over(PORT, c, dx, dy) for s, c, dx, dy in S[n])]
arc_pred = [n for n in sorted(S) if any(over(ARC, c, dx, dy) for s, c, dx, dy in S[n])]
print("hits logged   ", H)
print("port boxes    ", port_pred)
print("arcade boxes  ", arc_pred)

def sim(tab, hp=12):
    spent = {}          # slot -> last tick seen while spent (a slot's run ends when it leaves the log)
    hits = []
    last = {}
    for n in sorted(S):
        for s, c, dx, dy in S[n]:
            if s in last and last[s] != n - 1:
                spent.pop(s, None)      # a new shot in that slot
            last[s] = n
        for s, c, dx, dy in sorted(S[n]):
            if spent.get(s):
                continue
            if over(tab, c, dx, dy):
                spent[s] = True
                hits.append(n)
                break
        if len(hits) >= hp:
            break
    return hits
for nm, tab in (("port", PORT), ("arcade", ARC)):
    h = sim(tab)
    print(nm, "simulated hits", h, "D at", h[-1] if len(h) >= 12 else None, "rel", (h[-1] - 1268) if len(h) >= 12 else None)
