#!/usr/bin/env python3
"""Rounds 1 and 2 of two builds, tick by tick (jy5, 2026-12-18): the logs of tools/v9k/jy5/r12same.tcl.

    r12same.py A B            two runs (folders with rs_log.txt); exit 1 if any tick's state differs
    r12same.py --put NAME A   A's digest into tests/data/jy5_r12.json (a build whose rounds 1 and 2 are right: test ROM 54's at first;
                              test ROM 56's since step jytime, whose runs are test ROM 55's, tick for tick, to both rounds' clears;
                              r2 and r2quiet step fx58's: a sampled sound's start on the OPL4 takes some 17 us more, and from tick 444
                              (1,058) on round 2 takes another course, as it does at another moment of START;
                              r2 and r2quiet step hw59's, from tick 394 (338) on, by the same rule: the arena's copies through layer A's own
                              mask, and one test and two jumps more a VI; r1's 6,426 ticks stayed the record's;
                              all three step EQ1's: a set-up some microseconds longer. r1 (6,426 ticks still) parts at tick 1,063: one thug
                              joins the street's queue there, five ticks before test ROM 59's: the gate that asks whether the screen's lines
                              have room looks once a picture. r2 (4,217) from tick 201 on, where the van's fade waits for the street too;
                              all three step HW61's: the sound's line interrupts are shorter, the two frames' blanks longer (the effects'
                              ring by the turbo R's timer, C6 of docs/HW_OPL4.md), so that the same gate looks some microseconds elsewhere.
                              r1 parts at tick 1,041, by the street's queue alone; TIME's end is at tick 5,202 as before, and the pilot's
                              second fight with ED-209 is shorter (5,625). r2 (4,355) from tick 111 on, r2quiet from tick 304 on)
    r12same.py --get NAME B   B against that digest; exit 1 if a block of 50 ticks differs

What must be equal: the keys, RoboCop's place and state, his energy, the lives, the camera, the score, every enemy slot's bytes,
his shots' and the spawner's queues'. Told besides, not asked: the machine's time at each tick and the rest of the RAM.
"""
import json
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[3]
DATA = HERE / "tests" / "data" / "jy5_r12.json"
NAMES = "n time keys x y state aim energy lives camx camy score slots shots queues ram_C ram_D ram_E ram_F2".split()
MUST = [0, *range(2, 15)]
TOLD = [1, 15, 16, 17, 18]
BLOCK = 50


def load(d):
    ls = [ln.split() for ln in (Path(d) / "rs_log.txt").read_text().splitlines()]
    end = [ln for ln in ls if ln[0] == "END"]
    return [ln for ln in ls if len(ln) == len(NAMES)], " ".join(end[0][1:]) if end else "not ended"


def key(ln):
    return " ".join(ln[i] for i in MUST)


def digest(rows, end):
    out, c = [], 0
    for i, ln in enumerate(rows, 1):
        c = zlib.crc32(key(ln).encode(), c)
        if i % BLOCK == 0 or i == len(rows):
            out.append(f"{c:08x}")
    return {"ticks": len(rows), "end": end, "blocks": out}


def compare(a, b):
    (ra, ea), (rb, eb) = load(a), load(b)
    d = [i for i, (x, y) in enumerate(zip(ra, rb)) if key(x) != key(y)]
    print(f"{len(ra)} ticks ({ea}) and {len(rb)} ({eb}): {len(d)} differ")
    if d:
        x, y = ra[d[0]], rb[d[0]]
        print(f"  the first, tick {x[0]}: " + ", ".join(f"{NAMES[i]} {x[i]} / {y[i]}" for i in MUST if x[i] != y[i]))
    for i in TOLD:
        e = [k for k, (x, y) in enumerate(zip(ra, rb)) if x[i] != y[i]]
        more = ""
        if i == 1 and e:
            g = [abs(float(x[1]) - float(y[1])) for x, y in zip(ra, rb)]
            more = f", {max(g) * 1e6:.1f} us at most"
        print(f"  {NAMES[i]}: {len(e)} differ" + (f", the first at tick {ra[e[0]][0]}" if e else "") + more)
    return 1 if d or len(ra) != len(rb) or ea != eb or not ra else 0


def main(argv):
    if len(argv) == 3:
        return compare(argv[1], argv[2])
    if len(argv) != 4 or argv[1] not in ("--put", "--get"):
        print(__doc__, file=sys.stderr)
        return 2
    data = json.loads(DATA.read_text()) if DATA.exists() else {}
    got = digest(*load(argv[3]))
    if argv[1] == "--put":
        data[argv[2]] = got
        DATA.write_text(json.dumps(data, indent=0, sort_keys=True) + "\n")
        print(f"{argv[2]}: {got['ticks']} ticks, {got['end']}")
        return 0
    want = data[argv[2]]
    if want == got:
        print(f"{argv[2]}: the record's {want['ticks']} ticks, to the {want['end']}")
        return 0
    bad = [i for i, (x, y) in enumerate(zip(want["blocks"], got["blocks"])) if x != y]
    at = f"first within ticks {bad[0] * BLOCK + 1}-{bad[0] * BLOCK + BLOCK}" if bad else "only in its end"
    print(f"{argv[2]}: NOT the record's, {at} ({got['ticks']} ticks, {got['end']}; its {want['ticks']}, {want['end']})")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
