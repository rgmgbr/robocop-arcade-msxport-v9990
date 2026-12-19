#!/usr/bin/env python3
"""bankprof.py ROM BANK[,BANK...] FILE.sprof...: the time outside the interrupts in a cartridge bank at A000h, by label in the order of the
addresses (a label's place, its bytes, its share of all the time in each file), for tools/v9k/jy10/sprof.tcl's samples."""
import bisect
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sprof

r = sprof.Rom(sys.argv[1])
banks = [int(b) for b in sys.argv[2].split(",")]
vd, pcm, isr8 = r.main["V9_DISP"], r.main["PCM_ISR"], r.main["ISR8_AT"]


def isint(x):
    return x >= 0xC000 and (vd <= x < vd + 46 or pcm <= x < pcm + 0x80 or isr8 <= x < isr8 + 0x90)


cs, tots = [], []
for f in sys.argv[3:]:
    d = Path(f).read_bytes()
    c, tot = collections.defaultdict(collections.Counter), 0
    for o in range(0x10004, len(d) - 166, 167):
        pc, sp, ba, b8, seg = struct.unpack_from("<HHBBB", d, o)
        tot += 1
        if 0xA000 <= pc < 0xC000 and ba in banks:
            st = struct.unpack_from("<80H", d, o + 7)
            if not any(isint(w) for i, w in enumerate(st) if sp + 2 * i < 0xCFCE):
                c[ba][pc] += 1
    cs.append(c)
    tots.append(tot)
for b in banks:
    t = r.tab[b]
    at = [a for a, _ in t]
    sh = [collections.Counter() for _ in cs]
    for k, c in enumerate(cs):
        for pc, n in c[b].items():
            i = bisect.bisect_right(at, pc) - 1
            sh[k][t[i][0]] += n
    print(f"bank {b}: " + ", ".join(f"{100 * sum(s.values()) / q:.2f} %" for s, q in zip(sh, tots)))
    seen = sorted(set(a for s in sh for a in s))
    name = {}
    for a, n in t:
        name.setdefault(a, n)
    ua = sorted(set(at))
    for a in seen:
        i = ua.index(a)
        e = ua[i + 1] if i + 1 < len(ua) else 0xC000
        print(f"  {a:04X} {e - a:4} {name[a]:12} " + " ".join(f"{100 * s[a] / q:6.3f}" for s, q in zip(sh, tots)))
