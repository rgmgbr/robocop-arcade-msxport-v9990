#!/usr/bin/env python3
"""tools/v9k/m2h/m2h_conc.py (m2h, 2026-12-13): the live characters at once in a MAME run (raw.txt's O lists).

Usage: m2h_conc.py MAME_RUN_DIR...   Prints, per run, the most live characters at once (types 01 02 03 04 05 09 1D 2B),
the tick of that most, the count by type then, and how many ticks have more than N for N = 10..24."""
import collections
import sys

CHARS = {0x01, 0x02, 0x03, 0x04, 0x05, 0x09, 0x1D, 0x2B}


def run(d):
    best, bt, btypes = -1, 0, None
    hist = collections.Counter()
    for line in open(d + "/raw.txt"):
        if not line.startswith("T "):
            continue
        parts = line.split("|")
        t = int(parts[0].split()[1])
        o = [p for p in parts if p.strip().startswith("O")]
        if not o:
            continue
        objs = o[0].split()[1:]
        types = collections.Counter()
        for ob in objs:
            k, h = ob.split(":")
            ty = int(h[0:2], 16)
            if ty in CHARS:
                types[ty] += 1
        n = sum(types.values())
        hist[n] += 1
        if n > best:
            best, bt, btypes = n, t, types
    print(f"{d}: most {best} live characters at tick {bt}: " +
          " ".join(f"${k:02X} {v}" for k, v in sorted(btypes.items())))
    print("  ticks with more than N: " + ", ".join(f">{n} {sum(v for k, v in hist.items() if k > n)}"
                                                  for n in range(10, 25, 2)))


for d in sys.argv[1:]:
    run(d)
