#!/usr/bin/env python3
"""nf3_hud.py: the HUD's colours on round 5: what the play shows on the HUD's lines, the bottom group's LOW runs, MID's run.

On this map the camera stops with the ground of each floor on the window's line 204: his boots, the men's legs and what lies on the floor stand
on the very lines of POWER (196-203). Round 4's way, thirteen entries that nobody wears on those lines, has no answer here. So:

- POWER's bar is blue, or red under 8 points, never both: the two bars' glyphs are the same pictures with other pens (RED_OF). Both take the
  same five entries of bank 2 (BAR_ENT), and what changes is the LOW run: stretch F's, or F's red one.
- POWER's letters are black and white, and bank 2 has both for good: entry 4, and 2 (27,27,27). No write.
- Those five entries are free on lines 192 to 211 because round 5's records do not wear them there: RoboCop's lowest pieces have cells of their
  own without them (nf3_sprites.py), the things on the floor the same.
- On the roof (stretch R) everybody stands above line 188, ENEMY's bar is shown with POWER's: all thirteen pens, round 4's planner. Who lies there
  does reach down to line 196 (ROOF_LAST), and no bank has thirteen entries that are free by then: the letters and the blue bar take bank 2's, the
  red bar bank 0's, which the roof's scenery wears no more from line 185 on (hw61; until test ROM 60 this file counted the figures 8 lines too
  high, took all thirteen from bank 1, and a dead man's hand on the roof turned blue). Never the windows' black pen (window_pen), which a window
  that closes or opens shows down to line 211.

    Play(book, fit, runs) -> what the records show: .use[stretch] (212 lines x 64 entries), .count: how often each ENTAB number shows
    low(...) -> n3low.inc, n3low.json; mid(...) -> MID's runs, in an order for TMAP_Y"""
import collections
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_state as ST  # noqa: E402
import jy3_hud as H4  # noqa: E402

J, V = C.J, C.V
import m2k3_low as M3  # noqa: E402  (jy3_hud has put its folder on the path)
ROOF_X = 1312                                                  # the roof's stretch: from this camera x on everybody stands on y 480 or above
STRETCHES = {"F": C.CX0, "R": ROOF_X}
RED_OF = {8: 7, 4: 10, 5: 11, 6: 13, 9: 14}                    # the blue bar's pens (map 1's glyph pens) and the red one's at the same dots
BAR_ENT = {4: 13, 5: 15, 8: 10, 6: 6, 9: 14}                   # the blue pen: bank 2's entry. In the order of the writes
LETTER_ENT = {3: 4, 15: 2}                                     # POWER's letters: the play's own black and white
BAR_LINE = 192                                                 # the first line on which a write of F's can be in force
# (hw61) the last window line on which the sprites' banks show each entry on the roof: nf1's walks and thirteen more by a hand that errs
# (tools/v9k/eq2/r5hand.lua: somebody dead at every place of the roof), 134,908 ticks. The captures that this file reads hold less of it
ROOF_LAST = {1: {1: 195, 2: 193, 3: 192, 4: 187, 5: 194, 6: 188, 7: 192, 9: 196, 10: 179, 11: 194, 12: 194, 13: 187, 14: 187, 15: 195},
             2: {1: 187, 2: 184, 3: 187, 4: 187, 5: 187, 6: 172, 7: 187, 9: 187, 10: 173, 11: 186, 13: 153, 14: 172, 15: 166},
             3: {1: 187, 2: 196, 3: 194, 4: 187, 5: 187, 6: 187, 7: 187, 8: 186, 9: 187, 10: 187, 11: 187, 12: 195, 13: 187, 14: 196, 15: 187}}
NOT_BELOW = tuple(sorted(BAR_ENT.values()))                    # what nobody may wear in bank 2 from that line on
GREENS = (7, 8, 12)
TMAP_Y = 44                                                    # RoboCop's pieces of bank 2 that start above this window line are shown through bank 1
#                                                              (N3_TMAP). MID's last entry is back from line 45 on, a line late for the row that stands
#                                                              there whenever he does on a middle floor, his hips: it is one that no such row wears
CAR_CAM = 335                                                  # the last camera x that shows the police car (jy3_car.py: it stands at the same x)


