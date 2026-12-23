#!/usr/bin/env python3
"""The RAM overlap lint (BM3e, 2026-11-24): no two names of the RAM map share a byte while both can be live.

Map 5's work met RAM overlaps four times, each found only by a failed run: the page-flip sync list on map 5's
tile table (RD5b); the bomb slots zeroed by other code (BM1b); the job's RAM taken by other code (F10f4b); the
bursts' unions rf_xb on bomb slot 2 (BM3d: both at tc_slot + 368, D270h). This lint finds that class in the source.

What it reads:
- every `name: equ expr` of the assembly units (msx/game.asm, ram2.asm, ramx.asm and the Makefile's far banks,
  following their includes through their `if`/`else`/`endif`), evaluated as z80asm would, once with RBV 0 and
  once with RBV 1 (FAR27 only then). The far banks see game.asm's names (main_labels.inc) under their own.
  A name is RAM when its value lies in C000h-FFFFh and it is derived from a RAM base: an equate of a literal
  address C000h-FFFFh in msx/equ.inc or msx/ram.inc (MAPRAM, VARS, ERAM, BITREV, ...).
- each name's length: SIZE below; else its comment's leading length ("word", "2 bytes", "DBM_N x 4:",
  "TC_TILES:"), or a range "XXXXh-YYYYh" in its first comment line that starts at its address; else the next
  equate of its file when that one lies 1-64 bytes after it and comes from it or from the same base; else 1.
- each name's maps and phase: OWN below (by name, by pattern, by file), else every map, phase "play".
- the per-map tables (TABLES): tc_slot holds a byte a tile of the map (its tile count: build/conv, else TILES),
  live while the map scrolls; MAPRAM holds map 1's map (MAP_COLS x 16 words) and maps 2-7's row tables (a word
  a row), live all along the map.

- (FIX25) the code run on every map: the fixed code (game.asm and its includes), msx/ram2.asm and the far spans in
  EVERY_SPANS. A RAM name it reads or writes is live on every map and in every phase, whatever map it was made for
  (RD3b's RJ_CH, read by msx/isr.asm rb_drain before every picture, sat on map 4's ar_joy: FIX25), unless GUARDED
  holds it (each reference read and found behind a test of its map, with the reason).
- (FIX25) a fixed address: an equate of a literal address (RJ_CH: equ 0E2FDh) is a base, of no length, only when
  another RAM name or a span of EXTRA/OVERLAYS is derived from it (VARS, MAPRAM, ...); else it is a name like the
  others, with its length from the rules above.

What it reports, per RBV (exit 1 when any is not in ALLOW):
- two names whose bytes meet, both live on a common map in the same phase, unless one is a field of the other
  (derived from it and inside it);
- a name inside a per-map table's live part on a map where the name lives while the table does.
ALLOW holds the overlaps read and found to be by design, each with its reason; -v lists them too.
"""
import argparse
import re
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAM_LO, RAM_HI = 0xC000, 0x10000
MAPS = (1, 2, 3, 4, 5, 6, 7)
# The defaults of the product build's rom.inc switches (tools/mkrom.py writes them); RBV is the lint's own.
DEFS = {"LAB": 0, "CHEAT": 0, "M6_ON": 0, "M7_ON": 0, "INVULN": 0, "TAGSPR": 0, "MAGNETS": 0, "MG_SLIDE": 0, "M5_CAP": 0, "SO_TYPE": 0}
# Each map's tile count when build/conv is not there (measured 2026-11-24; map 6 2026-11-25, M6b1 (its solids); map 7
# 2026-11-30, REPRO1: release 1.0.0's conv/m27/stage7.til; it was the cache's whole TC_TILES, 512, whose span met
# kid27.inc's names on map 7 in a tree without map 7's conversion)
TILES = {1: 411, 2: 373, 3: 303, 4: 380, 5: 331, 6: 421, 7: 412}   # (M6b3: map 6 with its fighters' cells; M6b4b: its lasers')
# Each map's rows (maps 2-7: MAPRAM's row table, a word a row) when build/conv is not there (None: unknown, the
# lint then takes 64 rows)
ROWS = {2: 32, 3: 48, 4: 32, 5: 16, 6: 64, 7: 96}         # (2, 5 and 6 measured 2026-11-25, M6a5; 7 THUG5b, from a
                                                          #   regenerated tree's conv/m27/stage7.map: 192 bytes)

# Lengths the comments do not give (expressions in the source's names)
SIZE = {
    "tc_slot": "TC_TILES", "tc_tile": "2*TC_SLOTS", "tc_ref": "TC_SLOTS",
    "PRS": "2*PR_LEN",                              # (jy2) map 4's presses: their fields are offsets, not names
    "ZT_AT": "ZT_END-ZT_AT",                         # (om0) the front's unpacker's block; its two entries lie inside it
    "tk_new": "1",                                  # (jy2) a byte, and the base of the m3_ bytes after it
    "eb_tab": "EB_N*EB_LEN", "LF_RAM": "7*LF_LEN", "PCR": "1", "PCQ": "PC_SET+1", "FF_ST": "FF_MAX", "BITREV": "256", "VF_DL": "4*VF_DN",
    "DBM_S0": "DBM_LEN", "DBM_S1": "DBM_LEN", "DBM_S2": "DBM_LEN", "DBM_S3": "DBM_LEN",
    "DBM_SP": "DBM_N", "DBM_SY": "DBM_N", "PMJ": "PRS-PMJ", "H_BLK": "SDO_DF+10", "LVD": "5",
    "PAL_RAM": "96",                                # (M6b3) maps 2-7's palette under the grades (C900h-C95Fh)
    "FF_MP7": "2*FF_MAX",                           # (F12c14) map 7's pairs (msx/ram.inc)
    "ch_pic": "1", "VQ_SET": "1",                   # (FIX25) a flag and a state (msx/crane.asm, msx/van.asm), not up to
                                                    #   the next name
    "XS_B1": "XS_NA*SL_LEN", "XS_B2": "XS_N2*SL_LEN",   # (K2b) the crowd slots' blocks (msx/ram.inc, K2a)
    "EX4": "EX4_N*EX4_L", "AR_BLK": "SL_LEN", "J4_HIT": "2*NSHOTS", "J4_GX": "3",   # (jy5) map 4's explosions and $29's block
    "EX5": "EX4_N*EX4_L", "J5_HIT": "3*NSHOTS", "J5_GX": "3", "G5_TL": "2",         # (nf2) map 3's the same
    "XS7_A": "XS_N2*SL_LEN", "XS7_B": "XS_N7*SL_LEN", "EX7": "EX4_N*EX4_L", "J7_HIT": "3*NSHOTS", "J7_GX": "3", "J7_SAV": "SL_LEN",   # (om4) map 5's
    "J8_FM": "3*NSHOTS", "J8_W": "J8_WN", "J8_NS": "1", "J8_NW": "1", "J8_FP": "FF_SLOTS", "W8_OFF": "1", "RB_TKG": "1",   # (oc4) map 6's
}

