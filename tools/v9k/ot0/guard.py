#!/usr/bin/env python3
"""guard.py NEW OLD [--rounds 1,2,4,5,7,8] [--games N] [--ticks N] (ot0, 2026-12-23): tools/v9k/oc2/r8guard.py's guard of the closed rounds (the same keys by the tick, the rules' whole memory held
tick against tick) for a step that moves what the rounds read into other banks: a byte of the memory that holds a bank's number may then differ, and only so. The places that may are named here
(PLACES), and each difference there must be one of the moves that the two builds' own labels give (MOVES: the old build's bank of a thing, the new one's); so may the address in a call of an
entry that has another place in its bank's list (CALLS). Where a map's grid now stands behind its spawn list in one bank (JOINED), the words of its row table (MAPRAM) and the places inside
its blob (INBLOB) are all that list's length further on, no other number. All else is a fault, as there. The second half of a round's games begins with other noise in the memories. Exit 1: a place differs that is not named, or not by a move."""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "oc2"), str(Path(__file__).resolve().parents[1] / "sim")]
from machine import Build, Machine  # noqa: E402
import r8guard as rg  # noqa: E402

# the motorcycle's first bank (msx/ram.inc), its drawer's (msx/bikevdp.asm), the bank at 8000h, the spawn list's, the bank that the solids' look at the map puts back (msx/ramx.asm); the type
# bank and the boss's bank (msx/ram.inc), and the RAM's own calls of the type bank, whose operands a round's set-up writes (msx/ram.inc X4_B1 to X4_B3, msx/ramx.asm sdc_b)
PLACES = ("bk_b", "vm_bk", "sh_8", "st_sbank", "sdh_8+1", "st_xbank", "st_bbank", "X4_B1+1", "X4_B2+1", "sdc_b+1", "X4_B3+1")
MOVES = (("BIKE_BANK", 2, "BIKEH_BANK"), ("S6_BANK", 1, "S6_BANK"))       # (the old build's label, its banks, the new one's); and every FARn_BANK whose number is another one
CALLS = (("xct1+38", "mk_one18"),)              # words: a call in the RAM's code of an entry that changed places in its bank's list (msx/equ.inc; tools/mkrom.py --join)
JOINED = {8: "S6_BANK"}                         # by round: the list's bank, which is not the grid's in the old build and is in the new one
INBLOB = ("sd_cell",)                           # words: a place in the grid's blob at 8000h (its solids' cells: msx/sdinit_far.asm)


def equs(prefix: str) -> dict:
    """the build's own equates and labels (the main code's and the engine's bank FAR5's)"""
    got = {}
    for part in (".labels", ".far5.labels", ".ramx.labels", ".ram2.labels"):
        p = Path(prefix + part)
        for m in re.finditer(r"^(\w+):\s+equ \$([0-9a-f]+)", p.read_text() if p.exists() else "", re.M):
            got.setdefault(m[1], int(m[2], 16))
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("new")
    ap.add_argument("old")
    ap.add_argument("--rounds", type=lambda x: [int(k) for k in x.split(",")], default=[1, 2, 4, 5, 7, 8])
    ap.add_argument("--games", type=int, default=6)
    ap.add_argument("--ticks", type=int, default=1200)
    a = ap.parse_args()
    b, bad = [Build(a.new), Build(a.old)], 0
    new, old = equs(a.new), equs(a.old)

    def place(eq, p):
        base, _, k = p.partition("+")
        return eq[base] + int(k or 0) if base in eq else None
    every = PLACES + INBLOB + tuple(p for p, _ in CALLS)
    if any(place(new, p) is None or place(new, p) != place(old, p) for p in every):
        print("the places are not the same in the two builds:", {p: (place(new, p), place(old, p)) for p in every}, file=sys.stderr)
        return 2
    moves = {(old[x] + k, new[y]) for x, n, y in MOVES if x in old and y in new for k in range(n)}
    moves |= {(old[x], new[x]) for x in old if re.fullmatch(r"FAR\d+_BANK", x) and new.get(x, old[x]) != old[x]}
    out, left = rg.left_out(b[0]), np.zeros(rg.HIGH - rg.LOW, bool)
    left[b[0].g["ZT_AT"] - rg.LOW:b[0].g["ZT_END"] - rg.LOW] = True
    for rnd in a.rounds:
        for g in range(a.games):
            noise = g + 1 if 2 * g >= a.games else 0            # (half of the games with other noise in the memories at the power-on, the same in both builds)
            rg.Machine = lambda build, opl, phase, _, slow: Machine(build, opl, phase, noise, slow)     # noqa: B023
            (x, nx), (y, ny) = rg.play(b, rnd, 100 * rnd + g, a.ticks)
            n = min(len(x), len(y))
            d = x[:n] != y[:n]
            d[:, out] = False
            d[:, left] &= np.maximum.accumulate((x[:n] != x[0]) | (y[:n] != y[0]), 0)[:, left]
            seen = 0
            word = lambda m, t, k: int(m[t, k]) | int(m[t, k + 1]) << 8     # noqa: E731
            lab = JOINED.get(rnd)
            if lab and old[lab] != old[lab.replace("S", "M", 1)] and new[lab] == new[lab.replace("S", "M", 1)]:
                more, table = 17 * int(x[0, new["st_sn"] - rg.LOW]), range(new["MAPRAM"] - rg.LOW, new["MAPRAM"] - rg.LOW + 2 * int(x[0, new["st_rows"] - rg.LOW]), 2)
                for k in [*table] + [place(new, p) - rg.LOW for p in INBLOB]:
                    t = np.flatnonzero(d[:, k] | d[:, k + 1])
                    if all(word(x, j, k) - word(y, j, k) == more for j in t):
                        d[:, k:k + 2], seen = False, seen + len(t)
            for p, name in CALLS:
                k = place(new, p) - rg.LOW
                t = np.flatnonzero(d[:, k] | d[:, k + 1])
                if old[name] != new[name] and all((word(y, j, k), word(x, j, k)) == (old[name], new[name]) for j in t):
                    d[:, k:k + 2], seen = False, seen + len(t)
            for p in PLACES:
                k = place(new, p) - rg.LOW
                for t in np.flatnonzero(d[:, k]):
                    if (int(y[t, k]), int(x[t, k])) in moves:
                        d[t, k], seen = False, seen + 1
            at, t = np.flatnonzero(d.any(0)), np.flatnonzero(d.any(1))
            ok = not len(at) and len(x) == len(y) and nx == ny
            bad += not ok
            print(f"round {rnd}, game {g}{', other noise' * bool(noise)}: {n} ticks ({len(x)}, {len(y)}), {rg.LATE[-1]:+.1f} us: " + (f"the same ({seen} times a moved thing's place)" if ok else
                  f"{len(at)} places, from tick {t[0] if len(t) else '-'}: " + " ".join(f"{rg.LOW + k:04X}" for k in at[:12]) + ("" if nx == ny else " THE CHIPS' NOTES DIFFER")), flush=True)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
