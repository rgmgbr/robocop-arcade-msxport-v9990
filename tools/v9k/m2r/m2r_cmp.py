#!/usr/bin/env python3
"""tools/v9k/m2r/m2r_cmp.py (m2r, 2026-12-13): two courses' logs compared file by file, as krgfcmp: the times dropped,
k4f_log's stack samples ("sp XXXX") as one. For a course into round 2 against map 1's (KRGF): each file's equal prefix
and its first differing lines, raw, so that the first difference's time or tick shows it comes after map 1's clear.

Usage: m2r_cmp.py A_DIR B_DIR"""
import re
import sys
from pathlib import Path


def norm(ln):
    ln = re.sub(r"\bsp [0-9A-F]{4}\b", "sp ?", ln)
    f = ln.split()
    if f and re.fullmatch(r"-?[0-9]+\.[0-9]+", f[0]):
        f = f[1:]
    return " ".join(re.sub(r"\b[0-9]+\.[0-9]{3,}\b", "T", x) for x in f)


def main(a, b):
    bad = 0
    for pa in sorted(Path(a).glob("*.txt")):
        pb = Path(b) / pa.name
        if not pb.exists():
            print(f"{pa.name}: missing in B")
            bad += 1
            continue
        la, lb = pa.read_text().splitlines(), pb.read_text().splitlines()
        na, nb = [norm(x) for x in la], [norm(x) for x in lb]
        n = min(len(na), len(nb))
        first = next((i for i in range(n) if na[i] != nb[i]), n)
        if first == n and len(na) == len(nb):
            continue
        bad += 1
        print(f"{pa.name}: equal for {first} lines (lens {len(la)}/{len(lb)})")
        for i in range(first, min(first + 2, n)):
            print("   A", la[i][:160])
            print("   B", lb[i][:160])
        if first == n:
            print("   (one is a prefix of the other) next:", (la[n] if len(la) > n else lb[n])[:160])
    print("m2r_cmp:", "equal" if not bad else f"{bad} logs differ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
