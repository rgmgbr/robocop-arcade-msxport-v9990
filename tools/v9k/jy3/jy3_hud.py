#!/usr/bin/env python3
"""jy3_hud.py: the HUD's colours on map 4: which palette entries the play leaves free on the HUD's bands, by stretch, and the
bottom group's LOW runs in map 2's form (tools/v9k/m2k3/m2k3_low.py).

    usage(fit, book) -> {stretch: use (212 lines x 64 entries)}: the pixels x ticks of the play that show the entry on the line
    (what another sprite hides counts too: the safe side; a layer's 1000 a camera)
    low(use, out) -> writes jy3low.inc and jy3low.json: the LOW run, the cell banks and the nibble tables of each stretch

    top_counts(...) -> pixels x ticks of the play by line (0-63) and entry: the order of MID's writes goes by it
    mid_runs(counts, bank 2's colours, bank 0's two) -> MID's runs: bank 0's 14 and 15 first, then bank 2's entries as the play needs them
    icon(pal8) -> weapon 3's HUD icon: two cells in part 0's pens

The stretches go by the camera's x alone (S_FROM), so that one number tells the scene and the stretch: H and its lift are in E's
(camera x 1280-1399, the only place where the camera's y moves)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

import jy3_sprites as S  # noqa: E402

J, V = C.J, C.V
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2k3"))
STRETCHES = "ABCDEFG"
CAR_PAL, CAR_LINES = 5, (120, 187)                         # where the car's entries are the car's (jy3_car.py)
S_FROM = {"A": 256, "B": 608, "C": 904, "D": 1152, "E": 1280, "F": 1400, "G": 1792}
# (jy8) C from 904, not 864: RoboCop stands lower than the street in the presses' pit (y 752, x 736-991) and, knocked back as he jumps
# out of it, 10 lines inside its edge (x up to 1023): his feet are on the band's lines, and the camera is 120 px behind him at least. B's
# entries are of banks 0 and 1; C's are his own greys. No run of the arcade's has him there, so the usage does not tell.
PIT_SLAB = [18, 20, 23, 28, 29]                            # (jy8) nor the falling slabs' browns (bank 1: M4_SLAB) on the band's lines in B:
#                                                            they roll off the street's edge through the pit's floor, out of the map
SLAB_DOT = 26                                              # their sixth entry is one white pixel: free, but the last written of all
PORT_B = {3: 188, 8: 187, 10: 188, 14: 187, 19: 187, 22: 186}                    # (jy8) the last line each shows on in B in the port's own
#                                                            runs, where the arcade's do not (men's soles: the crowd stands elsewhere)
MID_LINE = 32                                              # MID's interrupt on maps 2 and on: entry k in force from line 33 + k
ICON = ((0x2076, 0x2074, 0x2077, 0x2075), (0x207A, 0x2078, 0x207B, 0x2079))      # weapon 3's icon: columns 26-27, 24-25 (TL, TR, BL, BR)
ICON_PEN, ICON_ENT = 8, (2, 2)                             # the part-0 pen (and its bank, entry) that only the other weapons' icons use:
ICON_BLK, ICON_X, ICON_Y = 9, 192, 16                      # with weapon 3 it holds the rifle's lilac; the HUD block; the extra one's place
ENEMY_PEN = 12                                             # (28,2,7): ENEMY's letters alone
LETTERS, BLUE, RED = [3, 15], [4, 5, 6, 8, 9], [7, 10, 11, 13, 14]     # the bottom group's pens by what shows them: POWER's letters, its
#                                                            bar, its bar under 8 points and ENEMY's bar
# (jy8) the group's pens by the first line that shows them, in any of its characters (row 29's from line 196, ENEMY's letters from 204;
# tests/test_jy8.py reads them in the glyphs). The band's writes are in force from line 185 + k (the planner counts 184 + k, the earliest);
# an interrupt held for more than 0.28 line loses a blank, 186 + k: 5 of 47,000 frames showed the bar's first line in the play's grey
FIRST = {3: 196, 4: 196, 15: 196, 10: 196, 5: 197, 7: 197, 8: 197, 11: 197, 6: 198, 13: 198, 9: 199, 14: 199, 12: 205}
ICON_RUN = "j4s"                                           # a run that shows it (from tick 1420)


def stretch(cx):
    return [s for s in STRETCHES if cx >= S_FROM[s]][-1]


def usage(fit, penmap, bank_of, car=(), runs=C.RUNS):
    cells = J.cells()
    use = {s: np.zeros((J.WINH, 64), np.int64) for s in STRETCHES}
    rows = {}

    def cell_rows(code, pal, fy):
        k = (code, pal, fy)
        if k not in rows:
            p = cells[code % len(cells)]
            p = p[::-1] if fy else p
            e = np.where(p > 0, penmap[pal][p] + 16 * bank_of[pal], 0)
            rows[k] = np.stack([np.bincount(q, minlength=64) for q in e])
        return rows[k]
    for name in runs:
        run = J.Run(name)
        for t, (cx, cy, ent) in run.ticks.items():
            s = stretch(cx)
            for code, pal, fx, fy, x, y in V.cells_of(ent):
                r = y - J.WIN0
                if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH or pal == CAR_PAL:
                    continue
                a, b = max(0, r), min(J.WINH, r + 16)
                use[s][a:b] += cell_rows(code, S.pal_row(code, pal), fy)[a - r:b - r]
        for cx, cy, bx, by in {tuple(q) for q in np.stack([run.fx, run.fy, run.bx, run.by], 1).tolist()}:
            s = stretch(cx)
            f = fit["front"][cy + J.WIN0:cy + J.WIN0 + J.WINH, cx:cx + 256]
            b = fit["back"][by + J.WIN0:by + J.WIN0 + J.WINH, bx:bx + 256]
            q = np.where(f > 0, f, b)
            for y in range(J.WINH):
                use[s][y, np.unique(q[y])] += 1000
    use["A"][CAR_LINES[0]:CAR_LINES[1] + 1, list(car)] += 1000                       # (car: every entry 0-63 its cells show)
    use["B"][186:, PIT_SLAB] += 1000
    use["B"][186:195, SLAB_DOT] += 1000
    for e, y in PORT_B.items():
        use["B"][y, e] += 1000
    for s in use:
        use[s][:, [0, 16, 32, 48]] = 0
    return use


def top_counts(penmap, bank_of, runs=C.RUNS, lines=64):
    """Pixels x ticks of the sprites (what others hide too) by line and entry on the top of the picture."""
    cells, out, rows = J.cells(), np.zeros((lines, 64), np.int64), {}
    for name in runs:
        for t, (cx, cy, ent) in J.Run(name).ticks.items():
            for code, pal, fx, fy, x, y in V.cells_of(ent):
                r = y - J.WIN0
                if x <= -16 or x >= 256 or r <= -16 or r >= lines or pal == CAR_PAL:
                    continue
                row = S.pal_row(code, pal)
                k = (code, pal, fy)
                if k not in rows:
                    p = cells[code % len(cells)]
                    p = p[::-1] if fy else p
                    rows[k] = np.stack([np.bincount(np.where(q > 0, penmap[row][q] + 16 * bank_of[row], 0), minlength=64) for q in p])
                a, b = max(0, r), min(lines, r + 16)
                out[a:b] += rows[k][a - r:b - r]
    out[:, [0, 16, 32, 48]] = 0
    return out


def mid_runs(counts, bank2, two, room=52):
    """MID's runs in the order that leaves the fewest of the play's pixels in the HUD's colours: an entry a line from line 33."""
    import itertools
    base = [(1, 2, 3), (5, 6), (9, 10, 11), (13, 14, 15)]
    best = None
    splits = [base] + [base[:i] + [g[:k], g[k:]] + base[i + 1:] for i, g in enumerate(base) for k in range(1, len(g))]
    for gs in splits:
        if 1 + 2 * (len(gs) + 1) + 39 > room:
            continue
        for order in itertools.permutations(gs):
            k, cost = 2, 0
            for g in order:
                for e in g:
                    cost += int(counts[MID_LINE:MID_LINE + 1 + k, 32 + e].sum())
                    k += 1
            if best is None or cost < best[0]:
                best = (cost, order)
    col = lambda c: [int(v) for v in c]                                                # noqa: E731
    return [(0, 14, [col(c) for c in two])] + [(2, g[0], [col(bank2[e]) for e in g]) for g in best[1]], best[0]


