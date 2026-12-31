#!/usr/bin/env python3
"""The code that rounds 1 and 2 run, byte by byte (jy5, 2026-12-18): test ROM 54's, but for map 4's own places.

    r12code.py NEW            a build (the prefix of its .code.bin ...) against tests/data/jy5_r12code.json; exit 1 on a difference
    r12code.py --put OLD NEW PLAIN   that file made again: OLD, a D4 build whose rounds 1 and 2 are right; NEW, the D4 build shown
                              equal to it in play; PLAIN, the product's build of the same sources (its bytes by NEW's places)

Why bytes: map 2's crowd gate decides once a picture, so a few instructions more a tick change who comes (jy5's slots did, from
tick 254 on, with no rule of map 2 changed). So maps 1 and 2 keep their bytes at their places; what a later map needs goes into
a bank of its own, or into the RAM copies on that map alone (msx/v9k/v9gate4.asm r4_on, r4_ram).
--put writes the places where NEW differs from OLD; what they are must be told in WHY below, by their label, or it refuses.
A change of these banks that is meant: run tools/v9k/jy5/r12run.tcl on the build (rounds 1 and 2 whole, tick by tick), then --put. Code
that these rounds do run and that the user wanted changed goes into MEANT: the record then has its new bytes, and asks for them.
"""
import json
import re
import sys
import zlib
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "tests" / "data" / "jy5_r12code.json"
# the fixed code, RAM2 with RAM3, the overlay; the far banks a round's tick or picture runs
SEGS = ["code", "ram2", "ramx", "far", *(f"far{n}" for n in (4, 5, 6, 7, 8, 10, 18, 19, 24, 29, 30, 31, 33))]    # (FAR32's one part, the front's layer,
#                                                                       stands in FAR15 since oc0: tests/test_oc0.py holds it)
BASE = {"code": 0x4000, "ram2": 0xD680, "ramx": 0xC300, "far31": 0x0100}         # (far31: the renderer, copied to page 0)
PART = 64
# the test ROM's number's digits (not compared): msx/weapons.asm's row and the renderer's message and HUD (V9_TESTID)
NUM = {"ram2": (0xE37E, 0xE381), "far30": (0xB291, 0xB292, 0xB2A9, 0xB2AA, 0xB37B, 0xB37C, 0xB705, 0xB70A)}
WHY = {                                     # label before the place: what is there that maps 1 and 2 never run
    "x_en_room": "the dead room of msx/ram2.asm x_en_room (no caller in this edition): map 4's explosions",
    "q_dat": "msx/ramx.asm q_dat: map 4's queues of the MSX2 edition, not used here: map 4's hits by slot",
    "x_hit_s": "as q_dat", "x_hit_e": "as q_dat", "x_hit_sw": "as q_dat", "xhs0": "as q_dat", "xhs1": "as q_dat",
    "x_qx_push": "msx/ramx.asm qx_push, qx_turn: map 4's alone", "x_qx_turn": "as x_qx_push",
    "screen_init": "msx/scrinit_far.asm: once a round's set-up, its end by way of r4_on (map 4's places in page 1 put or taken back)",
    "sih1": "msx/far7.asm x_si_h2's end (maps 3-7's set-up)", "x_si_h2": "as sih1",
    "x_o0f10": "msx/far10.asm: the slab $12's row of the types' table (map 4's)",
    "g2_gate": "msx/v9k/v9gate.asm: the jump of the maps without a crowd (not 1, not 2)",
    "g2_oth": "msx/v9k/v9gate.asm: whose gate a map has, but for maps 1 and 2: map 3's is FAR43's (nf2), map 5's FAR47's (om2), map 6's FAR51's (oc2)",
    "mp_bank4": "msx/v9k/v9map.asm: map 4's banks", "BANK_A000": "the renderer's code for map 4",
    "sdl1": "msx/cold_far.asm sd_life's end (jystand, the user's order of 2026-12-18): once a lost life, between its closing and its "
            "opening, the jump to sdl_st, which makes him stand",
    "mp_bank3": "msx/v9k/v9rset.asm: map 3's banks (nf2), in nine bytes that held nothing",
    "mp_bank7": "msx/v9k/v9boot.asm: map 5's banks (om2), in nine bytes that held nothing",
    "xvt1": "msx/cold_far.asm x_vdp_tb's call of the V9990's part of a restart, by msx/far19.asm nim_fx (hr1: the neutral interrupt routine after it): "
            "once a restart, never in a tick or a picture",
    "lvl0": "msx/pvload_far.asm lv_load: map 4's lifts' picture, no longer written into the V9958 (HW59): a map without a lift leaves before it",
}

