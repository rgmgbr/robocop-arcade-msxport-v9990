# M1G (d) (M1J: the windows may be given as arguments): the keyless sprites (SLOTKEY FFFFh: msx/v9k/v9r.asm slot_of keys only the cache's slots 0-175; the HUD's from
# V9_HUD_SLOT0 176 alternate pairs, "the shown pair is never written"; masked cells: msx/v9k/v9boot.asm vo_cell)
# 1. stability, outside the shutters: a slot shown in two dumps in a row keeps its 16 lines (keyless and keyed);
# 2. the shutters' masked cells: each shown entry's 16 lines, each equal to that entry's line in the frozen picture (the
#    closing: the last dump before its $30; the opening: the first dump after its last step) or blank (closed).
import glob, re, sys
R = sys.argv[1]
W = [(46.0, 46.957, 47.994, 48.228, 49.229), (56.0, 56.905, 57.940, 58.179, 59.175)]
# (M1J) windows from the arguments when given: sprchk.py RUN [K,S1,E1,S2,O2 ...] (the kill, the closing's $30, its last row,
# the opening's $30, its last step), for a run whose deaths are not M1G's
if len(sys.argv) > 2: W = [tuple(float(x) for x in a.split(',')) for a in sys.argv[2:]]
dumps = sorted((float(re.search(r'd(\d+\.\d+)\.v9vram$', p).group(1)), p[:-6]) for p in glob.glob(R + '/d*.v9vram'))
def rd(b): return open(b + 'v9vram', 'rb').read()
def lines(v, s): return [v[0x30000 + (s % 16) * 8 + (s // 16) * 2048 + 128 * r:][:8] for r in range(16)]
def sat(v): return [tuple(v[0x3FE00 + 4 * i:0x3FE04 + 4 * i]) for i in range(125)]
for (k, s1, e1, s2, o2) in W:
    win = [d for d in dumps if k <= d[0] <= o2 + 3.0]
    stab = [0, 0, set()]; prev = None
    for t, b in win:
        v = rd(b); sh = {e[1] for e in sat(v) if not e[3] & 0x10}
        shutter = s1 - 0.03 <= t <= o2 + 0.02
        if prev and not shutter and not prev[2]:
            for s in sh & prev[1]:
                stab[0] += 1
                if lines(v, s) != lines(prev[0], s): stab[1] += 1; stab[2].add((round(t, 3), s))
        prev = (v, sh, shutter)
    print(f"kill {k}: stability outside the shutters: {stab[0]} slot pairs, changed while shown {stab[1]} {sorted(stab[2])[:12]}")
    for name, a, z, refsel in (('closing', s1 - 0.005, e1 + 0.02, 'before'), ('opening', s2, o2 + 0.005, 'after')):
        ref_t, ref_b = [d for d in dumps if d[0] < s1 - 0.02][-1] if refsel == 'before' else [d for d in dumps if d[0] > o2 + 0.02][0]
        rv = rd(ref_b); rs = sat(rv)
        n = eq = blank = wrong = moved = 0; bad = []
        for t, b in [d for d in dumps if a <= d[0] <= z]:
            v = rd(b)
            for i, e in enumerate(sat(v)):
                if e[3] & 0x10: continue
                r = rs[i]
                if r[3] & 0x10 or (r[0], r[2], r[3] & 0xEF) != (e[0], e[2], e[3] & 0xEF): moved += 1; bad.append((round(t, 3), i, 'moved')); continue
                for ln, lr in zip(lines(v, e[1]), lines(rv, r[1])):
                    n += 1
                    if ln == lr: eq += 1
                    elif ln == bytes(8): blank += 1
                    else: wrong += 1; bad.append((round(t, 3), i, e[1], r[1]))
        print(f"  {name} (ref {ref_t:.3f}): lines {n}: as the frozen picture {eq}, blank {blank}, other {wrong}; entries moved/new {moved} {bad[:6]}")