# Where a name lives: (maps, phase). Phases: "play" (the map's walk and its fights: the default), "van" (map 2's van
# scene, from its set-up on), "boss" (a boss set: map 3's crane, map 4's boss and its arrest), "clear" (the stage's
# clear, after the play). Patterns match whole names; files give their equates' default.
OWN_NAME = [
    (r"VN_.*", (2,), "van"),
    (r"vf_.*|VF_.*", (2, 3, 4, 5, 7), "play"),     # (F12c14) the page-flip sync's job and list (vf_job, vf_dn, VF_DL):
                                                   #   every map whose job sets vf_job (map 2's van, map 3's crane, map 4's
                                                   #   boss, map 5's boss and robots, map 7's $25), as FAR4's x_vf_hcopy
                                                   #   appends to VF_DL while it is set (F12c13: map 7's FF_MP7 under it)
    (r"AR_(?!BLK|BOX|LN|NC|CU).*", (4,), "boss"),
    (r"ST3.*|CL_.*", (3, 4), "play"),
    (r"DBM_S[4-8]", (6,), "play"),                 # (oc4) five more on map 6, in the V9990 edition (msx/ram.inc)
    (r"DBM_.*", (5, 6), "play"),                   # (M6b3) the bombs' slots: map 5's, kept free on map 6 for M6b2
    (r"BU_.*|BF_.*", (5,), "play"),
    (r"LVD", (2, 3, 4, 5, 6, 7), "play"),          # LVD + 0-4: the VDP objects' shared box (msx/drum6.asm reads it)
    (r"LF_RAM|lf_.*", (4, 6, 7), "play"),          # the lifts: map 4's one, map 6's 6, map 7's 7 (msx/ram.inc LVD)
    (r"PCQX|P1_.*", (3,), "play"),                 # (TRX1) FAR24's copy of the pieces (msx/pieces_r8.asm): map 3 on the
                                                   #   R800 only, its keys at PCR + 0-56 (PCQX), its RAM P1_* (C7A0h-C832h)
    (r"PCR|PCQ", (2, 5), "play"),                  # (F12c30) the pieces' block: maps 2 and 5 (PC_MAPS 36); (F12c31) its keys, PC_MS
                                                   #   and PC_SET at PCQ (PC_SET+1 bytes), the rest the span pc_rest
    (r"CG_HLD|CG_HCN|CG_RT|CG_RJR|CG_RJ", (6, 7), "play"),   # (F12c30) CG3+5-+7, (FIX44) +8-+9 (msx/cagevdp.asm): maps 6-7 only
    (r"FF_MP7", (7,), "play"),                     # (F12c14) map 7's pairs only (x_ff_init: FF_BASE on map 7)
    (r"FF_.*|FG_.*", (5, 6), "play"),              # the fighters (maps 5-6's turrets, spikes and lasers: msx/far23.asm;
                                                   #   M6b3: map 6 by the stream, msx/ram.inc FF_ST). (THUG5b) Map 7 has no
                                                   #   fixed fighters yet (no stage7.solids), and its row table takes 96
                                                   #   rows (192 bytes), over FF_RAM (MAPRAM+128): its fighters need FF_RAM
                                                   #   moved first; add 7 back here with them
                                                   #   (K2b) FG_* (msx/ram.inc, M6b5): the cages' meeting with a fighter's
                                                   #   cell, msx/fighters.inc ff_cgm and msx/cgmeet.inc only (behind ff_map),
                                                   #   FF_SEND on: the fighters' too, not maps 2-7's by MAPRAM's rule
    (r"PAL_RAM", (2, 3, 4, 5, 6, 7), "play"),      # (M6b3) map 1's words lie there                # (M6b3) the robots' working block: map 5's, maps 6-7's (M6b2)
    (r"r_gh", (4,), "play"),                       # "map 4 only" (msx/equ.inc)
    (r"XS_B1", (1,), "play"),                      # (K2b) map 1's crowd slots (K2a: BITREV's page, maps 2-7's)
    (r"XS_B2|PS_X", (2, 3, 4), "play"),            # (K2b) map 2's crowd slots (K2a: C760h on, maps 2-7's free bytes;
                                                   #   [play] meets the van scene's names too) and (m2h) their marks; (jy5)
                                                   #   map 4's too, (nf2) map 3's
    (r"H2_BLK", (2,), "play"),                     # (m2h) map 2's second slot H (msx/ram.inc: MAPRAM's free bytes there)
    (r"EX4|AR_(BLK|BOX|LN|NC|CU)|J4_HIT|J4_GX|G4_(X|WAS|TL)", (4,), "play"),  # (jy5) map 4's own bytes (msx/ram.inc EX4 on)
    (r"EX5|J5_(HIT|GX)|G5_(X|WAS|TL)|W5_\w+", (3,), "play"),  # (nf2, nf5) map 3's own bytes (msx/ram.inc EX5 on)
    (r"XS7_[AB]|EX7|J7_(HIT|GX|NB|SQ)|W7_\w+", (5, 6), "play"),  # (om4) map 5's own bytes (msx/ram.inc XS7_A on); (oc4) map 6's too
    (r"J7_(MK|SAV)", (5,), "play"),
    (r"B6_(SUS|RG|SVC|KQ)", ("v9958",), "play"),   # (oc4) map 6's fight on the V9958 (msx/boss6.asm, FAR20): not in this edition's ROM (oc2), whose
                                                   #   own is msx/v9k/v9boss8.asm; the readers beside it are the V9958's jobs (OWN_FILE: boss6.asm)
    (r"J8_\w+|W8_OFF|RB_TKG", (6,), "play"),       # (oc4) map 6's own (msx/ram.inc J8_FM on); RB_TKG, msx/far23.asm's RB_TK, is counted
                                                   #   there by msx/v9k/v9gate5.asm r5_spw (if J8B: FAR51's build alone, map 6's)
    (r"h_rec2|tk_new", (2, 3, 4, 5, 6, 7), "play"),  # (jy2) the second pair's byte and her taker's first ticks: only map 2
                                                   #   sets them, but msx/ramx.asm x_h_step reads both on every map with a
                                                   #   pair: any other value there starts a second hostage (msx/far7.asm
                                                   #   x_si_h2 zeroes them on maps 3-7)
    (r"m3_(tkf|fli|flt|pc|pp)", (2, 3, 4, 5, 6, 7), "play"),  # (jy2) map 2's hit flash and broken crate, the bytes after them:
                                                   #   the renderer reads m3_flt and m3_fli wherever it draws solids
    (r"xs_loop2|xs_turn2|tk_now|sm2x", (2, 3, 4, 5, 6, 7), "play"),  # (m2h) entries of the maps 2-7 overlay (msx/ramx.asm)
    # (m2h2) sm2x: msx/shots.asm sm_m27 jumps to it on maps 2-7 only (after jr nz,sm_one, st_one 0)
    (r"clr_.*", MAPS, "clear"),
    (r"BP_.*", ("best",), "play"),                 # BEST PLAYERS (msx/far15.asm), in the map's RAM
    (r"FR_.*|STY_.*|TXT_BUF|FILM_[BT]|NZ_(ADR|RND)", ("front",), "play"),  # the front and the story (msx/far2.asm, msx/far3.asm), in the map's RAM
    (r"ZT_.*", ("front", "best"), "play"),       # (om0) the front's packed pictures (msx/v9k/v9zt.asm), in the same
]
# A file's equates take the first owner its header (first three lines) names: a scene ("bonus round", "the ending",
# "BEST PLAYERS": live only there), else "map N's" / "maps N-M" / "stage N's"; OWN_FILE overrides it.
SCENES = (("the ending", "ending"), ("BEST PLAYERS", "best"), ("bonus round", "bonus"))
OWN_FILE = {
    "ed209.asm": (MAPS, "boss"), "ed25.asm": ((7,), "boss"), "ed25pic.asm": ((7,), "boss"), "far.asm": (MAPS, "play"),
    "boss4.asm": ((4,), "boss"), "boss5.asm": ((5,), "play"), "b5rob.inc": ((5,), "play"),
    "rbfight.inc": ((5,), "play"), "rbjob.inc": ((5,), "play"), "rbf23.inc": ((5,), "play"),
    "far23.asm": ((5,), "play"), "far27.asm": ((5,), "play"), "van.asm": ((2,), "van"),
    "crane.asm": ((3,), "boss"), "far25.asm": ((3,), "boss"), "far17.asm": ((3,), "play"),
    "lift_far.asm": ((4, 6, 7), "play"), "liftvdp.asm": ((4, 6, 7), "play"), "boss6.asm": (("v9958",), "play"),
}
# (M6b2b) With M6_ON 1 the dome robots walk map 6 too (msx/far6.asm ty_m6): their walk's names (these files' and BU_*,
# the bursts') are maps 5 and 6's, in their M6_ON 1 homes (msx/equ.inc RBM_AT, RBM_B). --m6 lints that build.
M6_ROBOTS = ("far23.asm", "rbjob.inc", "far27.asm")