# (segment, from this label and offset, to this one, what): run by rounds 1 and 2, changed on purpose, shown equal in play
MEANT = [
    ("far30", "hb_r0", 0, "hb_r1", 0, "msx/v9k/v9hud.asm hud_build: TIME red under 0:30 (jytime, the user's order of 2026-12-19), in the same "
                                      "bytes and time"),
    ("far30", "wpi_n", 4, "wpi_n", 8, "the glyphs of Full, now in that code"),
    # nf2 (2026-12-19), round 5's way in: map 3 goes where map 4 went. None of it runs in a tick or a picture of rounds 1 and 2
    ("far7", "x_rt_intro", 3, "x_rt_intro", 12, "msx/rtext.asm: a round's text at its set-up, by the map: cp 3, jr c for cp 4, jr nz (the same time)"),
    ("far7", "sih4", 6, "sih4", 8, "msx/far7.asm: the crowd's slots at a round's set-up: the maps but 4 pass one compare more (sih5)"),
    ("far19", "sd_life", 3, "sd_life", 12, "msx/cold_far.asm: a lost life's closing, by the map: cp 3, jr c for cp 4, jr nz (the same time)"),
    ("far30", "mps3", 1, "mps3", 4, "msx/v9k/v9rset.asm: the place of mp_stm"),
    ("far30", "mps4", 0, "mp_bank4", 0, "msx/v9k/v9rset.asm: whose set a map shows, its banks, its own sites: once a set's load, map 3 added"),
    # HV1 (2026-12-20), the V9990 as a real machine wants it (docs/HW_V9990.md). Shown equal in play by tools/v9k/hv1/chip.py --same against test ROM 58
    ("code", "v9lmmm", 15, "v9lmmm", 16, "msx/game.asm: the cells' copies' write mask: layer A's half alone (the same time)"),
    ("far30", "vfc_b", 14, "vfc_q", 57, "msx/v9k/v9boot.asm: the clears' write masks (power-on, the front)"),
    ("far30", "vo_go", 10, "vo_go", 11, "msx/v9k/v9boot.asm: the windows' write mask"),
    ("far8", "vdc1", 13, "vdc1", 33, "msx/van.asm: the van's door's names by msx/far8.asm vd_row: read whole, then written"),
    ("far33", "vs1r", 0, "vtn_rom", 62, "msx/v9k/v9vanr.asm, in FAR33's free room: map 2's arena's copies, read whole, then written"),
    ("far33", "vs1a", 25, "vs1a", 51, "msx/v9k/v9van.asm vs1: vs1r's call"),
    ("far33", "vs2", 1, "vs2", 3, "msx/v9k/v9van.asm vs2: vs2c's call for vv_ram's"),
    ("far33", "vs2a", 15, "vs2a", 40, "msx/v9k/v9van.asm vs2: vtn's call"),
    ("far33", "vz_rom", 30, "vz_rom", 41, "msx/v9k/v9van.asm: where vt_run was"),
    # HW59 (2026-12-21), no register selected out of the play (docs/HW_V9990.md rule 3): two addresses, and a routine in a hole that held nothing
    ("far31", "vq_v", 14, "vq_v", 16, "msx/v9k/v9r.asm: the line interrupt set by way of V9_ILH: one test and two jumps more at each VI in play"),
    ("far30", "v9b_isr", 16, "v9b_isr", 18, "msx/v9k/v9boot.asm: once a round's set-up, by v9b_ilh to v9b_ram0"),
    ("far30", "v9b_ilh", 0, "ilh_end", 0, "msx/v9k/v9boot.asm: v9b_ilh and what it copies to V9_ILH"),
    # EQ1 (2026-12-21), round 1's way in every round: round 1 runs two of these places, once a round's set-up, with round 1's own value. Round 2's are meant
    ("far30", "vr1", 41, "vr1", 48, "msx/v9k/v9rset.asm: the backdrop of the black before a round, by v9s_bd (in the same seven bytes)"),
    ("far30", "v9s_bd", 0, "vsb1", 6, "msx/v9k/v9boot.asm v9s_bd, in bytes that held nothing: entry 17 on map 1 as before, entry 0 on the others"),
    # om2 (2026-12-22), round 7's way in: the maps but 3 and 4 pass one compare more once a round's set-up. Shown equal in play by
    # tools/v9k/sim/chance.py (22 games of rounds 1 and 2 against om0's build) and by the moments of 1,200 ticks of each
    ("far7", "sih5", 3, "sih5", 5, "msx/far7.asm: the crowd's slots at a round's set-up: the maps but 3 and 4 pass one compare more (sih7)"),
    ("far8", "vqm10", 1, "vqm10", 6, "msx/van.asm, round 2 alone: no fade at the van's place yet"),
    ("far8", "vt_set", 0, "vn_init", 0, "msx/van.asm, round 2 alone: the van's wait in round 1's order, the tune playing on (msx/far8.asm vt_fade, vt_late, vt_run: "
                                        "behind the recorded length)"),
    ("far8", "vt_xs2c", 10, "vt_xs2c", 11, "msx/far8.asm: vt_xs2's place"),
    ("far33", "m2k3_low", 10, "m2k3_low", 12, "build/v9k/game2/m2k3.inc: round 2's bottom band: the address of stretch F's run, two bytes earlier"),
    ("far33", "m2k3_lD", 0, "m2k3_lF", 66, "build/v9k/game2/m2k3.inc (tools/v9k/m2k3/m2k3_low.py): stretches D and E's runs in another order, F's two bytes earlier"),
    # (EQ1) the frame's colours in time amid round 2's 64-row columns: a map's site more (mp_wxo), round 1's with the operand it was assembled with
    ("far31", "m2_wxo", 0, "wd2h", 0, "msx/v9k/v9ovf.asm, round 2 alone: wadr_x with the interrupts off looks for line 227; where jy2's m4cam was"),
    ("far31", "m2wxl", 0, "m2os", 0, "msx/v9k/v9ovf.asm, round 2 alone: its call; where jy2's m4scl was"),
    ("far31", "mp_sites", 92, "mp_sites", 94, "tools/v9k/m2d/v9mt.py: the scene table's place, one site on (once a set's load)"),
    ("far31", "mp_sites", 106, "v9_mreq", 0, "tools/v9k/m2d/v9mt.py: the new site, the scene table's place and the sites' description behind it (once a set's load)"),
    ("far30", "mpr0", 94, "mpr0", 95, "msx/v9k/v9rset.asm: the scene table's place, one site on"),
    ("far30", "mp_patch", 1, "mp_patch", 8, "msx/v9k/v9rset.asm: the sites' description's place and their number"),
    # HW61 (2026-12-22): one byte of the play, two passages behind it. No byte more in any of them
    ("far30", "v9_gate", 4, "v9_gate", 5, "msx/v9k/v9boot.asm V9_GATE's mask: amid an effect's refill the V9990's line interrupt alone; its frame waits for the refill's end"),
    ("far30", "v9b_fblk", 0, "v9b_fblk", 22, "msx/v9k/v9boot.asm, the way to the front: the palette's black before P1's registers, in one blank"),
    ("far30", "v9b_over", 5, "v9b_over", 61, "msx/v9k/v9boot.asm, round 1's GAME OVER: a whole frame between the display-off and the page; the shutter's sound with the black"),
    # oc0 (2026-12-23), the ROM's room for round 8: nothing of it runs in a tick or a picture. Shown equal in play by tools/v9k/oc0/swap.py (12 games of rounds 1 and 2
    # against test ROM 66: every picture, effect and FM write) and after each set-up by tools/v9k/oc0/setups.py (the V9990's memory, registers and palette, the time)
    ("far19", "lv_load", 13, "lvl0", 0, "msx/pvload_far.asm lv_load, a map's start: FAR21, the cage's drawing on the V9958, is out; rounds 1 and 2 have no cage and leave before it"),
    ("far30", "mnb2", 14, "vb_w3", 0, "msx/v9k/v9boot.asm, the power-on: its two seconds are counted by FAR15's x_zt_pwr, which unpacks map 1's patterns meanwhile"),
    ("far30", "v9b_fv", 5, "v9b_fv", 12, "msx/v9k/v9boot.asm, the way to the front: its layer out of FAR15, not FAR32"),
    ("far30", "mpb1", 16, "mpb1", 38, "msx/v9k/v9rset.asm, a set-up: map 1's patterns by their place in the segments that they were unpacked into, not by their bank"),
    ("far30", "mp_zl", 0, "mpu1", 0, "build/v9k/oc0/v9zx.inc and msx/v9k/v9rset.asm mp_unz, round 2's set-up: where its streams and their list stand"),
    ("far30", "rs_rom", 11, "rs_rom", 73, "msx/v9k/v9rset.asm blob_up, a set-up: from those segments through page 1, in the time that the ROM took"),
    # oc2 (2026-12-23), round 8's way in: once a round's set-up or a map's own entry of a table. Shown equal in play by tools/v9k/oc2/r8guard.py (34 games of rounds 1, 2, 4, 5 and 7 against the
    # build before: every byte of the memory at every tick, the interrupts' too) and tools/v9k/sim/chance.py --as (rounds 1, 2 and 6)
    ("far4", "ms_tab", 21, "ms_tab", 22, "tools/mkrom.py's table of the maps' figures: map 6's bank, back in the ROM"),
    ("far19", "sd_tab", 12, "sd_tab", 13, "tools/mkrom.py's table of the solids: map 6's bank, back in the ROM"),
    ("far7", "sih7", 0, "sih8", 3, "msx/far7.asm, a set-up: whose gate gives the slots: one map more asked for, by every map but 3 and 4 (its last 7 bytes: behind the recorded length)"),
    ("far30", "mp_row", 17, "mp_row", 18, "msx/v9k/v9rset.asm, a set-up: maps 5 and 6 leave here (ret nc), not 5 alone (ret z)"),
    # oc2b (2026-12-23), round 8's own head. Shown equal in play by tools/v9k/oc2/r8guard.py: rounds 1 and 2, every byte of a tick's memory, its picture and its time
    ("far30", "mpr0", 6, "mpb1", 30, "msx/v9k/v9rset.asm: whose head a map has, map 6's own: once a set's load, one question more, in the eight NOPs behind it"),
    # (ot2b, 2026-12-24) in it, BC46h-BC49h: map 7 has a head of its own too, asked for by a call behind the bank's old end (mpr9) that maps 1 to 5 pass. Shown equal in play by
    # tools/v9k/ot0/guard.py: rounds 1, 2, 4, 5 and 7, ten games beside test ROM 67, every byte of every tick, +0.0 us
    # ot0 (2026-12-23), room for round 9: numbers alone, where the motorcycle of round 1 stands. Shown equal in play by tools/v9k/ot0/guard.py (rounds 1, 2, 4, 5, 7 and 8,
    # 36 games beside test ROM 67: every byte of the memory at every tick but the moved places' own numbers) and tools/v9k/sim/chance.py --as
    ("far4", "ms_b1", 5, "ms_b1", 6, "msx/far4.asm: the motorcycle's bank: its sections by themselves (BIKEH), no longer in their old bank"),
    ("far5", "bk_dir", 1, "bk_dir", 18, "msx/far5.asm: the places of its sections in that bank (build/v9k/ot0/bikeh_tab.inc, tools/v9k/ot0/mkplaces.py)"),
    # FAR12's living code stands in FAR18's bank and FAR27's in FAR16's, each byte at the place that it had (tools/mkrom.py --join); the two entries of FAR18's list that changed
    # places for it are the ITEM marker's
    ("code", "ebu9", 14, "ebu9", 15, "msx/bullets.asm: the number of FAR27's bank, FAR16's"),
    ("code", "rs_hd", 18, "rs_hd", 19, "msx/robosprites.asm: mk_xy18's place in FAR18's list (behind the V9958's picture: never run here)"),
    ("ram2", "xct1", 38, "xct1", 39, "msx/crates.asm: mk_one18's place in FAR18's list"),
    ("far7", "si_eb", 9, "si_eb", 18, "msx/sprinit_far.asm, a set-up: the number of FAR27's bank, twice"),
    ("far10", "f12go", 7, "f12go", 8, "msx/far10.asm: the number of FAR12's bank, FAR18's"),
    ("far10", "x_st3_10", 1, "x_st3_10", 2, "msx/far10.asm: the same number"),
    ("far18", "j_mk_xy18", 1, "j_mk_xy18", 6, "msx/far18.asm: the list's two entries in the other order"),
    # fx71 (2026-12-30), a player's two reports on test ROM 70: ED-209's shells and the flash at his gun (round 1), RoboCop's double shot (round 2); docs/V9990_PLAN.md, FX71. Both rounds whole
    # beside test ROM 70, tick by tick: in play round 1 is the same in every tick until ED-209's first shell; where the two part before it (round 1 without a shot, round 2), test ROM 70 parts
    # from itself in the same way when its processor is one per cent slower (what the crowd's gate sees at a picture's time), and so do rounds 4 and 9; rounds 5, 7 and 8 do not part
    ("code", "ebu2", 4, "ebu2", 5, "msx/bullets.asm: a bullet's age counted to 3, not to 2 (the flash's third tick)"),
    ("far", "ed_gun_at", 0, "ed_smoke_dy", 0, "tools/msxed209.py: ED-209's gun by his frame, the arcade's own places ($BE06), not 80 % of them"),
    ("far", "ed_muzzle", 0, "ed_box_hd", 0, "tools/msxed209.py: his gun's muzzle by its frame, the arcade's ($BE26)"),
    ("far24", "gsh1", 23, "v9g_more", 0, "msx/v9k/v9gate.asm g_shsub: ED-209's shells in the crowd's count known by their id, wherever they stand in the table"),
    ("far30", "v9b_rclr", 14, "v9b_rclr", 15, "msx/v9k/v9hud.asm, once a round's set-up: the number of the pictures' cells (V9_NKEY)"),
    ("far31", "v9_pic", 70, "v9_pic", 72, "msx/v9k/v9r.asm: obj_robs for obj_robo: from the boss on, the shells and the flash before RoboCop"),
    ("far31", "obj_bullets", 0, "obu_flash", 0, "msx/v9k/v9r.asm: no shell among the other bullets, and obj_robs behind them"),
    ("far31", "osh4", 13, "osh2", 0, "msx/v9k/v9r.asm obj_shots: the double shot's codes draw nothing here (ds_w2 draws the whole shot)"),
    ("far33", "d3_stub", 0, "vtn_rom", 62, "msx/v9k/v9rjt.inc, v9draw.asm: one entry more (d3_shell), so what stands behind the list three bytes on; de_shl"),
    ("far33", "vs1a", 25, "vs1a", 27, "msx/v9k/v9van.asm: vs1r's place, on by de_shl"),
    ("far33", "vs2", 1, "vs2", 3, "msx/v9k/v9van.asm: vs2c's place, likewise"),
    # fx73 (2026-12-31), the user's order: where round 1's ED-209 is hit and what its body does to RoboCop, by the arcade's own boxes and rules; docs/V9990_PLAN.md, FX73. All of it runs in
    # ED-209's fight alone (msx/ed209.asm ed_fight): both rounds are the same as test ROM 72's in every tick up to it. No label of the bank has moved but the two inside these places
    ("far", "ehs1", 8, "ehs1", 14, "msx/ed209.asm ed_hits: every box of each of his shots (ed_shot_m), not the first one"),
    ("far", "ed_shot_a", 5, "esa_b", 0, "msx/ed209.asm: a shot's list alone, for ed_shot_m"),
    ("far", "ed_touch", 0, "ed_clear", 0, "msx/ed209.asm: a beaten one is harmless; his fist; its touch by its frame"),
    ("far", "ed_want", 1, "ed_nbox", 0, "msx/ed209.asm, the room of the V9958's picture, never run here until now: ed_touch's end, his fist, weapon 1's boxes"),
    ("far", "ed_box_hd", 0, "ed_touch_boxes", 8, "tools/msxed209.py: the arcade's own boxes ($D71A, $D176 to $D1EC), not 80 % of them"),
]

