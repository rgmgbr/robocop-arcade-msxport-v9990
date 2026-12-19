#!/usr/bin/env python3
"""intprof.py FILE.sprof ROM: the interrupts' part of tools/v9k/jy10/sprof.tcl's samples, by routine and by 16-byte place, and the
time outside them by page of memory."""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sprof

r = sprof.Rom(sys.argv[2])
d = Path(sys.argv[1]).read_bytes()
vd = r.main["V9_DISP"]
pcm, isr8 = r.main["PCM_ISR"], r.main["ISR8_AT"]


def isint(x):
    return x >= 0xC000 and (vd <= x < vd + 46 or pcm <= x < pcm + 0x80 or isr8 <= x < isr8 + 0x90)


rec, tot = 167, 0
by, out, root = collections.Counter(), collections.Counter(), collections.Counter()
for o in range(0x10004, len(d) - rec + 1, rec):
    pc, sp, ba, b8, seg = struct.unpack_from("<HHBBB", d, o)
    st = struct.unpack_from("<80H", d, o + 7)
    tot += 1
    it = isint(pc)
    for i, w in enumerate(st):
        if it or sp + 2 * i >= r.main.get("STK_TOP", 0xCFCE):
            break
        it = isint(w)
    page = "page 3" if pc >= 0xC000 else f"bank {ba}" if pc >= 0xA000 else f"bank {b8} at 8000h" if pc >= 0x8000 else "page 1" if pc >= 0x4000 else "page 0"
    if it:
        by[(page, r.name(pc, ba, seg))] += 1
    else:
        out[page] += 1
print(f"{tot} samples; interrupts {100 * sum(by.values()) / tot:.1f} %")
for (p, n), k in by.most_common(45):
    print(f"{100 * k / tot:5.2f}  {p:18} {n}")
print("outside the interrupts:")
for p, k in out.most_common(24):
    print(f"{100 * k / tot:5.2f}  {p}")
