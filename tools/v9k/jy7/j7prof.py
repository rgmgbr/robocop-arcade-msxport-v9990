#!/usr/bin/env python3
"""The PCs of j7prof.tcl by label (jy7): j7prof.py RUN/prof.txt [TOP] [pic|tick] [--all]   (the labels of build/rom, the ROM just built)"""
import bisect
import re
import sys
from collections import Counter
from pathlib import Path

rom = Path(__file__).resolve().parents[3] / "build/rom"
log = Path.home() / "msxports-work/v9k/jy7_runs/fast.log"
banks = {int(b): n for n, b in re.findall(r"(FAR\d+) from bank (\d+)", log.read_text())}


def labels(f, pre):
    out = {}
    for ln in open(f):
        m = re.match(rf"{pre}(\w+):?\s+equ\s+\$?([0-9a-fA-F]+)h?", ln)
        if m:
            out.setdefault(int(m.group(2), 16), m.group(1))
    return out


main = labels(rom / "main_labels.inc", "")
p0 = {}
for k in (31, 35, 39):
    for a, n in labels(rom / f"far{k}x.inc", f"X{k}_").items():
        if a < 0x4000 and re.match(r"(m4|m7|H4|X31)", n) or k == 31 and 0x0100 <= a < 0x4000:
            p0[a] = n
tabs = {"main": sorted((a, n) for a, n in main.items() if 0x4000 <= a < 0x8000), "p0": sorted(p0.items())}
for b, n in banks.items():
    f = rom / f"far{n[3:]}x.inc"
    if f.exists():
        tabs[b] = sorted((a, q) for a, q in labels(f, f"X{n[3:]}_").items() if 0x8000 <= a < 0xC000)


def name(b, pc):
    t = tabs["main"] if 0x4000 <= pc < 0x8000 else tabs["p0"] if pc < 0x4000 else tabs.get(b, [])
    i = bisect.bisect_right([a for a, _ in t], pc) - 1
    w = banks.get(b, f"b{b}") if pc >= 0x8000 else "fix" if pc >= 0x4000 else "p0"
    return f"{w}:{t[i][1]}" if i >= 0 else f"{w}:{pc:04X}"


heap = {"pic": Counter(), "tick": Counter()}
for ln in open(sys.argv[1]):
    h, b, pc, n = ln.split()
    heap[h][name(int(b), int(pc))] += int(n)
top = int(sys.argv[2]) if len(sys.argv) > 2 else 40
for h in ([sys.argv[3]] if len(sys.argv) > 3 else ["pic", "tick"]):
    s = sum(heap[h].values())
    print(f"== {h}: {s} samples")
    for n, v in heap[h].most_common(top):
        print(f"{100 * v / s:5.1f} %  {n}")