# RAM with no equate of its own: code run from RAM, the stack, page tables (start, end: expressions; maps)
EXTRA = [
    ("isr8_code", "ISR8_AT", "ERAM", MAPS),                    # the R800's interrupt routine (msx/equ.inc ISR8_AT)
    ("ram2_code", "RAM2_AT", "RAM2_END", MAPS),                # msx/ram2.asm
    ("pc_rest", "PAL_RAM+SDR_PC+PC_NV", "PAL_RAM+SDR_PC+PC_LEN", (2, 5)),  # (F12c31) PCR + 57-139: the pieces' view and scratch
    ("lvd_lift", "LVD+5", "LVD+12", (4, 6, 7)),      # LVD's lift part (msx/liftvdp.asm, msx/far10.asm LVD+5)
    ("ldtab", "LDT_HI*256", "LDT_HI*256+256", (2, 3, 4, 5, 6, 7)),  # the line loader's mirror (gameinit_far.asm)
    ("pcm_isr_code", "PCM_ISR", "PCM_ISR+PCM_ISR_MAX", MAPS),  # the effects' line interrupt routine
    ("stack", "STK_TOP-STK_DEEP-32", "STK_TOP", MAPS),         # its deepest use and ram.inc's 32 bytes' margin
    # (F12c30) the pieces' block, PCR (msx/ram.inc SDR_PC, PC_LEN 140: CB44h-CBCFh, msx/pieces.asm): its size in SIZES and its
    # maps in OWN, the maps with pieces: tools/mkrom.py PC_MAPS (36: maps 2 and 5); x_pc_init and x_pc_mask return at once on the others. Map 1's
    # words (msx/gameinit_far.asm ml_one, MAPRAM + 32 x MAP_COLS: C000h-CBFFh) are the MAPRAM table (tables()), restart's
    # clear (msx/rsclr_far.asm, C000h-F37Fh) runs before every map's set-up (build/archive/m2/f12/f12c30.md)
]
# (M6b3) RAM that --free must not offer, holding named entries and variables of its own (no overlap is checked
# against these spans): maps 2-7's code overlays in MAPRAM (msx/equ.inc RAMX_AT to RAMX2_END: msx/ramx.asm from
# x_game_init on, then sd_hook's jump table, the solids' code and their variables) and the solids' tables under
# PAL_RAM (msx/ram.inc SDR_RIX: 96 rows' first cells; SDR_OBJ to the drum's logic's end)
OVERLAYS = [
    ("RAMX_AT", "RAMX2_END", (2, 3, 4, 5, 6, 7)),
    ("PAL_RAM+SDR_RIX", "PAL_RAM+SDR_RIX+96", (2, 3, 4, 5, 6, 7)),
    ("PAL_RAM+SDR_OBJ", "PAL_RAM+SDR_DF+DFL_LEN", (2, 3, 4, 5, 6, 7)),
]

# (FIX25) Far code run on every map, as (file, its first label, the label after it): the names it reads or writes are
# live on every map (the fixed code's and msx/ram2.asm's are taken whole)
EVERY_SPANS = [
    ("ed209.asm", "x_ed_feed", "xfd_o"),      # the job's dispatch: feed_step, the pump and rb_drain call it on every map
]
# (FIX25) Names the every-map code touches only behind a test of their own map (each reference read): they keep their
# maps. {name: reason}
_MAPS27 = "maps 2-7's overlay or tables (MAPRAM): "
# (K3r) The V9990 edition: EB_N 20, so eb_tab (E480h-E5BFh) and map 5's bombs DBM_S0-S1 after it (E5C0h-E5DFh) lie on the
# V9958's sprite tables, which this edition never runs (msx/frame.asm picture returns before robo_sprites; K3r's survey on
# gtQ's course: no read or write of E500h-E5EFh after the first tick). Map 4's FC_HD (msx/far24.asm, its V9958 cells) is
# the same path: map 4's V9990 step must give it RAM of its own before map 4 plays in this edition.
K3R_V9K = ("SW_IA", "SW_IB", "PL", "FC_HD", "PL_CAND", "PL_BS", "PL_BM", "PL_MX", "PL_GRP", "PL_NG", "PL_LS")
K3R_REASON = "(K3r) the V9990 edition's 20 bullets and the bombs after them over the V9958's sprite tables, never run there"

