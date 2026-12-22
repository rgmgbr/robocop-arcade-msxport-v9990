#!/usr/bin/env python3
"""Round 4 (the junk yard) of a build against the record of test ROM 56, the one the user closed (nf2, 2026-12-19), made anew by step fx58
with the two mends the user asked for (the police car's light, the thrown men's colours: no tick differs): the runs of tools/v9k/nf2/r4run.tcl.

    r4same.py --put FOLDER      FOLDER's runs (clear, quiet) become the record: tests/data/nf2_r4.json
    r4same.py --get FOLDER      FOLDER's runs against the record; exit 1 at any difference
    r4same.py A B               two folders of runs, with the first lines and pictures that differ

What must be equal, tick by tick: the keys, RoboCop (place, state, aim, energy, weapon, shots), the camera, every object's lines
(enemies, the lift, the presses, the magnets, the vehicles, the solids, the bullets, the explosions, the queues), the score, the sounds.
At each recorded moment: the V9990's registers (R#0-R#28), both name tables, the sprite table, the palette with the bands' changes, the
cells behind the table's entries, and the 212 x 256 pixels as shown. Told besides, not asked: the machine's time, and the two frames
of the closing window (its lines are palette writes under the beam: two runs of one ROM, some microseconds apart, show them a line apart).
A picture is the first one shown after its tick's start: where the tick starts some ms before a blank in one run and after it in the other
(OUT/r4_pic.txt's count is one off), the two are neighbours, not the same moment. That is told, not asked, for two pictures of a run at most
(fx58: p1842 of "quiet", 4.7 ms apart; the same tick's pictures in frames in a row were equal).
The record is step hw59's since 2026-12-21: no tick differs from fx58's. One test and two jumps more a VI and a way into the round a frame shorter
move the ticks against the blanks: from tick 2082 ("clear") and 2042 ("quiet") on up to 3 pictures more or fewer are shown before the same tick, so the
other of the two buffers holds them (R#18, the tables). Their dots are fx58's, but for the closing window's frame and four pictures seen at another moment: the closing text's cursor
is lit at e02.0 and e03.0 ("clear"), and p1942 and p2242 ("quiet") are the pictures beside the old ones (both builds' pictures at the nine ticks
around each were compared: the same characters, the thrown grenades a step on, his green flash on the other picture).
Step EQ1's record since the same night: no tick differs from hw59's. The sprite table's part (PARTS "table") holds the test number's cells, so every picture's
differs with the number; in dots, p1922 ("clear"), p1942, p2242 and p2442 ("quiet") and the closing text's e02.0 and e03.0 are the moments beside the old ones,
looked at side by side: the same scene, the thrown things and the men's arms a step on.
Left out: the test ROM's own number at the top left (lines 0-7, x 8-23), in the pixels and in its cell.
"""
import json
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(HERE / "tools" / "v9k" / "bn2"))
DATA = HERE / "tests" / "data" / "nf2_r4.json"
RUNS = ("clear", "quiet")
BLOCK = 50
PARTS = ("regs", "names", "table", "cells", "palette", "pixels")
MOVING = ("e00.4", "e01.0")         # the closing window
NUM = (8, 8, 24)                    # the test ROM's number: lines below 8, x 8 to 23


def ticks(d):
    """{tick: its lines without the machine's time and its VBL count}, the times, the last line that says how it ended."""
    out, when, end = {}, {}, "not ended"
    for ln in (Path(d) / "r4_log.txt").read_text().splitlines():
        p = ln.split()
        if p[0] in ("B", "Q"):
            if p[0] == "Q" and ("end" in p or "ends" in p or "flow" in p):
                p = p[:p.index("t")] if "t" in p else p
                end = " ".join(p)
            continue
        if p[0] == "ERR":
            raise SystemExit(f"{d}: the pilot failed: {ln}")
        n = int(p[1])
        if p[0] == "T":
            when[n] = float(p[2])
            p = p[:2] + p[4:]
        out.setdefault(n, []).append(" ".join(p))
    return out, when, end


def crc(b):
    return f"{zlib.crc32(b) & 0xFFFFFFFF:08x}"


