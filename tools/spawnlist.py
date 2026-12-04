#!/usr/bin/env python3
"""A stage's spawn list, as task_07 ($27BC) reads it (M3 of docs/PORT_PLAN.md).

task_07 walks a list of 24-byte records from the pointer at $FF8DCC. A record is taken when its
trigger point comes within the camera's view: trigger x in [camera x, camera x + 256], trigger y
in [camera y, camera y + 256] and above camera y - 48. Records are in trigger order; a record with
type $FF is skipped. obj_spawn ($2822) copies one into a free object of the table at $FF8FC8:

  +0  type, +1 variant          -> object +0, +1
  +2  trigger x, +4 trigger y
  +6  dx, +8 dy                 -> object x = trigger x + dx, y = trigger y + dy
  +10 -> object +$1E, +11 -> +$20, +12 -> +$13, +13 -> +$17, +14 (word) -> +$1A,
  +16 -> +$18 (the first action), +17 -> +$28

The lists by map: FUN_279E (REA) sets $FF8DCC from the longs at $DB0C by the map ($FFB218 - 1):
$DB28, $DFD8, $E650, $F160, $F748, $FF40 and $10708 for maps 1-7, each ended by a record with
trigger x $FFFF (stage 1's at $DFC0: never reached). --stage N takes map N's.
Prints the records until the end mark, then the types (those the port has: PORTED); with --inc,
writes them as the engine's data (msx/enemies.asm spawner): the .inc's SPAWN_N and SPAWN_LEN and the
.bin's records, SPAWN_LEN (17) bytes each, every field obj_spawn copies into the object (F5a's a6,
docs/F5_DESIGN.md 5.1):
   0 type, 1 variant, 2 trigger x, 4 trigger y, 6 x, 8 y (words, little-endian),
  10 the palette (+$13), 11 the energy (+$17), 12 +$1E (a gunman's fire),
  13 the first action (+$18: a gunman's $Ex replacements, msx/enemies.asm en_spawn; type $01's $FF),
  14 its delay (+$1A's low byte, +$1B: the lists hold 0-160; the high byte is 0 in every list, which
     write_inc asserts),
  15 the draw list (+$28: 1-5; nothing reads it yet), 16 +$20 (read by no code, the arcade's either:
     kept so that the record holds every field the arcade's does).
The ROM blob SPN (map 1) and maps 2-7's spawn<N>.bin with --stage N (make rom makes them all).

--diff NAME (easy, normal, hard, hardest; normal by default, the arcade's factory setting, as the Makefile's
DIFF: the user's choice of 2026-11-25, after test129; it was hard from 2026-11-14) plays the DIP "Difficulty" ($30C004 bits 2-3) as the
arcade does at every spawn: each record's energy through energy_by_difficulty ($5E18, called by obj_spawn
$2822 and obj_new $5C00) by its type's class (the table at $5ED0), and the .inc gets, beside SPAWN_N:
  DIFF   0-3 (Easy, Normal, Hard, Hardest), the setting the list was made with (tools/mkrom.py --diff
         refuses a list made with another one);
  ED_HP  ED-209's energy: ed209_spawn ($B99A) gives obj_new 22 (move.w #$0116,D2 at $B9A2: +$13 1, +$17
         22), through the same rule by its class ($5ED0[$2C], 2): 11, 22, 22, 33;
  EB_SPD the enemies' projectiles' speed: 22 (proj_spawn's callers, obj_muzzle's table $6BB6) through
         proj_speed_by_dip ($768A, called by proj_spawn $6FB2 for every projectile but type 7, the robots'
         lobbed grenades): 22, 22, 27 (x 1.25), 33 (x 1.5).
A gunman's replacement (obj_02_again $6A02: energy 1), the grenades ($1E: grenade_spawn), the wheels and the
explosions are made without it: the engine gives them their own (msx/enemies.asm en_spawn).

usage: spawnlist.py <maincpu.bin> [address, hex; default DB28 | --stage N] [--inc out.inc] [--diff NAME]
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

NAMES = {0x01: "thug", 0x02: "gunman up high", 0x05: "motorcycle", 0x07: "traffic light's red lamp", 0x19: "start object",
         0x1D: "bald thrower", 0x2B: "street thug"}
PORTED = (0x01, 0x02, 0x05, 0x1D, 0x2B)   # the types msx/enemies.asm and its kin play (2026-11-11)
SPAWN_TABLE = 0xDB0C                      # the lists' longs by map (FUN_279E)
SPAWN_LEN = 17                            # a record's bytes in the ROM (msx/enemies.asm sp_rec; mkrom checks)
DIFFS = ("easy", "normal", "hard", "hardest")   # the DIP "Difficulty": $30C004 bits 2-3 $08, $0C, $04, $00
CLASS_AT = 0x5ED0                         # energy_by_difficulty's class by type ($00-$2D)
ED209_D2 = 0xB9A2                         # ed209_spawn's move.w #$0116,D2 (+$13 the high byte, +$17 the low)
PROJ_SPEED = 22                           # the enemies' projectiles' speed the port fires (eb_fire)


def energy_by_difficulty(cls: int, energy: int, diff: str) -> int:
    """energy_by_difficulty ($5E18, REA): Normal keeps the energy; Easy halves it for a class other than
    0 and 3 (an energy of 1 kept); Hard adds its half (1 to an energy of 1) for classes 0 and 1; Hardest
    adds its half for class 2 and doubles every other class (asr.b, add.b, asl.b: byte arithmetic)."""
    if diff == "easy":
        return energy if cls in (0, 3) or energy == 1 else energy >> 1
    if diff == "hard":
        return energy if cls in (2, 3) else (energy + (1 if energy == 1 else energy >> 1)) & 0xFF
    if diff == "hardest":
        return (energy + (energy >> 1)) & 0xFF if cls == 2 else (energy << 1) & 0xFF
    return energy


def proj_speed(speed: int, diff: str, ptype: int = 1) -> int:
    """proj_speed_by_dip ($768A, REA), in proj_spawn: no change for type 7 nor with the DIP's bit 3 set
    (Easy, Normal); else the speed plus its half (Hardest) or its quarter (Hard), asr.b each."""
    if ptype == 7 or diff in ("easy", "normal"):
        return speed
    return speed + ((speed >> 1) >> 1 if diff == "hard" else speed >> 1)


def difficulty(prog: bytes, diff: str) -> dict:
    """The equates a list's .inc carries for the setting (the module's docstring): DIFF, ED_HP, EB_SPD."""
    if prog[ED209_D2:ED209_D2 + 2] != b"\x34\x3c":
        raise ValueError(f"no move.w #imm,D2 at ${ED209_D2:X}: not the program ed209_spawn was read in")
    ed = prog[ED209_D2 + 3]
    return {"DIFF": DIFFS.index(diff), "ED_HP": energy_by_difficulty(prog[CLASS_AT + 0x2C], ed, diff),
            "EB_SPD": proj_speed(PROJ_SPEED, diff)}


def with_difficulty(recs: list[dict], prog: bytes, diff: str) -> list[dict]:
    """The records with their energy (+$17) as obj_spawn leaves it on that setting."""
    out = []
    for r in recs:
        rest = bytearray(r["rest"])
        if r["type"] <= 0x2D:
            rest[3] = energy_by_difficulty(prog[CLASS_AT + r["type"]], rest[3], diff)
        out.append(dict(r, rest=bytes(rest)))
    return out


def records(prog: bytes, at: int) -> list[dict]:
    out = []
    while at + 24 <= len(prog):
        r = prog[at:at + 24]
        t, v = r[0], r[1]
        tx, ty, dx, dy = struct.unpack_from(">hhhh", r, 2)
        if t == 0 and v == 0 and (tx == -1 or (tx == 0 and ty == 0)):
            break
        out.append({"at": at, "type": t, "variant": v, "trigger": (tx, ty), "spawn": (tx + dx, ty + dy),
                    "rest": r[10:]})
        at += 24
    return out


VAN_CHILDREN = (    # van_spawn $9FDA (its two riders, list 3) and van_unload_one's table $9F5A (its eight passengers,
    # list 2; MAP2_TRUTH.md 7.1, 7.7): type, variant, x, y from the van's, +$13, +$17 (Normal), +$1E, +$28
    (0x01, 5, -40, -80, 10, 1, 2, 3), (0x01, 5, -16, -80, 10, 1, 1, 3),
    (0x01, 1, 40, -24, 10, 1, 2, 2), (0x01, 2, 40, -24, 8, 1, 2, 2), (0x09, 1, 40, -24, 10, 8, 0, 2),
    (0x01, 4, 40, -24, 12, 1, 2, 2), (0x09, 1, 40, -24, 10, 8, 0, 2), (0x1D, 1, 40, -24, 10, 2, 0, 2),
    (0x01, 4, 40, -24, 12, 1, 2, 2), (0x01, 2, 40, -24, 8, 1, 2, 2))


CRANE_CHILDREN = (  # (F8c) boss3_spawn $A518's operator, $01 v5 at the cab's (x - 8, y - 24), +$13 10 (D2 $0A01), a
    # submachine gun (+$1E 2: longboss's bursts), list 3 as the van's riders; msx/crane.asm places it (record 117)
    (0x01, 5, -8, -24, 10, 1, 2, 3),)


def children(table=VAN_CHILDREN) -> list[dict]:
    """Map 2's van's children as records after the list's own (the walk never takes them: trigger x FFFFh;
    msx/van.asm queues them by index, 68 on, and the fixed code's vb_spawn places them from the van)."""
    out = []
    for t, v, dx, dy, pal, hp, gun, lst in table:
        rest = bytes((gun, 0, pal, hp, 0, 0, 0, lst)) + bytes(6)
        out.append({"at": 0, "type": t, "variant": v, "trigger": (-1, 0), "spawn": (dx, dy), "rest": rest})
    return out