GUARDED = {
    "J4_GX": "(jy5) msx/v9k/v9gate4.asm j4i_gr writes it from the RAM copy's hook, put there on st_map 4 alone (r4_on)",
    "EX4": "(jy5) msx/ram2.asm x_exs4 writes it behind st_map 4 (cp 4, jp nz,x_ex_spawn)",
    "front_mode": "read by game.asm restart (the next round: no attract), before the map's set-up fills MAPRAM",
    "outm32": _MAPS27 + "msx/budget.asm enu_pat calls it on DR_MIR, which only maps 2-7 set",
    "en2_rec": _MAPS27 + "msx/budget.asm en_rec jumps to it on st_ebank, a map with EN2 (maps 2-7)",
    "h_step": _MAPS27 + "msx/enemies.asm eu2 calls it behind its type's maps 2-7 hook (call nz)",
    "xs_loop2": _MAPS27 + "(m2h) msx/enemies.asm eu_xs jumps to it on map 2 only (jr z,eux1 for map 1, jp nz,rp_tick for 3-7)",
    "xs_turn2": _MAPS27 + "(m2h) msx/enemies.asm xs_turn jumps to it on map 2 only (cp 2 / jr nz,xs_t1)",
    "sm2x": _MAPS27 + "(m2h2) msx/shots.asm sm_m27 jumps to it on maps 2-7 only (map 1: jr nz,sm_one, st_one 1)",
    "PS_X": "map 2's (m2h): msx/game.asm xs_psp and xs_step run only from msx/ramx.asm's map 2 crowd loop",
    "qx_push": _MAPS27 + "msx/enemies.asm sp_l88 calls it behind the spawner's maps 2-7 test (call nz)",
    "qx_turn": _MAPS27 + "msx/enemies.asm sp_turn calls it on map 4's turn only (cp 5 / call nz)",
    "sd_hook": _MAPS27 + "msx/scroll.asm map_word runs on maps 2-7 only (map 1's words are read in place)",
    "mw_row": _MAPS27 + "msx/scroll.asm map_word runs on maps 2-7 only",
    "sd_in": _MAPS27 + "msx/obj01.asm ow2 and gpb_air call it behind the solids' object tests (82h: maps 2-7)",
    "sdc_w2": _MAPS27 + "msx/shots.asm shot_new jumps to it for weapon 2 only (maps 2-7)",
    "sdc_w2d": _MAPS27 + "msx/robosprites.asm rs_s9 calls it behind w2_on (maps 2-7, F5's b4c)",
    "sd_wv": _MAPS27 + "msx/scroll.asm fs0a reads it behind st_map >= 2",
    "LVD": _MAPS27 + "msx/field.asm df_meet reads it behind LV_ANY (0 on map 1)",
    "H_BLK": _MAPS27 + "msx/field.asm df_meet reads it behind DF_ANY (0 on map 1)",
    "PAL_RAM": _MAPS27 + "msx/isr.asm pc_fuse (map 2-7's pieces, FAR7) and msx/obj01.asm ow2 (the solids) only",
    "CG_HLD": "map 7's (CG3+5): msx/field.asm fo_jmeet reads it behind st_map 7 (cp 7 / jr nz), FIX33",
    # (K2b) K2a's crowd slots: the fixed code names them only in msx/enemies.asm eu_xs (map 1: dec a / jr z to eux1;
    # map 2: the second dec a, jr nz past it to rp_tick on maps 3-7); xs_ptr then walks the map's own blocks, and
    # sl_ptr hands it out for slots XS_S on. msx/sprinit_far.asm sprites_init zeroes them behind the same tests
    "XS_B1": "map 1's crowd slots: msx/enemies.asm eu_xs takes them behind st_map 1 (dec a / jr z), K2a",
    "XS_B2": "map 2's crowd slots: msx/enemies.asm eu_xs takes them behind st_map 2 (dec a / jr nz rp_tick), K2a",
}

# The overlaps read and found to be by design: {frozenset of the two names (or name and table)}: reason
ALLOW = {
    frozenset(("BF_X", "DW_X")): "map 5: the fight's anchors over the walk's windows, free from the hand-over on (BM3d)",
    frozenset(("BF_X", "DW_Y")): "map 5: the fight's anchors over the walk's windows, free from the hand-over on (BM3d)",
}
ALLOW.update({frozenset((a, b)): K3R_REASON for a in ("eb_tab", "DBM_S0", "DBM_SP", "DBM_S1", "DBM_SY") for b in K3R_V9K})
# (SR1) the V9990 edition's pcm_isr_rom is 64 bytes (PCM_ISR_LEN 40h): SND_RUN (CE50h, msx/isr.asm snd_isr's re-entry
# guard) is the room's byte after it; msx/sound.asm stops the build if the routine ever reaches it
ALLOW[frozenset(("pcm_isr_code", "SND_RUN"))] = "SR1: SND_RUN in PCM_ISR's room past the 64-byte routine (msx/sound.asm checks it)"

ALLOW.update({frozenset(("PCQX", "MAPRAM")): "(TRX1) PCQX is PCQ (C040h) in FAR7's build of msx/pieces.asm, which masks maps 2 and 5 "
              "only; FAR24's copy, the one map 3 runs (on the R800), puts it at PCR (msx/pieces_r8.asm)"})
# (FIX25) The every-map rule's pairs, read and found by design
ALLOW.update({
    frozenset(("isr8_code", "TB_MODE")): "CPU alternatives (TRB1): the Z80 turbo's stubs (msx/cold_far.asm x_tb_isr) at"
        " TB_RAM-TB_MODE (D06Ah-D0A1h) on a Z80 with a V9958, or on the R800 only its routine at ISR8_AT",
    frozenset(("isr8_code", "SW_RAM")): "CPU alternatives: msx/isrfar.asm x_isr_copy puts the Z80's switch at SW_RAM, or on"
        " the R800 (xic_r8) only the R800's routine at ISR8_AT (9Ch bytes; the vertical maps' CAh); the Z80 alone arms"
        " the switch",
    frozenset(("G0", "VN_XW")): "map 4: B4 is the van's block (msx/boss4.asm: the van's names the shared code reads stay 0"
        " or serve map 4); msx/enemies.asm vb_spawn reads VN_XW only for a child queued with trigger x FFFFh (msx/van.asm)",
    frozenset(("M26", "VN_XW")): "map 7: st_bbank 0 (no boss bank yet), so neither en_step nor vb_spawn reads the van's names",
    frozenset(("VN_XW", "cn_x")): "map 3: the crane's block is the van's (msx/crane.asm cn_on: equ VN): cn_x at VN_XW's place",
    frozenset(("VG", "VN_WO")): "map 4: msx/boss4.asm keeps B4+200-203 (VN_PS..VN_WO) 0 for the shared code, and the arrest"
        " sets VN_WO for $29's tick (msx/far11.asm j_van_wo, F7h6); VG's grenades end before B4+200",
    frozenset(("VN_XW", "tc_slot")): "map 1 has no boss bank (st_bbank 0): msx/enemies.asm en_step and vb_spawn read no van name",
    frozenset(("VN_WO", "tc_slot")): "map 1 has no boss bank (st_bbank 0): msx/enemies.asm en_step and vb_spawn read no van name",
})
# (nf5) map 3's third run of crowd slots: the V9990 edition's alone, and its ROM holds no copy of the pieces for map 3 (PC_R8MAPS 0)
ALLOW[frozenset(("XS_B5", "PCQX"))] = "(nf5) msx/pieces_r8.asm's keys: that copy of the pieces is not in the V9990 edition (PC_R8MAPS 0)"
# (om4) map 5's crowd, its explosions, its bytes and its robots' saved block in the tile cache's second table: the V9990 edition draws no
# tile into the V9958 there, tc_get returns at once from the round's start on (msx/v9k/v9map7.asm r4_tg) and the slots' holds of
# msx/rbjob.inc, msx/far27.asm and msx/boss5.asm are the MSX2 edition's alone (if V9K == 0)
ALLOW.update({frozenset((n, q)): "(om4) map 5's crowd in the tile cache's second table, unused there in the V9990 edition (msx/ram.inc XS7_A)"
              for n in ("XS7_A", "XS7_B", "EX7", "J7_HIT", "J7_GX", "W7_N", "W7_B", "W7_SD", "W7_SG", "W7_OFF", "J7_MK", "J7_SAV", "J7_NB", "J7_SQ", "RB_SAV")
              for q in ("tc_tile", "tc_ref")})
ALLOW.update({frozenset(p): "(om4) one byte under two names, checked by the build (msx/boss6.asm, msx/boss6_eq.inc)"
              for p in (("RJ_CH", "B6_RJCH"), ("SB_D", "B6_SBD"))})
