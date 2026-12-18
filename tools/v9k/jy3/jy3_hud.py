#!/usr/bin/env python3
"""jy3_hud.py: the HUD's colours on map 4: which palette entries the play leaves free on the HUD's bands, by stretch, and the
bottom group's LOW runs in map 2's form (tools/v9k/m2k3/m2k3_low.py).

    usage(fit, book) -> {stretch: use (212 lines x 64 entries)}: True where a sprite or a layer of the play shows the entry on
    the line in any tick of the runs (what another sprite hides counts too: the safe side)
    low(use, out) -> writes jy3low.inc and jy3low.json: the LOW run, the cell banks and the nibble tables of each stretch

The stretches go by the camera's x alone (S_FROM), so that one number tells the scene and the stretch: H and E are in D's."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

import jy3_sprites as S  # noqa: E402

J, V = C.J, C.V
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2k3"))
STRETCHES = "ABCDFG"
CAR_ENT, CAR_LINES = (1, 5, 6, 10, 13, 15), (120, 187)  # bank 3's entries the car's band writes, and where they are the car's
S_FROM = {"A": 256, "B": 608, "C": 864, "D": 1152, "F": 1400, "G": 1792}


def stretch(cx):
    return [s for s in STRETCHES if cx >= S_FROM[s]][-1]


def usage(fit, penmap, bank_of, runs=C.RUNS):
    cells = J.cells()
    use = {s: np.zeros((J.WINH, 64), bool) for s in STRETCHES}
    rows = {}

    def cell_rows(code, pal, fy):
        k = (code, pal, fy)
        if k not in rows:
            p = cells[code % len(cells)]
            p = p[::-1] if fy else p
            r = np.zeros((16, 64), bool)
            e = np.where(p > 0, penmap[pal][p] + 16 * bank_of[pal], 0)
            for y in range(16):
                r[y, np.unique(e[y])] = True
            r[:, 0] = False
            rows[k] = r
        return rows[k]
    car = 5
    for name in runs:
        run = J.Run(name)
        done = set()
        for t, (cx, cy, ent) in run.ticks.items():
            s = stretch(cx)
            for code, pal, fx, fy, x, y in V.cells_of(ent):
                r = y - J.WIN0
                if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH or pal == car:
                    continue
                k = (s, code, pal, fy, r)
                if k in done:
                    continue
                done.add(k)
                a, b = max(0, r), min(J.WINH, r + 16)
                use[s][a:b] |= cell_rows(code, S.pal_row(code, pal), fy)[a - r:b - r]
        for cx, cy, bx, by in {tuple(q) for q in np.stack([run.fx, run.fy, run.bx, run.by], 1).tolist()}:
            s = stretch(cx)
            f = fit["front"][cy + J.WIN0:cy + J.WIN0 + J.WINH, cx:cx + 256]
            b = fit["back"][by + J.WIN0:by + J.WIN0 + J.WINH, bx:bx + 256]
            q = np.where(f > 0, f, b)
            for y in range(J.WINH):
                use[s][y, np.unique(q[y])] = True
    use["A"][CAR_LINES[0]:CAR_LINES[1] + 1, [48 + e for e in CAR_ENT]] = True      # the police car's band (map 2's SW_CAR run)
    for s in use:
        use[s][:, [0, 16, 32, 48]] = False
    return use


def low(use, g4, low1, fb, banks0):
    """The bottom group's plan: 13 colours in two banks of entries free from their swap's line to line 211."""
    import m2k3_low as M3
    pens = M3.pens_of_low(low1)                                # map 1's pens 3-15: the group's colours
    res = {}
    for s in STRETCHES:
        last = {}                                              # the last line of the play that shows an entry
        for e in range(64):
            y = np.nonzero(use[s][:, e])[0]
            last[e] = int(y.max()) if len(y) else -1
        best = None
        for b0 in (2, 1, 3, 0):                                # part 0: the letters' bank (pen 3)
            for b1 in range(4):
                if b1 == b0:
                    continue
                # never the flash's greens, nor bank 1's 1 and 2, which the blank does not put back (map 2's SW_BLANK)
                cand = sorted((last[16 * b + e], b, e) for b in (b0, b1) for e in range(1, 16)
                              if not (b == 2 and e in (7, 8, 12)) and not (b == 1 and e < 3))
                pick = cand[:13]
                if len(pick) < 13 or not any(b == b0 for _, b, _ in pick):
                    continue
                slack = min(M3.LOW_LINE + 1 + k - 1 - l for k, (l, b, e) in enumerate(pick))
                two = min(sum(1 for q in pick if q[1] == b0), sum(1 for q in pick if q[1] == b1))
                key = (min(slack, 2), -two, slack)
                if best is None or key > best[0]:
                    best = (key, pick, b0, b1, slack)
        (_, pick, b0, b1, slack) = best
        # which pen takes which entry: the pens of a block stay in one bank where they can (map 1's order of pens, the letters'
        # pen 3 in part 0's bank), the pens of the group's first line not last
        order = [p for p in (12, 7, 10, 11, 13, 14, 8, 9, 5, 6, 3, 4, 15)]
        ent = {}
        free = {b: [(l, e) for l, b_, e in pick if b_ == b] for b in (b0, b1)}
        nb = len(free[b0])
        part0 = [3, 12, 5, 6, 9, 8, 10, 11, 13, 14, 4, 7, 15][:nb]
        for b, ps in ((b0, part0), (b1, [p for p in range(3, 16) if p not in part0])):
            for (l, e), p in zip(sorted(free[b]), sorted(ps, key=order.index)):
                ent[p] = (b, e)
        seq = sorted(ent.items(), key=lambda kv: (last[16 * kv[1][0] + kv[1][1]], kv[1]))
        if seq[-1][0] in M3.FIRST_ROW:
            k = max(i for i, (p, _) in enumerate(seq) if p not in M3.FIRST_ROW)
            seq[k], seq[-1] = seq[-1], seq[k]
        writes = [(b, e, list(pens[p])) for p, (b, e) in seq]
        lines = {f"{b}:{e}": M3.LOW_LINE + 1 + k for k, (b, e, _) in enumerate(writes)}
        sl = {k: lines[k] - 1 - last[16 * int(k.split(":")[0]) + int(k.split(":")[1])] for k in lines}
        runs = []
        for b, e, c in writes:
            if runs and runs[-1][0] == b and runs[-1][1] + len(runs[-1][2]) == e:
                runs[-1][2].append(c)
            else:
                runs.append([b, e, [c]])
        nib = []
        for pb in (b0, b1):
            lo = [0] * 16
            for p, (b, e) in ent.items():
                if b == pb:
                    lo[p] = e
            nib += [[v << 4 for v in lo], lo]
        res[s] = {"from_cx": S_FROM[s], "writes": writes, "ent": {str(p): list(v) for p, v in sorted(ent.items())}, "banks": [b0, b1],
                  "runs": runs, "nib": nib, "lines": lines, "slack": sl, "least_slack": min(sl.values())}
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
