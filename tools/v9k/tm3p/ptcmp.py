import sys
def ld(p):
    r = []
    for ln in open(p):
        w = ln.split()
        if w and w[0] == "W": r.append((float(w[1]), w[2], tuple(w[3:])))
    return r
a, b = ld(sys.argv[1]), ld(sys.argv[2])
print(f"W lines: PTN {len(a)}, PT30 {len(b)}")
# pair by (time, values); count PC-only differences
sa = {(t, v): pc for t, pc, v in a}; sb = {(t, v): pc for t, pc, v in b}
both = set(sa) & set(sb); onlya = sorted(set(sa) - set(sb)); onlyb = sorted(set(sb) - set(sa))
pcd = sum(1 for k in both if sa[k] != sb[k])
print(f"same time and values: {len(both)} (of them {pcd} with another writer PC); only PTN {len(onlya)}, only PT30 {len(onlyb)}")
for nm, L in (("only PTN", onlya), ("only PT30", onlyb)):
    if L: print(f"  {nm}: {L[0][0]:.6f}-{L[-1][0]:.6f} s; past 12 s: {sum(1 for k in L if k[0] > 12.0)}")
pcs = {}
for k in both:
    if sa[k] != sb[k]: pcs[(sa[k], sb[k])] = pcs.get((sa[k], sb[k]), 0) + 1
print("  writer PC pairs (PTN, PT30):", sorted(pcs.items(), key=lambda x: -x[1])[:8])
tp = float(sys.argv[3])
pa = [(t, v) for t, pc, v in a if t >= tp]; pb = [(t, v) for t, pc, v in b if t >= tp]
print(f"from {tp} s (the walk's keys): PTN {len(pa)}, PT30 {len(pb)}, identical (time and values) {pa == pb}")