# (oc4) map 6's: the same table, by the same rule (msx/v9k/v9map8.asm is v9map7.asm once more)
ALLOW.update({frozenset((n, "tc_ref")): "(oc4) map 6's bytes in the tile cache's second table, unused there in the V9990 edition (msx/ram.inc J8_FM)"
              for n in ("W8_OFF", "J8_FM", "J8_W", "J8_NS", "J8_NW", "J8_FP")})
ALLOW.update({frozenset((n, "RB_BLK")): "(oc4) the blocks are map 5's alone in the V9990 edition: map 6's dome robots stand in the crowd's slots"
              " (msx/far23.asm x_rb_tick: the ways in ask for the map)" for n in ("DBM_S4", "DBM_S5", "DBM_S6", "DBM_S7", "DBM_S8")})
ALLOW[frozenset(("RB_TKG", "RB_TK"))] = "(oc4) one byte under two names, checked by the build (msx/far23.asm)"
# (oc4) LF_LEN stands in msx/ram.inc now, so that the lifts' slots have a length here (7: map 7's; LVD takes the rest)
ALLOW.update({frozenset(("LF_RAM", n)): "(oc4) map 4 has one lift: its presses take the slots from the third on (msx/equ.inc PRS)" for n in ("PRS", "r_gh")})
ALLOW[frozenset(("LF_RAM", "front_mode"))] = "(oc4) the front's: msx/game.asm restart reads it before the map's set-up fills MAPRAM (GUARDED)"
# (jy5) map 4's places in the RAM code (msx/equ.inc X4_): code, not data
ALLOW.update({frozenset((n, "ram2_code")): "(jy5) a place in msx/ram2.asm's code itself: x_en_room's room, dead in the V9990 edition"
              for n in ("X4_BMC", "X4_EXS", "X4_EXF", "X4_EX7")})
ALLOW.update({frozenset((n, q)): "(jy5) msx/ramx.asm x_hit_s, x_hit_e in q_dat's room: none of F7j's rules runs in the V9990 edition"
              for n in ("X4_HS", "X4_HE") for q in ("q_pri", "q_taken", "q_ndef", "q_def")})
# (F12a5) map 7's 96 rows fill MAPRAM's row table over FF_MP's pairs (maps 5-6's, MAPRAM+128): map 7's pairs lie at
# FF_MP7 (CB80h), the page x_ff_init puts in FF_BASE; every FF_MP site takes its page from there (msx/fighters.inc)
ALLOW.update({frozenset((n, "MAPRAM")): "map 7 (M7_ON 1): its fighters' pairs at FF_MP7 (FF_BASE, x_ff_init); FF_MP and"
              " FF_SH name maps 5-6's, never read on map 7" for n in ("FF_MP", "FF_SH")})
# (M6a5) maps 6-7's cage statistics (msx/cagevdp.asm CG_ST: tc_slot's slots 492-511, M6a2's design): map 6 has 126
# tiles; map 7 is not converted yet, so the lint takes the whole cache there. Its conversion (M7) must keep it under
# 492 tiles, or move them.
ALLOW.update({frozenset((n, "tc_slot")): "maps 6-7's cage statistics in tc_slot's slots 492-511: map 7 (not converted"
              " yet) must stay under 492 tiles (M6a2's design; M7 checks it)"
              for n in ("CG_T", "CG_JT", "CG_JL", "CG_MS", "CG_MI", "CG_WHY", "CG_NV", "CG_NB", "CG_NE", "CG_NJ", "CG_K",
                        "CG_VJ", "CG_RING", "CG_V")})

EQU = re.compile(r"^([A-Za-z_][A-Za-z_0-9]*):?\s+equ\s+([^;]*?)\s*(?:;(.*))?$", re.I)
INC = re.compile(r'^\s+include\s+"([^"]+)"', re.I)
IFX = re.compile(r"^\s+(if|ifdef|ifndef)\s+([^;]*?)\s*(?:;.*)?$", re.I)
ELSE = re.compile(r"^\s+else\b", re.I)
ENDIF = re.compile(r"^\s+endif\b", re.I)
TOKEN = re.compile(r"\s*(?:(\d[0-9A-Fa-f]*[hH])\b|\$([0-9A-Fa-f]+)\b|(0[xX][0-9A-Fa-f]+)|(\d+)|"
                   r"([A-Za-z_][A-Za-z_0-9]*)|('.')|(<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^~()<>!]))")
RANGE = re.compile(r"\b([0-9A-F]{4})h-([0-9A-F]{4})h\b")


class Unresolved(Exception):
    pass


def tokens(expr: str):
    pos, s = 0, expr.strip()
    while pos < len(s):
        m = TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise Unresolved(f"bad token in {expr!r}")
        pos = m.end()
        yield m.groups()


def names_of(expr: str) -> list:
    try:
        return [g[4] for g in tokens(expr) if g[4]]
    except Unresolved:
        return []


def evaluate(expr: str, value) -> int:
    warnings.filterwarnings("ignore", category=SyntaxWarning)    # a comment's words taken for a length: refused
    out = []
    for h, d, x, dec, name, ch, op in tokens(expr):
        if h:
            out.append(str(int(h[:-1], 16)))
        elif d:
            out.append(str(int(d, 16)))
        elif x:
            out.append(str(int(x, 16)))
        elif dec:
            out.append(str(int(dec)))
        elif name:
            out.append(f"({value(name)})")
        elif ch:
            out.append(str(ord(ch[1])))
        else:
            out.append({"/": "//", "&&": " and ", "||": " or ", "!": " not "}.get(op, op))
    try:
        return int(eval("".join(out), {"__builtins__": {}}, {}))  # noqa: S307 (numbers and operators only)
    except Exception as e:
        raise Unresolved(f"{expr!r}: {e}") from None


class Unit:
    """One assembly: its equates in order, each with the conditions it sits under."""

    def __init__(self, msx: Path, top: str):
        self.msx, self.top, self.equs, self.files = msx, top, [], []
        self.read(top, ())

    def read(self, name: str, conds: tuple):
        path = self.msx / name
        if not path.exists():           # rom.inc, main_labels.inc: the build's, read elsewhere
            return
        self.files.append(name)
        stack = list(conds)
        lines = path.read_text(encoding="latin-1").splitlines()
        for i, line in enumerate(lines):
            m = IFX.match(line)
            if m:
                kind, ex = m.group(1).lower(), m.group(2)
                stack.append((ex if kind == "if" else f"defined {ex}", kind != "ifndef"))
                continue
            if ELSE.match(line):
                ex, pol = stack[-1]
                stack[-1] = (ex, not pol)
                continue
            if ENDIF.match(line):
                stack.pop()
                continue
            m = INC.match(line)
            if m:
                self.read(m.group(1), tuple(stack))
                continue
            m = EQU.match(line)
            if m:
                nxt = next((EQU.match(t) for t in lines[i + 1:] if EQU.match(t)), None)
                self.equs.append(dict(name=m.group(1), expr=m.group(2), comment=(m.group(3) or "").strip(),
                                      file=name, line=i + 1, conds=tuple(stack),
                                      next=(nxt.group(1), nxt.group(2)) if nxt else None))


