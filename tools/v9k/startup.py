#!/usr/bin/env python3
"""startup.py LOG: tools/v9k/startup.tcl's runs judged (D1, 2026-12-01; M2MFR's mfcheck.py adapted).

A run is OK when the game started (its init breakpoint hit) and:
  - idle (no key, 90 s): at its end IM 2, SP in CF00h-CFFFh and the V9990's picture moving (V9_VBL, the V9990's
    frames, changed since the sample before);
  - play (the shooting walk, 75 s): every sample (one every 5 s; the DONE line, 10 ms after the last, is not judged) from init + 20 s in map 1 (st_map 1, flow 0) with IM 2, SP in
    CFxxh and V9_VBL moving.
A run whose game froze (the control: release 1.0.0's start-up on the disk-first set-up) prints FROZEN with what
stopped. The BIOS hooks entered after init are listed (HOOKS: address:count@first time)."""
import re, sys
S = re.compile(r'S ([\d.]+) pc (\w+) sp (\w+) im (\d) iff (\d) own (-?\d+) v9vbl +(-?\d+) vbl +(-?\d+) v9r8 (\w+) r1 (\w+) '
               r'map (-?\d+) round (-?\d+) flow (-?\d+)')
runs, order = {}, []
for line in open(sys.argv[1]):
    w = line.split()
    if len(w) < 2 or not re.match(r'[a-z0-9_]+$', w[0]): continue
    tag, kind = w[0], w[1]
    if kind == 'START':
        runs[tag] = dict(mode=re.search(r' ps .*? (idle|play) seed', line).group(1), mach=w[2], init=None, s=[], hooks='',
                         done='')
        order.append(tag)
    elif tag not in runs: continue
    elif kind == 'INIT': runs[tag]['init'] = float(w[2])
    elif kind == 'S': runs[tag]['s'].append(S.search(line).groups())
    elif kind == 'DONE':
        runs[tag]['done'] = line            # (its state 10 ms after the last sample's: the samples alone are judged)
    elif kind == 'HOOKS': runs[tag]['hooks'] = ' '.join(w[2:])
    elif kind in ('NOINIT', 'ERROR'): runs[tag]['done'] = line
bad_runs = 0
for tag in order:
    r = runs[tag]
    if r['init'] is None:
        print('%-7s %-18s NO INIT %s' % (tag, r['mach'], r['done'].strip()[:160])); bad_runs += 1; continue
    bad, prev, last = [], None, None
    for t, pc, sp, im, iff, own, v9, vbl, r8, r1, mp, rd, fl in r['s']:
        rel = float(t) - r['init']
        moving = prev is None or v9 != prev
        if r['mode'] == 'play' and rel >= 20:
            if im != '2' or int(sp, 16) >> 8 != 0xCF: bad.append('%.0f:im%s/sp%s' % (rel, im, sp))
            if not moving: bad.append('%.0f:V9990 still' % rel)
            if (mp, fl) != ('1', '0'): bad.append('%.0f:map%s/flow%s' % (rel, mp, fl))
        prev, last = v9, (rel, pc, sp, im, v9, r8, mp, fl, moving)
    rel, pc, sp, im, v9, r8, mp, fl, moving = last
    if r['mode'] == 'idle' and (im != '2' or int(sp, 16) >> 8 != 0xCF or not moving):
        bad.append('end %.0f s: im %s sp %s pc %s V9990 %s' % (rel, im, sp, pc, 'moving' if moving else 'still'))
    verdict = 'OK' if not bad else ('FROZEN' if not moving else 'BAD') + ' ' + ' '.join(bad[:4])
    bad_runs += bool(bad)
    print('%-7s %-18s %s init %7.3f end: im %s sp %s v9vbl %s r8 %s map %s flow %s | %s | hooks %s' % (
        tag, r['mach'], r['mode'], r['init'], im, sp, v9, r8, mp, fl, verdict, r['hooks'] or '-'))
sys.exit(1 if bad_runs else 0)
