#!/usr/bin/env python3
"""TM3H: two runs' per-frame front dumps compared (th.tcl: OUT/TAG.ev's F lines, a dump only when the frame changed).
    cmpf.py OUT A B [SHIFT]   frames paired by time (within 6 ms; B's times less SHIFT seconds)
A and B are tags in OUT (OUT/TAG.ev, OUT/TAG/), or paths to another run's tag (DIR/TAG: DIR/TAG.ev, DIR/TAG/), so that
two runs made in different folders compare (M1H: M1E's call failed in seq(), test ROM 31's A31 not being in OUT)."""
import hashlib, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.environ['SP'] + "/v9k/tm3c/tools")
import v9990screen as V

def seq(out, tag):
    base = tag if os.sep in tag else os.path.join(out, tag)
    if not os.path.exists(base + ".ev"):
        sys.exit("cmpf.py: no %s.ev (a tag in OUT, or DIR/TAG for another folder's run)" % base)
    s, last = [], None
    for line in open(base + ".ev"):
        w = line.split()
        if len(w) >= 2 and w[0] == "F":
            if len(w) >= 3 and w[2] == "dump":
                last = os.path.join(base, w[1])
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
