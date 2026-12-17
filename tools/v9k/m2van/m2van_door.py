# tools/v9k/m2van/m2van_door.py (m2van, 2026-12-17): the door's window lines (the van's passengers' way out) by owner
# in a run's k4m_pics.txt: per picture of ticks T0-T1, its fullest line of L0-L1, its count and its SAT entries by
# their RAM block (sl street slots, fo field, xs crowd slots, xb the bike's, rc RoboCop and his shots, bu bullets,
# so solids, ri the van's riders, vn the van group, pr the props, HUD).
#     m2van_door.py RUN_COURSE_DIR T0 T1 L0 L1
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'm2tg'))
import m2tg_over
BL = [("sl", 0xE225, 0xE225 + 2*41), ("fo", 0xE900, 0xE900 + 5*41), ("xs", 0xC760, 0xC760 + 9*41),
      ("xb", 0x0004, 0x0004 + 6*41), ("rc", 0xE0C8, 0xE0C8 + 25), ("bu", 0xE480, 0xE480 + 20*16),
      ("so", 0xC960, 0xCB40), ("ri", 0xD244, 0xD244 + 82), ("vn", 0xD100, 0xD244)]
def blk(i):
    for n, a, b in BL:
        if a <= i < b: return n
    return "pr" if i >> 8 == 0xFF else "?"
d = sys.argv[1]; t0, t1 = int(sys.argv[2]), int(sys.argv[3]); L0, L1 = int(sys.argv[4]), int(sys.argv[5])
for ln_ in open(os.path.join(d, "k4m_pics.txt")):
    if not ln_.startswith("P "): continue
    f = ln_.split("|"); head = f[0].split(); tick = int(head[2])
    if tick < t0 or tick > t1: continue
    lc = bytes.fromhex(f[1].strip()); objt = m2tg_over.words(f[2].strip()); ids = m2tg_over.words(f[3].strip())
    ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
    best = None
    for ln in range(L0, L1 + 1):
        on = [e for e, y in enumerate(ys) if 1 <= ((ln - y) & 255) <= 16]
        comp = {}
        for e in on:
            k = max([i for i, w in enumerate(objt) if (w & 255) <= e], default=None)
            n = "HUD" if k is None else blk(ids[k] if k < len(ids) else -1)
            comp[n] = comp.get(n, 0) + 1
        if best is None or lc[ln] > best[1]: best = (ln, lc[ln], comp)
    print(tick, best[0], best[1], " ".join(f"{k}{v}" for k, v in sorted(best[2].items())))