class Lint:
    def __init__(self, msx: Path, rbv: int, build: Path = None, makefile: Path = None, known: Path = None):
        self.msx, self.rbv = msx, rbv
        build = build if build is not None else ROOT / "build"
        makefile = makefile if makefile is not None else msx.parent / "Makefile"
        self.consts = dict(DEFS, RBV=rbv)
        rominc = build / "rom" / "rom.inc"
        if rominc.exists():             # the build's constants (MAP_COLS, NTILES, ...), its switches kept as DEFS
            for line in rominc.read_text(encoding="latin-1").splitlines():
                m = EQU.match(line)
                if m and m.group(1) not in self.consts:
                    try:
                        self.consts[m.group(1)] = evaluate(m.group(2), lambda n: 0)
                    except Unresolved:
                        pass
        self.tiles, self.rows = self.map_sizes(build)
        units = ["game.asm"]
        mk = makefile.read_text(encoding="latin-1") if makefile.exists() else ""
        for m in re.finditer(r"(\$\(if \$\(filter 1,\$\(RBV\)\)[ ,])?--(?:far|ram2|ramx) msx/(\S+?\.asm)", mk):
            if m.group(2).startswith("v9k/"):   # (K3d) the V9990 renderer (V9K): its RAM is page 0's own segment
                continue                        # (msx/v9k/v9r.asm VARS9 ...), its names in the logic's RAM aliases it reads
            if m.group(2) not in units and (not m.group(1) or rbv):
                units.append(m.group(2))
        self.units = [Unit(msx, u) for u in units]
        self.findings, self.allowed, self.unresolved, self.hdr = [], [], [], {}
        self.known = read_known(known if known is not None else ROOT / "tools" / "ramlint_known.txt")

    @staticmethod
    def map_sizes(build: Path):
        tiles, rows = dict(TILES), dict(ROWS)
        for m in range(2, 8):
            pre = build / "conv" / "m27" / f"stage{m}"
            til, mp, png = (pre.with_suffix(s) for s in (".til", ".map", ".png"))
            if til.exists():
                tiles[m] = len(til.read_bytes()) // 128
            if mp.exists() and png.exists():
                cols = int.from_bytes(png.read_bytes()[16:20], "big") // 16
                rows[m] = len(mp.read_bytes()) // 2 // cols
        return tiles, rows

    # --- the names' values, per unit (a far bank's own names over game.asm's)
    def resolve(self):
        main = self.units[0]
        self.defs = {}
        for u in self.units:
            table = {}
            for e in u.equs:
                table.setdefault(e["name"], []).append(e)
            self.defs[u.top] = table
        self.vals = {}
        rows = []
        for u in self.units:
            for e in u.equs:
                v = self.value(u.top, e["name"])
                if v is None or self.active(u.top, e["name"]) is not e:
                    continue
                rows.append((u.top, e, v))
        self.main_top = main.top
        return rows

    def lookup(self, top: str, name: str):
        for t in (top, self.units[0].top):
            if name in self.defs.get(t, {}):
                return t
        return None

    def active(self, top: str, name: str):
        t = self.lookup(top, name)
        if t is None:
            return None
        for e in self.defs[t][name]:
            if all(self.cond(t, ex, pol) for ex, pol in e["conds"]):
                return e
        return None

    def cond(self, top: str, ex: str, pol: bool) -> bool:
        if ex.startswith("defined "):
            n = ex[8:].strip()
            v = n in self.consts or self.lookup(top, n) is not None
        else:
            try:
                v = bool(evaluate(ex, lambda n: self.cvalue(top, n)))
            except Unresolved:
                v = True                # an error check's expression ($, ...): its block holds no equates
        return v == pol

    def cvalue(self, top: str, name: str) -> int:
        v = self.value(top, name)
        return 0 if v is None else v    # z80asm: a name not (yet) known is 0

    def value(self, top: str, name: str, depth: int = 0):
        if name in self.consts:
            return self.consts[name]
        t = self.lookup(top, name)
        if t is None or depth > 60:
            return None
        key = (t, name)
        if key in self.vals:
            return self.vals[key]
        self.vals[key] = None           # a loop: unresolved
        e = self.active(t, name)
        if e is None:
            return None
        try:
            v = evaluate(e["expr"], lambda n: self.need(t, n, depth))
        except Unresolved:
            v = None
        self.vals[key] = v
        return v

    def need(self, top: str, name: str, depth: int) -> int:
        v = self.value(top, name, depth + 1)
        if v is None:
            raise Unresolved(name)
        return v

    # --- the RAM names
    def build_names(self):
        rows = self.resolve()
        roots = set()
        for top, e, v in rows:
            if e["file"] in ("equ.inc", "ram.inc") and RAM_LO <= v < RAM_HI and not names_of(e["expr"]):
                roots.add(e["name"])
        self.roots = roots
        names = {}
        for top, e, v in rows:
            if not RAM_LO <= v < RAM_HI:
                continue
            base = self.base_chain(top, e)
            bare = not names_of(e["expr"])  # (om4) a file's own number: far23.asm's RB_SAV (C8C0h) lay unseen over m3_pc and m3_pp
            if not (base & roots or e["name"] in roots or bare):
                continue
            n = e["name"]
            if n in names and names[n]["addr"] == v:
                continue
            key = n if n not in names else f"{n}@{top}"
            names[key] = dict(name=n, addr=v, top=top, file=e["file"], line=e["line"], expr=e["expr"],
                              comment=e["comment"], next=e["next"], deps=self.deps(top, e))
        self.every = self.every_names()
        self.refs, self.alias = {}, set()
        for d in names.values():
            for n in set(names_of(d["expr"])):
                self.refs[n] = self.refs.get(n, 0) + 1
                if self.value(d["top"], n) == d["addr"]:
                    self.alias.add(n)
        spans = " ".join(f"{a} {b}" for _, a, b, _ in EXTRA) + " " + " ".join(f"{a} {b}" for a, b, _ in OVERLAYS)
        self.bases = {n for n in roots if self.refs.get(n, 0) or n in self.alias or n in names_of(spans)}
        self.mapram = self.need(self.units[0].top, "MAPRAM", 0)
        for name, lo, hi, maps in EXTRA:
            try:
                a = evaluate(lo, lambda x: self.need(self.units[0].top, x, 0))
                b = evaluate(hi, lambda x: self.need(self.units[0].top, x, 0))
            except Unresolved:
                continue
            names[name] = dict(name=name, addr=a, top=self.units[0].top, file="(no equate)", line=0, expr=lo,
                               comment=f"{b - a}:", next=None, deps=set(), extra=(set(maps), b - a))
        # A copy: a name whose comment starts with another RAM name at its address (msx/rbfight.inc's for FAR26 and
        # FAR27, msx/equ.inc's BU_* for the fixed code) is that name's bytes under a second name: left out
        byname = {}
        for d in names.values():
            byname.setdefault(d["name"], []).append(d)
        for k in list(names):
            d = names[k]
            m = re.match(r"\(?(?:msx/\S+\s+)?([A-Za-z_][A-Za-z_0-9]*)\b", d["comment"])
            if m and m.group(1) != d["name"] and any(o["addr"] == d["addr"] for o in byname.get(m.group(1), ())):
                d["copy_of"] = m.group(1)
                del names[k]
        self.names_list = list(names.values())
        for d in self.names_list:
            d["bases"] = set(names_of(d["expr"]))
        for k, d in names.items():
            if "extra" in d:
                d["maps"], d["size"], d["phase"], d["bases"] = d["extra"][0], d["extra"][1], "play", set()
                continue
            d["size"] = self.size_of(d)
            d["maps"], d["phase"] = self.owner(d)
        self.names = names

    def every_names(self) -> set:
        """(FIX25) The names the code run on every map reads or writes: the fixed code's and msx/ram2.asm's files
        (their equates and comments aside), and EVERY_SPANS's lines."""
        out, word = set(), re.compile(r"[A-Za-z_][A-Za-z_0-9]*")

        def take(lines):
            for line in lines:
                code = line.split(";")[0]
                if not EQU.match(line) and code.strip():
                    out.update(word.findall(code))
        for u in self.units:
            if u.top in ("game.asm", "ram2.asm"):
                for f in u.files:
                    if f not in ("equ.inc", "ram.inc"):
                        take((self.msx / f).read_text(encoding="latin-1").splitlines())
        for f, first, after in EVERY_SPANS:
            lines = (self.msx / f).read_text(encoding="latin-1").splitlines()
            at = {ln.split(":")[0]: i for i, ln in enumerate(lines) if re.match(r"[A-Za-z_][A-Za-z_0-9]*:", ln)}
            if first not in at or after not in at or at[after] <= at[first]:
                raise SystemExit(f"ramlint: EVERY_SPANS {f} {first}..{after}: labels not found in order")
            take(lines[at[first]:at[after]])
        return out

    def deps(self, top: str, e) -> set:
        """Every name e's value comes from, transitively."""
        out, todo = set(), list(names_of(e["expr"]))
        while todo:
            n = todo.pop()
            if n in out or n in self.consts:
                continue
            out.add(n)
            a = self.active(top, n)
            if a is not None:
                todo.extend(names_of(a["expr"]))
        return out

    def base_chain(self, top: str, e) -> set:
        return self.deps(top, e)

    def size_of(self, d) -> int:
        n = d["name"]
        val = (lambda x: self.need(d["top"], x, 0))
        if n in SIZE:
            try:
                return evaluate(SIZE[n], val)
            except Unresolved:
                pass
        if n in self.bases or n.endswith("_END"):  # a base (MAPRAM, VARS, ERAM, ...) or an end: a place
            return 0
        c = re.sub(r"^[0-9A-F]{4}h(-[0-9A-F]{4}h)?:?\s*", "", d["comment"])   # its address: "E6EFh: word"
        c = re.sub(r"^(\([^)]*\)\s*)+", "", c)   # leading tags: "(BM3d) ", "(F7f; ...) "
        c = re.sub(r"^:\s*", "", c)
        m = re.match(r"([A-Za-z0-9_ x*+()-]+?)\s*(?:[:,]|$)", c)
        lead = m.group(1).strip() if m else ""
        if not lead:
            m = re.match(r"(word|\d+ bytes?|a byte)\b", c)
            lead = m.group(1) if m else ""
        if lead:
            ex = re.sub(r"\bwords?\b", "*2", lead)
            ex = re.sub(r"\bbytes?\b|\ba byte\b", "*1", ex)
            ex = re.sub(r"\bx\b", "*", ex).strip()
            ex = re.sub(r"^\*", "1*", ex)
            try:
                s = evaluate(ex, val)
                if 1 <= s <= 4096:
                    return s
            except Unresolved:
                pass
        for a, b in RANGE.findall(d["comment"]):
            if int(a, 16) == d["addr"] and int(b, 16) >= int(a, 16):
                return int(b, 16) - int(a, 16) + 1
        if n in self.alias or self.refs.get(n, 0) >= 2:    # a struct's base (EDO, B4, LF_RAM, ...): its fields
            return 0                                       # carry the bytes
        ours = set(names_of(d["expr"]))     # else up to the next name above it from the same base (or from it)
        gaps = [e["addr"] - d["addr"] for e in self.names_list
                if 0 < e["addr"] - d["addr"] <= 64 and (n in e["bases"] or ours & e["bases"])]
        return min(gaps) if gaps else 1

    def owner(self, d):
        maps, phase = self.owner_own(d)
        if d["name"] in self.every and d["name"] not in GUARDED and all(isinstance(m, int) for m in maps):
            return set(MAPS), "play"            # (FIX25) touched by code run on every map
        return maps, phase

    def owner_own(self, d):
        maps, phase = self.owner_own0(d)
        if self.consts.get("M6_ON") and maps == {5} and phase == "play" and \
                (d["file"] in M6_ROBOTS or re.fullmatch(r"BU_.*", d["name"])):
            maps = {5, 6}
        if self.consts.get("M7_ON") and maps == {5, 6} and phase == "play" and \
                (d["file"] in M6_ROBOTS or re.fullmatch(r"BU_.*|FF_.*|FG_.*|DBM_.*", d["name"])):
            return {5, 6, 7}, phase             # (F12a2) map 7's dome robots, bombs and fixed fighters (M7_ON 1)
        return maps, phase

    def owner_own0(self, d):
        for pat, maps, phase in OWN_NAME:
            if re.fullmatch(pat, d["name"]):
                return set(maps), phase
        if d["file"] in OWN_FILE:
            maps, phase = OWN_FILE[d["file"]]
            return set(maps), phase
        own = self.header_owner(d["file"])
        cols = self.consts.get("MAP_COLS", 96)
        m = re.search(r"\bmaps? (\d)(?:-(\d)| and (\d))?\b", d["comment"][:90])
        if d["file"] in ("ram.inc", "equ.inc") and m:  # its comment's owner: "(F7t1h, map 4)", "maps 2-7: ..."
            lo = int(m.group(1))
            return set(range(lo, int(m.group(2) or lo) + 1)) | ({int(m.group(3))} if m.group(3) else set()), "play"
        if d["file"] in ("ram.inc", "equ.inc") and own == set(MAPS) and \
                self.mapram <= d["addr"] < self.mapram + 32 * cols:
            own = set(MAPS) - {1}       # in map 1's map (MAPRAM): maps 2-7's (map 1's frames are exact: I)
        return own, "play"

    def header_owner(self, name: str) -> set:
        if name in self.hdr:
            return self.hdr[name]
        path, own = self.msx / name, set(MAPS)
        head = " ".join(path.read_text(encoding="latin-1").splitlines()[:3]) if path.exists() else ""
        if name not in ("ram.inc", "equ.inc", "game.asm"):
            sc = [v for k, v in SCENES if k in head]
            m = re.search(r"\b(?:map|stage)s? (\d)(?:-(\d)| and (\d))?\b", head)
            if sc:
                own = {sc[0]}
            elif m:
                lo = int(m.group(1))
                hi = int(m.group(2) or lo)
                own = set(range(lo, hi + 1)) | ({int(m.group(3))} if m.group(3) else set())
        self.hdr[name] = own
        return own

    # --- the per-map tables: (name, {map: live length}, phase in which it lives)
    def tables(self):
        cols = self.consts.get("MAP_COLS", 96)
        mapram = {1: cols * 32}
        for m in range(2, 8):
            mapram[m] = 2 * (self.rows.get(m) or 64)
        return [("tc_slot", dict(self.tiles), ("play",)), ("MAPRAM", mapram, ("play", "van", "boss", "clear"))]

    # --- the check
    def run(self) -> list:
        self.build_names()
        hits = []
        items = sorted(self.names.values(), key=lambda d: d["addr"])
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                if b["addr"] >= a["addr"] + a["size"]:
                    break
                if a["name"] == b["name"]:
                    continue
                common = a["maps"] & b["maps"]
                if not b["size"] or not common or not ("play" in (a["phase"], b["phase"]) or a["phase"] == b["phase"]):
                    continue
                if self.field(a, b) or self.field(b, a):
                    continue
                hits.append(("names", a, b, sorted(common)))
        for tname, live, phases in self.tables():
            base = self.need(self.main_top, tname, 0)
            for d in items:
                if d["name"] == tname or not d["size"]:
                    continue
                for m in sorted(d["maps"]):
                    end = base + live.get(m, 0)
                    if d["phase"] in phases and d["addr"] < end and d["addr"] + d["size"] > base:
                        hits.append(("table", d, dict(name=tname, addr=base, size=live[m]), [m]))
                        break
        for h in hits:
            key = frozenset((h[1]["name"], h[2]["name"]))
            (self.allowed if key in ALLOW or key in self.known else self.findings).append(h)
        return self.findings

    def free(self, mp, length: int, lo: int = RAM_LO, hi: int = 0xE000) -> list:
        """The gaps in lo-hi no name live on map mp takes, nor that map's tables (any phase)."""
        used = bytearray(hi - lo)
        spans = [(d["addr"], d["size"]) for d in self.names.values() if mp in d["maps"]]
        spans += [(self.need(self.main_top, t, 0), live.get(mp, 0)) for t, live, _ in self.tables()]
        for a_, b_, maps in OVERLAYS:               # (M6b3) the code overlays and the solids' tables
            if mp in maps:
                lo_, hi_ = (evaluate(e, lambda x: self.need(self.main_top, x, 0)) for e in (a_, b_))
                spans.append((lo_, hi_ - lo_))
        for a, n in spans:
            for x in range(max(a, lo), min(a + n, hi)):
                used[x - lo] = 1
        out, start = [], None
        for x in range(lo, hi + 1):
            if x < hi and not used[x - lo]:
                start = x if start is None else start
            elif start is not None:
                if x - start >= length:
                    out.append((start, x))
                start = None
        return out

    @staticmethod
    def field(a, b) -> bool:
        """a is a field of b: defined from it, and inside it."""
        return b["name"] in a["deps"] and b["addr"] <= a["addr"] and a["addr"] + a["size"] <= b["addr"] + b["size"]