class Play:
    """What the arcade's runs show in round 5's records, by line and entry."""

    def __init__(self, bk, fit, runs=None, car=()):
        self.bk = bk
        self.use = {s: np.zeros((J.WINH, 64), np.int64) for s in STRETCHES}
        self.start = np.zeros((J.WINH, 64), bool)              # the same without the police car, while it is on the screen
        self.top = np.zeros((64, 64), np.int64)                # lines 0-63, what stays in its own bank there (RoboCop's bank 2 goes through TMAP)
        self.count = collections.Counter()
        self.new = collections.Counter()                       # times a record begins to show (a tick after one without it): a copy of its cells
        seen = collections.Counter()
        cams = collections.Counter()
        self.ticks = 0
        car_at = bk.m4.E["V9_CAR_BASE"]
        for name in C.runs(runs):
            m = ST.Moments(name)
            before = set()
            for t in sorted(m.run.ticks):
                if t not in m.run.own or t not in m.run.trace:
                    continue
                s = m.state(t)
                self.ticks += 1
                cx, cy = s["cam"]
                cams[(cx, cy)] += 1
                st = "R" if cx >= ROOF_X else "F"
                now = set()
                for (n, x, y, fl), ow in zip(s["objs"], s["owners"]):
                    r = self.number(n)
                    self.count[n] += 1
                    if r is None:
                        assert car_at <= n < car_at + 4, n         # (the police car, whose records are made from this very list)
                        continue
                    now.add(r)
                    if -80 < x - cx < 336:
                        seen[(st, r, y - cy - J.WIN0, fl & 1, ow == "r", cx <= CAR_CAM and cy > 700)] += 1
                for r in now - before:
                    self.new[r] += 1
                before = now
        for (st, r, yl, green, his, start), c in seen.items():
            for px, bank, fl, ox, oy in bk.recs[r]:
                a = yl + oy
                for j in range(16):
                    if 0 <= a + j < J.WINH:
                        h = np.bincount(px[j], minlength=16)
                        h[0] = 0
                        if green:
                            self.use[st][a + j, 32 + 7] += c * int(h.sum())
                            continue
                        self.use[st][a + j, 16 * bank:16 * bank + 16] += c * h
                        if start:
                            self.start[a + j, 16 * bank:16 * bank + 16] |= h > 0
                        if a + j < 64 and not (his and bank == 2 and a < TMAP_Y):
                            self.top[a + j, 16 * bank:16 * bank + 16] += c * h
        self.cams = cams
        img = np.where(fit["A"] > 0, fit["A"], fit["B"])       # one picture: both layers scroll as one
        ks = np.array(sorted(cams))
        rows = ks[:, 1][:, None] + J.WIN0 + np.arange(J.WINH)[None]
        for e in range(1, 16):
            cs = np.concatenate([np.zeros((img.shape[0], 1), np.int32), np.cumsum(img == e, 1, dtype=np.int32)], 1)
            n = cs[rows, ks[:, 0][:, None] + 256] - cs[rows, ks[:, 0][:, None]]
            for st, sel in (("F", ks[:, 0] < ROOF_X), ("R", ks[:, 0] >= ROOF_X)):
                self.use[st][:, e] += 1000 * (n[sel] > 0).sum(0)
        if len(car):
            self.use["F"][120:205, list(car)] += 1000
        for b, es in ROOF_LAST.items():
            for e, y in es.items():
                assert not self.use["R"][y + 1:, 16 * b + e].any(), (b, e, "shown on the roof below ROOF_LAST")
                self.use["R"][y, 16 * b + e] += 1

    def number(self, n):
        if isinstance(n, str):
            t, i = n.split("+")
            return self.bk.named[t][int(i)]
        return self.bk.ent[n]


