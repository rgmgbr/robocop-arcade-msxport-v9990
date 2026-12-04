# M1G (d): the sprites shown with a slot the cache does not key (SLOTKEY FFFFh) against the same slot's 16 lines in the
# window's first dump (0.5 s before the kill), by phase; and v9check's faults on the dumps after each opening.
import glob, os, re, sys, collections
R = sys.argv[1]
W = [(46.0, 46.957, 47.994, 48.228, 49.229), (56.0, 56.905, 57.940, 58.179, 59.175)]
dumps = sorted((float(re.search(r'd(\d+\.\d+)\.v9vram$', p).group(1)), p[:-6]) for p in glob.glob(R + '/d*.v9vram'))
def slot_bytes(v, s): return b''.join(v[0x30000 + (s % 16) * 8 + (s // 16) * 2048 + 128 * r:][:8] for r in range(16))
for (k, s1, e1, s2, o2) in W:
    win = [d for d in dumps if k - 0.5 <= d[0] <= o2 + 3.0]
    ref = open(win[0][1] + 'v9vram', 'rb').read()
    tally = collections.defaultdict(lambda: [0, 0]); slots_d = collections.defaultdict(set); keyed = collections.Counter()
    for t, b in win:
        if t < k: continue
        ph = 'death' if t < s1 else 'closing' if t <= e1 + 0.02 else 'black' if t < s2 else 'opening' if t <= o2 + 0.02 else 'after'
        v = open(b + 'v9vram', 'rb').read(); sk = open(b + 'v9slot').read().split() if os.path.exists(b + 'v9slot') else None
        if sk is None: continue
        sk = bytes(int(x) for x in sk) if len(sk) == 512 else bytes.fromhex(''.join(sk))
        for i in range(125):
            y, pat, x, at = v[0x3FE00 + 4 * i: 0x3FE04 + 4 * i]
            if at & 0x10: continue
            key = sk[2 * pat] | sk[2 * pat + 1] << 8
            if key != 0xFFFF: keyed[ph] += 1; continue
            same = slot_bytes(v, pat) == slot_bytes(ref, pat)
            tally[ph][0 if same else 1] += 1
            if not same: slots_d[ph].add(pat)
    print(f"kill {k}: ref {win[0][0]:.3f}; keyless shown (same, differ) by phase:", {p: tuple(tally[p]) for p in ('death', 'closing', 'black', 'opening', 'after')}, 'keyed', dict(keyed))
    for p in slots_d: print(f"   {p}: slots differing {sorted(slots_d[p])[:40]}")
vc = {}
for ln in open(R + '_v9check.txt'):
    m = re.match(r'd(\d+\.\d+): .*tiles_bad (\d+) .*canvas (\d+) swap_px (\d+) store_bad (\d+)', ln)
    if m: vc[float(m.group(1))] = tuple(int(g) for g in m.groups()[1:])
for (k, s1, e1, s2, o2) in W:
    sel = {t: f for t, f in vc.items() if o2 + 0.02 < t <= o2 + 3.9}
    bad = {n: sum(1 for f in sel.values() if f[j]) for j, n in enumerate(('tiles_bad', 'canvas', 'swap_px', 'store_bad'))}
    print(f"v9check after opening {o2}: {len(sel)} dumps ({min(sel):.3f}-{max(sel):.3f}), dumps with each fault: {bad}")
