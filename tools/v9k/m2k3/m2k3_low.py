#!/usr/bin/env python3
"""Step m2k3 (2026-12-13): the bottom HUD group's colours on map 2, by stretch (A-F), from m2f's lists
(build/v9k/map2_m2f/hud_swaps.json, the bottom group). Imported by tools/v9k/m2d/mkv9map2.py, which writes:

- build/v9k/game2/m2k3.inc: FAR33's data (msx/v9k/v9draw.asm m2k3's part): per stretch LOW's run (the swap format:
  the run count, then each R#14, 3n and the bytes), the bottom group's two cell banks (part 0, part 1: the MT's HUDPB
  2 and 3) and four 16-byte nibble tables (part 0 high, part 0 low, part 1 high, part 1 low: map 1's glyph pen p ->
  the stretch's entry when its bank is the part's, else 0), 64-aligned (m2k4; 256 before);
- build/v9k/game2/m2k3_low.json: the same for the checks (tools/v9k/m2k/m2k_caps.py --low).

The rules:
- map 1's bottom glyphs draw with bank 1's pens 3-15 (all in their bank-1 part); map 1's LOW writes their colours.
  Here each pen p goes to m2f's (bank, entry) for its colour in the stretch; a block's two cells take the stretch's
  two banks (part 0: the text's bank, the bank of pen 3; part 1: the other), each pixel into the cell of its bank;
- the writes go out one entry a line from line 183 (msx/v9k/v9r.asm bandw: entry k in force from line 184 + k), in
  m2f's order (by the line each entry is last shown on, m2f's release = swap line - slack), the latest last on 195;
  (m2k5) but the last write is never one of the pens the group shows on its first line, 196 (FIRST_ROW);
  (EQ1) and each is in force at least LATE = 3 lines before the first line that the group shows it on, as every entry of
  round 1's bands (tools/v9k/mkv9game.py, TM2E): the two video chips' clocks drift, so on a real machine the line
  interrupt may wait behind the sound's, and the band starts a line or two late;
- stretch E leaves out pen 12 (ENEMY's text, (28,2,7)): ENEMY shows only from the van's boss point T, camera x 1280,
  which is stretch F (msx/van.asm sets b_on). Its 12 writes come after one write of bank 1's entry 1 with its own play
  colour (no change on the screen), so that each keeps m2f's line;
- every entry LOW writes is put back in the blank (mkv9map2.py's BLANK runs: bank 0 and bank 1 as before, bank 2's
  entry 1, bank 3's 1-15).
"""
import json
from pathlib import Path

STRETCHES = "ABCDEF"
# the course s = camxw + camyw - 548 where each stretch begins (msx/v9k/v9ovf.asm scn_chk2: B from 192, then s / 256)
S_FROM = {"A": 0, "B": 192, "C": 512, "D": 768, "E": 1024, "F": 1280}
LOW_LINE = 183                      # V9_BL_LOW: entry k in force from LOW_LINE + 1 + k
TEXT_PEN = 3                        # black: POWER's and ENEMY's letters (map 1's glyphs 63-66, 76-79)
ENEMY_PEN = 12                      # (28,2,7): ENEMY's letters only (glyphs 76-79)
LATE = 3                            # (EQ1) the lines every entry has to spare when the band starts late
FIRST = {3: 196, 4: 196, 10: 196, 15: 196, 5: 197, 7: 197, 8: 197, 11: 197, 6: 198, 13: 198, 9: 199, 14: 199, 12: 205}
                                    # the first line the group shows each of map 1's pens on, its bars counted (tools/v9k/v9win.py BARS)
FIRST_ROW = (3, 4, 15)              # (m2k5) the map 1 pens the group shows on its first line, 196, in every stretch
                                    # (tools/v9k/m2k5/m2k5_low.py on the courses' dumps; 197 on: 5, 6, 9, 8, 10-14, 7)


def pens_of_low(low1):
    """{map 1's pen: (r, g, b)} from map 1's LOW runs [(bank 1, first entry, [rgb...])]."""
    out = {}
    for b, e0, cols in low1:
        assert b == 1
        for i, c in enumerate(cols):
            out[e0 + i] = tuple(int(v) for v in c)
    assert sorted(out) == list(range(3, 16)), sorted(out)
    return out


