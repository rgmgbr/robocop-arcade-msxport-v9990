#!/usr/bin/env python3
"""bnprof.tcl's profiles by routine (bn2): bnprof.py PRE.rom's prefix, prNNNNN.txt ...  (PRE.labels, PRE.far9.labels,
PRE.snd.labels beside the ROM). A routine: the nearest label below the PC in its bank."""
import re
import sys
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path


def labels(path, lo, hi):
    out = []
    if Path(path).exists():
        for ln in open(path):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m and lo <= int(m[2], 16) < hi:
                out.append((int(m[2], 16), m[1]))
    return sorted(out)


def main(argv):
    pre = argv[1]
    main_l = labels(pre + ".labels", 0x4000, 0xA000)
    far = labels(pre + ".far9.labels", 0xA000, 0xC000)
    eq = {n: a for a, n in labels(pre + ".far9.labels", 0, 0x10000)}
    rom0 = eq["b9r_rom"]
    ram = sorted((a - rom0 + eq["B9R_AT"], n) for a, n in far if rom0 <= a < rom0 + eq.get("B9R_LEN", 0x35F))
    obj = sorted((a - eq["b9o_rom"] + eq["B9O_AT"], n) for a, n in far if eq["b9o_rom"] <= a < eq["b9o_rom"] + eq["B9O_LEN"])
    snd = labels(pre + ".snd.labels", 0x8000, 0xA000)
    bank9 = {n: a for a, n in labels(pre + ".labels", 0, 0x10000)}.get("FAR9_BANK")
    for f in argv[2:]:
        tot = defaultdict(float)
        for ln in open(f):
            pc, b, t, k = ln.split()
            pc, b, t = int(pc, 16), int(b), float(t) * 1e6
            tab, tag = main_l, ""
            if pc >= 0xA000 and pc < 0xC000:
                tab, tag = (far, "") if b == bank9 else ([], f"bank {b}")
            elif pc >= 0xC000:
                tab, tag = (ram, "ram:") if pc < 0xC380 else (obj, "obj:") if 0xC5A8 <= pc < 0xC800 else ([], "ram")
            elif pc >= 0x8000:
                tab, tag = (snd, "snd:") if b == 63 else ([], f"8000h bank {b}")
            elif pc < 0x4000:
                tab, tag = [], "page 0"
            if tab:
                i = bisect_right(tab, (pc, "~")) - 1
                tot[tag + (tab[i][1] if i >= 0 else "?")] += t
            else:
                tot[tag] += t
        s = sum(tot.values())
        print(f"{Path(f).name}: {s:.0f} us ({s / 63.7:.0f} lines)")
        for n, t in sorted(tot.items(), key=lambda x: -x[1])[:34]:
            print(f"   {n:14s} {t:7.0f} us {t / 63.7:6.1f} lines")


if __name__ == "__main__":
    main(sys.argv)
