#!/usr/bin/env python3
"""Builds the port's Konami SCC MegaROM (msx/game.asm and its data).

Layout (8 KB banks):
- banks 0-1: the code, at 4000h-7FFFh;
- banks 2..: the tile cache's data, in VRAM order. A strip of 16 tiles is 2048 bytes: for each of
  its 16 lines, the 16 tiles' 8 bytes. Strips follow one another, so the data streams straight into
  VRAM from page 2;
- then the map: MAP_COLS x MAP_ROWS little-endian words, the tile index of each cell, row by row;
- then each --blob NAME=file, from a bank boundary (e.g. RoboCop's sprites, tools/msxsprites.py);
- then the code run from RAM (--ram2) and the far banks (--far, once per bank: FAR_BANK, FAR2_BANK,
  ... in the order given), each mapped at A000h while its code runs; `--far -` keeps a bank's number for a
  step whose bank is not merged yet (ROOM1: FAR15-FAR17 in a branch that adds FAR18); the banks that do not fit
  below the sound's bank (3Fh) go after the last blob and the tile strips' banks (ROOM1), so no other bank moves; the maps 2-7 code overlay
  (--ramx: msx/ramx.asm, run from MAPRAM at RAMX_AT) in RAM2's bank at RAMX_SRC, after RAM3's room;
- bank 3Fh: the sound (--snd; the Konami SCC mapper shows the SCC's registers with that bank only);
- from bank SFX_BANK (64: the image is then 1 MB at least): the effects' PCM (--sfx, tools/msxsfx.py);
- after them each --blobhi NAME=file, from a bank boundary (the front end's pictures and text, the
  music; EN2, the enemies of maps 2-7, with --en2 MAPS: those maps' st_tab rows name its first bank,
  st_ebank), none in a bank whose low 6 bits are 3Fh (read at 8000h: the SCC's registers would show
  there). With --m27 MAPS (the maps that show maps 2-7's set: tools/convsets.py BUILT) the blobs SPD
  (RoboCop's delta, made for the place it got: tools/sprblob.py delta_rebase), FL27 and FL28 (the
  gunman's atlases in object palettes 10 and 8), BM27 and GN27 (the explosion, the grenade) and BK27
  (the motorcycle's maps 2-7 conversion, tools/msxbike.py --m27 --own) must be given; mapset.inc (msx/far4.asm x_map_set) holds each map's set and its palette under the grades;
- a map's police car (--map's prefix with .anim, .anim58, .v58: stage 1's rules): its light's phases
  and the V9958's rows (copies of the rows its own cells lie in, after the map's rows) in anim.inc's
  an_tab (msx/gameinit_far.asm an_init, map_load).

The image is padded to a power of two, 128 KB at least. rom.inc (next to the ROM) gives the code
the banks and sizes (NAME_BANK for a blob, plus the blob's own .inc when there is one), and
pal.inc the palette under each colour grade (tools/msxgrade.py; included at the code's end: z80asm
emits bytes in source order); <out>.labels
the code's labels (for the checks' breakpoints, tools/openmsx_game.tcl).

A build can also be a cheat build for play tests (robocop2's CHEAT and INVULN; with --tag N a test build,
without it the release's cheat ROM, msx/input.asm lab_keys's TAG == 0 path): --cheat
reads F5 and F4 once a tick (msx/far3.asm x_cheat_keys: F5 ends the map at once, the shutter and the
next round as at its clear; F4 fills RoboCop's energy), and --invuln (with --cheat) takes no energy
off at a hit and no life at a death, and the time out kills no more (msx/robocop.asm robo_loss,
msx/cold_far.asm st_dying; msx/cheatkeys.inc stops the clock at 0:01). Their code is assembled only in such
builds (CHEAT, INVULN).

P7 (msx/far2.asm x_cad_set, robocop2's D2): --cad MAX,ADAPT,DOWN,ONE sets the logic ticks a picture may
run when the pictures are slow: at most MAX (1-4); 2 from 4 VBLs a picture (after a picture of 2-3
ticks, from DOWN), MAX from ADAPT VBLs at 60 Hz (a VBL less at 50 Hz); map 1 at most ONE; map 4's boss
fight (ED_PH on) at most BOSS4 (F7s1; MAX when left out). The default
4,8,4,3,2 is CAD12's (the user's CAD1 and CAD2, 2026-11-28: map 1 up to 3, the other maps up to 4); 3,8,4,2 was robocop2's plain rule; 3,8,5,2 keeps the light scenes at a tick a picture (the hysteresis);
1,8,5,1 runs a tick a picture through the same code (the control build).

The Difficulty (--diff NAME, the Makefile's DIFF): every spawn list must have been made with it
(tools/spawnlist.py --diff: its .inc's DIFF); map 1's .inc, pasted into rom.inc with the blob SPN, gives
the code DIFF, ED_HP (ED-209's energy) and EB_SPD (the enemies' projectiles' speed).

A test build (--tag N) shows "TEST N" in hardware sprites (tag.inc: the text in the palette's
lightest entry over a bar in its darkest), so that a photo of a real machine tells which build it runs. (m2mk) In the
V9990 edition (--v9k) N is also msx/equ.inc's V9_TESTID (rom.inc's TAG): the number over the lives and on the turbo R's
screen, 0-99; without --tag 0, the release (no number, the test-only code left out). The image must not hold "OPLL": the MSX Pico+ firmware
then takes a Konami SCC ROM for an FM-PAC game (robocop2, 2026-10-22).

The V9990 edition's room (nf0, docs/ROM_BUDGET.md; no bank of the other blobs moves for any of it):
- (om0) a room NAME=~N whose blob had a --blobtail keeps its last bank for it: the other N - 1 are free;
- --later 5,6,7: maps that nobody plays yet. Their grids and spawn lists (M<n>, S<n>) stay out: their rows in the tables stay as they were (a
  poison build's name the marker's bank), and their banks, the rooms (NAME=~N), the far banks left out (--far -) and the guard's bank are the
  free banks, printed at the end;
- --fill NAME=file: a blob in free banks side by side, chosen here (NAME_BANK in rom.inc, the text of NAME's .inc as another blob's; its folder
  is not on the include path: what code includes from there is copied into build/rom under a name of its own);
  --fill NAME=file,FIRST,N: N banks of the file from its bank FIRST on (a head longer than the free banks side by side);
  --fill FARn=!msx/file.asm: the next far bank in one of them. --fill64: the same for what begins with 64 zero bytes: the only kind
  that the bank after blob R4S takes, since the last sound of R4S ends there (msx/sound.asm ps_refill reads them);
- --tail NAME=file: a ZX0 stream over the last 2 KiB of the effects' banks, the streams one after another with no gap (NAME_BANK, NAME_AT: its
  first byte's place, 9800h-9FFFh; NAME_LEN), for msx/v9k/v9tail.asm. It refuses a byte that is not empty and prints what is left.
- (om4s) --span NAME=FARn:file: a sound over two banks side by side, as the effects' player goes from one to the next (msx/sound.asm pr_bank: past
  B7BFh it reads on from A000h of the bank after). Its last bytes stand at the start of a bank that a room keeps for a --blobtail, empty but for that
  tail; the rest at the end of what can be played (A000h-B7BFh) of FARn, a --fill, which takes the bank before for it (what stood there takes FARn's).
  FARn's code stays under it, and may go on from B800h (ds 0B800h-$). NAME_BANK, NAME_AT: its first byte's place. NAME=file: the start of the kept bank alone.
- (ots) --behind NAME=HOST:file: sounds of the same player's, from the end of what is played of HOST's last bank on (HOST: a --fill of data) and whole through a bank of their own
  right behind it, 6,080 bytes, which HOST's place then takes with its own. NAME_BANK, NAME_AT: the first byte's place. mkrom stops when HOST's data reach there.
  (oc2) A later map that is played again without its old place: its grid and its list as --fill M<n>=.../map<n>_map.bin (which this tool has just
  written) and S<n>=.../spawn<n>.bin, so that nothing of the rounds before moves; its rows in the tables are then the played maps'.
- (oc0) --farout 13,21: far banks left out until their round comes (as --far - in their places; FAROUT13 1 in rom.inc for the code that must know), and
  --late NAME[+K]: a room (NAME=~N; +K its bank K alone) or a FARn left out, whose banks only the --fills after --then take: those before it stay where they are. A later round's
  banks go after --then, so nothing of the rounds before moves for them, and a bank brought back (its number taken out of --farout) gets its place again by itself.
- (oc0) --stream NAME=file: a ZX0 stream as --tail's (NAME_BANK, NAME_AT, NAME_LEN; read by msx/v9k/v9tail.asm), but whole in the smallest --room that holds it, in
  the order given (one more at the list's end moves none before it); in the ends of the effects' banks, after the --tails, when no room does.
  --piece NAME=file: the same for what is read as it lies at 8000h: whole in one bank of a --room, or mkrom stops.
  (ot0) --then may be given again: each opens one more part, whose --fills, --rooms and streams are placed after all of those before it (its streams also into what the rooms before
  it left), and a --late name's banks are free from the --then behind it on. A --piece brings the table beside its file (x_tab.inc of x.bin) into build/rom, as a blob does.
  --dead FILE: stretches of the far banks' code that nothing of this edition runs or reads, a line each (dead_spec below): the bank keeps every other byte where it was, a ret stands
  at the stretch's start, and the rest is a --room. --joined MAPS: a map's spawn list before its grid, in one blob M<n> and one bank (S<n> is no --fill then; msx/gameinit_far.asm).
  A --piece's file.inc goes into rom.inc behind NAME_BANK and NAME_AT. A --room in the ends of the effects' banks: SFX+n:1800; the --tails end before the first such bank.
  --room BANK+n: a bank by its number.
  --move NAME: a --blob NAME=file (or FARn=!file.asm) stands in free banks chosen here, as a --fill of the part that names it; the banks of its own place in the row, which every
  blob after it keeps, are free from the next --then on. Only its numbers change (NAME_BANK, FARn_BANK).
  --next NAME=HOST: the --fill NAME stands right behind the blob or --fill HOST (a round's own banks behind those that it shares: a table's bank is then a fixed distance away);
  no word when there is no --fill NAME.
  --join FARa=FARb (before --dead): two far banks in one: what is left of FARa's code (all of it but its --dead lines, which must reach to the bank's end) goes to the same places of FARb,
  each of which must lie in a --dead line of FARb. No byte of either moves; FARa_BANK is FARb's number, FARa's own bank is free from the next --then on, and only what is left of
  FARb's dead stretches is a --room. An entry of the two jump tables at one place: swap one of them (msx/equ.inc) with one that nobody calls.
  --sound NAME=file: a sound of msx/sound.asm's, whole in one bank as a --piece, and in what is played of it: below B800h, its last 64 bytes zeros (they are read, not heard).
  --blob NAME=~N@file: a room that keeps file's numbers (file's .inc) in rom.inc, for code that still runs and reads not a byte of what stood there.
  --room NAME[+K]:FROM[-TO][*N]: empty bytes for them (hex, 0-2000), in bank K of NAME (a blob, FARn, MAP, RAM2, SFX), to its end or up to TO; *N: over the ends (from
  FROM, 1800, on) of N banks side by side, a stream going from one to the next. mkrom stops by the room's name when a byte of it is not empty.

usage: mkrom.py <level prefix, e.g. build/conv/stage1> <cols> <asm> <out.rom> [--tag N] [--cheat [--invuln]] [--damage N] [--energy N] [--diff NAME] [--cad MAX,ADAPT,DOWN,ONE[,BOSS4]] [--blob NAME=file ...] [--ram2 asm] [--ramx asm] [--far asm ...] [--snd asm] [--sfx blob] [--blobhi NAME=file ...] [--en2 MAPS] [--m27 MAPS] [--map N=prefix ...] [--lab N]
(the prefix's .til, .map and .pal come from tools/msxlevel.py; z80asm assembles the code)
"""
from __future__ import annotations

import json
import os
import struct
import subprocess
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from msxgrade import DEFAULT as GRADE_DEFAULT, GRADES, grade_pal  # noqa: E402
import m27  # noqa: E402
import convsets  # noqa: E402
import spawnlist  # noqa: E402
import sprblob  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parent / "v9k"))
import rul4  # noqa: E402

BANK = 0x2000
FONT = {  # 5x7 glyphs, one byte a line, bit 4 = the left column
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04], "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E], " ": [0] * 7,
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E], "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F], "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02], "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E], "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E], "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
}


