#!/usr/bin/env python3
"""ot3_hud.py: the HUD's colours on round 9 (tools/v9k/oc3/oc3_hud.py's way with this round's runs).

The top group, MID and the walk's bottom group (F, Fred) are round 8's to the byte: nobody wears their entries on their lines here either (checked by the
runs' pixels). The bottom group from the boss point on (G: POWER and ENEMY, all in bank 3) is this round's: bank 3 is the big robot's while it is there and the
two men's before and after it, and ONE run of LOW serves both, for ENEMY stays written to the round's end. So the men's colours are numbered by it
(ot3_sprites.HIGH).

    Play(book, layers, robot) -> what the runs show, by line and entry
    fight_low(...) -> that run; low(...) -> r9low.inc, r9low.json in round 8's form"""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import oc3_hud as HD8  # noqa: E402
import oc3_robots as RB8  # noqa: E402
import ot3_layers as LY  # noqa: E402
import ot3_robot as RB  # noqa: E402
import ot3_sprites as S  # noqa: E402
import ot3_state as ST  # noqa: E402

J, V, M3 = C.J, C.V, HD8.M3


class Play(HD8.Play):
    """What ot1's runs show in the records, by line and entry: .use["F"] before the boss point, .use["G"] from it on; .use["men"] the two men's part of G;
    .count, .new, .top as round 8's."""

    def __init__(self, bk, L, robot, runs=None):
        self.bk = bk
        self.use = {s: np.zeros((J.WINH, 64), np.int64) for s in ("F", "G", "men")}
        self.top, self.top_by = np.zeros((64, 64), np.int64), collections.Counter()
        self.low_by = {s: collections.Counter() for s in "FG"}
        self.count, self.new = collections.Counter(), collections.Counter()
        self.ticks = 0
        seen, grid, robots = collections.Counter(), collections.Counter(), collections.Counter()
        for name in C.runs(runs or C.EVERY):
            m = ST.Moments(name)
            before = set()
            for t in sorted(m.run.ticks):
                if t not in m.run.own or t not in m.run.trace:
                    continue
                s = m.state(t)
                self.ticks += 1
                cx, cy = s["cam"]
                st = "G" if s["place"] in ("fight", "end") else "F"
                for kind, x, y, f in s["grid"]:
                    grid[(st, kind, f, y - cy - J.WIN0)] += -32 < x - cx < 288
                for q in s["robots"]:
                    robots[(st, q[2] - cy - J.WIN0)] += 1
                now = set()
                for (n, x, y, fl), ow in zip(s["objs"], s["owners"]):
                    r = self.number(n)
                    self.count[n] += 1
                    assert r is not None, (name, t, n)
                    now.add(r)
                    if -80 < x - cx < 336:
                        seen[(st, n, self.themselves(n, r, y - cy - J.WIN0), y - cy - J.WIN0, fl & 1)] += 1
                for r in now - before:
                    self.new[r] += 1
                before = now
        for (st, n, r, yl, green), c in seen.items():
            who = self.name(n)
            for px, bank, fl, ox, oy in bk.recs[r]:
                a = yl + oy
                for j in range(16):
                    if 0 <= a + j < J.WINH:
                        h = np.bincount(px[j], minlength=16)
                        h[0] = 0
                        b = bank
                        if green:
                            b, h = 2, np.where(np.arange(16) == 7, h.sum(), 0)
                        self.use[st][a + j, 16 * b:16 * b + 16] += c * h
                        if st == "G" and who in ("KID", "PRES"):
                            self.use["men"][a + j, 16 * b:16 * b + 16] += c * h
                        if a + j < 64:
                            self.top[a + j, 16 * b:16 * b + 16] += c * h
                        if a + j < HD8.TUR[0]:
                            self.top_by[(who, b)] += c * int(h.sum())
                        if a + j >= 184:
                            for e in np.flatnonzero(h):
                                self.low_by[st][(who, b, int(e))] += c * int(h[e])
        for (st, kind, f, yl), c in grid.items():
            if kind == "cage":
                img, dy = L["cage"]["img"], LY.CAGE_DY
            else:
                typ = next(k for k, v in L["gridbox"].items() if v[0] == kind)
                _, w, h, dx, dy = L["gridbox"][typ]
                img = np.stack(L["patW"])[L["grid"][typ][f]].transpose(0, 2, 1, 3).reshape(8 * h, 8 * w)
            for j in range(len(img)):
                if 0 <= yl + dy + j < J.WINH:
                    self.use[st][yl + dy + j, 16:32] += c * np.bincount(img[j], minlength=16)
        last = robot_last(robot)
        for (st, yl), c in robots.items():
            for e in range(1, 16):
                if last[e] > -999:
                    self.use[st][max(0, yl - 119):max(0, min(J.WINH, yl + last[e] + 1)), 48 + e] += c
        for u in self.use.values():
            u[:, [0, 16, 32, 48]] = 0


