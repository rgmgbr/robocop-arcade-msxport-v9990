#!/usr/bin/env python3
"""tools/v9k/m2h/m2h_zcost.py (m2h, 2026-12-13): map 1's zero cost of m2h's changes, byte by byte, in every bank.

Usage: m2h_zcost.py REF_PRE NEW_PRE   (each PRE: PRE.rom and PRE's labels; NEW_PRE's folder holds rom.inc)
Every run of bytes that differs between the two ROMs is named by the new build's nearest label and classed:
  hook     one of m2h's same-size replacements on a path map 1 never runs (SITES: the label it ends before and its size)
  tail     code appended at a bank's end, after all of map 1's (TAILS: its first label)
  ramx     the maps 2-7 overlay's source (RAM2's bank, RAMX_SRC on): x_game_init copies it on maps 2-7 only
  other    anything else: map 1's code or data would differ (must be 0)
Prints one verdict line: "m2h_zcost: N bytes outside m2h's hooks, tails and the overlay" (N must be 0).
The runtime half of the proof is m2h_cov.tcl: each hook's and tail's entry is counted on map 1's courses (0)."""
import re
import sys
from pathlib import Path

BANK = 8192
# (labels file suffix, bank equate, base): the units m2h changes
UNITS = (("", None, 0x4000), (".far6", "FAR6_BANK", 0xA000), (".far7", "FAR7_BANK", 0xA000),
         (".far8", "FAR8_BANK", 0xA000))
# hook sites: (unit, label the replaced bytes end at, their size)
SITES = (("", "eux1", 9), ("", "xs_t1", 4), (".far6", "tyq1-2", 3), (".far6", "tyq1+3", 3), (".far6", "tk_tick+5", 5),
         (".far6", "tkt7-9", 3), (".far7", "si_xs-2", 7), (".far8", "vue_e1-8", 6))
TAILS = (("", "xs_psp"), (".far6", "hq_put"), (".far8", "vue_x"))


def labels(p):
    d = {}
    for ln in Path(p).read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):\s*equ\s+\$([0-9A-Fa-f]+)", ln)
        if m:
            d[m.group(1)] = int(m.group(2), 16)
    return d


def runs(a, b):
    out, s = [], None
    for i in range(min(len(a), len(b))):
        if a[i] != b[i] and s is None:
            s = i
        if a[i] == b[i] and s is not None:
            out.append((s, i))
            s = None
    if s is not None:
        out.append((s, len(a)))
    return out


def near(lab, a):
    best = max(((v, n) for n, v in lab.items() if v <= a), default=(0, "?"))
    return f"{best[1]}+{a - best[0]:X}h"


def main(argv):
    ref, new = argv[1], argv[2]
    ra, rb = Path(ref + ".rom").read_bytes(), Path(new + ".rom").read_bytes()
    inc = {}
    for ln in (Path(new).parent / "rom.inc").read_text().splitlines():
        m = re.match(r"^([A-Za-z_0-9]+):?\s+equ\s+(\d+)\s*$", ln)
        if m:
            inc[m.group(1)] = int(m.group(2))
    lab = {u: labels(new + u + ".labels") for u, _, _ in UNITS}
    fixed = lab[""]
    ram2_bank = None
    m = re.search(r"RAM code \d+ bytes in bank (\d+)", Path(new + ".rom").with_suffix(".log").read_text()) \
        if Path(new + ".rom").with_suffix(".log").exists() else None
    ram2_bank = int(m.group(1)) if m else inc.get("RAM2_BANK")
    bank_unit = {0: ("", 0x4000), 1: ("", 0x4000)}
    for u, eq, base in UNITS[1:]:
        bank_unit[inc[eq]] = (u, base)
    # allowed ranges by unit, as (lo, hi) addresses
    allow = {u: [] for u, _, _ in UNITS}

    def addr(u, spec):
        n, _, off = spec.partition("+")
        n, _, neg = n.partition("-")
        v = lab[u][n] + (int(off) if off else 0) - (int(neg) if neg else 0)
        return v
    for u, spec, size in SITES:
        if size:
            end = addr(u, spec)
            allow[u].append((end - size, end, "hook " + spec))
    for u, first in TAILS:
        allow[u].append((lab[u][first], 0x10000, "tail " + first))
    other, cls = 0, {}
    for k in range(len(ra) // BANK):
        A, B = ra[k * BANK:(k + 1) * BANK], rb[k * BANK:(k + 1) * BANK]
        if A == B:
            continue
        for s, e in runs(A, B):
            if k == ram2_bank and s >= fixed.get("RAMX_SRC", 0x9180) - 0x8000:
                c, where = "ramx", f"RAMX {0xC300 + s - (fixed.get('RAMX_SRC', 0x9180) - 0x8000):04X}h"
            elif k in bank_unit:
                u, base = bank_unit[k]
                a0 = base + (s if k != 1 else s + BANK)
                a1 = a0 + (e - s)
                where = f"{u or 'code'} {a0:04X}h {near(lab[u], a0)}"
                c = "other"
                for lo, hi, nm in allow[u]:
                    if lo <= a0 and a1 <= hi:
                        c = nm
            else:
                c, where = "other", f"bank {k} +{s:04X}h"
            if c == "other":
                other += e - s
            cls[c.split()[0]] = cls.get(c.split()[0], 0) + e - s
            print(f"  bank {k} {where} ({e - s} B): {c}")
    print(" bytes by class:", cls)
    print(f"m2h_zcost: {other} bytes outside m2h's hooks, tails and the overlay")
    return 1 if other else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
