#!/usr/bin/env python3
"""tools/v9k/m2k2/krgfcmp.py (m2k2): two KRGF runs' logs, file by file (the baseline m2a_runs/fix/e5/km/KRGF).
Usage: krgfcmp.py A_DIR B_DIR. Per log: "equal", or its differing lines' count with the first three pairs. Lines are
also compared with their times dropped (a line's first field when it parses as a number) and the stack samples
("sp=" fields) removed: a log equal that way differs only in sub-tick times or samples."""
import re
import sys
from pathlib import Path


def norm(ln):
    f = ln.split()
    if f and re.fullmatch(r"-?[0-9]+\.[0-9]+", f[0]):
        f = f[1:]
    f = [x for x in f if not x.lower().startswith(("sp=", "sp:"))]
    return " ".join(re.sub(r"\b[0-9]+\.[0-9]{3,}\b", "T", x) for x in f)


def main(a, b):
    bad = 0
    for pa in sorted(Path(a).glob("*.txt")):
        pb = Path(b) / pa.name
        if not pb.exists():
            print(f"{pa.name}: missing in B"); bad += 1; continue
        A, B = pa.read_bytes(), pb.read_bytes()
        if A == B:
            print(f"{pa.name}: equal ({len(A)} B)"); continue
        la, lb = pa.read_text(errors="replace").splitlines(), pb.read_text(errors="replace").splitlines()
        d = [(i, x, y) for i, (x, y) in enumerate(zip(la, lb)) if x != y]
        dn = [(i, x, y) for i, x, y in d if norm(x) != norm(y)]
        print(f"{pa.name}: {len(d)} lines differ of {len(la)}/{len(lb)}; {len(dn)} beyond times and samples")
        for i, x, y in (dn or d)[:3]:
            print(f"   {i}: A {x[:150]}\n   {i}: B {y[:150]}")
        bad += 1 if dn or len(la) != len(lb) else 0
    print(f"krgfcmp: {bad} logs differ beyond times and stack samples")


if __name__ == "__main__":
    main(*sys.argv[1:3])
