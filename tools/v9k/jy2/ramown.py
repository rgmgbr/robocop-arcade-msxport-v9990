#!/usr/bin/env python3
"""The work RAM by its writers (jy2): the bytes that both the V9990's side and the rules write in one map.

    ramown.py ROM_PREFIX RAMOWN.TXT...     the logs of tools/v9k/jy2/ramown.tcl (one map's runs), PREFIX.labels beside the ROM

The V9990's side: page 0 (the renderer), the far banks of msx/v9k/ (by PREFIX.farNN.labels' bank numbers: FAR30-FAR35); the
rules: every other bank, the fixed code. Prints the runs of bytes that both write, with the nearest RAM name below each, the
writers and one PC of each; exit 1 if a run is not in SHARED (what both sides write by design).
"""
import bisect
import re
import sys
from collections import defaultdict
from pathlib import Path

V9 = ("FAR30", "FAR31", "FAR33", "FAR34", "FAR35")
# what both sides write by design: name -> why
SHARED = {
    "V9_HOLD": "the display held: set where a picture is kept back, cleared at the first new one",
    "pk_f": "the sparks of his punch and spent shots: zeroed at the round's start by FAR30 (the HUD's set-up)",
    "V9_BUSY": "the picture under way: the game's loop and the blank's work",
    "clr_ev": "the clear's event: STAGE CLEAR on map 4 asked by FAR35 (r4_scon) for the arrest",
    "ED_PH": "page 0's m4cam and m4scl put 0 there for the picture's own code and the phase back (no tick between)",
    "t_run": "the clock stopped by the round's clear and by its text",
    "tk_fl": "the taker's hit flash: his picture's latch takes it (msx/v9k/v9draw.asm dtk_one)",
}
# the fields of the two street slots that the taker's picture changes for its own time and puts back (dtk_one)
FIELDS = ("en_hid", "en_flash")


def by_design(lb):
    """the addresses of the wider runs: the taker's FIELDS; the tile cache's books, emptied at round 4's start before the
    boss set takes the bytes (FAR35's r4_tg)"""
    out = set()
    if all(k in lb for k in ("sl_blk", "SL_LEN", "en_on") + FIELDS):
        out |= {lb["sl_blk"] + k * lb["SL_LEN"] + lb[f] - lb["en_on"] for k in (0, 1) for f in FIELDS}
    if "tc_tile" in lb and "TC_SLOTS" in lb:
        out |= set(range(lb["tc_tile"], lb["tc_tile"] + 2 * lb["TC_SLOTS"]))
    return out


def labels(p):
    return {m.group(1): int(m.group(2), 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(p).read_text(), re.M)}


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    lb = labels(argv[1] + ".labels")
    v9 = {"p0"} | {str(lb[f + "_BANK"]) for f in V9}
    ram = defaultdict(list)
    for k, v in lb.items():
        if 0xC000 <= v < 0xF380 and not k.startswith(("X3", "j_")):
            ram[v].append(k)
    at = sorted(ram)
    own = defaultdict(dict)
    for f in argv[2:]:
        for ln in open(f):
            if ln.startswith("R "):             # who reads (ramown.tcl's ::ro_rd): for the eye
                print(ln.strip())
                continue
            a, c, n, pc = ln.split()
            own[int(a, 16)].setdefault(c, pc)
    runs = []
    for a in sorted(own):
        w = own[a]
        if not (set(w) & v9 and set(w) - v9):
            continue
        key = (tuple(sorted(set(w) & v9)), tuple(sorted(set(w) - v9)))
        if runs and runs[-1][1] == a - 1 and runs[-1][2] == key:
            runs[-1][1] = a
        else:
            runs.append([a, a, key, w])
    bad, wide = 0, by_design(lb)
    for a, b, key, w in runs:
        k = bisect.bisect_right(at, a) - 1
        n = "/".join(ram[at[k]][:3]) + (f"+{a - at[k]}" if a > at[k] else "")
        if not (b - at[k] < 2 and any(x in SHARED for x in ram[at[k]])) and not wide.issuperset(range(a, b + 1)):
            bad += 1
            n = "* " + n
        print(f"{a:04X}-{b:04X} {n:40s} V9990 {' '.join(f'{c}:{w[c]}' for c in key[0])} | rules {' '.join(f'{c}:{w[c]}' for c in key[1])}")
    print(f"{len(own)} bytes written, {len(runs)} runs written by both sides, {bad} not by design (*)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