def mid(play, bank2, two, room):
    """MID's runs: round 4's (jy3_hud.py mid_runs), but of the orders with the fewest of the play's pixels in the HUD's colours the one whose
    last entry the fewest of RoboCop's pieces wear on their first line. Returns the runs, the pixels, those pieces."""
    bk, first = play.bk, np.zeros(16, np.int64)
    for r in {v for k in ("ROBO", "BODY", "ROBO3", "HELD") for v in bk.named[k] if v is not None}:
        for px, b, *_ in bk.recs[r]:
            if b == 2:
                first[np.unique(px[0])] += 1
    base = [(1, 2, 3), (5, 6), (9, 10, 11), (13, 14, 15)]
    orders = []
    for gs in [base] + [base[:i] + [g[:k], g[k:]] + base[i + 1:] for i, g in enumerate(base) for k in range(1, len(g))]:
        if 1 + 2 * (len(gs) + 1) + 39 > room:
            continue
        for order in itertools.permutations(gs):
            es = [0, 0] + [e for g in order for e in g]
            cost = sum(int(play.top[H4.MID_LINE:H4.MID_LINE + 1 + k, 32 + e].sum()) for k, e in enumerate(es) if k >= 2)
            orders.append((cost, int(first[es[-1]]), len(gs), order))
    cost, worn, _, best = min(orders)
    col = lambda c: [int(v) for v in c]                                                                                # noqa: E731
    assert H4.MID_LINE + 2 + sum(map(len, best)) == TMAP_Y + 1
    return [(0, 14, [col(c) for c in two])] + [(2, g[0], [col(bank2[e]) for e in g]) for g in best], cost, worn


def _res(writes, ent, banks, first, use, black, pad):
    """The plan of a stretch in round 4's form."""
    runs = []
    for b, e, c in writes:
        if runs and runs[-1][0] == b and runs[-1][1] + len(runs[-1][2]) == e:
            runs[-1][2].append(c)
        else:
            runs.append([b, e, [c]])
    nib = []
    for part, pb in enumerate(banks):
        lo = [0] * 16
        for p, (b, e) in ent.items():
            if b == pb and not (part and banks[0] == banks[1]):
                lo[p] = e
        nib += [[v << 4 for v in lo], lo]
    lines = {f"{b}:{e}": M3.LOW_LINE + 1 + k for k, (b, e, _) in enumerate(writes) if k >= pad}
    last = lambda b, e: int(np.nonzero(use[:, 16 * b + e])[0].max()) if use[:, 16 * b + e].any() else -1               # noqa: E731
    slack = {k: y - 1 - last(*map(int, k.split(":"))) for k, y in lines.items()}
    cost = sum(int(use[y:, 16 * int(k.split(":")[0]) + int(k.split(":")[1])].sum()) for k, y in lines.items())
    return {"from_cx": first, "writes": writes, "ent": {str(p): list(v) for p, v in sorted(ent.items())}, "banks": list(banks), "runs": runs, "nib": nib,
            "lines": lines, "slack": slack, "least_slack": min(slack.values()), "cost": cost, "black": black}


def window_pen(bank):
    """The entry of a scene's bank 0 nearest black: the windows' pen there (msx/v9k/v9shut4.asm s4_pen, T5_pens.inc). 14 and 15 are the HUD's."""
    c = [tuple(int(v) for v in q) for q in bank]
    return 1 + min(range(13), key=lambda i: (2 * c[i + 1][0] + 4 * c[i + 1][1] + c[i + 1][2], i))