def pack(r: dict) -> bytes:
    """A record as the engine reads it (SPAWN_LEN bytes: the module's docstring has the layout)."""
    rest = r["rest"]
    if rest[4]:
        raise ValueError(f"the record at ${r['at']:X}: +$1A's high byte is {rest[4]:#04x}, the engine keeps its low byte only")
    return (bytes((r["type"], r["variant"]))
            + struct.pack("<hhhh", r["trigger"][0], r["trigger"][1], r["spawn"][0], r["spawn"][1])
            + bytes((rest[2], rest[3], rest[0], rest[6], rest[5], rest[7], rest[1])))


def write_inc(recs: list[dict], path: Path, at: int, diff: dict | None = None) -> None:
    """The engine's data (msx/enemies.asm's spawner): <path>.bin, the records, SPAWN_LEN bytes each, a
    ROM blob (SPN, or S<n> for map n: mapped at 8000h by sp_rec); <path> the equates (with diff, the
    setting's: difficulty())."""
    if len(recs) > 255:
        raise ValueError(f"{len(recs)} records: the spawner counts them in a byte (st_sn, sp_idx)")
    data = b"".join(pack(r) for r in recs)
    assert len(data) == SPAWN_LEN * len(recs)
    path.with_suffix(".bin").write_bytes(data)
    text = (f"; generated by tools/spawnlist.py from the list at ${at:X} (task_07's records, in trigger order;\n"
            f"; the records in {path.with_suffix('.bin').name}, the ROM blob SPN or S<n>)\n"
            f"SPAWN_N:   equ {len(recs)}\n"
            f"SPAWN_LEN: equ {SPAWN_LEN}\n")
    if diff is not None:
        text += (f"; the Difficulty, {DIFFS[diff['DIFF']]}: the records' energies (energy_by_difficulty $5E18), ED-209's\n"
                 f"; (ed209_spawn $B99A through it) and the enemies' projectiles' speed ($768A)\n"
                 f"DIFF:      equ {diff['DIFF']}\n"
                 f"ED_HP:     equ {diff['ED_HP']}\n"
                 f"EB_SPD:    equ {diff['EB_SPD']}\n")
    path.write_text(text)