# (segment, label, offset, size, what): a later map's own way inside the compared length, which rounds 1 and 2 leave before it: compared in neither build,
# so that it may change (in a plain build more of a bank's end lies under the recorded length than in a D4 one)
NEVER = [
    ("far7", "sih5", 5, 19, "msx/far7.asm: map 3's slots, bytes and places at its set-up, behind the jump by which every other map leaves (nf2, nf5)"),
    # (oc6) the number of a bank of map 6's: the Makefile gives it, and it moves with what else goes into the ROM
    # and, since ot0, its place in that bank (its grid stands with what follows it: tools/mkrom.py --joined)
    # (ot2, 2026-12-23) and map 7's row behind it, in both tables: rounds 1 and 2 read their own rows alone (marks on the ROM: a set-up and two games each)
    ("far4", "ms_tab", 21, 7, "tools/mkrom.py's table of the maps' figures: the bank and the address of map 6's grid, and map 7's row"),
    ("far19", "sd_tab", 12, 6, "tools/mkrom.py's table of the solids: maps 6 and 7's rows, a bank and an address each"),
    ("far7", "sih7", 12, 1, "msx/far7.asm: FAR51's bank, map 6's gate (every other map leaves a byte later: the code around it is compared)"),
    # (ot0) the number of FAR35's bank, the way of map 4 and those after it: rounds 1 and 2 leave before each of them (cp 3, jr c or ret c), page 0's is no routine of theirs
    ("far7", "x_rt_intro", 13, 1, "msx/rtext.asm: FAR35's bank, a later round's text"),
    ("far19", "sd_life", 13, 1, "msx/cold_far.asm: FAR35's bank, a later round's closing at a lost life"),
    ("far30", "mp_stm", 10, 1, "msx/v9k/v9rset.asm: FAR35's bank, a later round's own sites"),
    ("far31", "m4_rs", 4, 1, "msx/v9k/v9ovf.asm: FAR35's bank, a later round's set-up"),
    # (oc5) the last fight of round 8 alone runs them: tools/v9k/sim/chance.py --as, 12 games of rounds 1, 2, 4, 5, 6 and 7 beside the build before
    ("far29", "j29_init", 0, 9, "msx/far29.asm: the three entries of map 6's two robots"),
    ("far29", "x_b6_init", 0, 0xA823 - 0xA027, "msx/boss6l.asm: their rules, up to its B6L_END, where restart's clear (which every round runs) stands"),
    # (ot2, 2026-12-23) map 7's own entries, and the place of the lifts' table (BY_NAME holds what it says of maps 1 and 2)
    ("far29", "j29_lft", 0, 24, "msx/far29.asm: the entries of the lifts, the cages and map 7's kidnapper"),
    ("far29", "x_lift_init", 26, 2, "msx/lift_far.asm: the address of lf_tab"),
]