def crates_inc(prefix: Path, out: Path, ground=None) -> None:
    """msx/crates.asm's data from tools/msxlevel.py's <prefix>.crates: each stack's record (CRS_LEN 40:
    its cells' box, its crates' bits, the pickup's type, the centres, the points, the tiles by state)."""
    src = prefix.with_suffix(".crates")
    stacks = []
    if src.exists():
        for line in src.read_text().splitlines():
            f = line.split()
            if f[0] == "stack":
                stacks.append({"box": [int(v) for v in f[1:5]], "objs": {}, "states": {}})
            elif f[0] == "crate":
                bit, x, y, t, pts = (int(v) for v in f[1:6])
                stacks[-1]["objs"][bit] = (x, y, t, pts)
            elif f[0] == "state":
                stacks[-1]["states"][int(f[1])] = [int(v) for v in f[2:]]
    lines = [f"; generated by tools/mkrom.py from {src.name}: msx/crates.asm's stacks", f"CR_N:      equ {len(stacks)}",
             "cr_data:"]
    for k, st in enumerate(stacks):
        c0, r0, nc, nr = st["box"]
        o = st["objs"]
        mask = sum(b for b in o if b < 4)
        ptype = o[4][2] if 4 in o else 0xFF
        ctr = [o.get(b, (0, 0, 0, 0)) for b in (1, 2, 4)]
        first = min(st["states"])
        lines += [f"        db {c0},{r0},{nc},{nr},{mask},{ptype}",
                  "        dw " + ",".join(f"{c[0]},{c[1]}" for c in ctr),
                  "        dw " + ",".join(f"0{c[3]:04X}h" for c in ctr),  # (BCD)
                  "        dw " + ",".join(f"cr_t{k}_{s if s in st['states'] else first}" for s in range(8))]
    for k, st in enumerate(stacks):
        c0, r0, nc, nr = st["box"]
        for s, ts in sorted(st["states"].items()):   # (each cell's ground with it: the map's words carry it)
            ts = [ground(t, c0 + i % nc, r0 + i // nc) if ground else t for i, t in enumerate(ts)]
            lines.append(f"cr_t{k}_{s}: dw " + ",".join(str(t) for t in ts))
    out.write_text("\n".join(lines) + "\n")


ZERO_OK = {"BB_X2",                                    # (BM3b: tools/msxbomb.py, the burst's first picture in its strip)
           "CP_CAB", "CAB_B",                         # (F8c: msx/crane.asm, tools/msxcrane.py: its first piece, its box's bottom)
           "VP_BODY", "VP_BODY1", "TAGSPR", "B4P_BODY_0", "V9K", "D4_ON", "CROWDS",         # the labels whose value 0 is meant (the check after the assembly)
           "P5BB",                                    # (PR5: msx/equ.inc, LAB 55 only: PR6's black box off)
           "OPL_BAL", "OP_LVL", "OPL_UP",             # (LV1, FX1: msx/equ.inc: the OPL4's music at the chip's level; OPL_UP 0 with OPL_BAL 1)
           "V9_TESTID",                               # (m2mk: msx/equ.inc, TAG's: 0 in an untagged build, the release)
           "FAROUT13", "FAROUT21",                    # (oc0: FAROUTS below: 0 when the bank is in the ROM)
    "AN_B0_38", "AN_COL", "AN_R0", "DR_ON", "FV_LO", "HC_BLANK", "HUD_P5", "HUD_POW_X", "RSPR0", "SPR0", "TAG",
    "CHEAT", "INVULN", "M6_ON", "M7_ON", "SCCFX_ON", "LAB", "THUG100", "MAGNETS", "MG_SLIDE", "PC_MAPS", "PC_R8MAPS", "M5_CAP", "RBV", "CR2W", "CR2T", "CR2V", "CR5F", "CR6F", "CR6W", "SO_TYPE", "DFL_ON", "DF_R0", "DF_C0F", "PCK_R",
    "VS_H1Y",                                          # (b6h: the riders' strip's first home, line 0: tools/msxvan.py)
    "BN_BG", "GUN0_X",                                 # (F6: the bonus's screen first in its blob, the gun's atlas x)
    "STZ_0", "BPZ_0", "ENZ_0", "BN_TAB", "BN_BOX",     # (R6, tools/zxpics.py: a packed blob's first stream; BON's tables
}                                                      #  plain at its packed blob's start)

SD_MAX = 16                     # maps 2-7's solids: objects a map at most (msx/solids.asm, SD_MAX)
SD_CAP = SD_MAX + 1             # (PACE2) their slots, the rifle sniper's drop's kept one too (msx/ram.inc SD_CAP)
SO_ROM = 11                     # an object's bytes in the blob (msx/solids.asm SO_*)
SC_LEN = 12                     # a cell's
SD_GROUND = {6: (16, 16), 7: (16, 16), 8: (16, 16), 9: (16, 16), 0x0A: (16, 16), 0x0B: (16, 16), 0x0C: (12, 24),
             0x0D: (8, 56)}
# the ground boxes' halves (solid_ground_boxes $1D08, REA: types 6-$B 16 x 16, $C 12 x 24, $D 8 x 56, 0-5 none);
# F10a2 added 8 (map 5's crate 8s: walk1's player stands on them, ticks 266-276), 9 and $D (no map's yet); F7t2d
# added $A (map 4's crate on the girders at x 1328, beside the $B at 1424: the table's words $10, $10)


PB_LEN = 16                     # a scenery piece's record (msx/pieces.asm PB_*)
PC_VMAX = 5                     # the pieces a view may hold (msx/ram.inc PC_VMAX)
PC_FF = 16                      # the FFh bytes before a pieces' blob (msx/pieces.asm pq_ff)


PC_TAB = 26                     # a shape's table: for each shift s 0-7 its bank (from the blob's) and offset (word),
                                # then its spans' offset from the count (F8a2, msx/pieces.asm pq_opq)
PC_GMAX = 24                    # a shape's 8-line groups at most (msx/pieces.asm PF_SP: 2 bytes each in the frame)
PC_BANKS = 12                   # the banks a map's pieces may take (F8a: map 3's flights take 9)


def pieces_blob(path: Path, onebit: bool = False) -> bytes:
    """A map's scenery pieces in front of the sprites (tools/levelprops.py's .pieces; F5's b5, b5b, F8a: msx/pieces.asm):
    their count, a record each by x (world x of the first column and of the column after the last, world y of
    the first row and of the row after the last, rows, bytes a row, its shape's table's offset from the count, the
    last column + 1 of the pieces up to it, a shift's strips' bytes: little-endian words), the shapes' tables, then
    the strips. A piece's strips (b5b: no shift at run time): for each shift s 0-7 and each byte column j -1 .. wb - 1,
    its rows' keep bytes (the inverse of the opaque bits) of the row shifted right by s: a sprite byte at dx = 8 k + s
    from the piece's first column keeps strip (s, k) (msx/pieces.asm pq_and). F8a: pieces of the same shape (the
    same bytes, rows and opaque bits: map 3's four mirrored flights) share their strips through one table, PC_TAB
    bytes (each shift's bank, counted from the blob's, and its strips' offset from the count in that bank). A shift's
    strips lie in one bank; when they do not all fit the blob's bank they go on in banks of their own, each one
    starting as the blob's does (PC_FF bytes FFh, the strips at the count's address: the blob then starts a bank).
    No view of the sprite plane's 288 columns (x -32..255) and the play field's lines with 16 more each side (232)
    may meet more than PC_VMAX of them (x_pc_mask keeps that many). (TRX1) onebit: the 1-bit strips of FAR24's
    copy (the turbo R's map 3): the blob holds the count, the records, the tables and the spans only, each shape's
    table entries all (k, 0); returned with each shape's strips (its columns j 0 .. wb - 1, h opaque bytes each), which
    main puts into far banks' tails (msx/pieces.asm p1_keys: p1_shp; the shifts made at run time)."""
    ps = []
    for line in path.read_text().splitlines():
        _, x0, y0, wb, h, hx = line.split()
        x0, y0, wb, h = int(x0), int(y0), int(wb), int(h)
        m = bytes.fromhex(hx)
        if len(m) != wb * h or not 0 < wb <= 30 or not 0 < h <= 255 or x0 % 8:
            raise ValueError(f"{path}: a piece at {x0},{y0} is not {wb} x {h} bytes on an 8-px column")
        ps.append((x0, y0, wb, h, m))
    for vx in range(min(p[0] for p in ps) - 288, max(p[0] + 8 * p[2] for p in ps) + 8, 8):
        for vy in range(min(p[1] for p in ps) - 232, max(p[1] + p[3] for p in ps) + 8, 8):
            n = sum(1 for x0, y0, wb, h, _ in ps
                    if x0 < vx + 288 and x0 + 8 * wb > vx and y0 < vy + 232 and y0 + h > vy)
            if n > PC_VMAX:
                raise ValueError(f"{path}: {n} pieces meet the view at {vx},{vy} (msx/ram.inc PC_VMAX {PC_VMAX})")
    ps.sort(key=lambda p: p[0])                 # (by x: x_pc_mask's scan stops at the first right of the view)
    shapes = []                                 # (wb, h, m) in their first piece's order
    for _, _, wb, h, m in ps:
        if (wb, h, m) not in shapes:
            shapes.append((wb, h, m))
    spans = []                                  # (F8a2) each shape's 8-line groups: the first opaque column and
    for wb, h, m in shapes:                     # the last + 1 (pixels from its first column; none: 255, 0)
        if (h + 7) // 8 > PC_GMAX:
            raise ValueError(f"{path}: a piece of {h} rows: more than {PC_GMAX} groups of 8 (msx/pieces.asm PF_SP)")
        sp = bytearray()
        for g in range(0, h, 8):
            cols = [8 * j + b for r in range(g, min(h, g + 8)) for j in range(wb) for b in range(8)
                    if m[r * wb + j] & (0x80 >> b)]
            sp += bytes((min(cols), max(cols) + 1)) if cols else bytes((255, 0))
        spans.append(bytes(sp))
    head = 1 + PB_LEN * len(ps) + PC_TAB * len(shapes) + sum(len(sp) for sp in spans)
    if onebit:
        out = bytearray([0xFF] * PC_FF)
        out.append(len(ps))
        mx1 = 0
        for x0, y0, wb, h, m in ps:
            mx1 = max(mx1, x0 + 8 * wb)
            k = shapes.index((wb, h, m))
            out += struct.pack("<HHHHBBHHH", x0, x0 + 8 * wb, y0, y0 + h, h, wb, 1 + PB_LEN * len(ps) + PC_TAB * k,
                               mx1, wb * h)
        for k in range(len(shapes)):
            out += struct.pack("<BH", k, 0) * 8
            out += struct.pack("<H", 1 + PB_LEN * len(ps) + PC_TAB * len(shapes) + sum(len(sp) for sp in spans[:k]))
        for sp in spans:
            out += sp
        return bytes(out), [bytes(m[r * wb + j] for j in range(wb) for r in range(h)) for wb, h, m in shapes]
    blocks = []                                 # (shape, s, the shift's strips)
    for k, (wb, h, m) in enumerate(shapes):
        for s in range(8):
            b = bytearray()
            for j in range(-1, wb):
                for r in range(h):
                    row = m[r * wb:(r + 1) * wb]
                    a = row[j] if 0 <= j < wb else 0
                    c = row[j + 1] if 0 <= j + 1 < wb else 0
                    b.append(~((a << s) | (c >> (8 - s))) & 0xFF)
            blocks.append((k, s, bytes(b)))
    room = BANK - PC_FF
    if max(len(b) for *_, b in blocks) > room:
        raise ValueError(f"{path}: a shift's strips are more than a bank")
    fill = [head]                               # each bank's bytes from the count on; first fit, the largest first
    place = {}
    for k, s, b in sorted(blocks, key=lambda t: -len(t[2])):
        for i, used in enumerate(fill):
            if used + len(b) <= room:
                break
        else:
            i = len(fill)
            fill.append(0)
        place[(k, s)] = (i, fill[i])
        fill[i] += len(b)
    if len(fill) > PC_BANKS:
        raise ValueError(f"{path}: the pieces' blob takes {len(fill)} banks, more than {PC_BANKS}")
    banks = [bytearray([0xFF] * PC_FF) for _ in fill]
    out = banks[0]
    out.append(len(ps))
    mx1 = 0
    for x0, y0, wb, h, m in ps:
        mx1 = max(mx1, x0 + 8 * wb)             # (the last column + 1 of the pieces up to it: its start)
        k = shapes.index((wb, h, m))
        out += struct.pack("<HHHHBBHHH", x0, x0 + 8 * wb, y0, y0 + h, h, wb, 1 + PB_LEN * len(ps) + PC_TAB * k,
                           mx1, (wb + 1) * h)
    for k in range(len(shapes)):
        for s in range(8):
            i, off = place[(k, s)]
            out += struct.pack("<BH", i, off)
        out += struct.pack("<H", 1 + PB_LEN * len(ps) + PC_TAB * len(shapes) + sum(len(sp) for sp in spans[:k]))
    for sp in spans:
        out += sp
    for (k, s), (i, off) in sorted(place.items(), key=lambda t: t[1]):
        b = next(bb for kk, ss, bb in blocks if (kk, ss) == (k, s))
        if len(banks[i]) != PC_FF + off:
            raise ValueError(f"{path}: the pieces' strips out of place")
        banks[i] += b
    if len(banks) == 1:
        return bytes(banks[0])
    return b"".join(bytes(bk) + bytes(BANK - len(bk)) for bk in banks[:-1]) + bytes(banks[-1])


def solids_blob(path: Path, mrows: int) -> bytes:
    """Maps 2-7's solids (tools/msxlevel.py's .solids; F5's b4b, msx/solids.asm): the objects' count, the
    cells' count, the objects (type, kind, next, the ground box's half width and height, x, y, the points
    as a BCD word), the cells (column, row, k1, k2: FFh none, a bar's cell 80h + its index from the bar's
    top; its tiles, words: one object absent, present (by its state: an animated scenery's frames 0-3); two none, k1, k2, both; a bar's background, foot,
    shaft; an animated scenery's four frames), then each map row's first cell (FFh: none), the cells sorted by row and column."""
    objs, cells, ffs = [], [], []
    ffc: dict = {}                              # (F10b4) each fighter's cells: place j -> (own tile, run's first)
    for line in path.read_text().splitlines():
        f = line.split()
        if f[0] == "ff":                        # (F10b) a fixed fighter: i type variant x y trigger x, y energy
            ffs.append([int(v) for v in f[1:]])
        elif f[0] == "obj":
            objs.append([int(v) for v in f[1:]])
        elif f[0] == "cell":
            cells.append([int(v) for v in f[1:5]] + [int(v) for v in f[5:]])
    if len(objs) > SD_MAX or len(cells) > 255:
        raise SystemExit(f"{path}: {len(objs)} objects (SD_MAX {SD_MAX}), {len(cells)} cells (255)")
    out = bytearray([len(objs), len(cells)])
    for i, (t, x, y, pts, nxt, kind) in enumerate(objs):
        gw, gh = (8, 0) if kind == 2 else SD_GROUND.get(t, (0, 0))
        if kind == 3:                           # (F7t1) the animated scenery: no ground; y 0 keeps x_sd_init's rows
            y = 0                               # (a bar's rule) to row 0, never probed; (F10a2) for points (it has
            cs = [c[0] for c in cells if i in (c[2], c[3])]     # none) its cells' first and last map column (msx/
            pts = min(cs) | max(cs) << 8 if cs else 0xFF00      # far10.asm xan_far: no redraw off every page)
        if kind == 5:                           # (F10b) the fixed fighters: no ground, no state of its own (y 0
            y, pts = 0, 0                       # as the animated scenery's)
        if kind == 4:                           # (F7t2a2) a press: half width 40, no box until msx/press.asm sets
            gw, gh, y = 40, 0, y + 37           # it (y - 4, 4); y + 37: x_sd_init's rows over its travel (y - 9
                                                # to y + 84, half 47: map rows 25-31 for both of map 4's)
        out += struct.pack("<BBBBBHHH", t, kind, nxt & 255, gw, gh, x, y, pts)
    rix = [255] * mrows
    cb = bytearray()                            # (PACE2) the cells' bytes (12 each: msx/solids.asm SC_LEN)
    for i, (c, r, k1, k2, *ts) in enumerate(cells):
        if rix[r] == 255:
            rix[r] = i
        if k2 >= 64:                            # (F10b) a fixed fighter's cell: 40h + the fighter; its words the
            i = k2 - 64                         # map's own tile, its run's first, its place in the column (from
            p = (ffs[i][4] - 15 - 256) // 16 - r     # the lowest, at y - 15), 0 (msx/ramx.asm sd_hook); (M6b4b) the
            j = FF_PLACE(ffs[i][1], p)              # place by type (tools/levelprops.py fighter_place), ff_ctab by p
            if i > 63 or not 0 <= p < FF_NCELLS.get(ffs[i][1], 0) or len(ts) != 2:
                raise SystemExit(f"{path}: fighter cell {c},{r}: fighter {i}, cell {p}, {len(ts)} tiles")
            ffc.setdefault(i, {})[p] = (ts[0], ts[1])
            k2, ts = 0x40 | i, ts + [j]
        if objs[k1][5] == 2:                     # a bar's cell: its index from the bar's top (its frame 1's
            k2 = 0x80 | (r - (objs[k1][2] - 55 - 256) // 16)    # cell, y - 55)
        cb += struct.pack("<BBBB", c, r, k1, k2 & 255) + b"".join(struct.pack("<H", t) for t in (ts + [0] * 4)[:4])
    if [(c[1], c[0]) for c in cells] != sorted((c[1], c[0]) for c in cells):
        raise SystemExit(f"{path}: the cells not sorted by row and column")
    # (PACE2, B3) before the cells, SD_CAP pairs: each slot's cells' range for the redraw walk, its first cell and
    # its end (msx/solids.asm sdf_rng; 0, 0: none, the slots past the map's objects too). The check: no cell outside
    # a range passes sdf1's test for that slot (k1 or k2 equal to it), so the walk copies the same cells
    keys = [(cb[12 * k + 2], cb[12 * k + 3]) for k in range(len(cells))]     # (k1, k2 as the ROM holds them)
    rng = bytearray()
    for o in range(SD_CAP):
        mine = [k for k, kk in enumerate(keys) if o in kk]
        first, end = (mine[0], mine[-1] + 1) if mine else (0, 0)
        bad = [k for k, kk in enumerate(keys) if o in kk and not first <= k < end]
        if bad or end > 255:
            raise SystemExit(f"{path}: object {o}'s cells {bad} outside its range {first}-{end}")
        rng += bytes([first, end])
    FF_MAPS[path] = ffs
    FF_CELLS[path] = ffc
    return bytes(out + rng + cb + bytes(rix))


FF_MAPS: dict = {}                              # (F10b) solids_blob's fixed fighters by .solids file
FF_CELLS: dict = {}                             # (F10b4) and their cells' tiles (msx/far23.asm x_ff_job)
FF_CSTEP = 20                                   # a fighter's cells in ff_ct<m>: five places x (own tile, run's first)
FF_CLASS = {0x1F: 1, 0x17: 0, 0x18: 0}          # their difficulty_class ($5ED0, REA): the turret 1, the spike 0, the laser 0
FF_NCELLS = {0x1F: 1, 0x17: 5, 0x18: 7}         # (M6b4b) their cells (tools/levelprops.py FIGHTER_CELLS); with map 6
                                                # in (M6_ON 1) ff_ct<m> holds each fighter's own cells only


def FF_PLACE(t: int, p: int) -> int:
    """(M6b4b) tools/levelprops.py fighter_place: the laser's top cell (p 6) place 0, its six below 1; else p."""
    return (0 if p == 6 else 1) if t == 0x18 else p
FF_ROM = 13                                     # a fighter's bytes in ff_tab.inc (msx/far23.asm FR_*)


def ff_walk(ffs: list, spawns: bytes) -> list:
    """(ot4) the arcade walks one list for everybody, and a record whose trigger is out of the view holds all behind it. The fixed fighters stand in a table of
    their own: each with the height at which the walk comes to it, the least trigger y up to its own (round 9: the turrets and beams of the fourth floor stand
    behind three thugs whose trigger is 8 px higher). FFS: solids_blob's rows, SPAWNS: the map's list (tools/spawnlist.py pack)"""
    from spawnlist import SPAWN_LEN
    rows = [spawns[k:k + SPAWN_LEN] for k in range(0, len(spawns), SPAWN_LEN)]
    word = lambda r, k: r[k] | r[k + 1] << 8
    at = {(r[0], word(r, 6), word(r, 8)): k for k, r in enumerate(rows) if r[0] in FF_NCELLS}
    for f in ffs:
        if (f[1], f[3], f[4]) not in at:
            raise SystemExit(f"fighter {f[0]} (${f[1]:02X} at {f[3]}, {f[4]}) is not in the map's list")
    return [(*f[:6], min(word(r, 4) for r in rows[:at[f[1], f[3], f[4]] + 1]), f[7]) for f in ffs]


def ff_table(by_map: dict, diff: str | None, cells_by_map: dict | None = None, ff_max: int = 13) -> str:
    """(F10b) ff_tab.inc (msx/far23.asm): by map 2-7 a word, its fighters' table (0: none); a table: the count, then
    each fighter's type, variant, x, y, trigger x, trigger y (words), its energy by the Difficulty (energy_by_difficulty
    $5E18 by its class), its first column (x - 7) / 16 - 16 and its column's top row (y - 15) / 16 - 16 less its cells
    (the turret 1, the spike 5). (F10b4) ff_ctab: by map 2-7 a word, its fighters' cells (0: none): FF_CSTEP bytes a
    fighter, its places 0-4 from the lowest cell up, each the map's own tile and its run's first (words; 0 past its
    cells), the solids blob's own words (msx/far23.asm x_ff_job draws them without walking the blob)."""
    from spawnlist import energy_by_difficulty
    lines = ["; generated by tools/mkrom.py (F10b): the fixed fighters ($1F, $17) by map 2-7 (msx/far23.asm)",
             f"FF_ROM:    equ {FF_ROM}", "ff_tab:"]
    lines += [f"        dw {'ff_m%d' % m if by_map.get(m) else 0}" for m in range(2, 8)]
    for m in range(2, 8):
        if not by_map.get(m):
            continue
        if len(by_map[m]) > ff_max:             # (msx/ram.inc FF_MAX: 13, M6b3's stream 40 with map 6 in)
            raise SystemExit(f"map {m}: {len(by_map[m])} fixed fighters (FF_MAX {ff_max})")
        lines.append(f"ff_m{m}:  db {len(by_map[m])}")
        for i, t, v, x, y, tx, ty, e in by_map[m]:
            en = energy_by_difficulty(FF_CLASS[t], e, diff or "normal")
            lines.append(f"        db {t}, {v}\n        dw {x}, {y}, {tx}, {ty}\n        db {en}, "
                         f"{(x - 7 - 256) // 16}, {(y - 15 - 256) // 16 - FF_NCELLS[t] + 1}")
    packed = ff_max > 13                        # (M6b4b) M6_ON 1 (map 6 in): each fighter's cells packed, FF_NCELLS[t]
    lines += [f"FF_CSTEP:  equ {FF_CSTEP}", "ff_ctab:"]      # places (msx/fighters.inc fwn2 steps by type)
    lines += [f"        dw {'ff_ct%d' % m if by_map.get(m) else 0}" for m in range(2, 8)]
    for m in range(2, 8):
        if not by_map.get(m):
            continue
        cm = (cells_by_map or {}).get(m, {})
        lines.append(f"ff_ct{m}:")
        for i, (_, t, *_r) in enumerate(by_map[m]):
            n = FF_NCELLS[t]
            got = cm.get(i, {})
            if sorted(got) != list(range(n)):
                raise SystemExit(f"map {m}: fighter {i} (${t:02X}) has cells at places {sorted(got)}, not 0-{n - 1}")
            words = [w for j in range(n if packed else 5) for w in (got.get(j, (0, 0)))]
            lines.append("        dw " + ", ".join(str(w) for w in words))
    return "\n".join(lines) + "\n"


def tag_patterns(text: str) -> bytes:
    """Eight characters in four 16x16 sprite patterns, two 8-pixel cells each (5x7 glyphs at the
    cells' top left, rows 4-10): "TEST n" and, in the fourth, RoboCop's energy (msx/game.asm
    rewrites it as it changes). A 16x16 pattern is the left half's 16 rows, then the right's."""
    text = text.ljust(8)[:8]
    out = bytearray()
    for k in range(4):
        for half in (0, 1):
            glyph = FONT[text[2 * k + half]]
            rows = [0] * 4 + [g << 3 for g in glyph] + [0] * 5
            out += bytes(rows)
    return bytes(out)


def lightest_darkest(pal: bytes) -> tuple[int, int]:
    """The palette's lightest and darkest entries (V9938 format: R<<4 | B, G), by luma."""
    luma = []
    for i in range(16):
        r, b, g = (pal[2 * i] >> 4) & 7, pal[2 * i] & 7, pal[2 * i + 1] & 7
        luma.append(0.299 * r + 0.587 * g + 0.114 * b)
    return max(range(16), key=luma.__getitem__), min(range(16), key=luma.__getitem__)
CODE_BANKS = 2
ROM_MIN = 128 * 1024
SND_BANK = 0x3F                 # (ROOM1) msx/equ.inc's SND_BANK, the sound's bank: the far banks keep below it or go
                                # after the blobs (checked against the labels)
SFX_BANK = 64                   # the effects' PCM, past the sound's bank 3Fh
GUARD_AT = 0x1FF0               # msx/guard.asm rom_guard's tag at GUARD_BANK's 1FF0h (a 2 MB image)
POISON_TAG = b"M2A POISON BANK "           # (m2a) the poison build's marker (--poison)
GUARD_BANK = 254               # (M2MFR) not the last bank: OPFXSD 1.18 (MegaFlashROM SCC+ SD) loads 255 banks
GUARD_TAG = b"RCABANK\xff"
FAROUTS = (13, 21)              # (oc0) the far banks that --farout may name and the code asks about (FAROUT13, FAROUT21 in rom.inc)
TILE_END = 0xE000      # the tile cache (VRAM 10000h on) must end below the sprite tables at 1E000h


def anim_part(path: Path):
    """An .anim file: its box (col, row, cols, rows, ticks, phases), its phases' bytes, and the rows
    and bytes that differ between them (r0, r1, b0, b1)."""
    lines = path.read_text().split()
    box = tuple(int(v) for v in lines[:6])
    if box[2:4] != (1, 1):
        raise SystemExit(f"{path}: one cell only for now ({box[2]} x {box[3]})")
    ph = [bytes.fromhex(h) for h in lines[6:6 + box[5]]]
    diff = [(r, b) for r in range(16) for b in range(8) if len({p[r * 8 + b] for p in ph}) > 1]
    return box, ph, (min(r for r, _ in diff), max(r for r, _ in diff),
                     min(b for _, b in diff), max(b for _, b in diff))


def anim_inc(prefix: Path, cols: int, ground=None) -> tuple[list[str], str]:
    """The equates and data of a prop's animated cell (tools/msxlevel.py's .anim and .anim58;
    msx/props.asm): the rows and bytes its phases change, each VDP's phases' bytes there; and the
    V9958's map patch (.v58: its own cells, msx/scroll.asm's map_load)."""
    patch = prefix.with_suffix(".v58")
    cells = [tuple(int(v) for v in l.split()) for l in patch.read_text().splitlines()] if patch.exists() else []
    if len(cells) > 255:
        raise SystemExit(f"{patch}: {len(cells)} cells, 255 at most")
    db = "map58:     ; the V9958's own map cells: their count, then each one's offset in MAPRAM and tile\n"
    db += f"        db {len(cells)}\n" + "".join(f"        dw {2 * (r * cols + c)},{ground(t, c, r) if ground else t}\n"
                                          for c, r, t in cells)
    a38 = prefix.with_suffix(".anim")
    if not a38.exists():
        return ["AN_ON:      equ 0"], db + "an_data38:\nan_data58:\n"
    box, ph38, ph58, (r0, nr, nb, b38, b58) = anim_box(prefix)
    eq = ["AN_ON:      equ 1", f"AN_COL:     equ {box[0]}", f"AN_ROW:     equ {box[1]}", f"AN_TICKS:   equ {box[4]}",
          f"AN_PH:      equ {box[5]}", f"AN_R0:      equ {r0}", f"AN_NR:      equ {nr}", f"AN_NB:      equ {nb}",
          f"AN_B0_38:   equ {b38}", f"AN_B0_58:   equ {b58}"]
    db += anim_rows(("an_data38", "an_data58"), ph38, ph58, (r0, nr, nb, b38, b58))
    return eq, db


def anim_box(prefix: Path):
    """A prop's animated cell: its box (col, row, cols, rows, ticks, phases), each VDP's phases, and the
    rows and bytes they change (r0, rows, bytes, the V9938's first byte, the V9958's)."""
    a38, a58 = prefix.with_suffix(".anim"), prefix.with_suffix(".anim58")
    box, ph38, d38 = anim_part(a38)
    box58, ph58, d58 = anim_part(a58) if a58.exists() else (box, ph38, d38)
    if box58 != box:
        raise SystemExit(f"{a58}: another cell or timing than {a38}")
    r0, r1 = min(d38[0], d58[0]), max(d38[1], d58[1])
    nb = max(d38[3] - d38[2], d58[3] - d58[2]) + 1
    return box, ph38, ph58, (r0, r1 - r0 + 1, nb, min(d38[2], 8 - nb), min(d58[2], 8 - nb))


def anim_rows(names, ph38, ph58, part) -> str:
    """Each VDP's phases' changed rows and bytes (msx/props.asm reads AN_NR x AN_NB bytes a phase)."""
    r0, nr, nb, b38, b58 = part
    rows = ["".join("        db " + ",".join(str(p[r * 8 + b]) for b in range(b0, b0 + nb)) + "\n"
                    for p in ph for r in range(r0, r0 + nr)) for ph, b0 in ((ph38, b38), (ph58, b58))]
    if rows[0] == rows[1]:                      # (F7u: the same bytes for both VDPs are kept once: FAR2's room)
        return f"{names[0]}:\n{names[1]}:\n" + rows[0]
    return f"{names[0]}:\n" + rows[0] + f"{names[1]}:\n" + rows[1]


def car_inc(prefix: Path, cars: dict) -> str:
    """anim.inc's per-map part (msx/gameinit_far.asm an_init, map_load): each map's police car with stage
    1's rules (map 1's own data above), its light's phases for each VDP and the V9958's row patch (the
    rows' words pointed at their copies with the car's own cells), and an_tab by map 1-7: the light's
    map row (0: none), each VDP's phases, the patch (0: none). A car's light must be map 1's cell (its
    box, rows, bytes and timing) on the same ring row (msx/props.asm writes AN_ROW's page line)."""
    db, tab = "", []
    one = None
    if prefix.with_suffix(".anim").exists():
        one = anim_box(prefix)
        tab.append(f"        db {one[0][1]}\n        dw an_data38, an_data58, 0\n")
    else:
        tab.append("        db 0\n        dw 0, 0, 0\n")
    for num in range(2, 8):
        if num not in cars:
            tab.append("        db 0\n        dw 0, 0, 0\n")
            continue
        mprefix, patch = cars[num]
        box, ph38, ph58, part = anim_box(mprefix)
        if one is None or box[0] != one[0][0] or box[2:] != one[0][2:] or part != one[3] or box[1] & 15 != one[0][1] & 15:
            raise SystemExit(f"{mprefix}: its light is not map 1's cell on map 1's ring row ({box}, {part})")
        if box[1] < 1 or box[1] > 255:
            raise SystemExit(f"{mprefix}: the light's row {box[1]}")
        db += anim_rows((f"an38_{num}", f"an58_{num}"), ph38, ph58, part)
        db += f"rw58_{num}:  ; the V9958's rows: their count, then each one's offset in the row table and word\n"
        db += f"        db {len(patch)}\n" + "".join(f"        dw {2 * r},{w}\n" for r, w in patch)
        tab.append(f"        db {box[1]}\n        dw an38_{num}, an58_{num}, rw58_{num}\n")
    return db + "an_tab:     ; by map 1-7: the light's map row (0: no car), each VDP's phases, the V9958's row patch\n" + "".join(tab)


def spawn_records(path: Path, diff: str | None = None) -> int:
    """A spawn list (tools/spawnlist.py --inc: <name>.bin and <name>.inc beside it): its records, after
    checking that it is in the engine's format (spawnlist.SPAWN_LEN bytes a record, msx/enemies.asm
    sp_rec): a list made by an older spawnlist.py (14 bytes a record up to F5a's a6) is refused, its
    size alone could pass (68 x 14 = 56 x 17). With diff (--diff), a list made on another Difficulty
    (its .inc's DIFF) or without one is refused too: its energies are another setting's."""
    inc = path.with_suffix(".inc")
    eq = {}
    if inc.exists():
        for line in inc.read_text().splitlines():
            name, _, val = line.partition(":")
            if val.strip().startswith("equ"):
                eq[name.strip()] = int(val.split()[1])
    n, size = eq.get("SPAWN_N"), path.stat().st_size
    if eq.get("SPAWN_LEN") != spawnlist.SPAWN_LEN or n is None or size != n * spawnlist.SPAWN_LEN or n > 255:
        raise ValueError(f"{path}: not tools/spawnlist.py's list of {spawnlist.SPAWN_LEN}-byte records "
                         f"({inc.name}: SPAWN_LEN {eq.get('SPAWN_LEN')}, SPAWN_N {n}; {size} bytes): make it again "
                         f"(make rom does)")
    if diff is not None and (eq.get("DIFF") != spawnlist.DIFFS.index(diff) or "ED_HP" not in eq or "EB_SPD" not in eq):
        made = spawnlist.DIFFS[eq["DIFF"]] if eq.get("DIFF") in range(4) else "none"
        raise ValueError(f"{path}: made with the Difficulty {made}, not {diff}: make it again (make rom DIFF={diff} does)")
    return n


def strips(til: bytes) -> bytes:
    """Tiles (128 bytes each, 8 bytes a line) reordered into VRAM strips of 16 tiles."""
    n = len(til) // 128
    out = bytearray()
    for s in range((n + 15) // 16):
        for line in range(16):
            for t in range(16):
                k = s * 16 + t
                out += til[k * 128 + line * 8:k * 128 + line * 8 + 8] if k < n else bytes(8)
    return bytes(out)


TAIL_AT = 0x1800                # (nf0) the effects' banks' last 2 KiB (--tail): only A000h-B7FFh of such a bank can be played


def later_room(out: Path, name: str, path: Path) -> Path:
    """(nf0) --later: zeros in as many banks as the blob takes, so that the blobs after it keep their banks (the last bank's
    end stays a --blobtail's: one byte of it only)."""
    n = (path.stat().st_size + BANK - 1) // BANK
    room = out.parent / f"later_{name.lower()}.bin"
    room.write_bytes(bytes((n - 1) * BANK + 1))
    return room


def bank_runs(banks) -> list[tuple[int, int]]:
    """the banks as runs side by side: (first, how many)"""
    runs: list[list[int]] = []
    for b in sorted(banks):
        if runs and b == runs[-1][0] + runs[-1][1]:
            runs[-1][1] += 1
        else:
            runs.append([b, 1])
    return [(b, n) for b, n in runs]


def runs_text(banks) -> str:
    return ", ".join(f"{b}-{b + n - 1}" if n > 1 else str(b) for b, n in bank_runs(banks)) or "none"


SFX_NEW = 6080                  # (om4s) a bank's bytes that an effect plays, A000h-B7BFh (msx/sound.asm BANK_NEW)
SFX_PAD = 64                    # (nf0) the zero bytes a sound ends with: msx/sound.asm ps_refill may read them in the next bank


def place_fills(items, free, holed=frozenset(), short={}):
    """(nf0) --fill, --fill64: {name: its first bank} for items (name, bytes, whether it begins with SFX_PAD zeros), the
    largest first, each at the start of the shortest run of free banks that holds it; and the banks left. A bank of holed (its first
    SFX_PAD bytes must stay 0) takes only an item that begins with zeros, which goes there first. A bank of short ({bank: the bytes it holds})
    takes an item of one bank that is no longer: data before any whole bank, code (1 byte here, its own length is checked once assembled)
    as the last choice.
    ValueError when one has no run."""
    left, at = set(free), {}
    for name, size, zeros in sorted(items, key=lambda t: (-t[1], not t[2])):
        n = max(1, (size + BANK - 1) // BANK)
        whole = left - holed - set(short)
        fit = [(0, 1, b) for b in left & holed if zeros and n == 1] + [(1, k, b) for b, k in bank_runs(whole) if k >= n]
        fit += [(0 if size > 1 else 2, 1, b) for b in left & set(short) if size <= short[b]]
        if not fit:
            raise ValueError(f"--fill {name}: {size} bytes, {n} banks side by side; the free ones are {runs_text(whole)}")
        at[name] = min(fit)[2]
        left -= set(range(at[name], at[name] + n))
    return at, left


def place_next(item, host: str, at, free):
    """(ot0) --next: the banks of ITEM (name, bytes, _) right behind those of HOST, which AT ({name: (its first bank, bytes)}) has. ValueError when one of them is not free"""
    name, size = item[:2]
    if host not in at:
        raise ValueError(f"--next {name}={host}: no blob or --fill of the name {host} has its place by then")
    first = at[host][0] + (at[host][1] + BANK - 1) // BANK
    want = range(first, first + max(1, (size + BANK - 1) // BANK))
    if not set(want) <= set(free):
        raise ValueError(f"--next {name}={host}: banks {want[0]}-{want[-1]} are not free ({', '.join(str(b) for b in want if b not in free)})")
    return want


def place_tails(items, first: int, banks: int):
    """(nf0) --tail: {name: (bank, the offset in it, bytes)} for items (name, bytes), one after another over the last 2 KiB
    (TAIL_AT on) of the effects' banks: a stream goes on from 9FFFh of a bank to 9800h of the next (msx/v9k/v9tail.asm);
    and the bytes left. ValueError when they do not fit, or a bank among them shows the SCC's registers there."""
    piece, at, pos = BANK - TAIL_AT, {}, 0
    for name, n in items:
        if n < 1 or pos + n > banks * piece:
            raise ValueError(f"--tail {name}: {n} bytes, {banks * piece - pos} left of the {banks} ends of 2 KiB")
        at[name] = (first + pos // piece, TAIL_AT + pos % piece, n)
        pos += n
    if any(b & 0x3F == 0x3F for b in range(first, first + (pos + piece - 1) // piece)):
        raise ValueError("--tail: a bank whose low six bits are 1 (the SCC's registers lie over its end at 9800h)")
    return at, banks * piece - pos


def tail_pieces(bank: int, off: int, n: int):
    """a tail's pieces: (the place in the image, the first byte of the stream there, its bytes)"""
    done = 0
    while done < n:
        k = min(n - done, BANK - off)
        yield bank * BANK + off, done, k
        done, bank, off = done + k, bank + 1, TAIL_AT


def room_spec(spec: str) -> tuple[str, int, int, int, int]:
    """(oc0) --room NAME[+K]:FROM[-TO][*N]: (NAME, K, FROM, TO, N). ValueError when it is none"""
    m = re.fullmatch(r"(\w+?)(?:\+(\d+))?:([0-9A-Fa-f]+)(?:-([0-9A-Fa-f]+))?(?:\*(\d+))?", spec)
    name, k, a, b, n = m.groups() if m else (None,) * 5
    a, b, n = int(a or "0", 16), int(b or "2000", 16), int(n or 1)
    if not m or not 0 <= a < b <= BANK or n < 1 or n > 1 and (a, b) != (TAIL_AT, BANK):
        raise ValueError(f"--room {spec}: NAME[+K]:FROM[-TO], or NAME[+K]:{TAIL_AT:X}*N")
    return name, int(k or 0), a, b, n


def dead_spec(path: Path) -> list[tuple[str, int, int, str, str]]:
    """(ot0) --dead FILE: a line a stretch of a far bank's code that nothing of this edition runs or reads: FARn FROM TO FIRST LAST, then why (after a bar). FROM and TO: its
    offsets in the bank (hex; TO the first byte behind it); FIRST and LAST: the same two places by name (a label of the bank, or label+n), held against the assembled code; "end", with
    TO 2000: to the bank's end, wherever its code ends"""
    out = []
    for ln in path.read_text().splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        m = re.match(r"(FAR\d*)\s+([0-9A-F]{4})\s+([0-9A-F]{4})\s+(\w+(?:\+\d+)?)\s+(\w+(?:\+\d+)?)\s*\|\s*\S", ln)
        if not m or not int(m[2], 16) < int(m[3], 16) <= BANK or (m[5] == "end") != (int(m[3], 16) == BANK):
            raise ValueError(f"--dead {path}: not a line FARn FROM TO FIRST LAST | why: {ln[:80]}")
        out.append((m[1], int(m[2], 16), int(m[3], 16), m[4], m[5]))
    return out


def dead_living(name: str, dead) -> list[tuple[int, int]]:
    """(ot0) what the --dead lines leave of a bank: [(from, to)]"""
    out, k = [], 0
    for a, b in sorted((a, b) for f, a, b, _, _ in dead if f == name):
        if a < k:
            raise ValueError(f"--dead {name} {a:04X}-{b:04X}: over the line before it")
        out += [(k, a)] * (a > k)
        k = b
    return out + [(k, BANK)] * (k < BANK)


def dead_rooms(dead, joins: dict, late=()) -> list:
    """(ot0) the --rooms that the --dead lines give: [(its name in a message, FARn, 0, from, to, 1)], less the ret at a stretch's start and, in a bank that --join put another one into,
    less what stands there of it; none in a bank that is itself put into another; and none under 64 bytes"""
    out = []
    for f, a, b, _, _ in dead:
        if f in joins:
            continue
        taken = sorted(r for g, h in joins.items() if h == f for r in dead_living(g, [*dead, *late]))
        k = dead_ret(a, b, taken)
        k = b if k is None else k + 1
        for x, y in [r for r in taken if r[0] < b and r[1] > a] + [(b, b)]:
            if x - k >= 64:
                out.append((f"{f}:{k:04X}-{x:04X} (--dead)", f, 0, k, x, 1))
            k = max(k, y)
    return out


def dead_ret(a: int, b: int, taken) -> int | None:
    """(ot0) where a stretch's ret stands: its first byte that is not TAKEN by another bank's code; None: every byte is"""
    for x, y in sorted(taken):
        if x <= a < y:
            a = y
    return a if a < b else None


def dead_out(code: bytes, a: int, b: int, first: str, last: str, labs: dict, name: str, kept, taken=()) -> tuple[bytes, int]:
    """(ot0) a far bank's code without the stretch a to b: a ret at its start (dead_ret), zeros behind it (a room), the entries of the jump table that led into it on that ret; and how
    many those are. ValueError when the two names are not there, or a piece that a set-up copies into the RAM (kept: its first and last label, tools/v9k/rul4.py) lies in it"""
    for what, at in ((first, a), (last, b)):
        base, _, k = what.partition("+")
        if what != "end" and labs.get(base, -1) + int(k or 0) != 0xA000 + at:
            raise ValueError(f"--dead {name} {a:04X}-{b:04X}: {what} is at {labs.get(base, -1) + int(k or 0) - 0xA000:04X}h of the bank, not {at:04X}h")
    for x, y in kept:                           # (in sixteens: up to 15 bytes behind it go with it)
        if labs[x] < 0xA000 + b and labs[x] + (labs[y] - labs[x] + 15 & ~15) > 0xA000 + a:
            raise ValueError(f"--dead {name} {a:04X}-{b:04X}: the set-ups copy {x} to {y} into the RAM")
    b = max(a, min(b, len(code)))               # (a line may begin behind the code: the bank's empty end)
    out, n, ret = bytearray(code), 0, dead_ret(a, b, taken)
    out[a:b] = bytes(b - a)
    if ret is not None:
        out[ret] = 0xC9
    for k in {v - 0xA000 for x, v in labs.items() if x[:2] == "j_" and 0xA000 <= v < 0xA100}:       # (the jump table's entries, those of other stretches apart)
        if code[k:k + 1] == b"\xc3" and not a <= k < b and a <= (code[k + 1] | code[k + 2] << 8) - 0xA000 < b:
            if ret is None:
                raise ValueError(f"--dead {name} {a:04X}-{b:04X}: no byte left for a ret, and the entry at {0xA000 + k:04X}h leads into it")
            out[k + 1:k + 3] = (0xA000 + ret).to_bytes(2, "little")
            n += 1
    return bytes(out), n


def join_banks(guest: str, host: str, codes: dict, dead) -> tuple[bytes, int]:
    """(ot0) --join: HOST's bank with what the --dead lines leave of GUEST's code at its own places, and how many bytes that is. ValueError when one of them is not in a stretch of HOST's"""
    out, n, code = bytearray(codes[host]), 0, codes[guest].ljust(BANK, b"\0")
    room = [(a, min(b, len(out))) for f, a, b, _, _ in dead if f == host]
    for a, b in dead_living(guest, dead):
        if a >= len(codes[guest]) or b == BANK:
            raise ValueError(f"--join {guest}={host}: {0xA000 + a:04X}h on is past {guest}'s code: a --dead line must reach to the bank's end")
        for k in range(a, b):
            if not any(x <= k < y for x, y in room):
                raise ValueError(f"--join {guest}={host}: {0xA000 + k:04X}h of {guest} is in no --dead line of {host}")
        out[a:b] = code[a:b]
        n += b - a
    return bytes(out), n


def place_streams(items, rooms):
    """(oc0) --stream, --piece: ({name: (bank, the offset in it, bytes)}, the rooms left, the names that no room holds) for items (name, bytes, whether whole in one
    bank: True, or the offset there that it must not pass) in their order, each at the start of the smallest room that holds it. A room: [bank, offset, bytes], in one bank or over the ends (TAIL_AT on) of banks side
    by side. ValueError when a piece (whole) has none."""
    left, at, over = [list(r) for r in rooms], {}, []
    for name, n, whole in items:
        end = BANK if whole is True else whole
        fit = min((r for r in left if r[2] >= n > 0 and (not whole or r[1] + n <= end)), key=lambda r: (r[2], r[0], r[1]), default=None)
        if fit is None:
            if whole:
                raise ValueError(f"--{'piece' if end == BANK else 'sound'} {name}: {n} bytes; no room in one bank" + f" below {end:04X}h" * (end != BANK)
                                 + f" (the largest: {max([0] + [min(r[2], end - r[1]) for r in left])})")
            over.append(name)
            continue
        at[name] = (fit[0], fit[1], n)
        end = fit[1] + n
        more = max(0, end - BANK + BANK - TAIL_AT - 1) // (BANK - TAIL_AT) if end > BANK else 0
        fit[0], fit[1], fit[2] = fit[0] + more, end - more * (BANK - TAIL_AT), fit[2] - n
    return at, [tuple(r) for r in left if r[2]], over


def place_span(n: int, heads: dict, at: dict, left: set, far: str | None, single):
    """(om4s) --span: (the first byte's bank, its offset there, how many bytes stand in that bank) for a sound of n bytes, whose last ones go to the
    start of a bank of heads ({bank: its empty bytes there}), the one with the most; what does not fit there goes to the end of the playable part of the
    bank before, which far, one of the --fills (at: {name: bank}, left: the free banks), takes: whoever stands there (single: the names of one bank
    each) goes to far's old place. at and left are changed. ValueError when it cannot be."""
    for b in sorted(heads, key=lambda k: (-heads[k], k)):
        first = n - heads[b]
        if first <= 0:
            return b, 0, n
        who = next((k for k, v in at.items() if v == b - 1), None)
        if far not in at or first < SFX_PAD or first > SFX_NEW or not (b - 1 in left or who in single):
            continue
        if who != far:
            old, at[far] = at[far], b - 1
            left.discard(b - 1)
            if who:
                at[who] = old
            else:
                left.add(old)
        return b - 1, SFX_NEW - first, first
    raise ValueError(f"{n} bytes; the kept banks' empty starts: " + (", ".join(f"{b}: {k}" for b, k in sorted(heads.items())) or "none") + f"; before them no bank for {far or 'the rest'}")


def place_behind(name: str, n: int, host: str, at: dict, files: dict):
    """(ots) --behind: (the first byte's bank, its offset there, how many bytes stand in that bank) for n bytes of sounds that end with a whole bank's playable part, right behind
    HOST, a --fill (at: {name: bank}, files: {name: its file}). ValueError when HOST is none, or its data reach there."""
    if host not in at or files[host][0] in "~!":
        raise ValueError(f"--behind {name}={host}: no --fill of data of the name {host}")
    size, first = Path(files[host]).stat().st_size, n - SFX_NEW
    last, used = divmod(size - 1, BANK)
    if not 0 < first <= SFX_NEW - used - 1:
        raise ValueError(f"--behind {name}={host}: {n} bytes, {SFX_NEW} of them in a bank of their own: {host} leaves {max(0, SFX_NEW - used - 1)} of what is played of its last bank")
    return at[host] + last, SFX_NEW - first, first


def span_clear(far: str, code: bytes, off: int, name: str) -> None:
    """(om4s) --span: ValueError when FARn's code has a byte where the sound stands, off to B7FFh: it ends under it, or leaves it empty and goes on from B800h"""
    if off < len(code) <= SFX_NEW + SFX_PAD or any(code[off:SFX_NEW + SFX_PAD]):
        k = next((k for k in range(off, min(len(code), SFX_NEW + SFX_PAD)) if code[k]), off)
        raise ValueError(f"--span {name}: {far}'s code ({len(code)} bytes) reaches into {0xA000 + off:04X}h-B7FFh (at {0xA000 + k:04X}h), where the sound {name} stands: "
                         f"it must end before {0xA000 + off:04X}h, or leave that empty and go on from B800h (ds 0B800h-$)")


def span_pieces(bank: int, off: int, first: int, data: bytes):
    """a span's pieces: (the place in the image, its bytes): the first bank's, with the next one's first SFX_PAD bytes behind them (a write of the
    player's that begins under B7C0h reads past it), and the next one's"""
    if first == len(data):
        return [(bank * BANK + off, data)]
    return [(bank * BANK + off, data[:first + SFX_PAD]), ((bank + 1) * BANK, data[first:])]


def put_empty(image, at: int, data: bytes, what: str) -> None:
    """(nf0) data into the image at at, where every byte must still be empty (00h or FFh): ValueError names the first that is not"""
    for k, v in enumerate(image[at:at + len(data)]):
        if v not in (0x00, 0xFF):
            raise ValueError(f"{what}: bank {(at + k) // BANK} is not empty at {(at + k) % BANK:04X}h")
    image[at:at + len(data)] = data


def zero_heads(image, holed) -> None:
    """(nf0) the banks whose first SFX_PAD bytes a sound reads: ValueError when one of those bytes is not 0"""
    for b in sorted(holed):
        if any(image[b * BANK:b * BANK + SFX_PAD]):
            raise ValueError(f"bank {b} must begin with {SFX_PAD} zero bytes (R4S's last sound ends there): --fill64")


def next_far(fars: list, path, name: str, farx: int, opt: str) -> int:
    """(jy2, nf0) FARn=!file.asm: the file joins the list as its next far bank; how many there are then. ValueError when the next
    one has another name, or when far banks stand outside the row already (farx)"""
    fars.append(Path(path))
    want = far_name(fars[-1], len(fars) - 1)
    if want != name or farx < len(fars) - 1:
        raise ValueError(f"{opt} {name}=!...: the next far bank is {want}")
    return len(fars)


def far_name(path, n: int) -> str:
    """A far bank's name: FARk for msx/fark.asm (F13b: FAR15 holds its name on a branch without FAR14), else
    FAR<its place in the --far list> (FAR, FAR2, ...)."""
    m = re.fullmatch(r"far(\d+)", Path(path).stem) if path else None     # (ROOM1: None, a reserved bank)
    return f"FAR{m.group(1)}" if m else ("FAR" if n == 0 else f"FAR{n + 1}")


def jxb(name: str) -> str:
    """msx/far6.asm is built once more for each round that has a type bank of its own, msx/v9k/v9gate5.asm (its gate, its spawner, its places in the
    code that runs from RAM) likewise: which one, as equates. J4B 1 in FAR40 alone, the junk yard's (jy5); J5B 1 where the narcotics factory's rules
    hold, the arcade's (nf2: FAR44, om4: FAR48, oc4: FAR52). (om4; oc4 made two of the one switch) J78 1 where what the OMNI headquarters' round
    mended holds, on its memory (msx/ram.inc XS7_A on): in its own banks and in round 8's; J7B 1 for what only the headquarters have (FAR47, FAR48);
    (oc2) J8B 1 for what only round 8 has, map 6, OMNI's own building (FAR51, FAR52: (ot2) they serve round 9, map 7, too, as they are). V9R8 1 in the
    banks of round 8 that are round 7's files once more: FAR50 (msx/v9k/v9map7.asm) and FAR53 (msx/v9k/v9mach7.asm). (ot2) V9R9 1 beside it in the
    two that are round 8's once more for round 9: FAR54 (msx/v9k/v9map9.asm) and FAR55 (msx/v9k/v9mach9.asm); (ot5) and in FAR58, the rules of round 9's end."""
    on = {"J4B": ("FAR40",), "J5B": ("FAR44", "FAR48", "FAR52"), "J7B": ("FAR47", "FAR48"), "J8B": ("FAR51", "FAR52"), "J78": ("FAR47", "FAR48", "FAR51", "FAR52"),
          "V9R8": ("FAR50", "FAR51", "FAR53", "FAR54", "FAR55", "FAR58"), "V9R9": ("FAR54", "FAR55", "FAR58")}
    return "".join(f"{k}:\tequ {int(name in f)}\n" for k, f in on.items())


def main(argv: list[str]) -> int:
    tag = 0
    if "--tag" in argv:
        i = argv.index("--tag")
        tag = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    cheat = {"CHEAT": 0, "INVULN": 0}          # a cheat build (FINAL1: also untagged): F5 the next map, F4
    for opt, name in (("--cheat", "CHEAT"), ("--invuln", "INVULN")):    # his energy; invulnerable
        if opt in argv:
            cheat[name] = 1
            argv = [a for a in argv if a != opt]
    if cheat["INVULN"] and not cheat["CHEAT"]:
        print("--invuln needs --cheat", file=sys.stderr)
        return 2
    en2_maps = set()                            # the maps whose enemies' pictures come from the blob EN2
    if "--en2" in argv:                         # (st_tab's st_ebank: its first bank; F5a a5): a blob
        i = argv.index("--en2")                 # named EN2 must be given
        en2_maps = {int(m) for m in argv[i + 1].split(",")}
        argv = argv[:i] + argv[i + 2:]
    m27_maps = set()                            # the maps that show maps 2-7's set (tools/convsets.py BUILT):
    if "--m27" in argv:                         # their palette (FAR4's mapset.inc, x_map_set), RoboCop's
        i = argv.index("--m27")                 # delta, the atlases, the explosion, the grenade, the bike's
        m27_maps = {int(m) for m in argv[i + 1].split(",")}     # colours (blobs SPD, FL27, FL28, BM27,
        argv = argv[:i] + argv[i + 2:]          # GN27 must be given), their police car's light
    mag = 2                                     # (UX1a) map 4's magnets: 0 off, 1 the chain standing still, 2 the
    if "--mag" in argv:                         # chain sliding as the arcade's (MAGNETS, MG_SLIDE in rom.inc)
        i = argv.index("--mag")
        mag = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    pcmaps = None                               # (UX1a) the maps whose scenery pieces mask the sprites (msx/pieces.asm),
    if "--pcmaps" in argv:                      # a comma list; None: every map with a .pieces
        i = argv.index("--pcmaps")
        pcmaps = {int(v) for v in argv[i + 1].split(",") if v}
        argv = argv[:i] + argv[i + 2:]
    pcr8 = set()                                # (TRX1) the maps whose pieces mask on the R800 only (FAR24)
    if "--pcr8" in argv:
        i = argv.index("--pcr8")
        pcr8 = {int(v) for v in argv[i + 1].split(",") if v}
        argv = argv[:i] + argv[i + 2:]
    lab = 0                                     # a lab build's switch (LAB in rom.inc: 0 in the product; a
    if "--lab" in argv:                         # lab's number, docs/F5_DESIGN.md section 9, e.g. 91)
        i = argv.index("--lab")
        lab = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    thug100 = int(os.environ.get("THUG100", "1"))   # (THUG2) EN2's $09, $0F, $29 at 100 % (the Makefile's THUG100, exported:
    if thug100 not in (0, 1):                   # the converter's choice, tools/msxenemies.py), so that msx/far10.asm's
        print("THUG100 must be 0 or 1", file=sys.stderr)    # muzzle offsets follow the pictures' scale
        return 2
    m5cap = int(os.environ.get("M5_CAP", "2"))    # (F10c2) map 5's jet-pack troopers $08 (msx/far6.asm ty_m5): 2 the
    if m5cap not in (0, 1, 2):                  # product's (the user's choice, 2026-11-23: option (b), two at once,
        print("M5_CAP must be 0, 1 or 2", file=sys.stderr)  # msx/far23.asm x_m5q); lab builds only: 0 none, 1 one
        return 2                                # at a time (the up-high slot)
    if m5cap != 2:
        print(f"M5_CAP {m5cap}: map 5's troopers {'none' if m5cap == 0 else 'one at a time'} (a lab build)", file=sys.stderr)
    crowds = int(os.environ.get("CROWDS", "1"))     # (K3e) maps 1-2's crowd slots (msx/enemies.asm eu_xs): 1 the
    if crowds not in (0, 1):                        # arcade's crowds (K2a, K2b), 0 release 1.0.0's caps (the Makefile's
        print("CROWDS must be 0 or 1", file=sys.stderr)  # CROWDS, exported)
        return 2
    if crowds == 0:
        print("CROWDS 0: maps 1-2's crowd slots off (release 1.0.0's caps)", file=sys.stderr)
    rbcap = int(os.environ.get("RB_CAP", "1"))  # (M6b2d) map 6's dome robots live at once (msx/far23.asm rb_room); the
    if rbcap not in (1, 2):                     # others wait in RB_PQ. Up to RB_N's 2 blocks: a cap of 4 (all 16 of the
        print("RB_CAP must be 1 or 2 (4 needs RB_N 4 on map 6: m6b2d.md)", file=sys.stderr)  # climb's appear) needs
        return 2                                # RB_N 4 and room for it (m6b2d.md); the user chooses the cap
    if rbcap != 1:
        print(f"RB_CAP {rbcap}: map 6's dome robots {rbcap} at a time (a lab build)", file=sys.stderr)
    rbv = int(os.environ.get("RBV", "1"))       # (F10f2) map 5's dome robots $1C (msx/far23.asm x_o1c): 1 the
    if rbv not in (0, 1):                       # product's since BM3h (the Makefile's RBV ?= 1); 0 a lab build without them
        print("RBV must be 0 or 1", file=sys.stderr)
        return 2
    if rbv:
        print("RBV 1: map 5's dome robots' logic, not drawn (a lab build)", file=sys.stderr)
    cr2w = int(os.environ.get("CR2W", "1"))     # (CR2) map 1's street backlog at the camera's end (docs/V9990_PLAN.md,
    cr2n = int(os.environ.get("CR2N", "2"))     # CR2): 1 the product's since test ROM 41 (the user's way A): ED-209 waits
                                                # (0 test ROM 40's code, byte-equal; 2 and 3 CR2's lab builds)
    cr2t = int(os.environ.get("CR2T", "90"))    # (CR2W 3) a hold's most ticks (0: none), then the camera moves on
    cr2v = int(os.environ.get("CR2V", "1"))     # 1: the backlog lasts while a street walker is on the window; 0: its
    if cr2v not in (0, 1):                      # queue and those apart only
        print("CR2V must be 0 or 1", file=sys.stderr)
        return 2
    if cr2w not in (0, 1, 2, 3) or not 1 <= cr2n <= 7 or not 0 <= cr2t <= 255:  # for it; 2 it comes after ED-209; 3 the
        print("CR2W must be 0-3, CR2N 1-7, CR2T 0-255", file=sys.stderr)  # scroll waits while CR2N or more street records
        return 2                                # wait (CR2T ticks at most a hold, till fewer wait), then as 1
    if cr2w != 1:
        print(f"CR2W {cr2w} CR2N {cr2n} CR2T {cr2t} CR2V {cr2v}: map 1's street backlog (a lab build)", file=sys.stderr)
    cr5f = int(os.environ.get("CR5F", "1"))     # (CR5) 1 the product's since test ROM 43: ED-209's hold at the street's
    if cr5f not in (0, 1):                      # end waits for the field slots' queue too (map 1's record 48, the field
        print("CR5F must be 0 or 1", file=sys.stderr)  # gunman near the end); 0 test ROM 42's code, byte-equal
        return 2
    if cr5f != 1:
        print(f"CR5F {cr5f}: ED-209's hold without the field queue (test ROM 42's code, a lab build)", file=sys.stderr)
    cr6f = int(os.environ.get("CR6F", "1"))     # (CR6) 1 the product's since test ROM 44 (the user's option 3, 2026-12-12):
    if cr6f not in (0, 1):                      # ED-209's hold no longer waits for the field slots' queue (map 1's record
        print("CR6F must be 0 or 1", file=sys.stderr)  # 48 comes during its fight, as in the arcade); 0 test ROM 43's code
        return 2
    if cr6f != 1:
        print(f"CR6F {cr6f}: ED-209 waits for the field queue too (test ROM 43's code, a lab build)", file=sys.stderr)
    cr6w = int(os.environ.get("CR6W", "0"))     # (CR6, a lab build) 1: in ED-209's fight the field slots' queue's head
    if cr6w not in (0, 1):                      # (map 1's record 48) is gated with ED-209 by its last picture, as test
        print("CR6W must be 0 or 1", file=sys.stderr)  # ROM 41's gate counts everything else (not proven: no exact room
        return 2                                # exists there, build/archive/cr6/cr6.md); 0 the product's
    if cr6w:
        print("CR6W 1: record 48 gated in ED-209's fight by its last picture (a lab build)", file=sys.stderr)
    ffslots = int(os.environ.get("FF_SLOTS", "24"))  # (M6b3, M6_ON 1) the fixed fighters' stream's slots (msx/ram.inc
    if not 13 <= ffslots <= 50:                 # FF_S): 18, map 6's peak of 17 on the climb (m6b1.md) and one more
        print("FF_SLOTS must be 13-50", file=sys.stderr)
        return 2
    tuning = {"DAMAGE_X": 1, "ENERGY": 40}      # RoboCop's losses x DAMAGE_X; his energy a life (the
    for opt, name in (("--damage", "DAMAGE_X"), ("--energy", "ENERGY")):    # arcade's own: 1, 40)
        if opt in argv:
            i = argv.index(opt)
            tuning[name] = int(argv[i + 1])
            argv = argv[:i] + argv[i + 2:]
    diff = None                                 # the Difficulty every spawn list must have been made with (their
    if "--diff" in argv:                        # .inc's DIFF; map 1's .inc gives rom.inc DIFF, ED_HP, EB_SPD)
        i = argv.index("--diff")
        diff = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        if diff not in spawnlist.DIFFS:
            print(f"--diff: one of {', '.join(spawnlist.DIFFS)}", file=sys.stderr)
            return 2
    cad = (4, 8, 4, 3, 2)                       # P7 (CAD12's default): a picture's ticks at most, the VBLs a picture for MAX
    if "--cad" in argv:                         # (60 Hz), for 2 after a picture of 2-3 ticks, map 1's most
        i = argv.index("--cad")
        cad = tuple(int(v) for v in argv[i + 1].split(","))
        argv = argv[:i] + argv[i + 2:]
    if len(cad) == 4:                           # (F7s1) BOSS4, map 4's boss fight's most (the V9990 edition: its whole round's): MAX unless given
        cad += (cad[0],)
    if len(cad) != 5 or not (1 <= cad[0] <= 4 and cad[1] >= 5 and 4 <= cad[2] <= cad[1]
                             and min(2, cad[0]) <= cad[3] <= cad[0] and min(2, cad[0]) <= cad[4] <= cad[0]):
        print("--cad MAX,ADAPT,DOWN,ONE[,BOSS4]: 1 <= MAX <= 4, ADAPT >= 5, 4 <= DOWN <= ADAPT, "
              "min(2, MAX) <= ONE, BOSS4 <= MAX", file=sys.stderr)
        return 2
    ram2 = None
    if "--ram2" in argv:                        # the code run from RAM (msx/ram2.asm), after the main
        i = argv.index("--ram2")                # code, with its labels
        ram2 = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    ramx = None
    if "--ramx" in argv:                        # the code overlay of maps 2-7 (msx/ramx.asm), run from
        i = argv.index("--ramx")                # MAPRAM, kept in RAM2's bank, with its labels
        ramx = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    fars = []
    while "--far" in argv:                      # code run from a ROM bank mapped at A000h (msx/far.asm,
        i = argv.index("--far")                 # msx/far2.asm), after the main code, with its labels
        fars.append(None if argv[i + 1] == "-" else Path(argv[i + 1]))   # (ROOM1: "-" a reserved bank)
        argv = argv[:i] + argv[i + 2:]
    farout = []                                 # (oc0) --farout 13,21: far banks left out until their round comes: as "--far -"
    if "--farout" in argv:
        i = argv.index("--farout")
        farout = sorted({int(v) for v in argv[i + 1].split(",") if v})
        argv = argv[:i] + argv[i + 2:]
        for k in farout:
            if k not in FAROUTS or k > len(fars) or fars[k - 1] is not None and far_name(fars[k - 1], k - 1) != f"FAR{k}":
                print(f"--farout {k}: one of {', '.join(map(str, FAROUTS))}, in its place of the --far list", file=sys.stderr)
                return 2
            fars[k - 1] = None
    farx = len(fars)                            # (PR5) --farx: a far bank after the others, in a fresh bank past the
    if "--farx" in argv:                        # blobs (a probe build's: the game's banks and the OPL4 streams' pages
        i = argv.index("--farx")                # stay where the product has them)
        fars.append(Path(argv[i + 1]))
        argv = argv[:i] + argv[i + 2:]
    snd = None
    if "--snd" in argv:                         # the sound (msx/sound.asm): ROM bank 3Fh at 8000h, where the
        i = argv.index("--snd")                 # Konami SCC mapper shows the SCC's registers (9800h) with it
        snd = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    opl = None
    if "--opl" in argv:                         # (S1ab) the OPL4's streams (tools/opl4/opl4music.py): in the
        i = argv.index("--opl")                 # free room once the rest is placed
        opl = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    sfx = None
    if "--sfx" in argv:                         # the effects' PCM (tools/msxsfx.py), from bank SFX_BANK
        i = argv.index("--sfx")
        sfx = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    blobs, blobs_hi = [], []
    maps = []                                   # the other maps (--map N=prefix: its .til, .map, .gnd and
    while "--map" in argv:                      # build/rom/spawnN.bin): msx/gameinit_far.asm's st_tab rows
        i = argv.index("--map")
        num, mprefix = argv[i + 1].split("=", 1)
        maps.append((int(num), Path(mprefix)))
        argv = argv[:i] + argv[i + 2:]
    en2_last = "--en2last" in argv              # (F12c9) M7_ON 1: EN2 placed after every other high blob, so that its
    argv = [a for a in argv if a != "--en2last"]  # 12th bank (map 7's president $28) shifts nothing past it
    stubs_hi = []
    poison = "--poison" in argv                 # (m2a) a lab build: every stub's NAME_BANK one free bank filled with a
    argv = [a for a in argv if a != "--poison"]   # marker (POISON_TAG), whose maps tools/v9k/m2a's watch counts; the
    stub_bank = 1                               # product's stubs NAME_BANK 1 (never read)
    v9k = 0
    if "--v9k" in argv:                         # (K3c) the turbo R + V9990 edition's test build: V9K in rom.inc
        argv.remove("--v9k")
        v9k = 1
    if v9k and not 0 <= tag <= 99:              # (m2mk) msx/equ.inc V9_TESTID is TAG: the HUD and the turbo R's
        print(f"--tag {tag}: the V9990 edition shows a test ROM's number in two digits (0-99)", file=sys.stderr)
        return 2                                # message show two digits at most
    d4 = 0                                      # (m2r) D4: a test ROM's start at round 2, after its intro, with the 2
    if "--d4" in argv:                          # key held at START (D4_ON in rom.inc: 0 in the product, which is then
        argv.remove("--d4")                     # byte-equal: msx/v9k/v9boot.asm v9b_fend)
        d4 = 1
    blobs_end = []                              # (m2d) --blobend NAME=file: as --blobhi, placed after the maps' blobs, so
    while "--blobend" in argv:                  # that a later map's set moves no bank of the blobs before it
        i = argv.index("--blobend")
        name, path = argv[i + 1].split("=", 1)
        blobs_end.append((name, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    far_tails = []                              # (m2g) --fartail NAME=FARn:file: data at the end of far bank FARn's 8 KiB
    while "--fartail" in argv:                  # (read at 8000h; NAME_BANK and NAME_AT in rom.inc), its code checked
        i = argv.index("--fartail")             # not to reach it (map 2's last ZX0 stream: tools/v9k/m2g/mkv9p2.py)
        name, spec = argv[i + 1].split("=", 1)
        fname, path = spec.split(":", 1)
        far_tails.append((name, fname, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    spans_in = []                               # (om4s) --span NAME=FARn:file or NAME=file: a sound over the end of FARn's playable part and
    while "--span" in argv:                     # the empty start of the bank that a room keeps for a --blobtail (place_span)
        i = argv.index("--span")
        name, spec = argv[i + 1].split("=", 1)
        fname, path = spec.split(":", 1) if ":" in spec else (None, spec)
        spans_in.append((name, fname, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    behind = {}                                 # (ots) --behind NAME=HOST:file: {HOST: (NAME, file)}, sounds over the end of a --fill's last bank and a bank of their own behind it
    while "--behind" in argv:
        i = argv.index("--behind")
        name, spec = argv[i + 1].split("=", 1)
        host, path = spec.split(":", 1)
        behind[host] = (name, Path(path))
        argv = argv[:i] + argv[i + 2:]
    blob_tails = []                             # (m2g) --blobtail NAME=BLOB:file: data at the end of blob BLOB's last bank
    while "--blobtail" in argv:                 # (read at 8000h; NAME_BANK and NAME_AT in rom.inc), the blob's bytes
        i = argv.index("--blobtail")            # checked not to reach it (map 2's ZX0 stream after the title's last
        name, spec = argv[i + 1].split("=", 1)  # 2,560 bytes: tools/v9k/m2g/mkv9p2.py)
        bname, path = spec.split(":", 1)
        blob_tails.append((name, bname, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    later = set()                               # (nf0) --later MAPS: maps that nobody plays in this edition yet. Their grids and
    if "--later" in argv:                       # spawn lists (M<n>, S<n>) leave the ROM, every other blob stays where it is, and
        i = argv.index("--later")               # their banks are free for --fill, as a room's and a far bank's left out ("--far -")
        later = {int(v) for v in argv[i + 1].split(",") if v}
        argv = argv[:i] + argv[i + 2:]
    fills, tail_in, zero64 = [], [], set()      # (nf0) --fill NAME=file: a blob in the free banks (place_fills), FARn=!file.asm
    streams, rooms_in, late, then_at, whole = [], [], {f"FAR{n}": 1 for n in farout}, [], {}     # (oc0) --stream, --room, --late, --then, --piece; (ot0) --sound
    dead_in, joined = [], set()                 # then_at: per --then, how many --fills, --rooms and streams stand before it; late: a name's first part
    moved = {}                                  # (ot0) --move NAME: the --then its old banks are free from
    nexts, joins, join_late = {}, {}, {}        # (ot0) --next NAME=HOST, --join GUEST=HOST
    if "--joined" in argv:                      # (ot0) --joined MAPS: the spawn list S<n> stands before the grid in the blob M<n> (msx/gameinit_far.asm ml_src)
        i = argv.index("--joined")
        joined = {int(v) for v in argv[i + 1].split(",") if v}
        argv = argv[:i] + argv[i + 2:]
    k = 0                                       # code there, --fill64 the same for one that begins with 64 zero bytes; --tail
    while k < len(argv):                        # NAME=file: a stream over the ends of the effects' banks (place_tails): NAME_BANK,
        if argv[k] in ("--fill", "--fill64", "--tail", "--stream", "--piece", "--sound"):     # NAME_AT and NAME_LEN in rom.inc
            name, path = argv[k + 1].split("=", 1)
            {"--tail": tail_in, "--stream": streams, "--piece": streams, "--sound": streams}.get(argv[k], fills).append((name, path))
            whole |= {name: BANK if argv[k] == "--piece" else SFX_NEW + SFX_PAD} if argv[k] in ("--piece", "--sound") else {}
            zero64 |= {name} if argv[k] == "--fill64" else set()
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--late":
            late[argv[k + 1]] = len(then_at) + 1
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--then":
            then_at.append((len(fills), len(rooms_in), len(streams)))
            argv = argv[:k] + argv[k + 1:]
        elif argv[k] == "--next":               # (ot0) a --fill right behind another blob
            name, _, host = argv[k + 1].partition("=")
            nexts[name] = host
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--move":               # (ot0) a blob in other banks than its place in the row
            moved[argv[k + 1]] = len(then_at) + 1
            fills.append((argv[k + 1], "?"))
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--join":               # (ot0) two far banks in one
            guest, _, host = argv[k + 1].partition("=")
            joins[guest], join_late[guest] = host, len(then_at) + 1
            if dead_in:
                print(f"--join {guest}={host}: behind a --dead (its rooms are made already)", file=sys.stderr)
                return 2
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--dead":               # (ot0) stretches of far banks' code that nothing of this edition runs: rooms
            try:
                new = dead_spec(Path(argv[k + 1]))
                rooms_in += dead_rooms(new, joins, dead_in)
                dead_in += new
            except ValueError as e:
                print(e, file=sys.stderr)
                return 2
            argv = argv[:k] + argv[k + 2:]
        elif argv[k] == "--room":
            try:
                rooms_in.append((argv[k + 1], *room_spec(argv[k + 1])))
            except ValueError as e:
                print(e, file=sys.stderr)
                return 2
            argv = argv[:k] + argv[k + 2:]
        else:
            k += 1
    back = {m for m in later if any(name == f"M{m}" for name, _ in fills)}     # (oc2) a later map that is played: its grid and its list among the --fills
    while "--blobhi" in argv:
        i = argv.index("--blobhi")
        name, path = argv[i + 1].split("=", 1)
        if path.startswith("@"):                # (K3c) a stub: NAME_BANK 1 (never read), no data, its .inc kept (the V9990
            stubs_hi.append((name, Path(path[1:])))     # test ROM leaves out what it never shows: the front's pictures,
        else:
            blobs_hi.append((name, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    while "--blob" in argv:
        i = argv.index("--blob")
        name, path = argv[i + 1].split("=", 1)
        if path.startswith("@"):                # (K5) a low blob stubbed as the high ones: the V9990 edition's diet (the
            stubs_hi.append((name, Path(path[1:])))     # V9958's pictures: the enemies' patterns, the HUD's characters)
        else:
            blobs.append((name, Path(path)))
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 5:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    prefix, cols, asm, out = Path(argv[1]), int(argv[2]), Path(argv[3]), Path(argv[4])
    rooms = []                                  # (jy2) NAME=~N, low or high: N empty banks kept where a blob was, so that
    far_in = {}                                 # the blobs after it keep their banks (the V9990 edition's room for the
    for group in (blobs, blobs_hi):             # next maps: NAME_BANK its first; a poison build fills them with the
        for k, (name, path) in enumerate(group):    # marker, so that a read of what was there is seen)
            if str(path).startswith("~"):
                rfile = out.parent / f"room_{name.lower()}.bin"
                hold = any(bname == name for _, bname, _ in blob_tails)     # (om0) its last bank stays a --blobtail's (one byte of it)
                n_banks, _, keep = str(path)[1:].partition("@")     # (ot0) ~N@file: the numbers of what stood there (file's .inc) stay in rom.inc: its
                rfile.write_bytes(bytes((int(n_banks) - hold) * BANK + hold))      # code still runs, and reads not a byte of it
                rfile.with_suffix(".inc").unlink(missing_ok=True)
                if keep:
                    rfile.with_suffix(".inc").write_text(Path(keep).with_suffix(".inc").read_text())
                group[k] = (name, rfile)
                rooms.append(name)
            elif str(path).startswith("!"):     # (jy2) FARn=!file.asm: a far bank (the next of the --far list, n) in this
                try:                            # one-bank place among the blobs: no bank of another blob and no page of
                    farx = next_far(fars, str(path)[1:], name, farx, "--blob")      # the OPL4's streams moves
                except ValueError as e:
                    print(e, file=sys.stderr)
                    return 2
                rfile = out.parent / f"room_{name.lower()}.bin"
                rfile.write_bytes(bytes(BANK))
                group[k] = (name, rfile)
                far_in[len(fars) - 1] = name
    for k, (name, path) in enumerate(fills):    # (ot0) --move: the blob's own file, or one empty bank for a far bank (its code goes in with the others')
        if path == "?":
            src = next((p for n, p in blobs + blobs_hi if n == name), None)
            if src is None or name in rooms:
                print(f"--move {name}: no --blob of that name with bytes of its own", file=sys.stderr)
                return 2
            fills[k] = (name, "~1" if name in far_in.values() else str(src))
    for k, (name, path) in enumerate(fills):    # (nf0) file,FIRST,N: N banks of a file from its bank FIRST on (a head cut in two)
        cut = re.fullmatch(r"(.+),(\d+),(\d+)", path)
        if cut:
            src, a, n = Path(cut[1]), int(cut[2]) * BANK, int(cut[3]) * BANK
            part = out.parent / f"fill_{name.lower()}.bin"
            data = src.read_bytes()[a:a + n]
            if not data:
                print(f"--fill {name}: {src} has no bank {cut[2]}", file=sys.stderr)
                return 2
            part.write_bytes(data)
            fills[k] = (name, str(part))
    for name, path in sorted(fills, key=lambda t: (len(t[0]), t[0])):   # (nf0) the same for code among the fills, by its number
        if path.startswith("!"):
            try:
                farx = next_far(fars, path[1:], name, farx, "--fill")
            except ValueError as e:
                print(e, file=sys.stderr)
                return 2
            far_in[len(fars) - 1] = name
    st_rows = {}
    sd_at, ff_src = {}, {}                                # map -> its solids' offset in its blob M<n> (msx/solids.asm)
    pc_at = {}                                  # map -> its scenery pieces' offset in M<n> (msx/pieces.asm)
    pc1_at = {}                                 # (TRX1) the same for --pcr8's 1-bit blob (FAR24's copy)
    p1_strips, p1_head, p1_map = [], b"", 0   #   its head and its shapes' strips (map 3 only: msx/pieces.asm pqm_r8)
    p1_place = {}                               #   shape -> (far name, its index, offset in the bank, bytes)
    pal_at = {}                                 # map -> its palette's grades' offset in M<n> (msx/far4.asm ms_cpy)
    cars = {}                                   # map -> its police car's prefix and the V9958's row patch
    map_strips = {}                             # map -> its tile strips (2 KiB each), placed in slots
    for num, mprefix in maps:                   # each map's blobs (after the effects, as --blobhi's)
        mtil = mprefix.with_suffix(".til").read_bytes()
        mmap = mprefix.with_suffix(".map").read_bytes()
        mgnd = mprefix.with_suffix(".gnd")
        mspn = out.parent / f"spawn{num}.bin"
        nt = len(mtil) // 128
        png = mprefix.with_suffix(".png").read_bytes()[:24]     # (the columns: its picture's width / 16,
        mcols = int.from_bytes(png[16:20], "big") // 16         # from the PNG's header)
        mrows = len(mmap) // 2 // mcols
        if nt > 512:
            print(f"map {num}: {nt} tiles, over the tile cache's TC_TILES (512)", file=sys.stderr)
            return 1
        cells = mgnd.read_bytes() if mgnd.exists() else bytes(mrows * mcols)
        # The map's blob, read from the ROM (msx/scroll.asm map_word): first its row table (a word a
        # row: the row's bank in the blob, from 0, in bits 13-15 and its offset there in bits 0-12),
        # then the rows, none across a bank's end. A row: a word a cell, the tile (bits 0-8) and the
        # arcade's ground cell's byte (tools/ground.py) in bits 9-15: its bits 0-5 in 9-14, its bit 7
        # (solid) in 15 (msx/obj01.asm gnd_probe, msx/pground_far.asm).
        if mrows > 96:
            print(f"map {num}: {mrows} rows, over map_load's row table (96)", file=sys.stderr)
            return 1
        lead = mspn.read_bytes() if num in joined else b""      # (ot0) --joined: its spawn list first, at 8000h (msx/enemies.asm sp_rec), then the grid
        words = bytearray(lead) + bytes(2 * mrows)
        for r in range(mrows):
            at = len(words)
            if at // BANK != (at + 2 * mcols - 1) // BANK:
                words += bytes((at // BANK + 1) * BANK - at)
                at = len(words)
            struct.pack_into("<H", words, len(lead) + 2 * r, ((at // BANK) << 13) | (at % BANK))
            for c in range(mcols):
                t = struct.unpack_from("<H", mmap, 2 * (r * mcols + c))[0]
                g = cells[r * mcols + c] if r * mcols + c < len(cells) else 0
                if g & 0x40:
                    print(f"map {num}: a ground cell ${g:02X} with bit 6, not kept", file=sys.stderr)
                t |= ((g & 0x3F) << 9) | ((g & 0x80) << 8)
                words += struct.pack("<H", t)
        # its police car (tools/levelprops.py, tools/msxlevel.py: .anim, .anim58, .v58), stage 1's rules: on
        # the V9958 the car 8 px right, its own cells (.v58) in copies of the rows they lie in, after the
        # rows; map_load points those rows' words at the copies (msx/gameinit_far.asm, anim.inc's rw58_N)
        v58 = mprefix.with_suffix(".v58")
        if mprefix.with_suffix(".anim").exists():
            cells58 = {}
            if v58.exists():
                for line in v58.read_text().splitlines():
                    c, r, t = (int(v) for v in line.split())
                    cells58.setdefault(r, {})[c] = t
            patch = []
            for r in sorted(cells58):
                at = len(words)
                if at // BANK != (at + 2 * mcols - 1) // BANK:
                    words += bytes((at // BANK + 1) * BANK - at)
                    at = len(words)
                patch.append((r, ((at // BANK) << 13) | (at % BANK)))
                for c in range(mcols):
                    t = cells58[r].get(c, struct.unpack_from("<H", mmap, 2 * (r * mcols + c))[0])
                    g = cells[r * mcols + c] if r * mcols + c < len(cells) else 0
                    words += struct.pack("<H", t | ((g & 0x3F) << 9) | ((g & 0x80) << 8))
            cars[num] = (mprefix, patch)
        mpath = out.parent / f"map{num}_map.bin"
        map_strips[num] = strips(mtil)          # (its tiles: strips in the free 2 KiB slots, E1)
        sdp = mprefix.with_suffix(".solids")    # its solids (F5's b4b, msx/solids.asm): after its rows,
        if sdp.exists():                        # within one bank
            sdb = solids_blob(sdp, mrows)
            ff_src[num] = sdp
            at = len(words)
            if at // BANK != (at + len(sdb) - 1) // BANK:
                words += bytes((at // BANK + 1) * BANK - at)
                at = len(words)
            sd_at[num] = at
            words += sdb
        pcp = mprefix.with_suffix(".pieces")    # its scenery pieces' opaque pixels (F5's b5, msx/pieces.asm):
        r8 = pcp.exists() and num in pcr8 and not (pcmaps is None or num in pcmaps)
        if pcp.exists() and (pcmaps is None or num in pcmaps or r8):  # after its solids, within one bank (UX1a: --pcmaps)
            try:
                if r8:                                  # (TRX1: --pcr8, the 1-bit blob: its head and its
                    p1_head, p1_strips = pieces_blob(pcp, onebit=True)   # strips go into far banks' tails, so
                    p1_map = num                        # the map's own stream stays as without them)
                else:
                    pcb = pieces_blob(pcp)
            except ValueError as e:
                print(e, file=sys.stderr)
                return 1
        if pcp.exists() and (pcmaps is None or num in pcmaps):
            at = len(words)
            if at // BANK != (at + len(pcb) - 1) // BANK or (len(pcb) > BANK and at % BANK):
                words += bytes((at // BANK + 1) * BANK - at)        # (F8a: a blob of several banks starts one)
                at = len(words)
            pc_at[num] = at + PC_FF
            words += pcb
        if num in m27_maps:                     # (F8a) its palette under each grade, which x_map_set copies into
            raw = (mprefix.with_suffix(".show.pal") if mprefix.with_suffix(".show.pal").exists()   # PAL_RAM: in
                   else mprefix.with_suffix(".pal")).read_bytes()                                    # its blob,
            pgb = b"".join(bytes(grade_pal(raw, g)) for g in range(len(GRADES)))                     # not FAR4's
            at = len(words)
            if at // BANK != (at + len(pgb) - 1) // BANK:
                words += bytes((at // BANK + 1) * BANK - at)
                at = len(words)
            pal_at[num] = at
            words += pgb
        mpath.write_bytes(bytes(words))
        blobs_hi.append((f"M{num}", later_room(out, f"M{num}", mpath) if num in later else mpath))
        nrec = 0
        if mspn.exists() and mspn.stat().st_size:
            blobs_hi.append((f"S{num}", later_room(out, f"S{num}", mspn) if num in later else mspn))
            try:
                nrec = spawn_records(mspn, diff)
            except ValueError as e:
                print(f"map {num}'s spawn list: {e}", file=sys.stderr)
                return 1
        st_rows[num] = (mcols, nrec, mspn.exists() and mspn.stat().st_size > 0, mrows)
    til = prefix.with_suffix(".til").read_bytes()
    tmap = prefix.with_suffix(".map").read_bytes()
    gnd1 = prefix.with_suffix(".gnd")           # (map 1's words carry its ground cells too, bits 9-15 as
    g1 = gnd1.read_bytes() if gnd1.exists() else b""    # the other maps': gnd_probe reads MAPRAM)

    def with_ground(t: int, c: int, r: int) -> int:
        g = g1[r * cols + c] if r * cols + c < len(g1) else 0
        return t | ((g & 0x3F) << 9) | ((g & 0x80) << 8)
    tmap = b"".join(struct.pack("<H", with_ground(struct.unpack_from("<H", tmap, 2 * i)[0], i % cols, i // cols))
                    for i in range(len(tmap) // 2))
    show = prefix.with_suffix(".show.pal")     # the palette as shown (tools/msxlevel.py's SHOW_SET)
    pal = (show if show.exists() else prefix.with_suffix(".pal")).read_bytes()
    an_eq, an_db = anim_inc(prefix, cols, with_ground)
    rows = len(tmap) // 2 // cols
    tiles = strips(til)
    map_strips[1] = tiles                       # (E1: no tile banks; the strips go into the free slots)
    tile_bank = 0
    map_bank = CODE_BANKS
    if rows != 16:
        print(f"the map has {rows} rows: msx/game.asm draws 16 (one 256-line page)", file=sys.stderr)
        return 1
    if len(til) // 128 > 512:
        print(f"{len(til) // 128} tiles, over the tile cache's TC_TILES (512)", file=sys.stderr)
        return 1
    blob_at = []
    bank = map_bank + (len(tmap) + BANK - 1) // BANK
    for name, path in blobs:
        if name == "SPN":                       # (map 1's spawn list: its format, as the other maps')
            try:
                spawn_records(path, diff)
            except ValueError as e:
                print(f"map 1's spawn list: {e}", file=sys.stderr)
                return 1
        blob_at.append((name, path, bank))
        bank += (path.stat().st_size + BANK - 1) // BANK
    ram2_bank = bank                            # (its bank, after the blobs)
    far_bank = ram2_bank + (1 if ram2 else 0)   # (the far code's, after it)
    hi_end = SFX_BANK + ((sfx.stat().st_size + BANK - 1) // BANK if sfx else 0)
    blobs_hi += blobs_end
    if en2_last:
        blobs_hi.sort(key=lambda nb: nb[0] == "EN2")
    if blobs_hi:                                # (after the effects; read at 8000h, so never in a bank
        bank = hi_end                           # whose low 6 bits
        for name, path in blobs_hi:             # are 3Fh: the Konami SCC mapper then shows the SCC's
            n = (path.stat().st_size + BANK - 1) // BANK               # registers at 9800h, the MSX
            while any(b & 0x3F == 0x3F for b in range(bank, bank + n)):  # Pico+ at B800h too)
                bank += 1
            blob_at.append((name, path, bank))
            bank += n
        if bank > 256:
            print(f"the blobs after the effects reach bank {bank}, past 2 MB", file=sys.stderr)
            return 1
        hi_end = bank
    crates_inc(prefix, out.parent / "crates.inc", with_ground)
    # E1 (docs/ROM_BUDGET.md): the tile strips (16 tiles, 2 KiB) in free 2 KiB slots, read at 8000h:
    # the effects' banks' last 2 KiB (1800h-1FFFh: 9800h-9FFFh at 8000h, plain ROM but in a bank whose
    # low 6 bits are 3Fh), the music's banks' (tools/msxmusic.py PAGE: their first 6 KiB), the room at
    # the end of the data blobs' last banks; then, when those run out, whole banks after the last blob
    slots = []
    if sfx:
        nsfx = (sfx.stat().st_size + BANK - 1) // BANK
        slots += [(b, 0x1800) for b in range(SFX_BANK, SFX_BANK + nsfx) if b & 0x3F != 0x3F]
    def tail_slots(b0, size):
        if size <= 0:
            return []
        last = b0 + (size - 1) // BANK
        used = size - (last - b0) * BANK
        return [] if last & 0x3F == 0x3F else [(last, o) for o in range((used + 2047) // 2048 * 2048, BANK, 2048)]
    slots += tail_slots(map_bank, len(tmap))
    for name, path, b in blob_at:
        n = (path.stat().st_size + BANK - 1) // BANK
        if name.startswith("MUS"):
            slots += [(k, 0x1800) for k in range(b, b + n - 1) if k & 0x3F != 0x3F]
        slots += tail_slots(b, path.stat().st_size)
    # (the banks below the effects' first: the room after stage 1's own blobs, banks its play selects
    # anyway, so its strips add few new banks to a cartridge's page cache; the effects' holes next)
    slots.sort(key=lambda bo: (bo[0] >= SFX_BANK, bo[0], bo[1]))
    if v9k:                                     # (K5) the V9990 edition draws from its own blobs: no map's V9958 tile
        map_strips = {}                         # strips (msx/tiles.asm tc_load returns at once; st_stab all 0)
    need = sum(len(v) // 2048 for v in map_strips.values())
    fresh = hi_end
    while need > len(slots):                    # (whole banks after the last blob, 4 slots each; the
        if fresh & 0x3F != 0x3F:                # last bank, 255, stays empty)
            slots += [(fresh, o) for o in range(0, BANK, 2048)]
        fresh += 1
        if fresh > 255:
            print(f"the maps' {need} tile strips: no room left under 2 MB", file=sys.stderr)
            return 1
    strip_at = {}
    for num in sorted(map_strips):
        strip_at[num] = [slots.pop(0) for _ in range(len(map_strips[num]) // 2048)]
    (out.parent / "strips.inc").write_text(
        "; generated by tools/mkrom.py: each map's tile strips (E1, docs/ROM_BUDGET.md): a strip's bank and\n"
        "; its offset's high byte (2 KiB, read at 8000h); st_stab: the tables by map (0: none)\n"
        + "".join(f"st_strip{num}:\n" + "".join("        db " + ",".join(f"{b},{o >> 8}" for b, o in strip_at[num][i:i + 8]) + "\n"
                                               for i in range(0, len(strip_at[num]), 8)) for num in sorted(strip_at))
        + "st_stab:\n        dw " + ",".join(f"st_strip{n}" if n in strip_at else "0" for n in range(1, 8)) + "\n")
    print(f"tile strips: {need} in free slots ({len(slots)} slots left)")
    lone = {far_name(f, n): far_bank + n for n, f in enumerate(fars) if n not in far_in and far_bank + n < SND_BANK and n < farx}     # (ot0) --join's
    if any(g not in lone or h not in {far_name(f, n) for n, f in enumerate(fars) if f} or h in joins for g, h in joins.items()):
        print(f"--join {joins}: a far bank that is not in the row, or is itself put into another", file=sys.stderr)
        return 2
    pool = {far_bank + n for n, f in enumerate(fars) if (f is None or far_name(f, n) in joins) and far_bank + n < SND_BANK}     # (nf0) the free banks: the
    for name, path, b in blob_at:               # far banks left out, the rooms, the later maps' places but a --blobtail's host
        n = (path.stat().st_size + BANK - 1) // BANK
        if name in rooms or name in moved:
            pool |= set(range(b, b + n - any(bname == name for _, bname, _ in blob_tails)))
        elif name[:1] in "MS" and name[1:].isdigit() and int(name[1:]) in later:
            pool |= set(range(b, b + n - any(bname == name for _, bname, _ in blob_tails)))
    holed = {b + (path.stat().st_size + BANK - 1) // BANK for name, path, b in blob_at if name == "R4S"}    # (round 4's last sound ends there)
    if pool and GUARD_BANK >= fresh and all(n in far_in or far_bank + n < SND_BANK and n < farx for n in range(len(fars))):
        pool.add(GUARD_BANK)                    # (the guard's bank, when no far bank goes after the blobs: free but for its
                                                # tag, which msx/guard.asm alone reads, at power-on)
    late_b = {far_bank + n: late[far_name(f, n)] for n, f in enumerate(fars) if f is None and far_name(f, n) in late}      # (oc0) the banks that only the
    late_b |= {b + k: max(late.get(name, 0), late.get(f"{name}+{k}", 0)) for name, path, b in blob_at if name in rooms      # --fills after a --then take
               for k in range(path.stat().st_size // BANK)}
    late_b |= {b + k: moved[name] for name, path, b in blob_at if name in moved for k in range((path.stat().st_size + BANK - 1) // BANK)}      # (ot0)
    late_b |= {lone[g]: k for g, k in join_late.items()}
    if any(bname in moved for _, bname, _ in blob_tails):
        print("--move: a blob whose last bank holds a --blobtail", file=sys.stderr)
        return 1
    try:
        fill_to, pool_left, parts = {}, set(pool), [0] + [n for n, _, _ in then_at] + [len(fills)]
        for part, (i, j) in enumerate(zip(parts, parts[1:])):       # (ot0) as many parts as there are --thens, one after another
            held = {b for b in pool_left if late_b.get(b, 0) > part}
            items = [(name, int(path[1:]) * BANK if path[0] == "~" else 1 if path[0] == "!" else Path(path).stat().st_size, name in zero64) for name, path in fills[i:j]]
            items = [(name, n + BANK if name in behind else n, z) for name, n, z in items]       # (ots) a --behind's own bank
            for item in [t for t in items if t[0] in nexts]:        # (ot0) --next: its place is given, before the others look for theirs
                to = place_next(item, nexts[item[0]], {n: (b, path.stat().st_size) for n, path, b in blob_at if n not in fill_to} |
                                {n: (fill_to[n], Path(q).stat().st_size) for n, q in fills if n in fill_to and q[0] not in "~!"}, pool_left - held)
                fill_to[item[0]], items = to[0], [t for t in items if t is not item]
                pool_left -= set(to)
            to, pool_left = place_fills(items, pool_left - held, holed, {GUARD_BANK: GUARD_AT})
            fill_to.update(to)
            pool_left |= held
        sfx_n = min([(sfx.stat().st_size + BANK - 1) // BANK if sfx else 0] + [k for _, name, k, _, b, _ in rooms_in if name == "SFX" and b > TAIL_AT])
        tail_to, tail_left = place_tails([(name, Path(path).stat().st_size) for name, path in tail_in], SFX_BANK, sfx_n)     # (ot0: up to a --room in one of
        ends = {bname: BANK - path.stat().st_size for _, bname, path in blob_tails if bname in rooms}      # (om4s) the kept banks' empty starts
        heads = {b + (path.stat().st_size - 1) // BANK: ends[name] for name, path, b in blob_at if name in ends}
        span_to = {}
        for name, fname, path in spans_in:
            span_to[name] = place_span(path.stat().st_size, heads, fill_to, pool_left, fname, {n for n, q in fills if q[0] == "!"})
            heads.pop(span_to[name][0] + (span_to[name][2] < path.stat().st_size))
        behind_to = {name: place_behind(name, path.stat().st_size, host, fill_to, {n: q for n, q in fills}) for host, (name, path) in behind.items()}
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    fill_at = [(name, None if path[0] in "~!" else Path(path), fill_to[name]) for name, path in fills]
    blob_at = [r for r in blob_at if r[0] not in fill_to]       # (oc2: a later map that is back; its old place went to the --fills)
    far_banks, nb = [], fresh                   # (ROOM1) the far banks: in a row from far_bank below the
    for n in range(len(fars)):                  # sound's bank; the others after the last blob and the
        if n in far_in:                         # strips' fresh banks (none of them moves), never in a bank
            far_banks.append({name: b for name, _, b in blob_at + fill_at}[far_in[n]])     # whose low 6 bits are 3Fh (bank 255
            continue                            # included); (jy2) one in a blob's place there
        if far_bank + n < SND_BANK and n < farx:
            far_banks.append(far_bank + n)
            continue
        while nb & 0x3F == 0x3F:
            nb += 1
        far_banks.append(nb)
        nb += 1
    names = [far_name(f, n) for n, f in enumerate(fars)]
    for g, h in joins.items():                  # (ot0) --join: the other one's bank
        far_banks[names.index(g)] = far_banks[names.index(h)]
    p5x, p5x_data = None, b""                   # (PR5) --farx's second bank (P5X_BANK, never a 3Fh one): its
    if farx < len(fars):                        # assembly's bytes past the first 8 KiB (msx/probe5/p5.asm)
        while nb & 0x3F == 0x3F:
            nb += 1
        p5x, nb = nb, nb + 1
        if p5x > 254:
            print(f"--farx's second bank {p5x}: past 2 MB less the last bank", file=sys.stderr)
            return 1
    if poison:                                  # (m2a) the poison bank: the highest one free under the guard bank
        top = max([hi_end, fresh] + [b + 1 for b in far_banks] + ([p5x + 1] if p5x is not None else []))
        free_b = [b for b in range(top, GUARD_BANK) if b & 0x3F != 0x3F]
        if not free_b and top <= 255:           # (m2i3) none left under the guard (map 2's own cells took bank 253):
            free_b = [255]                      # the last bank, a lab build's only (OPFXSD 1.18 loads 255 banks: no
                                                # product's data there; mapped at 9000h its 9800h-9FFFh are the SCC's)
        if not free_b or not stubs_hi:
            print("--poison: no stub, or no free bank under the guard bank", file=sys.stderr)
            return 1
        stub_bank = free_b[-1]
    far_names = [far_name(f, n) for n, f in enumerate(fars)]     # (INT2) a farK.asm named by its file must not
    if len(set(far_names)) != len(far_names):                  # take another bank's name by its place
        print(f"two far banks with one name: {' '.join(far_names)}", file=sys.stderr)
        return 1
    if far_banks and max(far_banks) > 254:
        print(f"the far banks reach bank {max(far_banks)}: past 2 MB less the last bank", file=sys.stderr)
        return 1
    bank_of = {name: b for name, _, b in blob_at + fill_at}
    if any(f"S{n}" in fill_to or f"M{n}" not in bank_of or n in later - back for n in joined):
        print(f"--joined {sorted(joined)}: a map without its grid here, or its spawn list given as a --fill too", file=sys.stderr)
        return 1
    bank_of |= {f"S{n}": bank_of[f"M{n}"] for n in joined}
    try:                                        # (oc0) the --streams into the --rooms; those that no room holds go on after the --tails
        where = {**bank_of, **{far_name(f, n): far_banks[n] for n, f in enumerate(fars)}, "MAP": map_bank, "RAM2": ram2_bank, "SFX": SFX_BANK, "BANK": 0}      # (ot0) BANK+61: by its number
        room_at = []
        for spec, name, k, a, b, n in rooms_in:
            if name not in where or name in joins:
                raise ValueError(f"--room {spec}: " + (f"{name} is one bank with {joins[name]} (--join): that one's name" if name in joins else f"no bank of the name {name}"))
            if any((where[name] + k + j) & 0x3F == 0x3F for j in range(n)):
                raise ValueError(f"--room {spec}: a bank whose low six bits are 1 (the SCC's registers lie over its end at 9800h)")
            room_at.append((where[name] + k, a, (b - a) * n))
        spots = sorted((r, at, at + k) for r, room in zip(rooms_in, room_at) for at, _, k in tail_pieces(*room))
        for (r, _, end), (q, at, _) in zip(sorted(spots, key=lambda s: s[1]), sorted(spots, key=lambda s: s[1])[1:]):
            if at < end:
                raise ValueError(f"--room {r[0]} and --room {q[0]}: the same bytes of bank {at // BANK}")
        stream_to, rooms_left, over, parts = {}, [], [], [(0, 0)] + [(r, k) for _, r, k in then_at] + [(len(rooms_in), len(streams))]
        for (r, i), (q, j) in zip(parts, parts[1:]):        # (ot0) part by part: a part's streams into its rooms and what the parts before it left
            to, rooms_left, more = place_streams([(name, Path(path).stat().st_size, whole.get(name, 0)) for name, path in streams[i:j]], rooms_left + room_at[r:q])
            stream_to.update(to)
            over += more
        if over:
            tail_in = tail_in + [(name, path) for name, path in streams if name in over]
            tail_to, tail_left = place_tails([(name, Path(path).stat().st_size) for name, path in tail_in], SFX_BANK, sfx_n)
            streams = [(name, path) for name, path in streams if name not in over]
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    if poison:                                  # (nf0) a later map's rows in the tables keep the numbers of before, so that no
        for num in later - back:                # byte of those banks changes (no reader: nobody plays it); here the marker's
            bank_of[f"M{num}"] = bank_of[f"S{num}"] = stub_bank

    def blob_last_bank(bname):                  # (m2g) --blobtail's bank: the blob's last
        bpath, b = {n: (p, k) for n, p, k in blob_at}[bname]
        return b + (bpath.stat().st_size - 1) // BANK
    # maps 2-7's set (--m27; tools/convsets.py, docs/FULL_PORT_PLAN.md 8.6): its blobs, RoboCop's delta made
    # for the place it got (tools/sprblob.py delta_rebase: its records' banks counted from SPR_BANK), and
    # FAR4's mapset.inc: each map's set, its palette under the grades, the bike's colours
    replace = {}
    spd_s3b = spd_w3b = 0
    ms = ["; generated by tools/mkrom.py: the maps' sets (msx/far4.asm x_map_set; docs/FULL_PORT_PLAN.md 8.6)"]
    m27_blobs = ("SPD", "FL27", "FL28", "BM27", "GN27", "BK27")
    if m27_maps:
        stubbed = {name for name, _ in stubs_hi}     # (m2a) the V9990 edition's stubs stand in for their blobs
        miss = [n for n in m27_blobs + ("SPR",) if n not in bank_of and n not in stubbed]
        if miss or not m27_maps <= set(st_rows):
            print(f"--m27 {sorted(m27_maps)}: no blob {' '.join(miss)}, or a map not given (--map)", file=sys.stderr)
            return 1
        path_of = {name: path for name, path, _ in blob_at}
    if m27_maps and "SPD" in stubbed:           # (m2a) RoboCop's delta a stub (the V9990 edition): spr_hb stays SPR_BANK
        spd_s3b = spd_w3b = stub_bank           # on every map (ms_b27's first byte); the heads' code still assembles
        ms.append("ms_b27:     db SPR_BANK, BM27_BANK, GN27_BANK, FL27_BANK, FL28_BANK, BK27_BANK   ; maps 2-7's banks"
                  " (SPD a stub: stage 1's head)")     # (msx/st3.asm, robosprites.asm: their spr_hb writes gated, V9K)
    elif m27_maps:
        eq = sprblob.equates(path_of["SPR"].with_suffix(".inc").read_text())
        dq = sprblob.equates(path_of["SPD"].with_suffix(".inc").read_text())
        spr, delta = path_of["SPR"].read_bytes(), path_of["SPD"].read_bytes()
        n = eq["SPR_COMPS"]
        try:                                    # (its lookups and shot patterns are stage 1's: the engine
            sprblob._spr_checks(spr, delta, n, eq["SPR_SHOTS"] + sprblob.ENTRY * sprblob.SPR_NSHOTS, "SPD")
            replace["SPD"] = sprblob.delta_rebase(delta, n, dq["SPD_REL"], bank_of["SPD"] - bank_of["SPR"],
                                                  dq.get("SPD_S3"), dq.get("SPD_W3"))
            spd_s3b = bank_of["SPD"] + dq["SPD_S3"] if "SPD_S3" in dq else 0
            spd_w3b = bank_of["SPD"] + dq["SPD_W3"] if "SPD_W3" in dq else 0
        except ValueError as e:                 # reads them from SPR_BANK)
            print(f"RoboCop's delta: {e}", file=sys.stderr)
            return 1
        ms.append(f"SPD_REL:    equ {bank_of['SPD'] - bank_of['SPR']}   ; the delta's first bank less SPR_BANK (rebased)")
        ms.append("ms_b27:     db SPD_BANK, BM27_BANK, GN27_BANK, FL27_BANK, FL28_BANK, BK27_BANK   ; maps 2-7's banks")
    else:
        ms.append("ms_b27:     db SPR_BANK, BM_BANK, GN_BANK, FLD_BANK, 0, BIKE_BANK  ; (no maps 2-7 set: stage 1's)")
    ms.append("ms_tab:     ; by map 1-7: its set (bit 0 maps 2-7's, bit 1 the gunman's second atlas, palette 8), its palette's"
              " bank and address at 8000h (its grades in its blob M<n>; 0: pal_grades)")
    prefix_of = dict(maps)
    for num in range(1, 8):
        if num not in m27_maps:
            ms.append("        db 0, 0\n        dw 0")
            continue
        mp = prefix_of[num]
        raw = (mp.with_suffix(".show.pal") if mp.with_suffix(".show.pal").exists() else mp.with_suffix(".pal")).read_bytes()
        m27.check_core(raw, f"map {num}'s palette ({mp})")
        if raw[2:16] != pal[2:16]:              # (entries 1-7: RoboCop's, stage 1's own: the HUD and the texts)
            print(f"map {num}'s palette: entries 1-7 are not stage 1's", file=sys.stderr)
            return 1
        sp = out.parent / f"spawn{num}.bin"
        recs = sp.read_bytes() if sp.exists() else b""
        two = any(recs[k] == 0x02 and recs[k + 10] == 8 for k in range(0, len(recs), spawnlist.SPAWN_LEN))
        ms.append(f"        db {1 | (2 if two else 0)}, {bank_of[f'M{num}'] + pal_at[num] // BANK}   ; map {num}: its grades"
                  f" from {mp.name}\n        dw {0x8000 + pal_at[num] % BANK}")
    # each map's tune: stage_tune_table $3BC4 by map ($33 maps 1, 3, 5; $35 maps 2, 4, 6; $37 map 7) as
    # the MSX's numbers (tools/msxmusic.py MUSIC + MUSIC_MAPS: tune 1 $33, 6 $35, 7 $37); the clock ($2348)
    st_tune = {2: 6, 3: 1, 4: 6, 5: 1, 6: 6, 7: 7}
    st_min = {2: 3, 3: 4, 4: 4, 5: 4, 6: 5, 7: 5}
    en2_stub = any(name == "EN2" for name, _ in stubs_hi)     # (K5) EN2 a stub: st_ebank 1 (never read, not 0: ENE)
    if en2_maps and (("EN2" not in bank_of and not en2_stub) or not en2_maps <= set(st_rows)):
        print(f"--en2 {sorted(en2_maps)}: no blob EN2, or a map not given (--map)", file=sys.stderr)
        return 1
    lines = ["; generated by tools/mkrom.py: st_tab's rows for maps 2-7 (msx/gameinit_far.asm; ST_LEN 17:",
             "; columns, a row's bytes, the camera's last x, the spawner's end, the tiles', map's, spawn",
             "; list's banks, the records, the tune, the minutes, map 1's flag, the type bank (FAR6, the sixth",
             "; --far: msx/far6.asm), the boss bank, EN2's first bank (0: ENE)); 0s: a map not converted yet"]
    xbank = "FAR6_BANK" if len(fars) >= 6 else "0"
    far_names = {far_name(f, n) for n, f in enumerate(fars)}
    boss_bank = {2: "FAR8", 4: "FAR11", 3: "FAR25", 5: "FAR26", 6: "FAR20", 7: "FAR22"}  # each map's boss bank (F8c: map 3's crane, FAR25; F10d2: map 5's, FAR26; M6c: map 6's robots, FAR20; F12b1: map 7's $25, FAR22)
    if "FAR53" in far_names:                    # (oc2) the V9990 edition: map 6's with its drawing there (msx/v9k/v9mach8.asm)
        boss_bank[6] = "FAR53"
    if "FAR55" in far_names:                    # (ot2) map 7's the same way (msx/v9k/v9mach9.asm)
        boss_bank[7] = "FAR55"
    boss_real = {far_name(f, n) for n, f in enumerate(fars) if f}    # (a reserved bank, "-", holds no boss)
    type_bank = {m: f for m, f in ((4, "FAR40"), (3, "FAR44"), (5, "FAR48"), (6, "FAR52"), (7, "FAR52")) if f in far_names}     # (jy5, nf2, om2, oc2) maps with a type bank of their own; (ot2) one for maps 6 and 7
    boss_real |= {boss_bank[m] for m in later - back if m in boss_bank and not poison}     # (nf0: a later map's row as it was)
    for num in range(2, 8):
        if num in st_rows:
            mcols, nrec, has_s, mrows = st_rows[num]
            sb = bank_of.get(f"S{num}", 0)
            lines += [f"        db {mcols}             ; map {num}",
                      f"        dw {mcols * 2}, {mcols * 16 - 256}, {256 + 16 * mcols}",
                      f"        db 0, {bank_of[f'M{num}']}, {sb}, {nrec}, {st_tune[num]}, {st_min[num]}, 0",
                      f"        db {type_bank[num] + '_BANK' if num in type_bank else xbank}, {boss_bank.get(num, 'X') + '_BANK' if boss_bank.get(num) in boss_real else 0}, "
                      f"{(stub_bank if en2_stub else bank_of['EN2']) if num in en2_maps else 0}"]       # (F5's b6: map 2's boss, msx/van.asm in FAR8, b6b; F7f: map 4's, msx/boss4.asm in FAR11; F8c: map 3's, msx/crane.asm in FAR25; F10d2: map 5's, msx/boss5.asm in FAR26)
        else:
            lines.append(f"        ds 17, 0           ; map {num}: not converted yet")
    st_text = "\n".join(lines) + "\n"
    for n, f in enumerate(fars):                # (nf0) a later map's boss bank as a number: the stubs' lint knows its name, and
        if far_name(f, n) in {boss_bank.get(m) for m in later - back}:     # nobody reads that row
            st_text = st_text.replace(f"{far_name(f, n)}_BANK", str(far_banks[n]))
    (out.parent / "stages.inc").write_text(st_text)
    # sd_tab (msx/sdinit_far.asm x_sd_init, in FAR19 since F5x3): maps 2-7's solids, their bank and address at 8000h (0: none)
    lines = ["; generated by tools/mkrom.py: sd_tab, maps 2-7's solids (msx/solids.asm): bank, address; 0 none",
             "sd_tab:"]
    for num in range(2, 8):
        if num in sd_at:
            lines.append(f"        db {bank_of[f'M{num}'] + sd_at[num] // BANK}\n        dw {0x8000 + sd_at[num] % BANK}")
        else:
            lines.append("        db 0\n        dw 0")
    (out.parent / "solids.inc").write_text("\n".join(lines) + "\n")
    for num, p in ff_src.items():               # (F10b2) the fighters' RAM (msx/ram.inc FF_RAM) is the row table's tail
        lim = 110 if num == 7 else 64           # (F12a5) maps 5-6's pairs at FF_RAM (+128); map 7's at FF_MP7: its rows up to FF_JOB (+220)
        if FF_MAPS.get(p) and num in st_rows and st_rows[num][3] > lim:
            raise SystemExit(f"map {num}: {st_rows[num][3]} rows with fixed fighters (msx/ram.inc FF_RAM: {lim} at most)")
    ffs = {n: FF_MAPS.get(p, []) for n, p in ff_src.items()}
    if ffs.get(7):                              # (ot4)
        ffs[7] = ff_walk(ffs[7], (out.parent / "spawn7.bin").read_bytes())
    (out.parent / "ff_tab.inc").write_text(ff_table(ffs, diff,
                                                    {n: FF_CELLS.get(p, {}) for n, p in ff_src.items()},
                                                    46 if any(n == 6 for n, _ in maps) else 13))
    # pc_tab (msx/pieces.asm x_pc_mask): maps 2-7's scenery pieces, their bank and address at 8000h (0: none)
    lines = ["; generated by tools/mkrom.py: pc_tab, maps 2-7's scenery pieces (msx/pieces.asm): bank, address; 0 none",
             "pc_tab:"]
    for num in range(2, 8):
        if num in pc_at:
            lines.append(f"        db {bank_of[f'M{num}'] + pc_at[num] // BANK}\n        dw {0x8000 + pc_at[num] % BANK}")
        else:
            lines.append("        db 0\n        dw 0")
    (out.parent / "pieces.inc").write_text("\n".join(lines) + "\n")
    lines = ["; generated by tools/mkrom.py: pc_tab for FAR24's copy of msx/pieces.asm (TRX1), the maps whose pieces mask on the R800 only",
             "pc_tab:"]
    lines += ["        db 0\n        dw 0"] * 6           # (FAR24's assembly writes it again with the head's place)
    (out.parent / "pieces1.inc").write_text("\n".join(lines) + "\n")
    for name, path in [(name, path) for name, path, _ in blob_at] + [(name, Path(path)) for name, path in streams]:      # (F5's b6; ot0: a piece's) a blob's table for a far bank (tools/msxvan.py's
        tab = path.with_name(path.stem + "_tab.inc")   # van_tab.inc: msx/far8.asm includes it)
        if tab.exists():
            (out.parent / tab.name).write_text(tab.read_text())
    # st_tab2's rows (msx/gameinit_far.asm; ST2_LEN 14), maps 1-7: the rows, the flags (bit 0: the
    # vertical scroll, R#23, the HUD in page 3), the view's first line under the arcade's camera (its
    # 200 of the arcade's 240: 34, or 48 where the camera keeps his feet 240 lines down), the camera's
    # L ($188B2), RoboCop's start, the camera's start ($24FA, $248A; docs FULL_PORT_PLAN.md), the
    # camera's last y
    starts = {1: (384, 480, 256, 256, 0x20), 2: (384, 480, 256, 256, 0x20), 3: (384, 992, 256, 752, 0x10),
              4: (384, 736, 256, 512, 0x20), 5: (384, 480, 256, 256, 0x10), 6: (384, 1248, 256, 1008, 0x10),
              7: (384, 1760, 256, 1520, 0x10)}
    if os.environ.get("LAB_START3"):            # (F8c, lab builds only, never the product's: map 3 started elsewhere,
        starts[3] = tuple(int(v) for v in os.environ["LAB_START3"].split(",")) + (0x10,)   # its boss: 1700,480,1536,256
        print(f"LAB_START3: map 3 starts at {starts[3][:4]} (a lab build)", file=sys.stderr)
    lines = ["; generated by tools/mkrom.py: st_tab2's rows for maps 1-7 (msx/gameinit_far.asm; ST2_LEN 14:",
             "; rows, flags, the view's first line, L, RoboCop's start x, y, the camera's start x, y, its",
             "; last y); 0s: a map not converted yet"]
    for num in range(1, 8):
        if num == 1 or num in st_rows:
            mrows = rows if num == 1 else st_rows[num][3]
            rx, ry, cx, cy, L = starts[num]
            vert = 1 if mrows > 16 else 0
            viewy = 48 if (vert and L == 0x10) else 34
            if vert and 143 <= (cy - 256 + viewy) % 256 <= 165:     # (msx/far2.asm fx_tbase: READY?'s
                print(f"map {num}: its start's R#23 {(cy - 256 + viewy) % 256} puts READY?'s texts across"
                      " the ring's wrap (msx/far2.asm fx_tbase)", file=sys.stderr)    # lines 90-113)
                return 1
            lines += [f"        db {mrows}, {vert}, {viewy}, {L}          ; map {num}",
                      f"        dw {rx}, {ry}, {cx}, {cy}, {mrows * 16}"]
        else:
            lines.append(f"        ds 14, 0           ; map {num}: not converted yet")
    (out.parent / "stages2.inc").write_text("\n".join(lines) + "\n")
    # the camera's locks (docs/FULL_PORT_PLAN.md 7, spec_movement.md 2; build/conv/maps.json, from the
    # 68000 program by tools/mapinfo.py): by map, its 128-px lock grid (task_03 $2CB2: a lock nibble by
    # RoboCop's place, bit 0 right, 1 down, 2 left, 3 up; a byte a cell) and its front block map's used
    # 256-px blocks (task_06, FUN_4688: the camera never enters an empty one; a byte a block), from the
    # map's world origin (256, 256); cl_tab: the grid, its columns, the blocks, their columns, by map
    mj = Path(prefix).parent / "maps.json"
    if not mj.exists():                         # (F7u: a regenerated tree without it built no locks, no lift)
        print(f"{mj}: missing (make mapinfo): the camera's locks and the lifts", file=sys.stderr)
        return 1
    mapsj = json.loads(mj.read_text())
    cl = ["; generated by tools/mkrom.py: the camera's locks by map (msx/vscroll_far.asm); 0: none", "cl_tab:"]
    m6_on = any(n == 6 for n, _ in maps)        # (M6a5b) map 6 in the ROM (rom.inc M6_ON): without it camlocks.inc
    if not m6_on:                               # and lifts.inc are main's byte for byte (FAR2 has room then)
        data = []
        for num in range(1, 8):
            m = mapsj.get(str(num))
            if m is None or (num != 1 and num not in st_rows):
                cl.append("        dw 0\n        db 0\n        dw 0\n        db 0")
                continue
            g = m["locks_128px"]
            b = m["blocks"]["used"]
            cl.append(f"        dw cl_g{num}\n        db {len(g[0])}\n        dw cl_b{num}\n        db {len(b[0])}")
            data.append(f"cl_g{num}:  ; {len(g)} rows of {len(g[0])}")
            data += ["        db " + ",".join(str(int(c, 16)) for c in row) for row in g]
            data.append(f"cl_b{num}:  ; {len(b)} rows of {len(b[0])}")
            data += ["        db " + ",".join(c for c in row) for row in b]
    else:
        tables = {}                                 # (M6a: FAR2 is full) the grids and block maps packed into one
        ents = []                                   # stream, cl_data: a table found whole in it is shared, else
        for num in range(1, 8):                     # appended over the stream's tail where that matches; the
            m = mapsj.get(str(num))                 # entries after the last map the ROM has are left out (cl_ent
            if m is None or (num != 1 and num not in st_rows):      # never reads them)
                ents.append(None)
                continue
            g = m["locks_128px"]
            b = m["blocks"]["used"]
            tables[f"cl_g{num}"] = bytes(int(c, 16) for row in g for c in row)
            tables[f"cl_b{num}"] = bytes(int(c) for row in b for c in row)
            ents.append((num, len(g[0]), len(b[0]), f"{len(g)} rows of {len(g[0])}, {len(b)} of {len(b[0])}"))
        stream, at = bytearray(), {}
        for name, tb in sorted(tables.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            k = stream.find(tb)
            if k < 0:
                ov = next((o for o in range(min(len(tb), len(stream)), 0, -1) if stream.endswith(tb[:o])), 0)
                k = len(stream) - ov
                stream += tb[ov:]
            at[name] = k
        while ents and ents[-1] is None:
            ents.pop()
        for e in ents:
            if e is None:
                cl.append("        dw 0\n        db 0\n        dw 0\n        db 0")
            else:
                num, gc, bc, txt = e
                cl.append(f"        dw cl_data+{at[f'cl_g{num}']}\n        db {gc}\n        dw cl_data+{at[f'cl_b{num}']}\n"
                          f"        db {bc}           ; map {num}: {txt}")
        data = ["cl_data:   ; " + f"{sum(len(t) for t in tables.values())} bytes of tables in {len(stream)}"]
        data += ["        db " + ",".join(str(v) for v in stream[i:i + 16]) for i in range(0, len(stream), 16)]
    (out.parent / "camlocks.inc").write_text("\n".join(cl + data) + "\n")
    # the lifts RoboCop rides (task_1B, msx/lift_far.asm; build/conv/maps.json from the 68000 program by
    # tools/mapinfo.py): lf_tab by map (0: none) -> a count, then per lift its x, bottom y, top y (words),
    # its look (byte) and checkpoint index (FFh none); lf_levels ($196B6), lf_back ($19466)
    lf = ["; generated by tools/mkrom.py: the lifts by map (msx/lift_far.asm); 0: none", "lf_tab:"]
    lfd = []
    for num in range(1, 8):
        m = mapsj.get(str(num))
        lifts = m.get("lifts", []) if m and (num == 1 or num in st_rows) else []
        if not lifts:
            lf.append("        dw 0")
            continue
        lf.append(f"        dw lf_m{num}")
        lfd.append(f"lf_m{num}:\n        db {len(lifts)}")
        lfd += [f"        dw {l['x']}, {l['bottom']}, {l['top']}\n        db {l['flags'] & 1}, {l['checkpoint']}" for l in lifts]
    if m6_on:                                   # (M6a: FAR2 is full) no entry after the last map the ROM has;
        last = max([1] + [n for n in range(2, 8) if n in st_rows])     # (M6a5b) never one of its maps: lf_init
        del lf[2 + last:]                       # reads every map's, and M6a's cut after the last map with lifts
    m7 = mapsj.get("7", {})                     # gave map 5 lf_m4's first bytes as its table (C801h, RAM)
    if not m6_on or any(m and (n == 1 or n in st_rows) and any(l["checkpoint"] != 255 for l in m.get("lifts", []))
                        for n, m in ((n, mapsj.get(str(n))) for n in range(1, 8))):    # map 7's checkpoints
        lfd.append("lf_levels:\n        dw " + ",".join(str(v) for v in m7.get("lift_levels", [0, 0, 0, 0])))
        lfd.append("lf_back:\n        dw " + ",".join(str(v) for v in m7.get("lift_back", [0] * 6)))
    else:                                       # (never read: lf_check and lf_call read them for a lift's
        lfd.append("lf_levels: equ lf_tab       ; (no map here has a checkpointed lift: never read)")
        lfd.append("lf_back:   equ lf_tab")
    (out.parent / "lifts.inc").write_text("\n".join(lf + lfd) + "\n")
    inc = out.parent / "rom.inc"
    inc.write_text("\n".join([
        f"; generated by tools/mkrom.py from {prefix}",
        f"NTILES:     equ {len(til) // 128}",
        f"MAP_BANK:   equ {map_bank}",
        f"MAP_COLS:   equ {cols}",
        f"MAP_ROWS:   equ {rows}",
        f"TAG:        equ {tag}",
        f"DAMAGE_X:   equ {tuning['DAMAGE_X']}",
        f"ENERGY:     equ {tuning['ENERGY']}",
        f"CHEAT:      equ {cheat['CHEAT']}",
        f"M6_ON:      equ {int(any(n == 6 for n, _ in maps))}",
        f"M7_ON:      equ {int(any(n == 7 for n, _ in maps))}",   # (F12a) map 7 in the ROM (Makefile M7_ON)   # (M6a5) map 6 in the ROM (Makefile M6_ON)
        f"SCCFX_ON:   equ {int(any(n == 'SCX' for n, _ in blobs_hi))}",   # (SND1) the effects as SCC voices (Makefile SCCFX_ON)
        f"INVULN:     equ {cheat['INVULN']}",
        f"LAB:        equ {lab}",
        f"V9K:        equ {v9k}",
        f"D4_ON:      equ {d4}",
        f"MAGNETS:    equ {int(mag > 0)}",
        f"MG_SLIDE:   equ {int(mag == 2)}",
        f"PC_MAPS:    equ {sum(1 << n for n in pc_at)}",
        f"PC_R8MAPS:  equ {(1 << p1_map) if p1_head else 0}",
        f"M5_CAP:     equ {m5cap}",
        f"RB_CAP:     equ {rbcap}",
        f"CROWDS:     equ {crowds}",
        f"THUG100:    equ {thug100}",
        f"RBV:        equ {rbv}",
        f"CR2W:       equ {cr2w}",
        f"CR2N:       equ {cr2n}",
        f"CR2T:       equ {cr2t}",
        f"CR2V:       equ {cr2v}",
        f"CR5F:       equ {cr5f}",
        f"CR6F:       equ {cr6f}",
        f"CR6W:       equ {cr6w}",
        *([f"FF_SLOTS:   equ {ffslots}"] if any(n == 6 for n, _ in maps) else []),   # (M6b3) the fighters' stream
        f"CAD_MAX:    equ {cad[0]}",
        f"CAD_ADAPT:  equ {cad[1]}",
        f"CAD_DOWN:   equ {cad[2]}",
        f"CAD_ONE:    equ {cad[3]}",
        f"CAD_B4:     equ {cad[4]}",
        f"TAG_FG:     equ {lightest_darkest(pal)[0]}",
        f"TAG_BG:     equ {lightest_darkest(pal)[1]}",
        f"RAM2_BANK:  equ {ram2_bank}",
        f"FAR_BANK:   equ {far_bank}",
    ] + [f"{far_name(f, n)}_BANK:  equ {far_banks[n]}" for n, f in enumerate(fars) if n] + (
        [f"P5X_BANK:   equ {p5x}"] if p5x is not None else []) + [
        f"SFX_BANK:   equ {SFX_BANK}",
        f"SPD_S3B:    equ {spd_s3b}            ; (F7h1) state 3's first head (0: none; msx/st3.asm)",
        f"SPD_W3B:    equ {spd_w3b}            ; (F7r) the rifle's head (0: none; msx/robosprites.asm)",
    ] + an_eq + [f"{name}_BANK: equ {bank_of[name]}" for name, _, _ in blob_at + fill_at if name not in far_in.values()] + [f"{name}_BANK: equ {stub_bank}" for name, _ in stubs_hi]
      + [f"FAROUT{n}:   equ {int(n in farout)}            ; (oc0) FAR{n} left out until its round comes (--farout)" for n in FAROUTS]
      + [ln for name, (b, o, n) in (tail_to | stream_to).items() for ln in (f"{name}_BANK: equ {b}", f"{name}_AT: equ {0x8000 + o}", f"{name}_LEN: equ {n}")]
      + [Path(path).with_suffix(".inc").read_text().rstrip("\n") for name, path in streams if name in whole and Path(path).with_suffix(".inc").exists()]     # (ot0) a piece's numbers
      + [ln for name, fname, path in far_tails for ln in (
          f"{name}_BANK: equ {far_banks[[far_name(f, n) for n, f in enumerate(fars)].index(fname)]}",
          f"{name}_AT: equ {0x8000 + BANK - path.stat().st_size}")]
      + [ln for name, _, _ in spans_in for ln in (f"{name}_BANK: equ {span_to[name][0]}", f"{name}_AT: equ {0x8000 + span_to[name][1]}")]
      + [ln for name, (b, o, _) in behind_to.items() for ln in (f"{name}_BANK: equ {b}", f"{name}_AT: equ {0x8000 + o}")]
      + [ln for name, bname, path in blob_tails for ln, in (
          [f"{name}_BANK: equ {blob_last_bank(bname)}"], [f"{name}_AT: equ {0x8000 + BANK - path.stat().st_size}"])]) + "\n" + "".join(
        path.with_suffix(".inc").read_text() for name, path in stubs_hi    # (jy2: M26's left out as the blobs' below)
        if path.with_suffix(".inc").exists() and not (name[:1] in "TMS" and name[1:].isdigit())) + "".join(
        path.with_suffix(".inc").read_text() for name, path, _ in blob_at + fill_at
        if path and path.with_suffix(".inc").exists() and not (name[:1] in "TMS" and name[1:].isdigit())   # (--map's: none;
        and name != "SPD"))                     # the delta's SPD_REL is its converter's place: mapset.inc's)
    pat = tag_patterns(f"TEST{tag}".ljust(6) + f"{tuning['ENERGY']:02d}") if tag else bytes(128)
    digits = b"".join(bytes(g << 3 for g in FONT[str(d)]) for d in range(10))
    (out.parent / "tag.inc").write_text(
        "tag_pat:  ; a test build's tag in four 16x16 sprites (TAG = 0: unused), tools/mkrom.py\n"
        + "".join("        db " + ",".join(str(b) for b in pat[i:i + 16]) + "\n" for i in range(0, 128, 16))
        + "tag_digits:  ; 0-9, 5x7, a byte a line (the energy's)\n"
        + "".join("        db " + ",".join(str(b) for b in digits[i:i + 7]) + "\n" for i in range(0, 70, 7)))
    gnd = prefix.with_suffix(".gnd")            # the ground (tools/ground.py): per map column, masks
    cells = gnd.read_bytes() if gnd.exists() else bytes(16 * cols)     # of its solid and street rows
    solid = [sum(1 << r for r in range(16) if cells[r * cols + c] & 0x80) for c in range(cols)]
    street = [sum(1 << r for r in range(16) if cells[r * cols + c] == 0x81) for c in range(cols)]
    (out.parent / "ground.inc").write_text(     # (map 1's ground is in its words since F4: msx/obj01.asm)
        "; the stage's ground (tools/ground.py's cells): in map 1's words, bits 9-15 (tools/mkrom.py)\n"
        f"GND_COLS:  equ {cols}\n")
    (out.parent / "anim.inc").write_text(
        "; a prop's animated cell, each VDP's phases' changed rows and bytes, and the V9958's map patch\n"
        "; (tools/mkrom.py)\n" + an_db + car_inc(prefix, cars))
    # the hostage taker's VDP pictures (F5's b2: tools/msxtaker.py, the blob TK27, maps 2-7's set): his class's
    # pictures' table (the converter's taker_tab.inc from the blob's folder, or an empty one) and the blob's
    # first bank, as tkpics.inc (msx/far5.asm; a name of its own: the blob's folder is on the include path)
    tk_path = dict((name, path) for name, path, _ in blob_at).get("TK27")
    tk_tab = tk_path.parent / "taker_tab.inc" if tk_path else None
    if tk_path and not tk_tab.exists():
        print(f"TK27: no {tk_tab} beside the blob (tools/msxtaker.py)", file=sys.stderr)
        return 1
    (out.parent / "tkpics.inc").write_text((tk_tab.read_text() if tk_tab else
        "; generated by tools/mkrom.py: no blob TK27, no taker's pictures (msx/bikevdp.asm's class $03 unused)\n"
        "tk_pics:    ds 160, 0\n")
        + f"tk_bank:    db {'TK27_BANK' if tk_path else 0}   ; (tools/mkrom.py: the first bank of the blob TK27)\n")
    (out.parent / "mapset.inc").write_text("\n".join(ms) + "\n")
    (out.parent / "pal.inc").write_text(
        "; the stage's 16 colours (V9938 format) under each colour grade (tools/msxgrade.py), from\n"
        "; tools/mkrom.py: the game starts in GRADE0, a test build's keys 1-3 switch them\n"
        f"GRADES:    equ {len(GRADES)}\n"
        f"GRADE0:    equ {GRADE_DEFAULT}\n"
        "pal_grades:\n"
        + "".join("        db " + ",".join(str(b) for b in grade_pal(pal, g)) + "\n" for g in range(len(GRADES)))
        + "pal_tx:     ; the same with entry 11 the texts' edge (tools/convsets.py TX_EDGE: msx/far4.asm x_tx_on)\n"
        + "".join("        db " + ",".join(str(b) for b in grade_pal(pal[:22] + convsets.tx_edge_pair() + pal[24:], g))
                  + "\n" for g in range(len(GRADES))))
    code = out.with_suffix(".code.bin")
    incs = []                                   # (and the blobs' folders: their data includes)
    for path in [p for _, p, _ in blob_at] + [p for _, p in stubs_hi]:     # (K3c: a stub's folder too; nf0: a --fill's never:
        if str(path.parent) not in incs:        # z80asm looks into the last folder first, and round 5's v9k.inc is not round 1's)
            incs += [str(path.parent)]
    r = subprocess.run(["z80asm", "-I", str(inc.parent), "-I", str(Path(asm).parent)] + [a for d in incs for a in ("-I", d)]
                       + ["-o", str(code), "--label=" + str(out.with_suffix(".labels")), str(asm)],
                       capture_output=True, text=True)
    if r.returncode or not code.exists():
        print(r.stdout + r.stderr, file=sys.stderr)
        return 1
    labels = {}
    for line in out.with_suffix(".labels").read_text().splitlines():
        name, _, val = line.partition(":")
        if val.strip().startswith("equ $"):
            labels[name] = int(val.strip()[5:], 16)
    zero = sorted(n for n, v in labels.items() if v == 0 and n not in ZERO_OK)
    if zero:            # (z80asm gives an equ that refers to a symbol defined later the value 0, silently)
        print(f"labels at 0 (a forward reference in an equ?): {' '.join(zero)}", file=sys.stderr)
        return 1
    r2 = b""
    if ram2:
        (out.parent / "main_labels.inc").write_text(out.with_suffix(".labels").read_text())
        r2bin = out.with_suffix(".ram2.bin")
        r = subprocess.run(["z80asm", "-I", str(out.parent), "-I", str(ram2.parent), "-o", str(r2bin),
                            "--label=" + str(out.with_suffix(".ram2.labels")), str(ram2)], capture_output=True, text=True)
        if r.returncode or not r2bin.exists():
            print(r.stdout + r.stderr, file=sys.stderr)
            return 1
        r2 = r2bin.read_bytes()
        room = labels["RAM2_END"] - labels["RAM2_AT"]
        if "RAM3_AT" in labels:                 # (its second part, RAM3, after RAM2's room)
            room += labels["RAM3_END"] - labels["RAM3_AT"]
            # (the field objects' state, fo_blk .. cr_jk, is the variables' last: msx/ram.inc checks that
            # fx_cmd and fx_addr lie apart from it, in tag_buf, since round 2's first step)
            if labels["cr_jk"] + 1 > labels["RAM3_AT"]:
                print("the variables reach RAM3_AT", file=sys.stderr)
                return 1
        if len(r2) > room or len(r2) > BANK or labels["ERAM_END"] > labels["RAM2_AT"]:
            print(f"msx/ram2.asm: {len(r2)} bytes for {room}, or ERAM_END over RAM2_AT", file=sys.stderr)
            return 1
        l2 = {}
        for line in out.with_suffix(".ram2.labels").read_text().splitlines():
            name, _, val = line.partition(":")
            if val.strip().startswith("equ $"):
                l2[name] = int(val.strip()[5:], 16)
        bad = [n for n in l2 if n.startswith("j_") and labels.get(n[2:]) != l2[n]]
        if bad:                                 # (the jump table against msx/equ.inc's entry points)
            print(f"msx/ram2.asm's jump table: {' '.join(bad)} not at msx/equ.inc's address", file=sys.stderr)
            return 1
    rx = b""
    if ramx:
        if not r2:
            print("--ramx needs --ram2 (the overlay is kept in RAM2's bank)", file=sys.stderr)
            return 1
        (out.parent / "main_labels.inc").write_text(out.with_suffix(".labels").read_text())
        rxbin = out.with_suffix(".ramx.bin")
        r = subprocess.run(["z80asm", "-I", str(out.parent), "-I", str(ramx.parent), "-o", str(rxbin),
                            "--label=" + str(out.with_suffix(".ramx.labels")), str(ramx)], capture_output=True, text=True)
        if r.returncode or not rxbin.exists():
            print(r.stdout + r.stderr, file=sys.stderr)
            return 1
        rx = rxbin.read_bytes()
        at = labels["RAMX_SRC"] - 0x8000
        rx_end = labels.get("RAMX2_END", labels["RAMX_END"])      # (F5's b4b: its second part)
        if len(rx) > rx_end - labels["RAMX_AT"] or len(r2) > at or at + len(rx) > BANK:
            print(f"{ramx}: {len(rx)} bytes for {rx_end - labels['RAMX_AT']}, or RAM2's code "
                  f"({len(r2)} bytes) past RAMX_SRC", file=sys.stderr)
            return 1
        lx = {}
        for line in out.with_suffix(".ramx.labels").read_text().splitlines():
            name, _, val = line.partition(":")
            if val.strip().startswith("equ $"):
                lx[name] = int(val.strip()[5:], 16)
        bad = [n for n in lx if n.startswith("j_") and labels.get(n[2:]) != lx[n]]
        if bad or lx.get("j_outm32") != labels["RAMX_AT"]:     # (its jump table against msx/equ.inc's)
            print(f"{ramx}'s jump table: {' '.join(bad) or 'j_outm32'} not at msx/equ.inc's address", file=sys.stderr)
            return 1
    fbs = []
    far_labs: list = []                         # (jy10) each far bank's own labels
    for n, far in enumerate(fars):
        if far is None:                         # (ROOM1: a reserved bank, left empty)
            fbs.append(b"")
            far_labs.append({})
            continue
        if far_name(far, n) == "FAR24":       # (TRX1) before FAR24 (msx/pieces_r8.asm): the 1-bit strips into the tails
            p1_used = {}                        # of banks built before it, the largest first; p1shp.inc: each shape's
            for k, data in sorted(list(enumerate(p1_strips)) + ([("H", p1_head)] if p1_head else []),
                                  key=lambda kd: -len(kd[1])):  # (H: the head, its 16 FFh bytes first)
                for c in ("FAR15", "FAR12", "FAR16", "FAR13", "FAR14", "FAR19"):
                    fnl = [far_name(f, i) for i, f in enumerate(fars)]
                    ci = fnl.index(c) if c in fnl else n
                    if ci >= n or fars[ci] is None:
                        continue
                    off = BANK - p1_used.get(c, 0) - len(data)
                    if off >= len(fbs[ci]):
                        p1_used[c] = BANK - off
                        p1_place[k] = (c, ci, off, data)
                        break
                else:
                    print(f"the 1-bit strips of {len(data)} bytes: no far bank's tail holds them", file=sys.stderr)
                    return 1
            if p1_head:
                hc, _, hoff, _ = p1_place["H"]
                (out.parent / "pieces1.inc").write_text(
                    "; generated by tools/mkrom.py: pc_tab for FAR24's copy of msx/pieces.asm (TRX1): the 1-bit blob's head\n"
                    "pc_tab:\n" + "".join(f"        db {hc}_BANK\n        dw {0x8000 + hoff + PC_FF}\n" if n == p1_map
                                          else "        db 0\n        dw 0\n" for n in range(2, 8)))
            (out.parent / "p1shp.inc").write_text(
                "; generated by tools/mkrom.py: p1_shp (TRX1, msx/pieces.asm p1_keys): each shape's 1-bit strips, bank, address\n"
                "p1_shp:\n" + "".join(f"        db {p1_place[k][0]}_BANK\n        dw {0x8000 + p1_place[k][2]}\n"
                                      for k in range(len(p1_strips))))
        (out.parent / "main_labels.inc").write_text(out.with_suffix(".labels").read_text() + jxb(far_name(far, n)))
        sfx_n = ".far" if n == 0 else f".far{n + 1}"
        fbin = out.with_suffix(sfx_n + ".bin")
        flab = out.with_suffix(sfx_n + ".labels")
        r = subprocess.run(["z80asm", "-I", str(out.parent), "-I", str(far.parent)] + [a for d in incs for a in ("-I", d)] + ["-o", str(fbin),
                            "--label=" + str(flab), str(far)], capture_output=True, text=True)
        if r.returncode or not fbin.exists():
            print(r.stdout + r.stderr, file=sys.stderr)
            return 1
        fb = fbin.read_bytes()
        if n == farx and p5x is not None and len(fb) <= 2 * BANK:    # (PR5) the rest into P5X_BANK
            fb, p5x_data = fb[:BANK], fb[BANK:]
        if len(fb) > BANK:
            print(f"{far}: {len(fb)} bytes, over a bank's {BANK}", file=sys.stderr)
            return 1
        lf = {}
        for line in flab.read_text().splitlines():
            name, _, val = line.partition(":")
            if val.strip().startswith("equ $"):
                lf[name] = int(val.strip()[5:], 16)
        bad = [n_ for n_ in lf if n_.startswith("j_") and n_ not in labels and labels.get(n_[2:]) != lf[n_]]
        if bad:                                 # (its jump table against msx/equ.inc's entry points)
            print(f"{far}'s jump table: {' '.join(bad)} not at msx/equ.inc's address", file=sys.stderr)
            return 1
        if far.parent.name == "v9k" or far.name in ("far6.asm", "far24.asm", "far2.asm", "far10.asm", "far12.asm", "far14.asm", "far17.asm",
                                                    "far18.asm", "far23.asm", "far27.asm", "far28.asm", "far29.asm"):
            # (jy2; jy10: four for msx/v9k/v9gate4.asm; nf4: two for msx/v9k/v9gate5.asm; oc4: three for round 8's, oc8: FAR29) its own labels as Xnn_NAME, for the banks
            nn = far_name(far, n)[3:]           # after it (through fx_far: FAR35 calls routines of FAR30 and FAR34 that no
            # jump table names; FAR6's: the place of the tile cache's hook in page 1's RAM copy, TG_AT)
            (out.parent / f"far{nn}x.inc").write_text(
                f"; generated by tools/mkrom.py: {far.name}'s own labels (bank FAR{nn})\n"
                + "".join(f"X{nn}_{k}: equ {v:05X}h\n" for k, v in lf.items() if k not in labels and v < 0x10000))
        fbs.append(fb)
        far_labs.append(lf)
    names = [far_name(f, k) for k, f in enumerate(fars)]
    for end, typ, path, what in (("FAR36", "FAR40", rul4.SPEC, "map 4"), ("FAR43", "FAR44", rul4.SPEC5, "map 3"),
                                 ("FAR47", "FAR48", rul4.SPEC7, "map 5"), ("FAR51", "FAR52", rul4.SPEC8, "map 6")):
        if end not in names or typ not in names:
            continue
        # (jy10; nf4: map 3's) the round's rules in RAM: the pieces' table at its gate's bank's end
        blob = rul4.build({nm: (fars[k], far_banks[k], fbs[k], {**labels, **far_labs[k]}) for k, nm in enumerate(names) if fars[k] is not None},
                          lambda nm: out.with_suffix(".labels").read_text() + jxb(nm),
                          [out.parent] + [Path(d) for d in incs], out.parent / path.stem[2:], path=path, what=what)
        k = names.index(end)
        if len(fbs[k]) + len(blob) + 2 > BANK:
            print(f"{end}: no room for the rules' page's table ({len(blob)} bytes)", file=sys.stderr)
            return 1
        at = BANK - 2 - len(blob)
        fbs[k] = fbs[k].ljust(at, b"\0") + blob + (0xA000 + at).to_bytes(2, "little")
    try:                                        # (ot0) --dead: once the rules' pages are made from the whole code
        rul = [(name, x, y) for path in (rul4.SPEC, rul4.SPEC5, rul4.SPEC7, rul4.SPEC8) for name, _, x, y in rul4.spec(path)[0]]
        for name, a, b, first, last in sorted(dead_in):       # (a bank's entries before what they lead to)
            if name not in names or not fbs[names.index(name)]:
                raise ValueError(f"--dead {name}: no such far bank here")
            k = names.index(name)
            taken = [r for g, h in joins.items() if h == name for r in dead_living(g, dead_in)]
            fbs[k], n = dead_out(fbs[k], a, b, first, last, {**labels, **far_labs[k]}, name, [(x, y) for f, x, y in rul if f == name], taken)
            if n and name in joins:             # (its ret does not go into the other bank)
                raise ValueError(f"--join {name}={joins[name]}: {n} entries of its jump table lead into {first} to {last}, which is left out: a --dead line for them")
            print(f"dead code: {name} {0xA000 + a:04X}h-{0xA000 + b - 1:04X}h ({first} to {last}) left out, {n} entries of its jump table on a ret there")
        for g, h in joins.items():              # (ot0) --join, once each has lost what nobody runs
            fbs[names.index(h)], n = join_banks(g, h, dict(zip(names, fbs)), dead_in)
            fbs[names.index(g)] = b""
            print(f"joined: {g}, {n} bytes of code at their own places in {h}'s bank {far_banks[names.index(h)]}")
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    for k, (c, ci, off, data) in sorted(p1_place.items(), key=lambda kv: str(kv[0])):   # (TRX1) into their tails
        fb = bytearray(fbs[ci].ljust(BANK, b"\0"))
        if len(fbs[ci].rstrip(b"\0")) > off and fbs[ci][off:off + len(data)].strip(b"\0"):
            print(f"{c}: its code reaches the 1-bit strips at {off}", file=sys.stderr)
            return 1
        fb[off:off + len(data)] = data
        fbs[ci] = bytes(fb)
        print(f"map {p1_map}'s 1-bit blob, {'its head' if k == 'H' else f'shape {k}'}: {len(data)} bytes in {c} (bank {far_banks[ci]}) at {0x8000 + off:04X}h")
    sb = b""
    if snd:
        (out.parent / "main_labels.inc").write_text(out.with_suffix(".labels").read_text())
        sbin = out.with_suffix(".snd.bin")
        r = subprocess.run(["z80asm", "-I", str(out.parent), "-I", str(snd.parent)] + [a for d in incs for a in ("-I", d)] + ["-o", str(sbin),
                            "--label=" + str(out.with_suffix(".snd.labels")), str(snd)], capture_output=True, text=True)
        if r.returncode or not sbin.exists():
            print(r.stdout + r.stderr, file=sys.stderr)
            return 1
        sb = sbin.read_bytes()
        if sb[:1] != b"\xc3":                   # (its jump table first: nothing assembled before its org)
            print(f"{snd}: the bank does not start with its jump table", file=sys.stderr)
            return 1
        if len(sb) > 0x1800:                    # (9800h on: the SCC's registers)
            print(f"{snd}: {len(sb)} bytes, over 6 KB", file=sys.stderr)
            return 1
        ls = {}
        for line in out.with_suffix(".snd.labels").read_text().splitlines():
            name, _, val = line.partition(":")
            if val.strip().startswith("equ $"):
                ls[name] = int(val.strip()[5:], 16)
        bad = [n for n in ls if n.startswith("j_") and n not in labels and labels.get(n[2:]) != ls[n]]
        if bad:
            print(f"{snd}'s jump table: {' '.join(bad)} not at msx/equ.inc's address", file=sys.stderr)
            return 1
        if labels["SND_BANK"] in far_banks or labels["SND_BANK"] != SND_BANK:
            print(f"the banks reach SND_BANK ({labels['SND_BANK']})", file=sys.stderr)
            return 1
    if labels["SL_LEN"] > 48 or labels["SL_TABN"] != 2 + labels["FO_N"]:
        print("msx/enemies.asm: sl_copy holds 48 LDIs and sl_tab 2 + FO_N blocks", file=sys.stderr)
        return 1
    body = code.read_bytes()
    if len(body) > CODE_BANKS * BANK:
        print(f"code is {len(body)} bytes, over {CODE_BANKS * BANK}", file=sys.stderr)
        return 1
    image = bytearray(body.ljust(CODE_BANKS * BANK, b"\xff"))
    image += tmap
    for name, path, b in blob_at:
        if (name, path) not in blobs_hi:
            image = image.ljust(b * BANK, b"\0") + path.read_bytes()
    if r2:
        image = image.ljust(ram2_bank * BANK, b"\0") + r2
    if rx:
        image = image.ljust(ram2_bank * BANK + labels["RAMX_SRC"] - 0x8000, b"\0") + rx
    for n, fb in enumerate(fbs):                # (the banks below the sound's; those after the blobs below)
        if far_banks[n] < SND_BANK and n not in far_in and names[n] not in joins:
            image = image.ljust(far_banks[n] * BANK, b"\0") + fb
    if sb:
        image = image.ljust(labels["SND_BANK"] * BANK, b"\0") + sb
    if sfx:
        image = image.ljust(SFX_BANK * BANK, b"\0") + sfx.read_bytes()
        if len(image) > 256 * BANK:
            print(f"{sfx}: the image passes 2 MB", file=sys.stderr)
            return 1
    for name, path, b in blob_at:
        if (name, path) in blobs_hi:
            image = image.ljust(b * BANK, b"\0") + replace.get(name, path.read_bytes())
    hi_far = [(far_banks[n], fb) for n, fb in enumerate(fbs) if (far_banks[n] >= SND_BANK or n in far_in) and names[n] not in joins]
    if p5x_data:
        hi_far.append((p5x, p5x_data))
    size = ROM_MIN
    while size < max([len(image)] + [(b + 1) * BANK for b, _ in hi_far]):
        size *= 2
    image = image.ljust(size, b"\xff")
    for b, fb in hi_far:                        # (ROOM1) the far banks after the blobs: into empty banks
        if any(v not in (0x00, 0xFF) for v in image[b * BANK:(b + 1) * BANK]):
            print(f"far bank {b}: not empty", file=sys.stderr)
            return 1
        image[b * BANK:b * BANK + len(fb)] = fb
    for name, fname, path in far_tails:         # (m2g) into the far bank's last bytes, past its code
        if fname in joins:
            print(f"--fartail {name}: {fname} is one bank with {joins[fname]} (--join)", file=sys.stderr)
            return 1
        n = [far_name(f, k) for k, f in enumerate(fars)].index(fname)
        data, b = path.read_bytes(), far_banks[n]
        off = BANK - len(data)
        if len(fbs[n].rstrip(b"\0")) > off or any(v not in (0x00, 0xFF) for v in image[b * BANK + off:(b + 1) * BANK]):
            print(f"--fartail {name}: {fname}'s code ({len(fbs[n])} bytes) reaches its {len(data)} bytes", file=sys.stderr)
            return 1
        image[b * BANK + off:(b + 1) * BANK] = data
        print(f"{name}: {len(data)} bytes at the end of {fname} (bank {b}, from {0x8000 + off:04X}h; its code {len(fbs[n])} bytes)")
    for name, bname, path in blob_tails:        # (m2g) into the blob's last bank's last bytes, past the blob's
        data, b = path.read_bytes(), blob_last_bank(bname)
        bpath = {n: p for n, p, _ in blob_at}[bname]
        used = bpath.stat().st_size - (b - {n: k for n, _, k in blob_at}[bname]) * BANK
        off = BANK - len(data)
        if b & 0x3F == 0x3F or used > off or any(v not in (0x00, 0xFF) for v in image[b * BANK + off:(b + 1) * BANK]):
            print(f"--blobtail {name}: {bname}'s last bank {b} ({used} bytes) has no room for its {len(data)} bytes",
                  file=sys.stderr)
            return 1
        image[b * BANK + off:(b + 1) * BANK] = data
        print(f"{name}: {len(data)} bytes at the end of {bname}'s last bank (bank {b}, from {0x8000 + off:04X}h; "
              f"{bname}'s {used} bytes before)")
    try:
        for name, path, b in fill_at:           # (nf0) the free banks' blobs (their code went in with the far banks)
            data = path.read_bytes() if path else b""
            put_empty(image, b * BANK, data, f"--fill {name}")
            if path:
                print(f"{name}: {len(data)} bytes in the free banks {b}-{b + max(0, len(data) - 1) // BANK}")
        for name, fname, path in spans_in:      # (om4s) the sounds over two banks
            data, (b, o, n) = path.read_bytes(), span_to[name]
            if n < len(data):
                span_clear(fname, fbs[[far_name(f, k) for k, f in enumerate(fars)].index(fname)], o, name)
            for at, part in span_pieces(b, o, n, data):
                put_empty(image, at, part, f"--span {name}" + (f" ({fname})" if fname else ""))
            print(f"{name}: {len(data)} bytes, {n} from bank {b}'s {0x8000 + o:04X}h on" + (f" ({fname}'s end), {len(data) - n} at bank {b + 1}'s start" if n < len(data) else ""))
        for host, (name, path) in behind.items():       # (ots) the sounds behind a --fill
            data, (b, o, n) = path.read_bytes(), behind_to[name]
            for at, part in span_pieces(b, o, n, data):
                put_empty(image, at, part, f"--behind {name} ({host})")
            print(f"{name}: {len(data)} bytes, {n} from bank {b}'s {0x8000 + o:04X}h on ({host}'s end), {len(data) - n} in bank {b + 1}")
        for name, path in tail_in:              # (nf0) the streams over the ends of the effects' banks
            data = Path(path).read_bytes()
            for at, k, n in tail_pieces(*tail_to[name]):
                put_empty(image, at, data[k:k + n], f"--tail {name}")
            b, o, n = tail_to[name]
            print(f"tail {name}: {n} bytes from bank {b}'s {0x8000 + o:04X}h on")
        for (spec, *_), room in zip(rooms_in, room_at):     # (oc0) the rooms, each still empty, then the streams in them
            for at, _, n in tail_pieces(*room):
                put_empty(image, at, bytes(image[at:at + n]), f"--room {spec}")
        for name, path in streams:
            data = Path(path).read_bytes()
            for at, k, n in tail_pieces(*stream_to[name]):
                put_empty(image, at, data[k:k + n], f"--stream {name}")
            b, o, n = stream_to[name]
            print(f"stream {name}: {n} bytes from bank {b}'s {0x8000 + o:04X}h on")
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    for num, places in strip_at.items():        # (E1: each strip into its slot, found empty)
        for i, (b, o) in enumerate(places):
            at = b * BANK + o
            if any(v not in (0x00, 0xFF) for v in image[at:at + 2048]):
                print(f"map {num}'s strip {i}: bank {b} at {o:04X}h is not empty", file=sys.stderr)
                return 1
            image[at:at + 2048] = map_strips[num][i * 2048:(i + 1) * 2048]
    if poison:                                  # (m2a) the poison bank filled before the OPL4's streams take free banks
        at = stub_bank * BANK
        if any(v not in (0x00, 0xFF) for v in image[at:at + BANK]):
            print(f"--poison: bank {stub_bank} is not empty", file=sys.stderr)
            return 1
        image[at:at + BANK] = (POISON_TAG * (BANK // len(POISON_TAG) + 1))[:BANK]
        for b in pool_left:                     # (jy2, nf0) the free banks too: what was there must never be read
            at, n = b * BANK + (SFX_PAD if b in holed else 0), GUARD_AT if b == GUARD_BANK else BANK - (SFX_PAD if b in holed else 0)
            image[at:at + n] = (POISON_TAG * (BANK // len(POISON_TAG)))[:n]
    try:
        zero_heads(image, holed)                # (nf0) whatever is there now
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    if opl:                     # (S1ab) the OPL4's streams, linear (tools/opl4/opl4music.py), into the room
        data = opl.read_bytes() # left: empty banks, then the effects' strips' slots left, then the far banks'
        PGT = 0x17C8            # tails; each read at A000h-B7FFh (the MSX Pico+'s rule, as the music's). The
        if sb and len(sb) > PGT:  # pages' table at the sound bank's 17C8h (msx/opl4/player.asm OP_PGT; S1f: 11 pages)
            print(f"the sound is {len(sb)} bytes: over the OPL pages' table at {PGT:04X}h", file=sys.stderr)
            return 1
        used = set(range(CODE_BANKS)) | {labels["SND_BANK"], 255} | set(far_banks) | ({p5x} if p5x is not None else set()) | pool
        for name, path, b in blob_at:
            used |= set(range(b, b + (path.stat().st_size + BANK - 1) // BANK))
        if sfx:
            used |= set(range(SFX_BANK, SFX_BANK + (sfx.stat().st_size + BANK - 1) // BANK))
        free = lambda a, n: all(v in (0x00, 0xFF) for v in image[a:a + n])
        spans = [(b, 0) for b in range(len(image) // BANK) if b not in used and free(b * BANK, BANK)]
        left = {}
        for b, o in slots:
            if o < 0x1800 and free(b * BANK + o, 0x1800 - o):
                left[b] = min(o, left.get(b, o))
        spans += sorted(left.items())
        for n, fb in enumerate(fbs):
            b, o = far_banks[n], (len(fb) + 255) // 256 * 256
            if b not in left and o <= 0x1800 - 512 and free(b * BANK + o, 0x1800 - o):
                spans.append((b, o))
        lin, pages = 0, []
        for b, o in spans:
            if lin >= len(data):
                break
            n = min(0x1800 - o, len(data) - lin)
            image[b * BANK + o:b * BANK + o + n] = data[lin:lin + n]
            pages.append((b, 0xA0 + (o >> 8), 0xB8, lin))
            lin += 0x1800 - o
        if lin < len(data) or len(pages) > 11:
            print(f"{opl}: {len(data)} bytes, no room for them ({len(pages)} pages)", file=sys.stderr)
            return 1
        tab = b"".join(bytes((b, s0, e0, l & 0xFF, l >> 8)) for b, s0, e0, l in pages) + b"\xff"
        at = labels["SND_BANK"] * BANK + PGT
        image[at:at + len(tab)] = tab
        print(f"OPL streams: {len(data)} bytes in {len(pages)} pages: " + ", ".join(
            f"bank {b} {(s0 - 0xA0) << 8:04X}h-17FFh" for b, s0, e0, l in pages))
    if "rom_guard" in labels:   # (msx/guard.asm: a device that holds less shows another bank there)
        if size != 256 * BANK:
            print(f"the image is {size} bytes: msx/guard.asm reads its tag at bank {GUARD_BANK} (2 MB)", file=sys.stderr)
            return 1
        at = GUARD_BANK * BANK + GUARD_AT
        if any(v not in (0x00, 0xFF) for v in image[at:at + len(GUARD_TAG)]):
            print(f"data at bank {GUARD_BANK}'s {GUARD_AT:04X}h: no room for rom_guard's tag", file=sys.stderr)
            return 1
        image[at:at + len(GUARD_TAG)] = GUARD_TAG
    if b"OPLL" in image:
        print("the image holds 'OPLL': the MSX Pico+ would take it for an FM-PAC game", file=sys.stderr)
        return 1
    out.write_bytes(bytes(image))
    B = BANK                                    # the budget (docs/ROM_BUDGET.md): banks holding data and
    held = [k for k in range(len(image) // B)   # banks empty (all FFh or 00h) of the 256
            if image[k * B:(k + 1) * B].count(0xFF) != B and image[k * B:(k + 1) * B].count(0) != B]
    print(f"ROM budget: {len(held)} of 256 banks hold data, {256 - len(held)} empty "
          f"(the 2 MiB limit: docs/ROM_BUDGET.md)")
    if stubs_hi:                                # (K5) what the V9990 edition leaves out (NAME_BANK 1, never read)
        print("stubs (no data): " + " ".join(name for name, _ in stubs_hi))
    for name, path, b in blob_at:               # (jy2)
        if name in rooms:
            n = path.stat().st_size // BANK
            print(f"room {name}: banks {b}-{b + n - 1} ({n})" + (", taken by --fill" if not set(range(b, b + n)) <= pool_left else
                                                                 ", filled with the marker" if poison else ", empty"))
    if pool:                                    # (nf0)
        print(f"free banks: {runs_text(pool_left)} ({len(pool_left)} of {len(pool)})" + (", filled with the marker" if poison else ", empty") +
              "".join(f"; {b} from its byte {SFX_PAD} on (--fill64)" for b in sorted(pool_left & holed)) +
              (f"; {GUARD_BANK} but for its last {BANK - GUARD_AT} bytes (rom_guard's tag)" if GUARD_BANK in pool_left else ""))
    if sfx and v9k:
        print(f"the effects' banks' ends: {sum(n for _, _, n in tail_to.values())} bytes in {len(tail_to)} streams, {tail_left} left")
    if rooms_in:                                # (oc0)
        print(f"rooms for streams left: {sum(n for _, _, n in rooms_left)} bytes: " + ", ".join(
            f"{n} at {b}'s {0x8000 + o:04X}h" for b, o, n in sorted(rooms_left, key=lambda r: -r[2])))
    if poison:
        print(f"poison bank {stub_bank} (every stub's NAME_BANK; {POISON_TAG.decode().strip()!r})")
    cheats = "".join(f", {n.lower()}" for n in ("CHEAT", "INVULN") if cheat[n])
    print(f"{out}: {len(image)} bytes{f', test tag TEST{tag}' if tag else ''}{cheats}, P7 {','.join(map(str, cad))}; code {len(body)}, {len(til) // 128} tiles in "
          f"{len(tiles) // 2048} strips, map {cols}x{rows} in bank {map_bank}"
          + "".join(f", {name} from bank {b}" for name, _, b in blob_at)
          + (f", RAM code {len(r2)} bytes in bank {ram2_bank}" if r2 else "")
          + (f", the maps 2-7 overlay {len(rx)} bytes there" if rx else "")
          + (f", lab {lab}" if lab else "")
          + "".join(f", far code {len(fb)} bytes in bank {far_banks[n]}" for n, fb in enumerate(fbs))
          + (f", sound {len(sb)} bytes in bank {labels['SND_BANK']}" if sb else "")
          + (f", effects in banks {SFX_BANK}-{SFX_BANK + (sfx.stat().st_size - 1) // BANK}" if sfx else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