def robot_last(R):
    """The last line, from the robot's place, that shows each of bank 3's entries, in any picture (a hit has the same entries)."""
    out, pens = [-999] * 16, R["col"]["pens"]
    for _, right, _ in RB.pics():
        img = RB8.draw(right)
        for y in np.flatnonzero(img.any(1)):
            for v in np.unique(pens[img[y][img[y] > 0]]).tolist():
                out[v] = max(out[v], int(y) - RB8.OY)
    return out


def men_last(bk):
    """{the men's colour: the last line of the window that shows it}: from every picture of theirs, at their feet's line."""
    line, out = 479 - C.ROW_CY - J.WIN0, {}
    bank = bk.men["bank"]
    for name in ("KID", "PRES"):
        for r in bk.named[name]:
            for px, b, fl, ox, oy in bk.recs[r] if r is not None else ():
                for j in range(16):
                    for e in np.unique(px[j][px[j] > 0]) if b == 3 else ():
                        k = tuple(int(v) for v in bank[e])
                        out[k] = max(out.get(k, -1), line + oy + j)
    return out


PADS = 1                                        # the run starts with one write that changes nothing (round 8's has two: its robots stand a line lower)


def fight_low(use, pens, pad_w, robots=None):
    """The run from the boss point on: all thirteen pens in bank 3: first the three entries that the robot never wears (13-15: round 8's greens there) and that
    the men show only high over their feet, then 1 to 10 from the line under every foot on; 11 and 12 stay. In force from line 184 + k on, the pads counted,
    SPARE lines or more before the first line that shows it."""
    order = sorted(HD8.H4.FIRST, key=lambda p: (HD8.H4.FIRST[p], p))
    seq = [13, 14, 15, *range(1, 11)]
    at = lambda k: M3.LOW_LINE + 1 + PADS + k                                                                          # noqa: E731
    last = {e: int(np.flatnonzero(use[:, 48 + e]).max()) if use[:, 48 + e].any() else -1 for e in range(1, 16)}
    assert all(last[e] < at(k) for k, e in enumerate(seq)), ("a foot in the run's colours", last)
    assert all(at(k) + HD8.SPARE <= HD8.H4.FIRST[p] for k, p in enumerate(order))
    ent = {p: (3, e) for p, e in zip(order, seq)}
    writes = [pad_w[:3]] + [(3, e, list(pens[p])) for p, e in zip(order, seq)]
    return HD8.H5._res(writes, ent, (3, 3), 0, use, [], PADS)


def low(play, out, low1, fb, robot_bank=None):
    """r9low.inc and r9low.json: round 8's file with G from here."""
    keep, HD8.fight_low = HD8.fight_low, fight_low
    try:
        HD8.low(play, out, low1, fb, robot_bank)
    finally:
        HD8.fight_low = keep
    s = (out / "r8low.inc").read_text()
    a = "; build/v9k/r8/r8low.inc: generated by tools/v9k/oc3/oc3_hud.py: round 8's bottom HUD group in the form of round 5's n3low.inc: the walk (0),"
    b = ("; the fight (1: ENEMY's letters and bar with POWER's, from the robots' layer on, while the camera's y is under N8_FIGHT_CY) and the walk's with",)
    assert a in s and b[0] in s
    s = s.replace(a, "; build/v9k/r9/r9low.inc: generated by tools/v9k/ot3/ot3_hud.py: round 9's bottom HUD group in round 8's form: the walk (0: round 8's bytes),")
    s = s.replace(b[0], "; from the boss point to the round's end (1: ENEMY's letters and bar with POWER's, bank 3, the robot's or the two men's) and the walk's with")
    (out / "r9low.inc").write_text(s.replace("R8LOW", "R9LOW").replace("r8low", "r9low"))
    (out / "r8low.inc").unlink()
    (out / "r8low.json").rename(out / "r9low.json")
    import json
    return json.loads((out / "r9low.json").read_text())


if __name__ == "__main__":
    import pickle
    import ot3_bank0 as B0
    import ot3_layers as LY
    import mkv9map2 as M2
    f = B0.fit(view=B0.View())
    b = S.build()
    ST.prepare(b)
    R = RB.build()
    L = LY.build(f, b)
    p = Play(b, L, R)
    print("ticks", p.ticks, "numbers shown", len(p.count), "records", len(p.new))
    pickle.dump({"use": p.use, "count": p.count, "new": p.new, "top": p.top, "top_by": p.top_by, "low_by": p.low_by}, open(C.WORK / "ot3_runs/play.pkl", "wb"))
    E1, h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
    pens = M3.pens_of_low(M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"]))
    print("the bottom group's pens", {k: tuple(v) for k, v in pens.items()} if isinstance(pens, dict) else pens)
    print("robot's last lines", {e: 187 + v for e, v in enumerate(robot_last(R)) if v > -999}, "men's", men_last(b))
