#!/usr/bin/env python3
"""M1I: test ROM 31's build (A) against the branch's (B), part by part (each .bin a ROM bank or the fixed code):
identical; or every difference a relocation (a word that moved with the label it points into), a FAR30 -> FAR24
bank constant, or a block only one side has (named by its labels).  romdiff.py ADIR/base BDIR/base"""
import sys, re, os, glob, difflib, bisect
A, B = sys.argv[1], sys.argv[2]
def labels(p):
    d = {}
    if os.path.exists(p):
        for ln in open(p):
            m = re.match(r'(\S+):\s+equ \$([0-9A-Fa-f]+)', ln)
            if m: d[m.group(1)] = int(m.group(2), 16)
    return d
def parts(base):
    return {os.path.basename(f)[len(os.path.basename(base)):]: f for f in glob.glob(base + '.*.bin')}
pa, pb = parts(A), parts(B)
la_all, lb_all = labels(A + '.labels'), labels(B + '.labels')
for k in sorted(set(pa) | set(pb)):
    if k not in pa or k not in pb: print('%-12s only in %s' % (k, 'A' if k in pa else 'B')); continue
    a, b = open(pa[k], 'rb').read(), open(pb[k], 'rb').read()
    if a == b: print('%-12s identical (%d bytes)' % (k, len(a))); continue
    lk = k[:-4] + '.labels'
    la, lb = labels(A + lk) or la_all, labels(B + lk) or lb_all
    common = {n: (la[n], lb[n]) for n in la if n in lb}
    shifts = sorted((va, vb - va) for va, vb in common.values())
    keys = [s[0] for s in shifts]
    def shift_at(x):
        i = bisect.bisect_right(keys, x) - 1
        return shifts[i][1] if i >= 0 else None
    base = None
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    reloc = bank = other = 0; blocks = []
    fa, f24 = la.get('FAR30_BANK'), lb.get('FAR24_BANK')
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        if tag == 'replace' and i2 - i1 == j2 - j1:
            i = i1
            while i < i2:
                j = j1 + (i - i1)
                if a[i] == b[j]: i += 1; continue
                # a word starting at i-1 or i
                ok = False
                for s in (i - 1, i):
                    if s < 0 or s + 1 >= len(a): continue
                    t = j1 + (s - i1)
                    wa, wb = a[s] | a[s+1] << 8, b[t] | b[t+1] << 8
                    sh = shift_at(wa)
                    if sh is not None and wb - wa == sh and wa != wb: ok = True; reloc += 1; i = s + 2; break
                if not ok:
                    if fa is not None and a[i] == fa and b[j] == f24: bank += 1
                    else: other += 1; blocks.append(('byte', i1, j1, a[i], b[j]))
                    i += 1
        else:
            blocks.append((tag, i1, i2, j1, j2))
    print('%-12s %d / %d bytes: relocated words %d, FAR30->FAR24 bank bytes %d, other bytes %d, blocks %d' % (k, len(a), len(b), reloc, bank, other, len([x for x in blocks if x[0] != 'byte'])))
    # name the blocks by B's labels (the nearest label at or before the block, assuming the part's base from a label)
    inv = sorted((v, n) for n, v in lb.items())
    for x in blocks[:12]:
        print('     ', x[:5])
