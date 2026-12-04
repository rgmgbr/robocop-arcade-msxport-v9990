import sys, collections
def ld(p):
    r = []
    for ln in open(p):
        w = ln.split()
        if w and w[0] == "W" and 10.0 <= float(w[1]) <= 38.7303: r.append((float(w[1]), w[2], tuple(w[3:])))
    return r
a, b = ld(sys.argv[1]), ld(sys.argv[2])
bins = collections.OrderedDict()
for x, y in zip(a, b):
    k = int(x[0])
    d = bins.setdefault(k, [0, 0, 0, set(), set()])
    d[0] += 1
    if x[2] != y[2]: d[1] += 1
    if abs(x[0] - y[0]) > 1e-7: d[2] += 1; d[3].add(round((y[0] - x[0]) * 1e6, 1))
    d[4].add((x[1], y[1]))
for k, d in bins.items():
    print(f"{k:3d}-{k+1} s: {d[0]:5d} writes, values differ {d[1]:5d}, times differ {d[2]:5d} (PT30 later by us: {sorted(d[3])[:4]}{'...' if len(d[3]) > 4 else ''}), PCs {sorted(d[4])[:3]}")
# where values differ: show the first few pairs
n = 0
for x, y in zip(a, b):
    if x[2] != y[2]:
        print("  value pair", x, y); n += 1
        if n >= 4: break