# a bank of which rounds 1 and 2 run nothing behind this place (label, offset): not compared from there on, so it may grow or shrink. FAR29: restart's clear and
# the lifts' set-up up to its ret z, by which a map without a lift leaves (marks on the ROM, ot2: a set-up and two games of each round)
LAST = {"far29": ("x_lift_init", 35)}
# (segment, label, size): what they read behind it, compared by its name, and the place (label, offset) of the word that names it
BY_NAME = [("far29", "lf_tab", 4, "x_lift_init", 26)]                           # maps 1 and 2 have no lift: two words of 0


def kind(pre):
    """"d4" or "plain", or None for a build that this check does not know (a cheat's, the poison's)"""
    tail = Path(pre).name.split("_v9k", 1)[-1]
    return None if re.search("cheat|invuln|poison|mute", tail) else "d4" if tail.endswith("_d4") else "plain"


def seg(pre, n):
    p = Path(f"{pre}.{n}.bin")
    return p.read_bytes() if p.exists() else None


def labels(pre, n):
    at, p = BASE.get(n, 0xA000), Path(f"{pre}.labels" if n == "code" else f"{pre}.{n}.labels")
    if not p.exists():
        return []
    return sorted((int(m[2], 16) - at, m[1]) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", p.read_text(), re.M)
                  if int(m[2], 16) >= at)