def main(argv: list[str]) -> int:
    inc = None
    if "--inc" in argv:
        i = argv.index("--inc")
        inc = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    diff = "normal"
    if "--diff" in argv:
        i = argv.index("--diff")
        diff = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        if diff not in DIFFS:
            print(f"--diff: one of {', '.join(DIFFS)}", file=sys.stderr)
            return 2
    stage = None
    if "--stage" in argv:
        i = argv.index("--stage")
        stage = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if len(argv) not in (2, 3) or (stage and len(argv) == 3):
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    prog = Path(argv[1]).read_bytes()
    if stage:
        at = struct.unpack_from(">I", prog, SPAWN_TABLE + 4 * (stage - 1))[0]
    else:
        at = int(argv[2], 16) if len(argv) == 3 else 0xDB28
    recs = records(prog, at)
    if stage == 2:                              # (F5's b6) the van's children (docs/F5_DESIGN.md 5.4): trigger x
        recs += children()                      # FFFFh, their x, y offsets from the van's
    if stage == 3:                              # (F8c) the crane's operator, record 117
        assert len(recs) == 117, "msx/crane.asm CR_REC"
        recs += children(CRANE_CHILDREN)
    recs = with_difficulty(recs, prog, diff)
    if inc:
        eq = difficulty(prog, diff)
        write_inc(recs, inc, at, eq)
        print(f"{len(recs)} records -> {inc} ({diff}: ED-209 {eq['ED_HP']}, projectiles {eq['EB_SPD']})")
        return 0
    for r in recs:
        print(f"{r['at']:#07x} type {r['type']:02x} ({NAMES.get(r['type'], '?')}) variant {r['variant']} "
              f"trigger {r['trigger'][0]},{r['trigger'][1]} spawn {r['spawn'][0]},{r['spawn'][1]} "
              f"action {r['rest'][6]} +$1E {r['rest'][0]:02x} +$20 {r['rest'][1]:02x} +$13 {r['rest'][2]:02x} "
              f"+$17 {r['rest'][3]:02x} +$1A {r['rest'][4]:02x}{r['rest'][5]:02x} +$28 {r['rest'][7]:02x}")
    types = {}
    for r in recs:
        types[r["type"]] = types.get(r["type"], 0) + 1
    print(f"{len(recs)} records from ${at:X} to ${at + 24 * len(recs):X} (the end mark); by type: "
          + ", ".join(f"{t:02x} x{n}" for t, n in sorted(types.items())))
    ported = sum(n for t, n in types.items() if t in PORTED)
    print(f"types the port has ({' '.join(f'{t:02x}' for t in PORTED)}): {ported} records; the others: "
          f"{len(recs) - ported} records of types " + " ".join(f"{t:02x}" for t in sorted(types) if t not in PORTED))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
