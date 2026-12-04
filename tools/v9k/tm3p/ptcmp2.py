import sys
def ld(p):
    r = []
    for ln in open(p):
        w = ln.split()
        if w and w[0] == "W": r.append((float(w[1]), w[2], tuple(w[3:])))
    return r
a, b = ld(sys.argv[1]), ld(sys.argv[2])
def win(L, t0, t1): return [x for x in L if t0 <= x[0] <= t1]
for t0, t1, nm in ((0, 8.6, "power-on to 8.6 s"), (8.6, 10.0, "the front 8.6-10.0 s"), (10.0, 38.7303, "START to play 1 (the opening)"), (38.7303, 100.0, "play 1 (38.7303-100.0 s)"), (100.0, 101, "past 100 s (the run's tail)")):
    A, B = win(a, t0, t1), win(b, t0, t1)
    av = [(t, v) for t, pc, v in A]; bv = [(t, v) for t, pc, v in B]
    pcs = sorted({(x[1], y[1]) for x, y in zip(A, B) if x[1] != y[1]}) if av == bv else None
    sa, sb = set(av), set(bv)
    oa = sorted(sa - sb); ob = sorted(sb - sa)
    print(f"{nm}: PTN {len(A)}, PT30 {len(B)}; times+values identical: {av == bv}; writer PCs differing: {pcs if pcs is not None else '-'}; "
          f"only PTN {len(oa)} {('%.4f-%.4f' % (oa[0][0], oa[-1][0])) if oa else ''}, only PT30 {len(ob)} {('%.4f-%.4f' % (ob[0][0], ob[-1][0])) if ob else ''}")
    if oa and av != bv:
        # same values, shifted in time? compare the value sequences
        print(f"   value sequences equal (times ignored): {[v for t, v in av] == [v for t, v in bv]}; first differing pair: "
              + next((f'{x} / {y}' for x, y in zip(av, bv) if x != y), 'none'))