def low(play, out, low1, fb, banks0):
    """The bottom group by stretch: F (POWER alone, its bar blue), R (the roof: both bars, ENEMY's letters), Fred (F with the red bar)."""
    pens = M3.pens_of_low(low1)
    pad_w = (1, 1, [int(v) for v in fb[1][1]])                 # a write that changes nothing
    res = {}
    pad = 13 - len(BAR_ENT)
    for name, pen in (("F", lambda p: p), ("Fred", lambda p: RED_OF[p])):
        ent = {p: (2, e) for p, e in LETTER_ENT.items()}
        for p, e in BAR_ENT.items():
            ent[p] = ent[RED_OF[p]] = (2, e)
        writes = [pad_w] * pad + [(2, e, list(pens[pen(p)])) for p, e in BAR_ENT.items()]
        # each pen's entry is in force by the first line that shows it, an interrupt late (2 lines after the earliest)
        for k, p in enumerate(BAR_ENT):
            assert M3.LOW_LINE + 3 + pad + k <= min(H4.FIRST[p], H4.FIRST[RED_OF[p]]), (name, p)
        assert M3.LOW_LINE + 1 + pad >= BAR_LINE
        res[name] = _res(writes, ent, (2, 2), C.CX0, play.use["F"], [4], pad)
    keep = H4.STRETCHES, H4.S_FROM
    H4.STRETCHES, H4.S_FROM = "G", {"G": ROOF_X}                # round 4's planner, its stretch with ENEMY's letters
    try:
        tmp = out / "low_tmp"
        tmp.mkdir()
        use = play.use["R"].copy()
        use[-1, window_pen(banks0[-1])] += 1000                # the windows' black shows down to the last line while one moves
        res["R"] = H4.low({"G": use}, tmp, low1, fb, banks0)["G"]
        for f in tmp.iterdir():
            f.unlink()
        tmp.rmdir()
    finally:
        H4.STRETCHES, H4.S_FROM = keep
    order = ("F", "R", "Fred")
    inc = ["; build/v9k/game3/n3low.inc: generated by tools/v9k/nf3/nf3_hud.py: round 5's bottom HUD group in the form of round 4's jy3low.inc:",
           "; two stretches by the camera's x (n3low_from), F the floors and R the roof, and behind them F's run with the red bar: the one to load",
           "; while POWER is under 8 points. Its cells are F's (both bars have the same entries): only the run changes.",
           f"N3LOW_N: equ {len(STRETCHES)}                    ; the stretches", f"N3LOW_RED: equ {order.index('Fred')}                  ; the red run's number in n3low_run",
           "n3low_run:                      ; each one's LOW run (its address)", "        dw " + ",".join(f"n3low_l{s}" for s in order),
           "n3low_pb:                       ; each one's cell banks: part 0, part 1",
           "        db " + ",".join(f"{res[s]['banks'][0]},{res[s]['banks'][1]}" for s in order), "n3low_from:",
           "        dw " + ",".join(str(x) for x in STRETCHES.values())]
    for s in order:
        rb = M3.run_bytes(res[s]["runs"])
        assert len(rb) <= M3.LOW_MAX, (s, len(rb))
        inc += [f"n3low_l{s}:".ljust(32) + f"; {s}: {len(rb)} B, " + " ".join(f"{b}:{e}" for b, e, _ in res[s]["writes"]), "        db " + ",".join(str(v) for v in rb)]
    inc += ["        ds (64 - ($ & 63)) & 63, 0", "n3low_nib:                      ; per stretch 64 B: part 0 high, low, part 1 high, low (pen -> entry)"]
    for s in order:
        inc += ["        db " + ",".join(str(v) for v in t) for t in res[s]["nib"]]
    (out / "n3low.inc").write_text("\n".join(inc) + "\n")
    (out / "n3low.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def icon_inc(out):
    """n3hud.inc: weapon 3's HUD icon, round 4's bytes under round 5's names (the arcade's text palettes are the same)."""
    s = (C.G4 / "jy3hud.inc").read_text()
    s = s.replace("build/v9k/game4/jy3hud.inc: generated by tools/v9k/jy3/jy3_hud.py: weapon 3's HUD icon on map 4",
                  "build/v9k/game3/n3hud.inc: round 4's jy3hud.inc (tools/v9k/jy3/jy3_hud.py) under round 5's names: weapon 3's HUD icon")
    (out / "n3hud.inc").write_text(s.replace("M4_WP", "N3_WP").replace("m4_wp", "n3_wp"))


if __name__ == "__main__":
    import nf3_bank0 as B0
    import nf3_sprites as S
    f = B0.fit(range(1), kicks=20)
    b = S.build(f)
    p = Play(b, f)
    print("ticks", p.ticks, "records shown", len(p.count))
    for s in STRETCHES:
        u = p.use[s]
        print(s, "last line by entry:", {k: " ".join(f"{e}:{int(np.nonzero(u[:, 16 * k + e])[0].max()) if u[:, 16 * k + e].any() else -1}" for e in range(1, 16)) for k in range(4)})
        print("   pixels x ticks from line 192 in bank 2:", {e: int(u[192:, 32 + e].sum()) for e in range(1, 16) if u[192:, 32 + e].any()})
    print("top, not his: bank 2 on lines 0-45", {e: int(p.top[:46, 32 + e].sum()) for e in range(1, 16) if p.top[:46, 32 + e].any()})
