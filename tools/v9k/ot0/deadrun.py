#!/usr/bin/env python3
"""deadrun.py PREFIX [--first K] [--plays N] [--seconds S] [--rounds N,N] [--dead FILE] [--cover] (ot0, 2026-12-24): does anything run or read a stretch of the far banks' code that
tools/v9k/ot0/dead.txt calls dead? tools/mkrom.py --dead left it out of the ROM, and what a set-up reads stands there now: code that still went there would run a picture's bytes.

Games by chance (tools/v9k/sim/chance.py) from every round, the front and the ending on the small machine compiled with its record of the cartridge's bytes (machine.c, COVER). Told, with exit
1: a byte of a dead stretch that was fetched as code, or read at A000h-BFFFh, where a far bank's code reads its own tables (the streams and pieces that stand there now are read at
8000h-9FFFh, and by the set-ups alone; the sounds among them, SOUNDS, by the effects' player at A000h). Left out: the ret at a stretch's start, where an entry of the jump table may lead, and what another bank put in with --join has there.
--cover: also how much of what is left of each of those banks ran: what the games show and what they do not. A cheat build goes furthest: F5 ends its rounds. PREFIX: a build with its label
files."""
import argparse
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "sim"), str(HERE.parents[1])]
import machine  # noqa: E402

machine.library(("-DCOVER",))                                               # (before any machine is made)
import chance  # noqa: E402
import mkrom  # noqa: E402

BANK, JOINS = 8192, {"FAR12": "FAR18", "FAR27": "FAR16"}                    # (the Makefile's V9JOINS)
SOUNDS = ("Q15S",)                                                          # (the Makefile's V9R9SOUNDS)
ROUNDS = [1, 2, 4, 5, 6, 7, 8, 9, 10]                                       # (machine.py KEY: 10 the ending; round 3, the first bonus round, is 6's own code)


def record():
    """(the record of every byte of the cartridge: 1 fetched, 2 read at A000h-BFFFh, 4 read elsewhere)"""
    f = machine.library().m_cover
    f.restype = C.c_void_p
    return np.ctypeslib.as_array(C.cast(f(), C.POINTER(C.c_uint8)), (256 * BANK,))


def judge(build, cov, dead):
    """([(the stretch, how many of its bytes ran, how many were read, the first of them)] for each line of DEAD where one was; {bank: (bytes of the rest that ran or were read, of how many)})"""
    out, rest = [], {}
    for f, a, b, first, _ in dead:
        if f in JOINS:                                                      # (its own bank is another's now: what is left of it is judged in the host's)
            continue
        at = build.g[f + "_BANK"] * BANK
        taken = sorted(r for g, h in JOINS.items() if h == f for r in mkrom.dead_living(g, dead))
        c = cov[at + a:at + b].copy()
        for x, y in taken:
            c[max(0, x - a):max(0, y - a)] = 0
        ret = mkrom.dead_ret(a, b, taken)
        if ret is not None:
            c[ret - a] &= 0xFE
        for n in SOUNDS:
            if build.g.get(n + "_BANK") == build.g[f + "_BANK"]:
                x = build.g[n + "_AT"] - 0x8000 - a
                c[max(0, x):max(0, x + build.g[n + "_LEN"])] &= 0xFD
        ran, read = c & 1 > 0, c & 2 > 0
        if ran.any() or read.any():
            out.append((f"{f} {a:04X}-{b:04X} {first}", int(ran.sum()), int(read.sum()), a + int(np.flatnonzero(ran | read)[0])))
    for f in sorted({d[0] for d in dead} - set(JOINS), key=lambda f: int(f[3:] or 1)):
        at, live = build.g[f + "_BANK"] * BANK, np.zeros(BANK, bool)
        for g in (f, *(g for g, h in JOINS.items() if h == f)):
            for x, y in mkrom.dead_living(g, dead):
                live[x:y] = True
        live &= np.frombuffer(build.rom[at:at + BANK], np.uint8) != 0
        rest[f] = int((live & (cov[at:at + BANK] & 3 > 0)).sum()), int(live.sum())
    return out, rest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--plays", type=int, default=9)
    ap.add_argument("--seconds", type=float, default=260.0)
    ap.add_argument("--rounds", type=lambda x: [int(k) for k in x.split(",")], default=ROUNDS)
    ap.add_argument("--dead", type=Path, default=HERE / "dead.txt")
    ap.add_argument("--cover", action="store_true")
    a = ap.parse_args()
    build, dead, n = machine.Build(a.prefix), mkrom.dead_spec(a.dead), 0
    for k in range(a.first, a.first + a.plays):
        told, bad, *_ = chance.game(build, k, a.seconds, 0, rounds=[a.rounds[k % len(a.rounds)]])
        print(told, *(f"\n  FAULT {b}" for b in bad), flush=True)
        n += len(bad)
    out, rest = judge(build, record(), dead)
    for name, ran, read, at in out:
        print(f"  NOT DEAD {name}: {ran} of its bytes ran, {read} were read, the first at {at:04X}h of the bank")
    print(f"{a.plays} games: {len(dead)} stretches, {len(out)} of them asked for")
    if a.cover:
        print("of what is left of those banks ran or was read: " + ", ".join(f"{f} {x} of {y}" for f, (x, y) in rest.items()))
    return int(bool(out or n))


if __name__ == "__main__":
    sys.exit(main())