def picture(prefix):
    import numpy as np
    import shot
    vram = Path(f"{prefix}.v9vram").read_bytes()
    regs = [int(x) for x in Path(f"{prefix}.v9regs").read_text().split()]
    table = vram[0x3FE00:0x3FE00 + 500]
    cells = b""
    for k in range(0, 500, 4):
        y, n, x, at = table[k:k + 4]
        y, x = (y + 1) & 0xFF, x + 256 * (at & 3)
        if y < 212 and not at & 0x10:
            base = ((regs[25] & 0x0E) << 14) + 128 * (n & 0xF0) + 8 * (n & 0x0F)
            cell = bytearray(b"".join(vram[base + 128 * r:base + 128 * r + 8] for r in range(16)))
            for r in range(max(0, NUM[0] - y)):
                for i in range(16):
                    if NUM[1] <= x + i < NUM[2]:
                        cell[8 * r + i // 2] &= 0xF0 if i & 1 else 0x0F
            cells += cell
    pal = Path(f"{prefix}.v9pal").read_bytes() + Path(f"{prefix}.v9bands").read_bytes()
    r13 = "\n".join(x for x in Path(f"{prefix}.v9r13").read_text().splitlines() if not x.startswith(("vram", "lines")))
    pic = np.array(shot.frame(prefix)[0], np.uint8)
    pic[:NUM[0], NUM[1]:NUM[2]] = 0
    return {"regs": crc(bytes(regs[:29])), "names": crc(vram[0x7C000:0x80000]), "table": crc(table), "cells": crc(cells),
            "palette": crc(pal + r13.encode()), "pixels": crc(pic.tobytes())}


def digest(d):
    t, when, end = ticks(d)
    blocks, c = [], 0
    last = max(t) if t else 0
    for n in range(1, last + 1):
        c = zlib.crc32("\n".join(t.get(n, [])).encode(), c)
        if n % BLOCK == 0 or n == last:
            blocks.append(f"{c & 0xFFFFFFFF:08x}")
    pics = {p.stem: picture(p.with_suffix("")) for p in sorted(Path(d).glob("[pe]*.v9r13"))}
    c = Path(d) / "r4_pic.txt"
    n = dict(map(int, ln.split()) for ln in c.read_text().splitlines() if len(ln.split()) == 2) if c.exists() else {}
    return {"ticks": last, "end": end, "blocks": blocks, "pictures": pics, "shown": {k: n.get(int(k[1:]), 0) for k in pics if k[0] == "p"}}


def judge(name, want, got):
    """The differences of one run, as lines."""
    out = []
    if want["blocks"] != got["blocks"] or want["ticks"] != got["ticks"]:
        bad = [i for i, (x, y) in enumerate(zip(want["blocks"], got["blocks"])) if x != y]
        out.append(f"{name}: the play differs, first " + (f"within ticks {bad[0] * BLOCK + 1}-{(bad[0] + 1) * BLOCK}" if bad else "in its length")
                   + f" ({got['ticks']} ticks; the record's {want['ticks']})")
    if want["end"] != got["end"]:
        out.append(f"{name}: it ends with '{got['end']}', the record with '{want['end']}'")
    if sorted(want["pictures"]) != sorted(got["pictures"]):
        out.append(f"{name}: {len(got['pictures'])} pictures, the record's {len(want['pictures'])}")
    other = [k for k, n in want.get("shown", {}).items() if got["shown"].get(k, n) != n]
    for k in sorted(set(want["pictures"]) & set(got["pictures"])):
        d = [p for p in PARTS if want["pictures"][k][p] != got["pictures"][k][p]]
        if d and k in MOVING:
            print(f"(told, not asked) {name}: the closing window's frame {k} differs in its {', '.join(d)}")
        elif d and k in other and len(other) <= 2:
            print(f"(told, not asked) {name}: {k} is the picture {want['shown'][k]} of one run, {got['shown'][k]} of the other: its neighbour")
        elif d:
            out.append(f"{name}: picture {k} differs in its {', '.join(d)}")
    return out


def compare(a, b):
    bad = 0
    for r in RUNS:
        if not (Path(a) / r / "r4_log.txt").exists() or not (Path(b) / r / "r4_log.txt").exists():
            continue
        (ta, wa, _), (tb, wb, _) = ticks(Path(a) / r), ticks(Path(b) / r)
        d = [n for n in sorted(set(ta) | set(tb)) if ta.get(n) != tb.get(n)]
        far = max((abs(wa[n] - wa[1] - wb[n] + wb[1]) for n in set(wa) & set(wb)), default=0)
        print(f"{r}: {len(ta)} and {len(tb)} ticks, {len(d)} differ; the times {far * 1e3:.3f} ms apart at most")
        if d:
            x, y = ta.get(d[0], []), tb.get(d[0], [])
            for ln in [f"  < {v}" for v in x if v not in y][:6] + [f"  > {v}" for v in y if v not in x][:6]:
                print(ln)
        out = judge(r, digest(Path(a) / r), digest(Path(b) / r))
        print("\n".join(out) or f"{r}: equal")
        bad += len(out)
    return 1 if bad else 0


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    if argv[1] not in ("--put", "--get"):
        return compare(argv[1], argv[2])
    got = {r: digest(Path(argv[2]) / r) for r in RUNS}
    if argv[1] == "--put":
        DATA.write_text(json.dumps(got, indent=0, sort_keys=True) + "\n")
        for r in RUNS:
            print(f"{r}: {got[r]['ticks']} ticks, '{got[r]['end']}', {len(got[r]['pictures'])} pictures")
        return 0
    want = json.loads(DATA.read_text())
    out = [ln for r in RUNS for ln in judge(r, want[r], got[r])]
    n = sum(len(got[r]["pictures"]) for r in RUNS)
    print("\n".join(out) or f"round 4 as the record has it (test ROM 56 and fx58's two mends): {' + '.join(str(got[r]['ticks']) for r in RUNS)} ticks, {n} pictures")
    return 1 if out else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