def runs(a, b):
    out = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            if out and i - out[-1][1] <= 8:
                out[-1][1] = i + 1
            else:
                out.append([i, i + 1])
    return out


def masked(pre, n, rec):
    """the segment's bytes with map 4's places 0"""
    d = seg(pre, n)
    if d is None or len(d) < rec["len"]:
        return None
    lab = {name: at for at, name in labels(pre, n)}
    for name, size, by, off in [v[1:] for v in BY_NAME if v[0] == n]:
        if name not in lab or by not in lab or any(d[lab[name]:lab[name] + size]) or d[lab[by] + off] + 256 * d[lab[by] + off + 1] != lab[name] + BASE.get(n, 0xA000):
            return None
    d = bytearray(d[:rec["len"]])
    for name, off, size in rec["not"]:
        if name not in lab:
            return None
        d[lab[name] + off:lab[name] + off + size] = bytes(size)
    for at in NUM.get(n, ()):
        if at - BASE.get(n, 0xA000) < rec["len"]:
            d[at - BASE.get(n, 0xA000)] = 0
    return bytes(d)


def parts(d):
    return [f"{zlib.crc32(d[i:i + PART]):08x}" for i in range(0, len(d), PART)]


def check(pre, data=None):
    """the segments that are not test ROM 54's, each with a word"""
    data = (data or json.loads(DATA.read_text()))[kind(pre)]
    bad = []
    for n, rec in data.items():
        d = masked(pre, n, rec)
        if d is None:
            bad.append(f"{n}: missing, shorter than {rec['len']} bytes, a label gone, or what BY_NAME asks for not so")
            continue
        at = [i * PART for i, (x, y) in enumerate(zip(parts(d), rec["parts"])) if x != y]
        if at:
            bad.append(f"{n}: differs from {BASE.get(n, 0xA000) + at[0]:04X}h on ({len(at)} of {len(rec['parts'])} parts of {PART} bytes)")
    return bad


