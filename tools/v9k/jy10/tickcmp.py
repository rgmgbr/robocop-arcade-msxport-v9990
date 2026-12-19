#!/usr/bin/env python3
"""tickcmp.py ROMA RUNA ROMB RUNB [--list]: two runs of tools/v9k/jy10/tickst.tcl on map 4 compared tick by tick: every byte of the logic's
RAM (C000h-FFFFh, the crowd's second run and the gate's bytes in page 0) at every tick. Exit 1 when one differs that is not in NOT_RULES.
RUN: the folder with ticks.bin. ROM: the ROM's prefix (its labels).

NOT_RULES: what the rules neither read nor write, each with its reason. Nothing is filtered by a trial run: a byte is there by its name."""
import argparse
import bisect
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

NOT_RULES = [   # (first label or address, last label or address (or a length), what it is)
    ("mus_q", "pcm_s+39", "the sound: the player runs by the interrupts"),
    ("sfx_qt", "sfx_qb+7", "the sound's queue"),
    ("hs_acc", "hs_fr", "the play time shown at the end: V-blanks"),
    ("V9_VBL", "V9_NEST+1", "the V9990's frames"),
    ("vbl_count", "last_tick", "the V-blanks"),
    ("tk_n", "tk_n", "the pace's odd V-blank"),
    ("LAST_R19", "LAST_R19", "the interrupts' line"),
    (0xCE52, 0xCFD1, "the stack, the interrupt's copy of registers"),
    ("V9_DISP+11", "V9_DISP+12", "the dispatcher's operand (msx/v9k/v9rul4.inc T4_OP)"),
    (0x3FC0, 0x3FD3, "HLINE's end: the picture's (msx/v9k/v9ram.inc)"),
    (0x3FDC, 0x3FDD, "g4_rw: an address of the gate's bank, another in its copy"),
    ("sdh_r+1", "sdh_hl+2", "sd_hook's operands: map 4's map_word no longer runs it (msx/v9k/v9gate4.asm mw_sd)"),
    ("sdi_out", "sdi_rix+3", "x_sd_in's kept registers, its callers'"),
    ("sd_jt", "sd_jt", "the V9958's redraw job: its age"),
    ("sd_thl", "sd_nc", "the V9958's redraw job"),
    ("cr_jc", "cr_tile+1", "the V9958's redraw job"),
    ("cr_jk", "cr_jk", "the V9958's redraw job (cr_jk+1: the objects' number)"),
    ("fo_pg", "fo_pg", "the V9958's strip's page"),
    ("col_lo", "cj_row", "the V9958's columns and column job"),
    ("cj_first", "cj_mrow", "the V9958's column job"),
    ("dr0", "rj_end", "the V9958's rows and row job"),
    ("cmd_t", "cmd_t+14", "the V9958's command"),
    ("last_cmd", "last_cmd+14", "the V9958's last command"),
    ("H_BLK+58", "H_BLK+74", "SDO_SH: the state each object's cells show on the V9958"),
    ("PAL_RAM+569", "PAL_RAM+579", "the drum's box wanted on the V9958 (DFL_NX on)"),
    # the flying drum's picture on the V9958 (msx/drumvdp.asm): its job starts once the V9958's ring has nothing to do, so with one tick a
    # picture; round 4 has no such jobs any more. Nobody in round 4 waits for them: bm_tick (msx/boom.asm) steps alone in this edition, and
    # b4_load (msx/boss4.asm), which asked for DF_ANY, never runs (B4Q_SET 4)
    ("PAL_RAM+566", "PAL_RAM+567", "DFL_PIC, DFL_HOLD: the drum's picture and slots in the V9958's memory"),
    ("H_BLK+126", "H_BLK+135", "DFD: the drum's box drawn on the V9958, its job's union"),
    ("ED_PH+6", "ED_PH+6", "ed_job: the V9958's one job"),
    ("DF_ANY", "DF_ANY", "the drum's picture on the V9958's pages"),
    ("GN_ANY+2", "GN_ANY+11", "gc_x to gc_pg: a copy's box on the V9958 (msx/gren_ram.inc)"),
    ("cmd_p", "cmd_p+14", "the V9958's page command"),
    ("pmp_fd", "pmp_fd", "the pump ran a V9958 job's step"),
    ("vm_tj", "vm_tj", "the V-blank of the last V9958 job's end"),
    ("an_tick", "an_hi", "the police car's light on the V9958"),
    ("X4_X1+4", "X4_X1+5", "the operand of the crowd loop's call that round 4 hooks (msx/v9k/v9gate4.asm t4_fr)"),
    ("sdi0b", "sdi0b+2", "x_sd_in's place that round 4 hooks (msx/v9k/v9gate4.asm t4_sd)"),
    ("sdi_k+1", "sdi_k+1", "x_sd_in's last object looked at, written before it is read in every call"),
    ("sdi_f+1", "sdi_f+1", "its state, as sdi_k"),
    ("sdi_h+1", "sdi_h+1", "its half height, as sdi_k"),
    ("sh_a", "sh_a", "the bank left at A000h: each stage maps its own (shown by bankflip.tcl: the other bank left there at every tick)"),
]
OBJ, OBJ_LEN, OBJ_N, SO_MP = "PAL_RAM+96", 16, 17, 11      # each solid's SO_MP: the state its cells take on the V9958
TC = ("tc_slot", "tc_hand", "the V9958's tile cache")       # the boss set takes its place (ED_PH 1 on): from then on a byte of it counts
# once either run has written it; till then it holds what the cache left there
END = [("clr_ev", "clr_ev"), ("clr_vt", "clr_vl"), ("AR_ST", "AR_T0+1"), ("AR_BOX", "AR_CU"), ("ED_PH", "ED_PH")]  # the stage's end: V-blanks


