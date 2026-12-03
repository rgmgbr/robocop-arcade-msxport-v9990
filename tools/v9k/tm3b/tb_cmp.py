#!/usr/bin/env python3
"""TM3B (2026-12-03): runs of SP/tm3b_work/go.tcl compared.  tb_cmp.py OLD NEW [FORCED]
OLD/NEW: tick-locked walks (tb.txt: R play starts, T per tick the logic's bytes E020h-E03Fh, U each upload's
picture), their V9990 frames (p<play>t<tick>.v9*) and every V9990/OPL4 access (io.txt, tools/v9k/tm3a/tm3a_io.tcl)."""
import collections, glob, os, sys

OPL = (196, 197, 198, 199, 126, 127)


def tb(path):
    R, T, U = [], {}, {}
    for ln in open(os.path.join(path, 'tb.txt')):
        p = ln.split()
        if p[0] == 'R':
            R.append(float(p[1]))
        elif p[0] == 'T':
            T[(int(p[2]), int(p[3]))] = p[4]
        elif p[0] == 'U':
            U.setdefault((int(p[2]), int(p[3])), float(p[1]))
    return R, T, U


def bands(x):
    try:
        return [l for l in open(x + '.v9bands') if not l.startswith('timing')]
    except OSError:
        return None


def io(path, t_play):
    s = collections.defaultdict(collections.Counter)
    seq = collections.defaultdict(list)
    last, viol, ok, wave = None, [], 0, 0
    for ln in open(os.path.join(path, 'io.txt')):
        p = ln.split()
        if len(p) < 11 or p[0] != 'A':
            continue
        t, n, d, port, pc, x, vh, v0, v1 = float(p[1]), int(p[3]), p[4], int(p[5]), int(p[6]), p[7], int(p[8]), p[9], p[10]
        if port == 103 and d == 'w':
            s['p7']['%.2f:%s>%s' % (t, v0, v1)] += n
        if port == 99 and d == 'w' and x in ('R8', 'R15'):
            s[x + ('play' if t >= t_play else 'pre')][pc] += n
        if port == 97 and d == 'w':
            s['pal'][('P' if vh == 0 else 'H' if vh == 1 else 'V') + ('play' if t >= t_play else 'pre')] += n
            s['palpc'][pc] += n
        if port == 96 and d == 'r':
            s['vramrd'][pc] += n
        if port in OPL:
            if d == 'r' and port == 196 and t >= t_play:
                s['c4'][pc] += n
            if d == 'w' and port in (197, 199, 127):
                vals = [v0] if n == 1 else [v0, v1] if n == 2 else [v0] + ['?'] * (n - 2) + [v1]
                seq[(port, x)].extend(vals)
            if port in (126, 127) and t >= t_play:
                wave += 1
                if last and last[0] == 'r' and last[1] == 196 and (int(last[2]) & 3) == 0:
                    ok += 1
                elif len(viol) < 1000:
                    viol.append('%.4f %s %d %s' % (t, d, port, x))
            last = (d, port, v1)
    return s, seq, wave, ok, viol