def icon(tops):
    """Weapon 3's HUD icon (rows 4-5, columns 24-27, palette 2): two 16x16 cells in part 0's pens 4-15 (the glyphs' numbering, before
    M5_T0); tops: part 0's twelve colours. Its sixth colour, which the group lacks, takes pen 8's entry, free while weapon 3 is
    in his hands. Returns the cells, that colour and [(colour, pen, its colour, dE, pixels)] of the rest."""
    from v9hud import arcade_pens
    rom, pal = J.rom(), J.Run(ICON_RUN).pal
    tops = [list(map(int, c)) for c in tops]
    lt, worst = V.lab(V.shown(np.array(tops))), (-1.0, 0)
    cells, use = np.zeros((2, 16, 16), np.int64), {}
    for b, words in enumerate(ICON):
        for place, w in enumerate(words):
            p = arcade_pens(rom, w & 0xFFF)
            for pen in np.unique(p[p > 0]):
                c5 = V.to5(pal[(w >> 12) * 16 + pen].astype(np.int64))
                d = np.sqrt(((lt - V.lab(V.shown(c5[None]))[0]) ** 2).sum(-1))
                d[ICON_PEN - 4] = 1e9
                k = int(d.argmin())
                q = use.setdefault(int(pen), [[int(v) for v in c5], 4 + k, float(d[k]), 0])
                q[3] += int((p == pen).sum())
                y, x = 8 * (place >> 1), 8 * (place & 1)
                cells[b][y:y + 8, x:x + 8][p == pen] = pen                              # the arcade's pens first
                worst = max(worst, (q[2], int(pen)))
    use[worst[1]][1:3] = [ICON_PEN, 0.0]
    lut = np.zeros(16, np.uint8)
    for pen, (c, k, d, n) in use.items():
        lut[pen] = k
    return lut[cells], use[worst[1]][0], [(p, *v) for p, v in sorted(use.items())]