def ticks(run):
    b, i, out = (Path(run) / "ticks.bin").read_bytes(), 0, []
    while i < len(b) and b[i:i + 4] == b"TKS1":
        n, ln = struct.unpack_from("<ii", b, i + 4)
        if i + 12 + ln > len(b):
            break
        out.append((n, b[i + 12:i + 12 + ln]))
        i += 12 + ln
    return out


def labels(pre):
    by, at = {}, {}
    for f in (pre + ".labels", pre + ".ram2.labels", pre + ".ramx.labels"):
        for ln in open(f):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m:
                by.setdefault(m[1], int(m[2], 16))
                if int(m[2], 16) >= 0xC000 and not re.search(r"_(LEN|END|SET)$", m[1]):
                    at.setdefault(int(m[2], 16), m[1])
    return by, sorted(at.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roma"), ap.add_argument("runa"), ap.add_argument("romb"), ap.add_argument("runb")
    ap.add_argument("--list", action="store_true", help="the bytes of NOT_RULES that differ too")
    a = ap.parse_args()
    by, lab = labels(a.roma)
    by2, _ = labels(a.romb)
    at = [x for x, _ in lab]

    def place(x):
        if isinstance(x, int):
            return x
        n, *add = x.split("+")
        if by[n] != by2.get(n):
            raise SystemExit(f"{n}: {by[n]:04X}h in one ROM, {by2.get(n, 0):04X}h in the other")
        return by[n] + sum(int(v) for v in add)

    def key(x):
        return x - 0xC000 if x >= 0xC000 else 0x4000 + x if x < 0x100 else 0x4100 + x - 0x3FC0

    def addr(k):
        return 0xC000 + k if k < 0x4000 else k - 0x4000 if k < 0x4100 else 0x3FC0 + k - 0x4100

    def name(k):
        x = addr(k)
        if x < 0x4000:
            return f"page0:{x:04X}"
        i = bisect.bisect_right(at, x) - 1
        return f"{lab[i][1]}+{x - lab[i][0]}" if i >= 0 else f"{x:04X}"
    size = 0x4000 + 0x100 + 0x40
    skip = np.zeros(size, bool)
    why = {}
    for x, y, w in NOT_RULES:
        for p in range(place(x), place(y) + 1):
            skip[key(p)] = True
            why[key(p)] = w
    for i in range(OBJ_N):
        k = key(place(OBJ) + i * OBJ_LEN + SO_MP)
        skip[k] = True
        why[k] = "SO_MP: the state a solid's cells take on the V9958"
    tc = np.zeros(size, bool)
    tc[key(place(TC[0])):key(place(TC[1])) + 1] = True
    end = np.zeros(size, bool)
    for x, y in END:
        end[key(place(x)):key(place(y)) + 1] = True
    ph, clr = key(place("ED_PH")), None

    ta, tb = ticks(a.runa), ticks(a.runb)
    n = min(len(ta), len(tb))
    bad, rest, left = {}, collections.Counter(), None
    first_end = None
    for (na, da), (nb, db) in zip(ta, tb):
        if na != nb:
            raise SystemExit(f"tick {na} against {nb}")
        if da == db and left is None:
            continue
        x, y = np.frombuffer(zlib.decompress(da), np.uint8), np.frombuffer(zlib.decompress(db), np.uint8)
        d = x != y
        ok = skip.copy()
        if not x[ph] and not y[ph]:
            ok |= tc
        else:
            if left is None:
                left, x0, y0 = tc.copy(), x, y
            left &= (x == x0) & (y == y0)
            ok |= left
        if x[ph] >= 2 and (first_end is None and (d & end).any()):
            first_end = na
        if first_end is not None:
            ok |= end
        for k in np.flatnonzero(d & ok):
            rest[int(k)] += 1
        for k in np.flatnonzero(d & ~ok):
            e = bad.setdefault(int(k), [na, int(x[k]), int(y[k]), 0])
            e[3] += 1
    print(f"{Path(a.runa).name} {Path(a.runb).name}: {n} ticks compared ({len(ta)}, {len(tb)}): {len(bad)} bytes of the rules differ"
          f" ({len(rest)} of the drawing's, the sound's and the time's)" + (f"; the stage's end runs by V-blanks from tick {first_end}" if first_end else ""))
    for k in sorted(bad, key=lambda k: bad[k][0])[:None if a.list else 40]:
        print(f"  {addr(k):04X} {name(k):22} first at tick {bad[k][0]}: {bad[k][1]:02X} {bad[k][2]:02X}; {bad[k][3]} ticks")
    if a.list:
        for k in sorted(rest):
            print(f"  ({addr(k):04X} {name(k):22} {rest[k]} ticks: {why.get(k) or (TC[2] if tc[k] else 'the stage end')})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
