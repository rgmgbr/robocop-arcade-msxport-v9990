import sys
# M1G: the death's timeline from tmG.tcl's log: per kill, the $3E (death start), lives' change (sd_life), the $30s,
# the pictures (P), wait_tick's idle (W..w) and busy (w..W) times, the camera, the closing's steps.
def load(p):
    out = []
    for ln in open(p):
        f = ln.split()
        if len(f) < 4: continue
        out.append((float(f[0]), int(f[1][1:]) if f[1] != 'v' else int(f[2]), f[3:] if f[1] != 'v' else f[4:], ln.rstrip()))
    return out
for p in sys.argv[1:]:
    ev = load(p)
    print('==', p)
    kills = [i for i, e in enumerate(ev) if e[3].endswith(' kill')]
    for k in kills:
        t0 = ev[k][0]
        seg = [e for e in ev if t0 - 0.6 <= e[0] < t0 + 2.6]
        s3e = next((e[0] for e in seg if 'sfx3E' in e[3] and e[0] >= t0), None)
        s30 = [e[0] for e in seg if 'sfx30' in e[3] and e[0] >= t0]
        lv0 = None; tl = None; cams = set(); st6 = None
        for e in seg:
            if ' F ' in e[3]:
                f = e[3].split(); i = f.index('F')
                cam, st, lv = f[i+2], f[i+4], f[i+6]
                if e[0] >= t0 and st == '6' and st6 is None: st6 = e[0]
                if lv0 is None: lv0 = lv
                if lv != lv0 and tl is None: tl = e[0]
                if s3e and s3e <= e[0] <= (tl or 1e9): cams.add(cam)
        pics = [e[0] for e in seg if e[3].split()[-1] == 'P' and s3e and s3e - 0.2 <= e[0] <= (tl or t0 + 1)]
        W = [e[0] for e in seg if e[3].split()[-1] == 'W']; w = [e[0] for e in seg if e[3].split()[-1] == 'w']
        idle = busy = 0.0
        for a in W:
            if s3e and s3e <= a <= (tl or 0):
                b = next((x for x in w if x > a), None)
                if b and b <= tl: idle += b - a
        print(f"kill {t0:.3f} st6 {st6} sfx3E {s3e} lives-change-frame {tl} sfx30 {s30[:2]}")
        if s3e and tl:
            print(f"  death {s3e:.4f}->{tl:.4f} = {tl-s3e:.4f} s = {(tl-s3e)*60:.1f} fr; cams {sorted(cams)}; pictures {len([x for x in pics if x>=s3e])}, idle in wait_tick {idle*1000:.1f} ms ({idle/(tl-s3e)*100:.0f} %)")
            print('  P times rel to sfx3E (ms):', ' '.join(f"{(x-s3e)*1000:.0f}" for x in pics))
        steps = [(e[0], e[3].split()[-1]) for e in seg if e[3].split()[-1] in ('v9b_lclose','vcl2','vo_comp','vo_bnam','vo_umap','vo_mprep','vo_mfull','vo_msat','vcl4','vcl7','v9b_lopen','vo_sh0')]
        if steps: print('  steps:', ' '.join(f"{n}@{(t-(tl or t0))*1000:.0f}" for t, n in steps))
