#!/usr/bin/env python3
"""n4prof.py (nf4, 2026-12-19): tools/v9k/jy10/sprof.py with round 5's page 0 named as it lies: the renderer's copy (FAR31) and, over it, the
pieces of msx/v9k/v9r5.asm (FAR41 r4_ovl) and of msx/v9k/v9mach5.asm (FAR37 m5_ovl), read from the ROM itself ("dw place, length" and the
bytes, 0 at the end). The same arguments; the samples: tools/v9k/jy10/sprof.tcl.

    n4prof.py FILE.sprof ROM --within NAME [--top N] [--per N]: what runs inside NAME alone (a picture: m4_pic's caller m4_w; "ticks": all but
    the pictures and the interrupts): each routine by itself, as a share of NAME's time, and in ms for each of N (the pictures or the ticks of
    the stretch); then where that code lies."""
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy10"))
import sprof  # noqa: E402
from rul4 import SPEC5  # noqa: E402


class Rom(sprof.Rom):
    def __init__(self, prefix):
        sprof.SPEC = sprof.spec(SPEC5)[0]       # (segment 15: round 5's rules' page)
        super().__init__(prefix)

        def own(n):
            return {k: a for k, a in sprof.read(f"{prefix}.far{n}.labels").items() if k not in self.main and not re.match(r"X\d*_|X[0-9]", k)}
        p0 = {a: k for k, a in own(31).items() if 0x100 <= a < 0x2000}
        for n, lst in ((41, "r4_ovl"), (37, "m5_ovl")):
            lab, bank = own(n), self.main[f"FAR{n}_BANK"]
            o = bank * 8192 + lab[lst] - 0xA000
            while True:
                at, ln = struct.unpack_from("<HH", self.rom, o)
                if not at:
                    break
                o += 4 + ln
                for a in [a for a in p0 if at <= a < at + ln]:
                    del p0[a]
                for k, a in lab.items():
                    if at <= a < at + ln and not re.search(r"^(CMD|V9|M5_|M4_|H4_|R4_|G_)", k):
                        p0[a] = k
        self.tab["p0"] = sorted(p0.items())


def chains(path, r, n=160):
    """(chain of names from the place up, PC, the bank at A000h) of every sample; an interrupt's is ["INT"]"""
    d = Path(path).read_bytes()
    ram, p1, p09, p0r = d[4:0x4004], d[0x4004:0x8004], d[0x8004:0xC004], d[0xC004:0x10004]
    vd, pcm, isr8, fk, top = r.main["V9_DISP"], r.main["PCM_ISR"], r.main["ISR8_AT"], r.main["fk_go"] + 3, r.main.get("STK_TOP", 0xCFCE)

    def byte(x, bank, seg):
        if x >= 0xC000:
            return ram[x - 0xC000]
        if x >= 0xA000:
            o = bank * 8192 + x - 0xA000
            return r.rom[o] if o < len(r.rom) else 0
        return 0 if x >= 0x8000 else p1[x - 0x4000] if x >= 0x4000 else p0r[x] if seg == 15 else p09[x]

    def isint(x):
        return x >= 0xC000 and (vd <= x < vd + 46 or pcm <= x < pcm + 0x80 or isr8 <= x < isr8 + 0x90)
    rec = 7 + n
    for o in range(0x10004, len(d) - rec + 1, rec):
        pc, sp, ba, b8, seg = struct.unpack_from("<HHBBB", d, o)
        st = struct.unpack_from(f"<{n // 2}H", d, o + 7)
        ch, it, bank, i = [r.name(pc, ba, seg)], isint(pc), ba, 0
        while i < len(st) and not it and sp + 2 * i < top:
            w = st[i]
            if isint(w):
                it = True
            elif w == fk:
                if i + 1 < len(st):
                    bank = st[i + 1] >> 8
                i += 1
            elif w >= 0x100 and not 0x8000 <= w < 0xA000 and byte((w - 3) & 0xFFFF, bank, seg) in sprof.CALLS:
                ch.append(r.name(w - 1, bank, seg))
            i += 1
        yield (["INT"] if it else ch), pc, ba


def within(argv):
    r = Rom(argv[2])
    name = argv[argv.index("--within") + 1]
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 60
    per = int(argv[argv.index("--per") + 1]) if "--per" in argv else 0
    slf, where, tot, n = collections.Counter(), collections.Counter(), 0, 0
    for ch, pc, ba in chains(argv[1], r):
        tot += 1
        if (ch[0] == "INT" or "m4_w" in ch) if name == "ticks" else name not in ch:
            continue
        n += 1
        slf[ch[0]] += 1
        where["page 3" if pc >= 0xC000 else f"bank {ba}" if pc >= 0xA000 else "8000h" if pc >= 0x8000 else "page 1" if pc >= 0x4000 else "page 0"] += 1
    print(f"{n} of {tot} samples within {name}: {100 * n / tot:.1f} % of the time" + (f", {n / 10 / per:.1f} ms for each of {per}" if per else ""))
    for k, v in slf.most_common(top):
        print(f"{100 * v / n:6.2f} %" + (f"  {v / 10 / per:6.2f} ms" if per else "") + f"  {k}")
    print("the code's place:", ", ".join(f"{k} {100 * v / n:.1f} %" for k, v in where.most_common(12)))


sprof.Rom = Rom
if __name__ == "__main__":
    within(sys.argv) if "--within" in sys.argv else sprof.main()
