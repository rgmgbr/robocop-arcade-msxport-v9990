#!/usr/bin/env python3
"""FZ2: the drift runs' logs (fz2.tcl over FZ1's fz.tcl): the special lines, the front's and the record's events, the
name entry's keys and effects, rfi_on with pcm_fr set, and IFF and SP over the 1/60 s samples."""
import sys, collections
for path in sys.argv[1:]:
    F, ev, keys, sq, rfi, pf, spec = [], [], [], [], [], [], []
    for ln in open(path):
        p = ln.split()
        if not p: continue
        k = p[0]
        if k == 'F': F.append((float(p[1]), dict(zip(p[2::2], p[3::2]))))
        elif k == 'E': ev.append((float(p[1]), p[2]))
        elif k == 'KEY': keys.append((float(p[1]), p[2]))
        elif k == 'SQ': sq.append((float(p[1]), p[2]))
        elif k == 'RFI': rfi.append((float(p[1]), p[5], p[7]))
        elif k == 'PCMFR': pf.append((round(float(p[1]), 3), p[2]))
        else: spec.append(ln.strip()[:400])
    print(path)
    for s in spec: print('  ' + s)
    print('  events', dict(collections.Counter(n for t, n in ev)))
    te = [t for t, n in ev if n == 'x_bt_entry']
    print('  bt_over at', [round(t, 3) for t, n in ev if n == 'x_bt_over'], 'bt_entry at', [round(t, 3) for t in te])
    if te:
        t0 = te[0]
        print('  after the entry: fr_title at', [round(t, 2) for t, n in ev if n == 'fr_title' and t > t0],
              'fr_film at', [round(t, 2) for t, n in ev if n == 'fr_film' and t > t0],
              'bp_screen at', [round(t, 2) for t, n in ev if n == 'bp_screen' and t > t0])
        print('  keys from the entry', [(round(t - t0, 2), k) for t, k in keys if k != '-'])
        print('  effects queued in the entry', [(round(t, 2), v) for t, v in sq if t0 <= t <= t0 + 40])
    print('  effects queued', len(sq), '; rfi_on with pcm_fr set', len(rfi), (rfi[0][0], rfi[-1][0]) if rfi else '',
          'iff', dict(collections.Counter(r[1] for r in rfi)), 'sp', sorted(set(r[2] for r in rfi))[:8])
    print('  pcm_fr writes', len(pf), pf[:8], pf[-4:])
    sps = [int(d['sp'], 16) for t, d in F]
    print('  samples', len(F), 'iff', dict(collections.Counter(d['iff'] for t, d in F)), 'sp %04X-%04X' % (min(sps), max(sps)),
          'pages', dict(collections.Counter('%02X' % (s >> 8) for s in sps)))
    run = best = 0; bt = None
    for t, d in F:
        run = run + 1 if d['iff'] == '0' else 0
        if run > best: best, bt = run, t
    print('  longest iff-0 run', best, 'samples, ending', bt)
    odd = [(round(t, 3), d['sp'], d['pc']) for t, d in F if not 0xC000 <= int(d['sp'], 16) <= 0xF380]
    print('  sp outside C000h-F380h', len(odd), odd[:6])
