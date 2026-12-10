#!/usr/bin/env python3
"""tools/v9k/pw1/pw1sum.py (PW1, 2026-12-10): tools/v9k/pw1/pw1.tcl's log summed up, one block a run.

    pw1sum.py DIR/pw.log

Per run: each opl_init (its time, outcome C: 2 an OPL4, 1 oi_o3, 0 oi_c0; attempts; first failure's kind; the detection's
time), each load (its time, the read back), the state at each opl_init's end (opl_on, op_fix, pw: pw_boot.pw_bk.pw_sec.
pw_wt.pw_rd), the watch (runs, the proof's result, a run's cost), the redo and its cost, the tune requests (MQ), the
voices' path (ok_cmd's phrases $3E-$4F: on the wavetable with opl_on 6 or more, else v1.0.0's on the SCC), the seconds
with a tune asked for and no FM write (from the first request), the tick's hook, the state at the end and the HUD's row 2
(columns 1-5: the test number, then the code)."""
import sys

runs, cur = [], None
for ln in open(sys.argv[1]):
    p = ln.split()
    if not p:
        continue
    if p[0] == 'RUN':
        cur = {'tag': p[1], 'mach': p[2], 'ev': [], 'ok': [], 'wpf': [], 'mq': []}
        runs.append(cur)
        continue
    k = p[0]
    if k == 'OK':
        cur['ok'].append((float(p[1]), int(p[2], 16), int(p[4], 16)))
    elif k == 'WPF':
        cur['wpf'].append((float(p[1]), p[3], float(p[5])))
    elif k == 'MQ':
        cur['mq'].append((float(p[1]), int(p[2], 16)))
        cur['ev'].append(ln.strip())
    elif k == 'FMS':
        cur['fms'] = [int(x) for x in p[1:]]
    elif k in ('OUT', 'LOAD', 'RB', 'OPLQ', 'REDOEND', 'ALIVE', 'HOOK', 'END', 'HUD'):
        cur['ev'].append(ln.strip())
for r in runs:
    print('== %s (%s)' % (r['tag'], r['mach']))
    for e in r['ev']:
        print('  ' + e[:150])
    w = r['wpf']
    if w:
        fails = [x for x in w if x[1] != 'C0']
        print('  WATCH runs %d (proof failed %d, passed %d at %s), a run %.3f-%.3f ms, mean %.3f' % (
            len(w), len(fails), len(w) - len(fails), ','.join('%.2f' % x[0] for x in w if x[1] == 'C0') or '-',
            min(x[2] for x in w), max(x[2] for x in w), sum(x[2] for x in w) / len(w)))
    ph = [x for x in r['ok'] if 0x3E <= x[1] <= 0x4F]
    if ph:
        segs, last = [], None
        for t, c, on in ph:
            path = 'wave' if on >= 6 and not (c == 0x4B and on < 0x0A) else 'scc'
            if last and last[0] == path:
                last[2] = t; last[3] += 1
            else:
                last = [path, t, t, 1]; segs.append(last)
        print('  VOICES ' + '; '.join('%s %d (%.1f-%.1f s)' % (s[0], s[3], s[1], s[2]) for s in segs))
    if r['mq'] and 'fms' in r:
        quiet, asked = [], False
        mq = sorted(r['mq'])
        for s in range(int(mq[0][0]) + 1, len(r['fms'])):
            reqs = [v for t, v in mq if t < s]
            asked = bool(reqs) and reqs[-1] < 0xF0
            if asked and r['fms'][s] == 0:
                quiet.append(s)
        print('  MUSIC first request %.2f s; seconds with a tune asked for and no FM write: %s' % (
            mq[0][0], ','.join(map(str, quiet)) or 'none'))
