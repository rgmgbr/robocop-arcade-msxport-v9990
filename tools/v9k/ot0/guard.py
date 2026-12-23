#!/usr/bin/env python3
"""guard.py NEW OLD [--rounds 1,2,4,5,7,8] [--games N] [--ticks N] (ot0, 2026-12-23): tools/v9k/oc2/r8guard.py's guard of the closed rounds (the same keys by the tick, the rules' whole memory held
tick against tick) for a step that moves what the rounds read into other banks: a byte of the memory that holds a bank's number may then differ, and only so. The places that may are named here
(PLACES), and each difference there must be one of the moves that the two builds' own labels give (MOVES: the old build's bank of a thing, the new one's). All else is a fault, as there.
Exit 1: a place differs that is not named, or not by a move."""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "oc2"), str(Path(__file__).resolve().parents[1] / "sim")]
from machine import Build  # noqa: E402
import r8guard as rg  # noqa: E402

PLACES = ("bk_b", "vm_bk", "sh_8")              # the motorcycle's first bank (msx/ram.inc), its drawer's (msx/bikevdp.asm), the bank at 8000h
MOVES = (("BIKE_BANK", 2, "BIKEH_BANK"),)       # (the old build's label, its banks, the new one's)


def equs(prefix: str) -> dict:
    """the build's own equates and labels (the main code's and the engine's bank FAR5's)"""
    got = {}
    for part in (".labels", ".far5.labels"):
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
    if any(new.get(p) != old.get(p) or p not in new for p in PLACES):
        print("the places that hold a bank's number are not the same in the two builds:", {p: (new.get(p), old.get(p)) for p in PLACES}, file=sys.stderr)
        return 2
    moves = {(old[x] + k, new[y]) for x, n, y in MOVES if x in old and y in new for k in range(n)}
    out, left = rg.left_out(b[0]), np.zeros(rg.HIGH - rg.LOW, bool)
    left[b[0].g["ZT_AT"] - rg.LOW:b[0].g["ZT_END"] - rg.LOW] = True
    for rnd in a.rounds:
        for g in range(a.games):
            (x, nx), (y, ny) = rg.play(b, rnd, 100 * rnd + g, a.ticks)
            n = min(len(x), len(y))
            d = x[:n] != y[:n]
            d[:, out] = False
            d[:, left] &= np.maximum.accumulate((x[:n] != x[0]) | (y[:n] != y[0]), 0)[:, left]
            seen = 0
            for p in PLACES:
                k = new[p] - rg.LOW
                for t in np.flatnonzero(d[:, k]):
                    if (int(y[t, k]), int(x[t, k])) in moves:
                        d[t, k], seen = False, seen + 1
            at, t = np.flatnonzero(d.any(0)), np.flatnonzero(d.any(1))
            ok = not len(at) and len(x) == len(y) and nx == ny
            bad += not ok
            print(f"round {rnd}, game {g}: {n} ticks ({len(x)}, {len(y)}), {rg.LATE[-1]:+.1f} us: " + (f"the same ({seen} times a moved bank's number)" if ok else
                  f"{len(at)} places, from tick {t[0] if len(t) else '-'}: " + " ".join(f"{rg.LOW + k:04X}" for k in at[:12]) + ("" if nx == ny else " THE CHIPS' NOTES DIFFER")), flush=True)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
