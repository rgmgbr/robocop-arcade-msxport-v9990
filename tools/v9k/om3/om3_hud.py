#!/usr/bin/env python3
"""om3_hud.py: the HUD's colours on round 7: what the play shows on the HUD's lines, the bottom group's LOW runs, MID's run (rounds 4's and 5's
way: tools/v9k/jy3/jy3_hud.py, tools/v9k/nf3/nf3_hud.py).

On this map the ground is y 480 from end to end (window line 188), so round 4's way serves: the bottom group's pens stand in entries that the
play leaves free on their lines, one plan for the walk (A, POWER alone) and one for the boss's place (G, with ENEMY's letters and bar).

    Play(book, fit, layers, runs) -> what the records show: .use[stretch] (212 lines x 64 entries), .count: how often each ENTAB number shows,
        .new: how often a record begins to show, .top: the top lines by scene, .tmap: his pieces that go through N7_TMAP by camera
    low(...) -> r7low.inc, r7low.json; mid(...) -> MID's runs"""
import collections
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import om3_bank0 as B0  # noqa: E402
import om3_state as ST  # noqa: E402
import jy3_hud as H4  # noqa: E402
import nf3_hud as H5  # noqa: E402

J, V = C.J, C.V
STRETCHES = {"A": C.CX0, "G": C.CX1}                            # the walk; the boss's place (H4's planner gives its stretch G ENEMY's letters)
TMAP_Y = H5.TMAP_Y
HIS = ("ROBO", "BODY", "ROBO3", "POSE")


