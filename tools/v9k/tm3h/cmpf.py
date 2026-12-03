#!/usr/bin/env python3
"""TM3H: two runs' per-frame front dumps compared (th.tcl: OUT/TAG.ev's F lines, a dump only when the frame changed).
    cmpf.py OUT A B [SHIFT]   frames paired by time (within 6 ms; B's times less SHIFT seconds)"""
import hashlib, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.environ['SP'] + "/v9k/tm3c/tools")
import v9990screen as V

def seq(out, tag):
    s, last = [], None
    for line in open(os.path.join(out, tag + ".ev")):
        w = line.split()
        if w and w[0] == "F":
            if w[2] == "dump":
                last = os.path.join(out, tag, w[1])
            s.append((float(w[1][1:]), last))
    return s

def pic(path):
    return V.render(V.load(path))[0]

def h(path):
    return path, hashlib.sha1(repr(pic(path)).encode()).hexdigest()

def main(a):
    out, ta, tb = a[:3]
    sh = float(a[3]) if len(a) > 3 else 0.0
    sa, sb = seq(out, ta), seq(out, tb)
    paths = sorted({p for _, p in sa + sb if p})
    with Pool(8) as pool:
        H = dict(pool.map(h, paths, chunksize=4))
    j, pairs, una = 0, [], 0
    for t, p in sa:
        while j < len(sb) and sb[j][0] - sh < t - 0.006:
            j += 1
        if j < len(sb) and abs(sb[j][0] - sh - t) < 0.006:
            pairs.append((t, p, sb[j][1])); j += 1
        else:
            una += 1
    diff = [(t, pa, pb) for t, pa, pb in pairs if H.get(pa) != H.get(pb)]
    print(f"{ta} vs {tb}: {len(pairs)} frames paired ({len(sa)} and {len(sb)}; {una} of {ta}'s unpaired), "
          f"{len(pairs) - len(diff)} identical, {len(diff)} differ")
    runs, cur = [], None
    for t, pa, pb in diff:
        if cur and t - cur[1] < 0.02:
            cur[1] = t; cur[2] += 1
        else:
            cur = [t, t, 1, pa, pb]; runs.append(cur)
    for r in runs[:60]:
        A, B = pic(r[3]), pic(r[4])
        px = sum(1 for ra, rb in zip(A, B) for ca, cb in zip(ra, rb) if ca != cb)
        print(f"  differ {r[0]:.4f}-{r[1]:.4f}: {r[2]} frames (first: {px} pixels)")
    return 1 if diff else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
