#!/usr/bin/env python3
"""sprof.py FILE.sprof ROM [--top N] [--tree DEPTH [--min PCT] [--root NAME]] [--who NAME]: tools/v9k/jy10/sprof.tcl's samples, each with
its callers: the share of the time spent in each routine with all that it calls (inclusive) and by itself (--self: in that order); --tree: from the main loop
down; --who NAME: who calls it. The interrupts are one line ("INT"). ROM: the ROM's prefix (ROM.rom, its labels)."""
import argparse
import bisect
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from rul4 import spec  # noqa: E402

SPEC = spec()[0]
CALLS = {0xCD, 0xC4, 0xCC, 0xD4, 0xDC, 0xE4, 0xEC, 0xF4, 0xFC}


def read(p):
    out = {}
    for ln in open(p):
        m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
        if m:
            out[m[1]] = int(m[2], 16)
    return out


class Rom:
    def __init__(self, prefix):
        self.rom = Path(prefix + ".rom").read_bytes()
        self.main = read(prefix + ".labels")
        eq = set()
        self.tab = {"p1": [(a, n) for n, a in self.main.items() if 0x4000 <= a < 0x8000 and not re.search(r"_(BANK|LEN|SET)$|^BANK_|^HUD_|^ED_", n)],
                    "ram": [(a, n) for n, a in self.main.items() if a >= 0xC000]}
        self.p0 = {}
        for f in sorted(Path(prefix).parent.glob(Path(prefix).name + ".far*.labels")):
            n = re.search(r"\.far(\d*)\.labels$", f.name)[1]
            bank = self.main.get(f"FAR{n}_BANK")
            lab = read(f)
            own = {k: a for k, a in lab.items() if k not in self.main and not re.match(r"X\d*_|X[0-9]", k)}
            if bank is not None:
                self.tab[bank] = [(a, k) for k, a in own.items() if 0xA000 <= a < 0xC000]
            if n == "31":
                self.tab["p0"] = self.tab.get("p0", []) + [(a, k) for k, a in own.items() if 0x100 <= a < 0x2000]
            if n == "35":
                self.tab["p0"] = self.tab.get("p0", []) + [(a, k) for k, a in own.items() if 0x100 <= a < 0x2000 and re.match(r"m4|r4|h4", k)]
            for b, sh, x, y in SPEC:            # (segment 15: the pieces, at their place less the bank's shift)
                if b == f"FAR{n}" and x in own:
                    end = own.get(y, 0xC000)
                    self.tab["p0r"] = self.tab.get("p0r", []) + [(a - sh, k) for k, a in own.items() if own[x] <= a < end]
        self.tab = {k: sorted(v) for k, v in self.tab.items()}

    def name(self, pc, bank, seg):
        k = "ram" if pc >= 0xC000 else bank if pc >= 0xA000 else "data" if pc >= 0x8000 else "p1" if pc >= 0x4000 else "p0r" if seg == 15 else "p0"
        t = self.tab.get(k)
        i = bisect.bisect_right(t, (pc, "~")) - 1 if t else -1
        return (f"{k}:" if not isinstance(k, str) else "") + (t[i][1] if i >= 0 else f"{pc:04X}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("rom")
    ap.add_argument("--top", type=int, default=60)
    ap.add_argument("--tree", type=int, default=0)
    ap.add_argument("--min", type=float, default=0.5)
    ap.add_argument("--root")
    ap.add_argument("--who")
    ap.add_argument("--self", action="store_true", help="the routines by their own time alone")
    a = ap.parse_args()
    r = Rom(a.rom)
    d = Path(a.file).read_bytes()
    ram, p1, p09, p0r = d[4:0x4004], d[0x4004:0x8004], d[0x8004:0xC004], d[0xC004:0x10004]
    ints = [r.main[k] for k in ("V9_DISP", "PCM_ISR", "ISR8_AT", "ISR_RAM") if k in r.main]
    vd = r.main["V9_DISP"]
    fk = r.main["fk_go"] + 3

    def byte(x, bank, seg):
        if x >= 0xC000:
            return ram[x - 0xC000]
        if x >= 0xA000:
            o = bank * 8192 + x - 0xA000
            return r.rom[o] if o < len(r.rom) else 0
        if x >= 0x8000:
            return 0
        return p1[x - 0x4000] if x >= 0x4000 else p0r[x] if seg == 15 else p09[x]

    def isint(x):
        return x >= 0xC000 and (vd <= x < vd + 46 or r.main["PCM_ISR"] <= x < r.main["PCM_ISR"] + 0x80 or r.main["ISR8_AT"] <= x < r.main["ISR8_AT"] + 0x90)
    n = 160
    rec = 7 + n
    tot = 0
    inc, slf, par = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    tree = collections.Counter()
    cache = {}
    for o in range(0x10004, len(d) - rec + 1, rec):
        pc, sp, ba, b8, seg = struct.unpack_from("<HHBBB", d, o)
        st = struct.unpack_from(f"<{n // 2}H", d, o + 7)
        tot += 1
        key = (pc, ba, seg, st)
        ch = cache.get(key)
        if ch is None:
            ch = [r.name(pc, ba, seg)]
            it = isint(pc)
            bank = ba
            i = 0
            while i < len(st) and not it:
                w = st[i]
                if sp + 2 * i >= r.main.get("STK_TOP", 0xCFCE):
                    break
                if isint(w):
                    it = True
                    break
                if w == fk:
                    if i + 1 < len(st):
                        bank = st[i + 1] >> 8
                    i += 2
                    continue
                ok = w >= 0x100 and not 0x8000 <= w < 0xA000 and byte((w - 3) & 0xFFFF, bank, seg) in CALLS
                if ok:
                    ch.append(r.name(w - 1, bank, seg))
                i += 1
            if it:
                ch = ["INT"]
            cache[key] = ch
        slf[ch[0]] += 1
        for x in set(ch):
            inc[x] += 1
        for x, y in zip(ch, ch[1:]):
            par[x][y] += 1
        if a.tree:
            p = ch[::-1]
            if a.root:
                if a.root not in p:
                    continue
                p = p[p.index(a.root):]
            for k in range(1, min(len(p), a.tree) + 1):
                tree[tuple(p[:k])] += 1
    print(f"{tot} samples")
    if a.who:
        for x, k in inc.most_common():
            if x.split(":")[-1] == a.who:
                print(f"{x}: inclusive {100 * k / tot:.2f} %, itself {100 * slf[x] / tot:.2f} %; called from", ", ".join(f"{y} {100 * v / tot:.2f}" for y, v in par[x].most_common(12)))
        return
    if a.tree:
        kids = collections.defaultdict(list)
        for k, v in tree.items():
            kids[k[:-1]].append((v, k))

        def show(k, dep):
            for v, c in sorted(kids[k], reverse=True):
                if 100 * v / tot >= a.min:
                    print(f"{'  ' * dep}{100 * v / tot:5.1f}  {c[-1]}")
                    show(c, dep + 1)
        show((), 0)
        return
    if a.self:
        print("by itself:")
        for x, k in slf.most_common(a.top):
            print(f"{100 * k / tot:5.2f}%  {x}")
        return
    print("inclusive:")
    for x, k in inc.most_common(a.top):
        print(f"{100 * k / tot:5.1f}% {100 * slf[x] / tot:5.1f}%  {x}")


if __name__ == "__main__":
    main()
