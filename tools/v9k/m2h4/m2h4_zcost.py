#!/usr/bin/env python3
"""tools/v9k/m2h4/m2h4_zcost.py (m2h4, 2026-12-13): map 1's zero cost of m2h4's FAR6 change, byte by byte.
Usage: m2h4_zcost.py REF_PRE NEW_PRE   (PRE.rom, PRE.far6.labels; build/rom/rom.inc beside NEW_PRE)
Every bank but FAR6 must be equal; in FAR6 every differing byte must lie at or past m2h3's tail (m3_sbx, map 2's code,
reached only from FAR6's solids and types ticks on maps 2-7). Prints the runs of differing bytes with the nearest label."""
import re
import sys
from pathlib import Path

BANK = 8192


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+\$([0-9A-Fa-f]+)", ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


def main(ref, new):
    ra, rb = Path(ref + ".rom").read_bytes(), Path(new + ".rom").read_bytes()
    inc = {}
    for ln in (Path(new).parent / "rom.inc").read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):?\s+equ\s+(\d+)\s*$", ln)
        if m:
            inc[m.group(1)] = int(m.group(2))
    b6 = inc["FAR6_BANK"]
    other = [b for b in range(len(ra) // BANK) if b != b6 and ra[b * BANK:(b + 1) * BANK] != rb[b * BANK:(b + 1) * BANK]]
    la, lb = labels(ref + ".far6.labels"), labels(new + ".far6.labels")
    tail_a, tail_b = la["m3_sbx"], lb["m3_sbx"]
    a6, b6b = ra[b6 * BANK:(b6 + 1) * BANK], rb[b6 * BANK:(b6 + 1) * BANK]
    runs, s = [], None
    for i in range(BANK):
        d = a6[i] != b6b[i]
        if d and s is None:
            s = i
        if not d and s is not None:
            runs.append((s, i))
            s = None
    if s is not None:
        runs.append((s, BANK))
    out_tail = 0
    for s, e in runs:
        a = 0xA000 + s
        near = max(((v, n) for n, v in lb.items() if 0xA000 <= v <= a), default=(0, "?"))
        cls = "tail" if a >= tail_a and a >= tail_b else "BODY"
        if cls == "BODY":
            out_tail += e - s
        print(f"  {a:04X}-{0xA000 + e - 1:04X} {e - s:5d} B  {near[1]}+{a - near[0]:X}h  {cls}")
    print(f"m2h4_zcost: banks other than FAR6 that differ: {other or 'none'}; FAR6 bytes differing before m2h3's tail "
          f"(m3_sbx {tail_a:04X}h): {out_tail}")


main(sys.argv[1], sys.argv[2])
