#!/usr/bin/env python3
"""The effects of two builds, as the player took them (nf0, 2026-12-19): the logs of tools/v9k/nf0/fxrun.tcl compared.

usage: fxsame.py A B        (two runs' folders with fx.txt); exit 1 if an effect's bytes differ, if one is missing, if the OPL4's RAM
                            differs, or if the player read past B7FFh of an effects' bank (64-122: the bytes there are other data's now)"""
import re
import sys
from pathlib import Path


def read(d):
    fx, opl, end = {}, [], False
    for ln in (Path(d) / "fx.txt").read_text().splitlines():
        f = ln.split()
        if f[0] == "F":
            fx[int(f[1], 16)] = (int(f[2]), f[3], f[4:])
        elif f[0] == "OPL":
            opl.append(tuple(f[1:]))
        elif f[0] == "END":
            end = True
    return fx, opl, end


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    (a, oa, ea), (b, ob, eb) = read(argv[1]), read(argv[2])
    bad = [f"{d}: the run did not end" for d, e in ((argv[1], ea), (argv[2], eb)) if not e]
    for n in sorted(set(a) | set(b)):
        if a.get(n, ())[:2] != b.get(n, ())[:2]:
            bad.append(f"effect {n:02X}h: {a.get(n)} / {b.get(n)}")
    for d, fx in ((argv[1], a), (argv[2], b)):
        for n, (_, _, rs) in fx.items():
            for r in rs:
                m = re.fullmatch(r"(\d+):([0-9A-F]{4})-([0-9A-F]{4})", r)
                if 64 <= int(m[1]) <= 122 and int(m[3], 16) > 0xB7FF:
                    bad.append(f"{d}: effect {n:02X}h read bank {m[1]} up to {m[3]}h")
    if oa != ob:
        bad.append(f"the OPL4's RAM: {oa} / {ob}")
    played = [n for n, v in a.items() if v[0]]
    print(f"{len(played)} effects with sound of {len(a)} asked for, {sum(v[0] for v in a.values())} samples; the OPL4's RAM: {'none' if not oa else oa[0][0]}; "
          f"{len(bad)} differences")
    print("\n".join(bad[:20]))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