def read_known(path: Path) -> dict:
    """tools/ramlint_known.txt: the overlaps found on main when the lint came (BM3e), one pair a line, "A B  # note".
    They are listed, not failed: only an overlap new since then fails."""
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            body, _, note = line.partition("#")
            f = body.split()
            if len(f) == 2:
                out[frozenset(f)] = note.strip()
    return out


def show(d) -> str:
    return (f"{d['name']} {d['addr']:04X}h-{d['addr'] + d['size'] - 1:04X}h"
            + (f" ({d['file']}:{d['line']})" if "file" in d else ""))


def describe(h) -> str:
    kind, a, b, maps = h
    where = "map " + ",".join(map(str, maps))
    if kind == "table":
        return f"{show(a)} [{a['phase']}] inside {b['name']}'s live {b['size']} bytes on {where}"
    return f"{show(a)} [{a['phase']}] meets {show(b)} on {where}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--msx", default=str(ROOT / "msx"))
    ap.add_argument("--build", default=str(ROOT / "build"))
    ap.add_argument("--rbv", type=int, choices=(0, 1), action="append")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--dump", action="store_true", help="list every RAM name with its range, maps and phase")
    ap.add_argument("--known", default=str(ROOT / "tools" / "ramlint_known.txt"))
    ap.add_argument("--m6", action="store_true", help="(M6b2b) lint the M6_ON 1 build (map 6 in the ROM)")
    ap.add_argument("--m7", action="store_true", help="(F12a2) lint the M7_ON 1 build (maps 6 and 7 in the ROM)")
    ap.add_argument("--free", metavar="MAP:LEN", help="list the gaps of LEN bytes or more no name live on MAP takes")
    ap.add_argument("--write-known", action="store_true", help="write every overlap found to --known (a baseline)")
    a = ap.parse_args(argv)
    if a.m6 or a.m7:
        DEFS["M6_ON"] = 1
    if a.m7:
        DEFS["M7_ON"] = 1
        # (F12c14) maps 6-7's cage block CG2 (msx/cagevdp.asm): its box, +0-+4, has no name (CG_Y.. CG_OFF name +5-+13)
        EXTRA.append(("cg2_box", "CG2", "CG2+5", (6, 7)))
        EXTRA.append(("cg3_blk", "CG3", "CG3+5", (6, 7)))    # (F12c21) map 7's third cage block (cleared on map 6):
        EXTRA.append(("cg3_tail", "CG3+10", "CG3+14", (6, 7)))   # (FIX44) +8, +9 are CG_RJ, CG_RJR
        EXTRA.append(("cg4_blk", "CG4", "CG4+14", (6, 7)))    # (F12c29) map 7's fourth cage block (cleared on map 6)  # +5-+7 are CG_HLD, CG_HCN, CG_RT (F12c26)
    bad, found, notes = 0, set(), {}
    for rbv in a.rbv or (0, 1):
        lt = Lint(Path(a.msx), rbv, Path(a.build), known=Path(a.known))
        lt.run()
        if a.free:
            mp, ln = a.free.split(":")
            mp = int(mp) if mp.isdigit() else mp
            print(f"RBV {rbv}: free on map {mp}, {ln} bytes or more: " + ", ".join(
                f"{lo:04X}h-{hi - 1:04X}h ({hi - lo})" for lo, hi in lt.free(mp, int(ln))))
            continue
        if a.dump:
            for d in sorted(lt.names.values(), key=lambda d: d["addr"]):
                print(f"  {show(d)} maps {''.join(map(str, sorted(d['maps'])))} {d['phase']}")
        print(f"ramlint RBV {rbv}: {len(lt.names)} RAM names, tiles {lt.tiles}, rows {lt.rows}; "
              f"{len(lt.findings)} new overlaps; {len(lt.allowed)} known (tools/ramlint_known.txt) or by design (ALLOW)")
        for h in lt.findings:
            print("  OVERLAP " + describe(h))
        if a.verbose:
            for h in lt.allowed:
                k = frozenset((h[1]["name"], h[2]["name"]))
                print("  " + ("by design: " + ALLOW[k] if k in ALLOW else "known") + ": " + describe(h))
        bad += len(lt.findings)
        found.update(frozenset((h[1]["name"], h[2]["name"])) for h in lt.findings + lt.allowed)
        notes.update({frozenset((h[1]["name"], h[2]["name"])): describe(h) for h in lt.findings})
    if a.write_known:
        old = read_known(Path(a.known))
        with open(a.known, "w") as f:
            f.write("# tools/ramlint.py's overlaps found on main when it came (BM3e, 2026-11-24): listed, not failed.\n"
                    "# A pair here was not each read: a new overlap fails make test; review these as their maps are worked on.\n")
            for k in sorted(found, key=lambda k: sorted(k)):
                f.write(" ".join(sorted(k)) + "  # " + (old.get(k) or notes.get(k, "")) + "\n")
        return 0
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