def plan(hud_swaps, low1, fb1_1):
    """Per stretch: writes [(bank, entry, rgb)] in order, ent {pen: (bank, entry)}, banks (part 0, part 1), runs."""
    d = json.loads(Path(hud_swaps).read_text())
    pen_col = pens_of_low(low1)
    col_pen = {c: p for p, c in pen_col.items()}
    res = {}
    for s in STRETCHES:
        bot = d["stretches"][s]["bot"]
        ent = {col_pen[tuple(x["colour5"])]: (int(x["bank"]), int(x["entry"])) for x in bot["entries"]}
        assert sorted(ent) == list(range(3, 16)), (s, sorted(ent))
        rel = {}
        for key, line, slack in bot["swap_lines"]:
            b, e = (int(v) for v in key.split(":"))
            rel[(b, e)] = int(line) - int(slack)
        if s == "E":
            del ent[ENEMY_PEN]
        assert len(set(ent.values())) == len(ent) and all(e >= 1 for _, e in ent.values()), s
        order = sorted(ent.items(), key=lambda kv: (rel[kv[1]], kv[1]))
        # (m2k5) LOW's 13th write is in force from line 196, the group's first, only when all its bytes go out in line
        # 195's blank: its blue byte fell past it in some frames on both machines (m2k5's true raster: 14 px of white
        # at (28,28,0) on line 196 in D and E). So the last write is never a pen of FIRST_ROW: swapped with the latest
        # one before it that is not (its slack for the characters grows; the swapped pen's stays >= 2, asserted below)
        if order[-1][0] in FIRST_ROW:
            k = max(i for i, (p, _) in enumerate(order) if p not in FIRST_ROW)
            order[k], order[-1] = order[-1], order[k]
        # (EQ1) D's and E's white (pen 15) was the 12th write, in force from line 195 for line 196: a band two lines late
        # showed the top row of POWER's letters in a colour of the play. A pen with fewer than LATE lines to spare goes
        # back to the last place that leaves it LATE, and the ones between go a line later
        pad = 13 - len(order)
        for _ in order:
            late, i = min((FIRST[p] - (LOW_LINE + 1 + pad + i), i) for i, (p, _) in enumerate(order))
            if late >= LATE:
                break
            order.insert(i - (LATE - late), order.pop(i))
        spare = min(FIRST[p] - (LOW_LINE + 1 + pad + i) for i, (p, _) in enumerate(order))
        assert spare >= LATE and order[-1][0] not in FIRST_ROW, (s, spare, order)
        writes = [(b, e, pen_col[p]) for p, (b, e) in order]
        writes = [(1, 1, tuple(int(v) for v in fb1_1))] * pad + writes
        lines = {f"{b}:{e}": LOW_LINE + k for k, (b, e, _) in enumerate(writes) if k >= pad}
        slack = {k: lines[k] - rel[tuple(int(v) for v in k.split(":"))] for k in lines}
        assert min(slack.values()) >= 2, (s, slack)
        banks = sorted({b for b, _ in ent.values()})
        assert len(banks) == 2, (s, banks)
        p0 = ent[TEXT_PEN][0]
        p1 = [b for b in banks if b != p0][0]
        runs = []
        for b, e, c in writes:
            if runs and runs[-1][0] == b and runs[-1][1] + len(runs[-1][2]) == e:
                runs[-1][2].append(c)
            else:
                runs.append([b, e, [c]])
        nib = []
        for part_bank in (p0, p1):
            lo = [0] * 16
            for p, (b, e) in ent.items():
                if b == part_bank:
                    lo[p] = e
            nib += [[v << 4 for v in lo], lo]
        res[s] = {"from_s": S_FROM[s], "writes": [[b, e, list(c)] for b, e, c in writes], "pad": pad,
                  "ent": {str(p): list(be) for p, be in sorted(ent.items())}, "banks": [p0, p1],
                  "runs": [[b, e, [list(c) for c in cs]] for b, e, cs in runs], "nib": nib,
                  "lines": lines, "slack": slack, "spare": spare}
    return res


def run_bytes(runs):
    out = bytearray([len(runs)])
    for b, e, cs in runs:
        out += bytes([((b * 16 + e) * 4) & 0xFF, 3 * len(cs)]) + bytes(int(v) for c in cs for v in c)
    return bytes(out)


LOW_MAX = 66                        # 13 runs of one entry: each slot's room (msx/v9k/v9ram.inc M2_LOW0, M2_LOW1)


def write(res, g2):
    """build/v9k/game2/m2k3.inc and m2k3_low.json."""
    inc = ["; build/v9k/game2/m2k3.inc: generated by tools/v9k/m2k3/m2k3_low.py (via tools/v9k/m2d/mkv9map2.py): map 2's",
           "; bottom HUD group by stretch A-F (FAR33, msx/v9k/v9draw.asm: m2k3's part)"]
    inc.append("m2k3_low:                       ; each stretch's LOW run (its address)")
    inc.append("        dw " + ",".join(f"m2k3_l{s}" for s in STRETCHES))
    inc.append("m2k3_pb:                        ; each stretch's cell banks: part 0, part 1 (the MT's HUDPB 2, 3)")
    inc.append("        db " + ",".join(f"{res[s]['banks'][0]},{res[s]['banks'][1]}" for s in STRETCHES))
    inc.append("m2k3_from:                      ; (m2k4) each stretch's first course s (msx/v9k/v9ovf.asm scn_chk2's)")
    inc.append("        dw " + ",".join(str(S_FROM[s]) for s in STRETCHES))
    for s in STRETCHES:
        rb = run_bytes(res[s]["runs"])
        assert len(rb) <= LOW_MAX, (s, len(rb))
        res[s]["low_len"] = len(rb)
        inc.append(f"m2k3_l{s}:                       ; {s}: {len(rb)} B, " +
                   " ".join(f"{b}:{e}" for b, e, _ in res[s]["writes"]))
        inc.append("        db " + ",".join(str(v) for v in rb))
    inc.append("        ds (64 - ($ & 63)) & 63, 0          ; (m2k4) each stretch's 64 B in one page (its tables 16-aligned)")
    inc.append("m2k3_nib:                       ; per stretch 64 B: part 0 high, low, part 1 high, low (pen -> entry)")
    for s in STRETCHES:
        for t in res[s]["nib"]:
            inc.append("        db " + ",".join(str(v) for v in t))
    (Path(g2) / "m2k3.inc").write_text("\n".join(inc) + "\n")
    (Path(g2) / "m2k3_low.json").write_text(json.dumps(res, indent=1) + "\n")
    return res