def write_hud(g4, tops, swp):
    """jy3hud.inc: what the HUD needs on map 4 beyond maps 1 and 2's; swp: where the blank's runs hold pen 8's entry."""
    cells, col, rep = icon(tops)
    inc = ["; build/v9k/game4/jy3hud.inc: generated by tools/v9k/jy3/jy3_hud.py: weapon 3's HUD icon on map 4 ($207A $2078 $2076 $2074 over",
           "; $207B $2079 $2077 $2075, palette 2, rows 4-5, columns 24-27), in the glyphs' part-0 pens, before M5_T0, as m2i3w.inc's m3_wpi.",
           "; Each arcade pen: its colour, the pen here, dE, pixels:"]
    inc += [f";   pen {p}: {tuple(c)} -> {k} dE {d:.1f} ({n} px)" for p, c, k, d, n in rep]
    inc += [f"M4_WPBLK:       equ {ICON_BLK}".ljust(28) + "; the HUD block of the icon's right half (as map 2's M3_WPBLK)",
            f"M4_WPX:         equ {ICON_X}".ljust(28) + "; the left half's place: no block of the HUD stands there: one sprite more",
            f"M4_WPY:         equ {ICON_Y}",
            f"M4_WPENT:       equ {ICON_ENT[0] * 16 + ICON_ENT[1]}".ljust(28) + "; (bank x 16 + entry) pen 8's entry on the top band: the other weapons' icons alone use it",
            f"M4_WPSWP:       equ {swp}".ljust(28) + "; where its R, G, B stand in the blank's runs (from V9_SW_BLANK)",
            "m4_wp3c:        db " + ",".join(map(str, col)) + "                 ; its colour while weapon 3 is in his hands",
            "m4_wp0c:        db " + ",".join(map(str, tops[ICON_PEN - 4])) + "                ; and with any other",
            "m4_wpi3:                        ; 128 B the right half (columns 26-27), 128 B the left one (24-25)"]
    data = C.pack(cells[0]) + C.pack(cells[1])
    inc += ["        db " + ",".join(str(v) for v in data[i:i + 16]) for i in range(0, 256, 16)]
    (g4 / "jy3hud.inc").write_text("\n".join(inc) + "\n")
    return rep