def main():
    old, new = sys.argv[1], sys.argv[2]
    Ro, To, Uo = tb(old)
    Rn, Tn, Un = tb(new)
    print('plays (v9_round) old %s new %s' % (['%.2f' % r for r in Ro], ['%.2f' % r for r in Rn]))
    for P in sorted(set(k[0] for k in To) | set(k[0] for k in Tn)):
        a = sorted(k[1] for k in To if k[0] == P)
        b = sorted(k[1] for k in Tn if k[0] == P)
        same = sum(1 for k in To if k[0] == P and Tn.get(k) == To[k])
        first = next((k for k in sorted(To) if k[0] == P and k in Tn and Tn[k] != To[k]), None)
        print('play %d: ticks old %d new %d; logic bytes identical at %d; first difference %s' % (P, len(a), len(b), same, first))
    po = set(Uo)
    pn = set(Un)
    print('pictures uploaded: old %d new %d, at the same (play, tick) %d' % (len(po), len(pn), len(po & pn)))
    do = {os.path.basename(f)[:-7]: f[:-7] for f in glob.glob(os.path.join(old, 'p*t*.v9vram'))}
    dn = {os.path.basename(f)[:-7]: f[:-7] for f in glob.glob(os.path.join(new, 'p*t*.v9vram'))}
    same, diff = 0, []
    for k in sorted(set(do) & set(dn)):
        a, b = do[k], dn[k]
        dd = [e for e in ('.v9vram', '.v9pal') if open(a + e, 'rb').read() != open(b + e, 'rb').read()]
        ra, rb = open(a + '.v9regs').read().split(), open(b + '.v9regs').read().split()
        dr = [i for i in range(min(len(ra), len(rb))) if ra[i] != rb[i]]
        if dr:
            dd.append('regs%s' % dr)
        if bands(a) != bands(b):
            dd.append('bands')
        if dd:
            diff.append((k, dd))
        else:
            same += 1
    print('frames dumped: old %d new %d; both %d: identical %d, differ %d %s' % (len(do), len(dn), len(set(do) & set(dn)), same, len(diff), diff[:8]))
    tp = min(Ro[0], Rn[0]) if Ro and Rn else 0
    so, qo, wo, oko, vo = io(old, Ro[0] if Ro else 0)
    sn, qn, wn, okn, vn = io(new, Rn[0] if Rn else 0)
    for key in ('p7', 'R8pre', 'R8play', 'R15pre', 'R15play', 'pal', 'vramrd', 'c4'):
        print('%-8s old %s' % (key, dict(so[key])))
        print('%-8s new %s' % (key, dict(sn[key])))
    print('palette writes by PC new (play set-up load):', dict(sn['palpc']))
    regs = sorted(set(qo) | set(qn))
    bad = [r for r in regs if qo.get(r) != qn.get(r)]
    print('OPL4 data registers written: old %d new %d; sequences identical %d, differ %d %s' % (
        len(qo), len(qn), len(regs) - len(bad), len(bad), bad[:10]))
    for r in bad[:4]:
        a, b = qo.get(r, []), qn.get(r, [])
        i = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), min(len(a), len(b)))
        print('  %s: old %d values new %d, first difference at %d: %s / %s' % (r, len(a), len(b), i, a[i:i + 4], b[i:i + 4]))
    print('OPL4 data writes: old FM0 %d FM1 %d wave %d; new %d %d %d' % tuple(
        sum(len(v) for k, v in q.items() if k[0] == port) for q in (qo, qn) for port in (197, 199, 127)))
    print('wave accesses after the play start: old %d (after a clear status read %d), new %d (%d); new without: %s' % (
        wo, oko, wn, okn, vn[:5]))
    if len(sys.argv) > 3:
        Rf, Tf, Uf = tb(sys.argv[3])
        sf, qf, wf, okf, vf = io(sys.argv[3], Rf[0] if Rf else 0)
        wv = {k: v for k, v in qf.items() if k[0] == 127}
        wvn = {k: v[:len(qf.get(k, []))] for k, v in qn.items() if k[0] == 127}
        print('FORCED: wave accesses %d (after a clear status read %d); C4h reads by PC %s; wave registers %d, each '
              'a prefix of the normal run\'s sequence: %d of %d; key-ons (w104-w127 values >= 128) %d' % (
                  wf, okf, dict(sf['c4']), len(wv), sum(1 for k in wv if qn.get(k, [])[:len(wv[k])] == wv[k]), len(wv),
                  sum(1 for k, v in wv.items() if 104 <= int(k[1][1:]) <= 127 for x in v if x != '?' and int(x) >= 128)))
        print('FORCED plays %s, ticks %d' % (['%.2f' % r for r in Rf], len(Tf)))


main()