def put(old, new, plain):
    data = {"d4": {}, "plain": {}}
    for n in SEGS:
        a, b = seg(old, n), seg(new, n)
        if n in LAST:
            a = a[:dict((name, x) for x, name in labels(new, n))[LAST[n][0]] + LAST[n][1]]
        if a is None or b is None or len(b) < len(a):
            raise SystemExit(f"{n}: missing, or shorter than the old one")
        lab, rec = labels(new, n), {"len": len(a), "not": []}
        at = {name: x for x, name in lab}
        for _, lo, i, hi, j, why in [m for m in MEANT if m[0] == n]:
            i, j = at[lo] + i, at[hi] + j
            print(f"{n}: {BASE.get(n, 0xA000) + i:04X}h-{BASE.get(n, 0xA000) + j - 1:04X}h, {sum(x != y for x, y in zip(a[i:j], b[i:j]))} bytes new: {why}")
            a = a[:i] + b[i:j] + a[j:]
        for at in (x - BASE.get(n, 0xA000) for x in NUM.get(n, ())):            # (the two builds may bear two test numbers)
            a = a[:at] + b[at:at + 1] + a[at + 1:]
        for _, name, off, size, _ in [v for v in NEVER if v[0] == n]:           # (compared in neither build)
            i = dict((name, x) for x, name in lab)[name] + off
            a = (a[:i] + b[i:i + size] + a[i + size:])[:len(a)]
        for lo, hi in runs(a, b):
            at, name = [x for x in lab if x[0] <= lo][-1]
            if name not in WHY:
                raise SystemExit(f"{n}: {BASE.get(n, 0xA000) + lo:04X}h differs, behind {name}: not a place of map 4's told in WHY")
            rec["not"].append([name, lo - at, hi - lo])
        no = {i for lo, hi in runs(a, b) for i in range(lo, hi)} | {at - BASE.get(n, 0xA000) for at in NUM.get(n, ())}
        if masked(new, n, rec) != bytes(0 if i in no else a[i] for i in range(len(a))):
            raise SystemExit(n)
        for k, pre in (("d4", new), ("plain", plain)):
            r = {**rec, "len": min(len(a), len(seg(pre, n))), "not": list(rec["not"])}
            at = {name: x for x, name in labels(pre, n)}
            for _, name, off, size, why in [v for v in NEVER if v[0] == n]:
                size = min(size, r["len"] - at[name] - off)
                if size > 0:
                    r["not"].append([name, off, size])
                    print(f"{n}, {k}: {name} + {off}, {size} bytes not compared: {why}")
            data[k][n] = {**r, "parts": parts(masked(pre, n, r))}
        print(f"{n}: {len(a)} bytes, {sum(s for _, _, s in rec['not'])} not compared: " + ", ".join(f"{x} +{o} ({s})" for x, o, s in rec["not"]))
    DATA.write_text(json.dumps(data, sort_keys=True) + "\n")


def main(argv):
    if len(argv) == 5 and argv[1] == "--put":
        put(*argv[2:])
        return 0
    if len(argv) != 2 or kind(argv[1]) is None:
        print(__doc__, file=sys.stderr)
        return 2
    bad = check(argv[1])
    print("\n".join(bad) or "rounds 1 and 2 run the recorded bytes: test ROM 54's, but for the places of WHY and MEANT")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