class Play:
    """What the arcade's runs show in round 7's records, by line and entry."""

    def __init__(self, bk, fit, layers, runs=None):
        self.bk = bk
        self.use = {s: np.zeros((J.WINH, 64), np.int64) for s in STRETCHES}
        self.top = np.zeros((64, 64), np.int64)                # lines 0-63, what stays in its own bank there
        self.by_scene = np.zeros((B0.CUTS and len(B0.CUTS) + 1, 64), np.int64)                # an entry's pixels x ticks by scene of the walk
        self.tmap = collections.Counter()                      # (camera x // 100 x 100): his pieces of bank 2 on the top lines
        self.count, self.new, self.at, self.seen_in = collections.Counter(), collections.Counter(), {}, {s: set() for s in STRETCHES}
        seen, cams = collections.Counter(), collections.Counter()
        self.ticks = 0
        boss = collections.Counter()
        for name in C.runs(runs):
            m = ST.Moments(name)
            before = set()
            for t in sorted(m.run.ticks):
                if t not in m.run.own or t not in m.run.trace:
                    continue
                s = m.state(t)
                self.ticks += 1
                cx, cy = s["cam"]
                cams[cx] += 1
                if s["boss"]:
                    boss[tuple(s["boss"][1:])] += 1
                st, sc = "G" if cx >= C.CX1 else "A", B0.scene_of(cx)
                now = set()
                for (n, x, y, fl), ow in zip(s["objs"], s["owners"]):
                    r = self.number(n)
                    self.count[n] += 1
                    self.seen_in[st].add(n)
                    lo, hi = self.at.get(n, (9999, 0))
                    self.at[n] = (min(lo, cx), max(hi, cx))
                    assert r is not None, (name, t, n)
                    now.add(r)
                    if -80 < x - cx < 336:
                        seen[(st, sc, r, y - cy - J.WIN0, fl & 1, ow == "r", cx // 100 * 100 if ow == "r" else 0)] += 1
                for r in now - before:
                    self.new[r] += 1
                before = now
        for (st, sc, r, yl, green, his, cam), c in seen.items():
            for px, bank, fl, ox, oy in bk.recs[r]:
                a = yl + oy
                if his and bank == 2 and a < TMAP_Y and not green and a > -16:
                    self.tmap[cam] += c
                for j in range(16):
                    if 0 <= a + j < J.WINH:
                        h = np.bincount(px[j], minlength=16)
                        h[0] = 0
                        if green:
                            self.use[st][a + j, 32 + 7] += c * int(h.sum())
                            continue
                        self.use[st][a + j, 16 * bank:16 * bank + 16] += c * h
                        self.by_scene[sc, 16 * bank:16 * bank + 16] += c * h
                        if a + j < 64 and not (his and bank == 2 and a < TMAP_Y):
                            self.top[a + j, 16 * bank:16 * bank + 16] += c * h
        self.cams = cams
        self.standing()
        for cx in cams:                                         # the layers: 1,000 a camera
            f, bx = fit["A"][C.CY + J.WIN0:C.CY + J.WIN0 + J.WINH, cx:cx + 256], C.back_x(cx)
            q = np.where(f > 0, f, fit["B"][C.BWY + J.WIN0:C.BWY + J.WIN0 + J.WINH, bx:bx + 256])
            u = self.use["G" if cx >= C.CX1 else "A"]
            for y in range(J.WINH):
                u[y, np.unique(q[y])] += 1000
        first, own = fit["own"]
        for (y, face, f, fl) in boss:                          # the boss: his entries on his lines, in any frame
            img = layers["boss"]["pics"][(face, f)]
            for j in np.flatnonzero(img.any(1)):
                ln = y - 144 + j - C.CY - J.WIN0
                if 0 <= ln < J.WINH:
                    self.use["G"][ln, np.unique(img[j])] += 1000
        self.use["G"][B0.BAND:, first:first + own] += 1         # (theirs to the last line: the band's run stands until the blank)
        for u in self.use.values():
            u[:, [0, 16, 32, 48]] = 0

    def standing(self):
        """What the runs do not show but a player's may: every frame of a man at the lowest place where a run has it, in every suit that his type wears in
        that stretch (n7x and n7q bring everybody to the boss's place alive), one count each."""
        bk, low, suits = self.bk, collections.defaultdict(int), {}
        for name in C.runs():
            for tr in J.Run(name).trace.values():
                for o in tr["objs"].values():
                    if o["drawn"] and o["type"] in bk.sets:
                        low[(o["type"], o["frame"])] = max(low[(o["type"], o["frame"])], o["y"])
        for t, q in bk.sets.items():
            for s, ns in self.seen_in.items():
                suits[(t, s)] = {(n - q["at"]) // (6 * q["nf"]) for n in ns if isinstance(n, int) and q["at"] <= n < q["at"] + len(q["tab"])}
        self.stood = 0
        for t, q in bk.sets.items():
            for i, r in enumerate(q["tab"]):
                y = low.get((t, i // 6 % q["nf"] + 1), 0)
                there = [s for s in STRETCHES if i // (6 * q["nf"]) in suits[(t, s)]]
                if r is None or not y or not there or t in (0x08, 0x0E):       # (the squadrons fly, the explosions are counted)
                    continue
                self.stood += 1
                for px, bank, fl, ox, oy in bk.recs[r]:
                    for j in range(16):
                        ln = y - C.CY - J.WIN0 + oy + j
                        if 0 <= ln < J.WINH:
                            for s in there:
                                self.use[s][ln, 16 * bank + np.unique(px[j])] += 1

    def number(self, n):
        if isinstance(n, str):
            t, i = n.split("+")
            return self.bk.named[t][int(i)]
        return self.bk.ent[n]


def mid(play, bank2, two, room):
    """Round 5's choice of MID's order (nf3_hud.mid)."""
    play.bk.named.setdefault("HELD", [])
    try:
        return H5.mid(play, bank2, two, room)
    finally:
        del play.bk.named["HELD"]


def low(play, out, low1, fb, banks0):
    """The bottom group by stretch with round 4's planner; written as r7low.inc and r7low.json."""
    keep = H4.STRETCHES, H4.S_FROM
    H4.STRETCHES, H4.S_FROM = "".join(STRETCHES), dict(STRETCHES)
    try:
        res = H4.low({k: v.copy() for k, v in play.use.items()}, out, low1, fb, banks0)
    finally:
        H4.STRETCHES, H4.S_FROM = keep
    s = (out / "jy3low.inc").read_text()
    s = s.replace("build/v9k/game4/jy3low.inc: generated by tools/v9k/jy3/jy3_hud.py: map 4's bottom HUD group by stretch",
                  "build/v9k/r7/r7low.inc: generated by tools/v9k/om3/om3_hud.py: round 7's bottom HUD group by stretch (A the walk, G the boss's place)")
    (out / "r7low.inc").write_text(s.replace("JY3LOW_", "R7LOW_").replace("jy3low_", "r7low_"))
    (out / "r7low.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "jy3low.inc").unlink()
    (out / "jy3low.json").unlink()
    return res


def icon_inc(out):
    """r7hud.inc: weapon 3's HUD icon, round 4's bytes under round 7's names (the arcade's text palettes are the same)."""
    s = (C.G4 / "jy3hud.inc").read_text()
    a = "build/v9k/game4/jy3hud.inc: generated by tools/v9k/jy3/jy3_hud.py: weapon 3's HUD icon on map 4"
    assert a in s
    s = s.replace(a, "build/v9k/r7/r7hud.inc: round 4's jy3hud.inc (tools/v9k/jy3/jy3_hud.py) under round 7's names: weapon 3's HUD icon")
    (out / "r7hud.inc").write_text(s.replace("M4_WP", "N7_WP").replace("m4_wp", "n7_wp"))


if __name__ == "__main__":
    import om3_layers as LY
    import om3_sprites as S
    f = B0.fit(start=B0.START)
    L = LY.build(f)
    b = S.build(f)
    ST.prepare(b, {"covers_at": S.add_covers(b, L["covers"])})
    S.place(b)
    p = Play(b, f, L)
    print("ticks", p.ticks, "numbers shown", len(p.count), "records", len(p.new))
    for s in STRETCHES:
        u = p.use[s]
        print(s, "last line by entry:", {k: " ".join(f"{e}:{int(np.nonzero(u[:, 16 * k + e])[0].max()) if u[:, 16 * k + e].any() else -1}" for e in range(1, 16)) for k in range(4)})
        print("   pixels x ticks from line 185:", {f"{e >> 4}:{e & 15}": int(u[185:, e].sum()) for e in range(64) if u[185:, e].any()})
    print("top, not his: bank 2 on lines 0-45", {e: int(p.top[:46, 32 + e].sum()) for e in range(1, 16) if p.top[:46, 32 + e].any()})
    print("his pieces through N7_TMAP by camera", sorted(p.tmap.items()))
    print("bank 1's four entries by scene", {e: p.by_scene[:, 16 + e].tolist() for e in S.FREE1})