def low(use, g4, low1, fb, banks0):
    """The bottom group's plan: its 13 colours (12 but in the arena: ENEMY's letters show only there) in entries that the play leaves
    free from their swap's line to line 211: of one bank where one can hold them all (a block is then one sprite, not two), else the
    letters' and the blue bar's in one, the red bar's in another (a block is two only while the red bar shows beside a letter)."""
    import m2k3_low as M3
    pens = M3.pens_of_low(low1)                                # map 1's pens 3-15: the group's colours
    pad_w = (1, 1, [int(v) for v in fb[1][1]])                 # a write that changes nothing: bank 1's entry 1 with its own colour
    res = {}
    for s in STRETCHES:
        last = {}                                              # the last line of the play that shows an entry
        for e in range(64):
            y = np.nonzero(use[s][:, e])[0]
            last[e] = int(y.max()) if len(y) else -1
        # never the flash's greens, nor bank 1's 1 and 2, which the blank does not put back (map 2's SW_BLANK)
        ok = lambda b, e: not (b == 2 and e in (7, 8, 12)) and not (b == 1 and e < 3)        # noqa: E731
        best = None
        for b0 in range(4):                                    # part 0: the letters' and the blue bar's bank
            black = [e for e in range(1, 16) if b0 and (np.array(fb[b0][e]) == 0).all()][:1]     # the play's own black there serves pen 3
            g0 = [p for p in LETTERS + BLUE if p != 3 or not black] + ([ENEMY_PEN] if s == "G" else [])
            for b1 in range(4):
                free = {b: sorted((last[16 * b + e], e) for e in range(1, 16) if ok(b, e) and not (b == b0 and e in black)) for b in {b0, b1}}
                if b1 == b0:
                    if len(free[b0]) < len(g0) + len(RED):
                        continue
                    pick = [(l, b0, e) for l, e in free[b0][:len(g0) + len(RED)]]
                else:
                    if len(free[b0]) < len(g0) or len(free[b1]) < len(RED):
                        continue
                    pick = [(l, b0, e) for l, e in free[b0][:len(g0)]] + [(l, b1, e) for l, e in free[b1][:len(RED)]]
                pick.sort()
                pad = 13 - len(pick)                           # the writes end on line 195 whatever their number
                at = [M3.LOW_LINE + 1 + pad + k for k in range(len(pick))]                   # the line each is in force from
                slack = min(y - 1 - l for y, (l, b, e) in zip(at, pick))
                cost = sum(int(use[s][y:, 16 * b + e].sum()) for y, (l, b, e) in zip(at, pick))
                key = (b0 == b1 and cost < 500, -cost, min(slack, 2), b0 == b1, slack)
                if best is None or key > best[0]:
                    best = (key, pick, b0, b1, black, cost, pad, g0)
        (_, pick, b0, b1, black, cost, pad, g0) = best
        # which pen takes which entry: by the first line that shows it (FIRST), so that a band that comes a line late shows nothing
        order = sorted(FIRST, key=lambda p: (FIRST[p], p))
        ent = {3: (b0, black[0])} if black else {}
        for b, ps in ((b0, g0 + RED),) if b1 == b0 else ((b0, g0), (b1, RED)):
            for (l, b_, e), p in zip([q for q in pick if q[1] == b], sorted(ps, key=order.index)):
                ent[p] = (b, e)
        seq = sorted(((p, be) for p, be in ent.items() if not (black and p == 3)), key=lambda kv: (last[16 * kv[1][0] + kv[1][1]], kv[1]))
        late = {p: M3.LOW_LINE + 3 + pad + k for k, (p, _) in enumerate(seq)}                 # in force from there when a line late
        assert all(y <= FIRST[p] for p, y in late.items()), (s, late)
        writes = [pad_w] * pad + [(b, e, list(pens[p])) for p, (b, e) in seq]
        lines = {f"{b}:{e}": M3.LOW_LINE + 1 + k for k, (b, e, _) in enumerate(writes) if k >= pad}
        sl = {k: lines[k] - 1 - last[16 * int(k.split(":")[0]) + int(k.split(":")[1])] for k in lines}
        runs = []
        for b, e, c in writes:
            if runs and runs[-1][0] == b and runs[-1][1] + len(runs[-1][2]) == e:
                runs[-1][2].append(c)
            else:
                runs.append([b, e, [c]])
        nib = []
        for part, pb in enumerate((b0, b1)):
            lo = [0] * 16
            for p, (b, e) in ent.items():
                if b == pb and not (part and b1 == b0):
                    lo[p] = e
            nib += [[v << 4 for v in lo], lo]
        res[s] = {"from_cx": S_FROM[s], "writes": writes, "ent": {str(p): list(v) for p, v in sorted(ent.items())}, "banks": [b0, b1],
                  "runs": runs, "nib": nib, "lines": lines, "slack": sl, "least_slack": min(sl.values()), "cost": cost, "black": black}
    inc = ["; build/v9k/game4/jy3low.inc: generated by tools/v9k/jy3/jy3_hud.py: map 4's bottom HUD group by stretch, in the form of",
           "; map 2's m2k3.inc (jy3low_from holds the camera's x, camxw, where each stretch begins)", f"JY3LOW_N: equ {len(STRETCHES)}                   ; the stretches",
           "jy3low_run:                     ; each stretch's LOW run (its address)",
           "        dw " + ",".join(f"jy3low_l{s}" for s in STRETCHES), "jy3low_pb:                      ; each stretch's cell banks: part 0, part 1",
           "        db " + ",".join(f"{res[s]['banks'][0]},{res[s]['banks'][1]}" for s in STRETCHES), "jy3low_from:",
           "        dw " + ",".join(str(S_FROM[s]) for s in STRETCHES)]
    for s in STRETCHES:
        rb = M3.run_bytes(res[s]["runs"])
        assert len(rb) <= M3.LOW_MAX, (s, len(rb))
        inc += [f"jy3low_l{s}:                       ; {s}: {len(rb)} B, " + " ".join(f"{b}:{e}" for b, e, _ in res[s]["writes"]),
                "        db " + ",".join(str(v) for v in rb)]
    inc += ["        ds (64 - ($ & 63)) & 63, 0", "jy3low_nib:                     ; per stretch 64 B: part 0 high, low, part 1 high, low (pen -> entry)"]
    for s in STRETCHES:
        inc += ["        db " + ",".join(str(v) for v in t) for t in res[s]["nib"]]
    (g4 / "jy3low.inc").write_text("\n".join(inc) + "\n")
    (g4 / "jy3low.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


if __name__ == "__main__":
    import jy3_bank0 as B0
    f = B0.fit(seeds=range(1))
    bank_of, penmap = S.maps(f["pens"])
    u = usage(f, penmap, bank_of)
    for s in STRETCHES:
        top = {b: [e for e in range(1, 16) if u[s][:32, 16 * b + e].any()] for b in range(4)}
        bot = {b: {e: int(np.nonzero(u[s][:, 16 * b + e])[0].max()) if u[s][:, 16 * b + e].any() else -1 for e in range(1, 16)} for b in range(4)}
        print(s, "on lines 0-31:", top)
        print("   last line:", {b: " ".join(f"{e}:{v}" for e, v in d.items()) for b, d in bot.items()})
