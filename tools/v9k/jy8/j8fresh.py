#!/usr/bin/env python3
"""j8fresh.py (jy8, 2026-12-18): two first ticks of one round (tools/v9k/jy8/fresh.tcl): what differs.

    j8fresh.py A.bin.z B.bin.z [--fresh F2.bin.z F3.bin.z ...] [--rom PREFIX]

A, F2, F3: the same round on machines just powered, each with other random bytes in its memory; what differs between them is nobody's (or the
random word's) and is left out. B: the round after something else. Prints each run of differing bytes (gaps under 16 joined) by the memory it lies in: the mapper's segments (with the CPU's address of the page
it stands in, and the label before it), the V9990's memory, its registers, its palette, page 1's RAM copy. The V9990's counts and what a
game carries (the score, the random word, the clocks) differ by nature: the reader judges."""
import re
import sys
import zlib
from pathlib import Path

import numpy as np

PAGE = {3: 0xC000, 2: 0x4000, 1: 0x8000, 0: 0xC000}


def load(p):
    d = zlib.decompress(Path(p).read_bytes())
    n = len(d) - 0x80000 - 64 - 256 - 0x4000 - 32 - 64
    cut = np.cumsum([0, n, 0x80000, 64, 256, 0x4000, 32, 64])
    return [np.frombuffer(d[a:b], np.uint8) for a, b in zip(cut, cut[1:])]


def still(m, turn):
    """Where the power-on's fill stands as tools/openmsx_game.tcl laid it (rg_ram_random: 64 KB over and over; rg_v9_random: each block
    turned by 4099 bytes more): nobody has written there. The fill is read back: each byte the value most blocks hold."""
    b = np.stack([np.roll(q, k * turn) for k, q in enumerate(m[:len(m) // 65536 * 65536].reshape(-1, 65536))])
    s = np.sort(b, axis=0)
    n = np.stack([(s == q).sum(0) for q in s])
    f = s[n.argmax(0), np.arange(65536)]
    return np.concatenate([np.roll(q == f, -k * turn) for k, q in enumerate(b)])


def runs(a, b, gap=16):
    k = np.nonzero(a != b)[0]
    if not len(k):
        return []
    cut = np.nonzero(np.diff(k) > gap)[0]
    s, e = np.r_[k[0], k[cut + 1]], np.r_[k[cut], k[-1]]
    return [(int(x), int(y), int((a[x:y + 1] != b[x:y + 1]).sum())) for x, y in zip(s, e)]


def main(argv):
    a, b = load(argv[1]), load(argv[2])
    rom = argv[argv.index("--rom") + 1] if "--rom" in argv else None
    fresh = []
    if "--fresh" in argv:
        for f in argv[argv.index("--fresh") + 1:]:
            if f.startswith("--"):
                break
            fresh.append(load(f))
    own = [np.zeros(len(x), bool) for x in a]
    for f in fresh:
        own = [o | (x != y) for o, x, y in zip(own, a, f)]
    if fresh:                                               # and what none of them has written yet
        for i, turn in ((0, 0), (1, 4099)):
            own[i] |= np.logical_and.reduce([still(f[i], turn) for f in [a] + fresh])
    b = [np.where(o, x, y) for o, x, y in zip(own, a, b)]
    if fresh:
        print("left out, as the fresh machines differ there:", ", ".join(str(int(o.sum())) for o in own))
    lab = []
    if rom:
        for ln in open(rom + ".labels"):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m and int(m[2], 16) >= 0xC000:
                lab.append((int(m[2], 16), m[1]))
        lab.sort()
    name = lambda x: next((f"{n}+{x - v}" for v, n in reversed(lab) if v <= x), "")                       # noqa: E731
    tot = 0
    for what, x, y in zip(("mapper", "V9990 memory", "V9990 registers", "V9990 palette", "page 1 (RAM copy)", "V9958 palette", "V9958 registers"), a, b):
        r = runs(x, y)
        tot += sum(q[2] for q in r)
        print(f"{what}: {sum(q[2] for q in r)} bytes differ in {len(r)} places")
        for s, e, n in r[:int(argv[argv.index("--places") + 1]) if "--places" in argv else 60]:
            if what == "mapper":
                g, o = s >> 14, s & 0x3FFF
                print(f"   segment {g} +{o:04X}-{(e & 0x3FFF):04X} {n}" + (f"  C000h+: {0xC000 + o:04X} {name(0xC000 + o)}" if g in (0, 3) and lab else ""))
            else:
                print(f"   {s:05X}-{e:05X} {n}: {x[s:s + 8].tobytes().hex()} {y[s:s + 8].tobytes().hex()}")
    return 0 if not tot else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
