# tools/v9k/m2van/m2van_penv.py (m2van, 2026-12-17): the van's passengers' own entries per window line in their
# first 26 ticks (way out + fall + landing), from a run's k4m_pics.txt and m2c_log.txt (N lines: rec, slot), relative
# to the door's line (711 - camyw): the measure behind msx/v9k/v9gate.asm's g2c_pdoor.
#     m2van_penv.py RUN_COURSE_DIR...
import os, sys, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'm2tg'))
import m2tg_over
SLOTS = {0: 0xE225, 1: 0xE225 + 41}
for i in range(9): SLOTS[8 + i] = 0xC760 + 41 * i
env = collections.defaultdict(int); bytype = collections.defaultdict(lambda: collections.defaultdict(int))
for d in sys.argv[1:]:
    made = []
    camy = {}
    for l in open(os.path.join(d, 'm2c_log.txt')):
        f = l.split()
        if f[0] == 'N' and int(f[2]) >= 70: made.append((int(f[1]), int(f[2]), int(f[3])))
        if f[0] == 'T': camy[int(f[1])] = int(f[11])
    pics = {}
    for ln_ in open(os.path.join(d, 'k4m_pics.txt')):
        if not ln_.startswith('P '): continue
        f = ln_.split('|'); tick = int(f[0].split()[2])
        pics[tick] = f
    for t0, rec, slot in made:
        blk = SLOTS.get(slot)
        if blk is None: print('slot?', slot); continue
        for t in range(t0, t0 + 27):
            if t not in pics: continue
            f = pics[t]
            objt = m2tg_over.words(f[2].strip()); ids = m2tg_over.words(f[3].strip())
            ty = [int(x) for x in f[4].split(',') if x.strip() != '']
            ys = [int(x) for x in f[5].split(',') if x.strip() != '']
            cnt = [0] * 256
            for k, w in enumerate(objt):
                i = ids[k] if k < len(ids) else -1
                if i != blk: continue
                e0 = w & 255; e1 = (objt[k + 1] & 255) if k + 1 < len(objt) else len(ys)
                for y in ys[e0:e1]:
                    for L in range(y + 1, y + 17): cnt[L & 255] += 1
            door = 711 - (camy.get(t, 512) + 36)
            for L in range(212):
                if cnt[L]:
                    env[L - door] = max(env[L - door], cnt[L])
                    bytype[rec][L - door] = max(bytype[rec][L - door], cnt[L])
ks = sorted(env)
print('rel lines', ks[0], ks[-1])
row = []
prev = None
for k in range(ks[0], ks[-1] + 1):
    v = env.get(k, 0)
    if v != prev: row.append((k, v)); prev = v
print('envelope (from rel line: count):', row)
