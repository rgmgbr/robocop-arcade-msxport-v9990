#!/usr/bin/env python3
"""oc3_hud.py: the HUD's colours on round 8: what the play shows on the HUD's lines, the bottom group's LOW runs, MID's run.

On the climb the ground of every floor is the window's line 204, as on round 5: his boots and the men's legs stand on the very lines of POWER
(196-203). So the walk has round 5's way (tools/v9k/nf3/nf3_hud.py): POWER's bar in five entries of bank 2 that nobody wears down there in this
round's records (oc3_sprites.py own()), its letters in the play's own black and white, and the red bar as another run on the same entries. In
the fight ENEMY's letters and bar stand under POWER's: all thirteen pens, in bank 3, which nobody but the two big robots wears on the top floors:
they are layer A's, and their feet are the window's line 187 at the most.

The top group: its first part has twelve entries of bank 2, as on every round; its second, the weapon's icon's two blues, bank 1's 4 and 8 (round
2's way: BLUES), because nobody wears those on lines 0 to 35 here, and bank 0's fifteen are all the scenery's. MID puts the thirteen back, one a
line from line 33 on. Until then only the turrets and the dome robots would show them wrong: they have a second record for those lines
(N8_TURTOP, N8_ROBTOP: no run of MAME's has a robot so high, r8pix.py's own walks do).

    Play(book, fit, layers, runs) -> what the records show: .use[stretch] (212 lines x 64 entries), .count: how often each ENTAB number shows,
        .new: how often a record begins to show, .top: the sprites on lines 0-63 by entry, .top_by: by whom
    low(...) -> r8low.inc, r8low.json; mid(...) -> MID's runs"""
import collections
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_state as ST  # noqa: E402
import oc3_robots as RB  # noqa: E402
import oc3_sprites as S  # noqa: E402
import jy3_hud as H4  # noqa: E402
import nf3_hud as H5  # noqa: E402

J, V, M3 = C.J, C.V, H5.M3
STRETCHES = ("F", "G", "Fred")                                  # the runs of r8low_run: the walk, the fight, the walk's under 8 points
BLUES = {14: 4, 15: 8}                                         # the top group's part 1: its glyphs' pens, bank 1's entries
assert tuple(BLUES.values()) == S.ICON
ROB_H = 32                                                     # a dome robot's picture begins so many lines over its place
WALK_CY = 512                                                  # the fight's stretch and layer A hold over this camera y; from it on down the walk's
TUR = (46, 191)                                                # the window's lines on which a turret is itself, in bank 2: above them that bank may still
#                                                                have the top group's colours, under them POWER's bar's. A piece of his that passes
#                                                                them has TURTOP's record
ROOM_PADS = 2                                                  # the fight's run starts with two writes that change nothing: the robots' feet, which wear
#                                                                the bank's darkest entries, end on line 188


class Play:
    """What the arcade's runs show in round 8's records, by line and entry."""

    def __init__(self, bk, fit, layers, runs=None):
        self.bk = bk
        self.use = {s: np.zeros((J.WINH, 64), np.int64) for s in "FG"}
        self.top = np.zeros((64, 64), np.int64)
        self.top_by = collections.Counter()                    # (the owner's kind, bank): pixels x ticks on lines 0-45
        self.low_by = {s: collections.Counter() for s in "FG"} # (the ENTAB name, bank, entry) from line 184 on
        self.count, self.new, self.at = collections.Counter(), collections.Counter(), {}
        self.ticks = 0
        seen, cams, grid, robots = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
        in_fight = {a: b for a, b in zip(range(bk.at_of["SOL"], bk.at_of["SOL"] + 16), bk.named["SOLF"])}
        for name in C.runs(runs or RUNS):
            m = ST.Moments(name)
            before = set()
            for t in sorted(m.run.ticks):
                if t not in m.run.own or t not in m.run.trace:
                    continue
                s = m.state(t)
                self.ticks += 1
                cx, cy = s["cam"]
                st = "G" if s["fight"] and cy < WALK_CY else "F"
                cams[(st, cx, cy)] += 1
                for kind, x, y, f in s["grid"]:
                    grid[(st, kind, f, y - cy - J.WIN0)] += -32 < x - cx < 288
                for q in s["robots"]:
                    robots[(st, q[2] - cy - J.WIN0)] += 1
                now = set()
                for (n, x, y, fl), ow in zip(s["objs"], s["owners"]):
                    r = in_fight[n] if st == "G" and n in in_fight else self.number(n)
                    self.count[n] += 1
                    lo, hi = self.at.get(n, (9999, 0))
                    self.at[n] = (min(lo, cy), max(hi, cy))
                    assert r is not None, (name, t, n)
                    now.add(r)
                    if -80 < x - cx < 336:
                        seen[(st, n, self.themselves(n, r, y - cy - J.WIN0), y - cy - J.WIN0, fl & 1, ow == "r")] += 1
                for r in now - before:
                    self.new[r] += 1
                before = now
        for (st, n, r, yl, green, his), c in seen.items():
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
                        if a + j < 64:
                            self.top[a + j, 16 * b:16 * b + 16] += c * h
                        if a + j < TUR[0]:
                            self.top_by[(who, b)] += c * int(h.sum())
                        if a + j >= 184:
                            for e in np.flatnonzero(h):
                                self.low_by[st][(who, b, int(e))] += c * int(h[e])
        self.cams, self.robots = cams, robots
        for (st, cx, cy) in cams:                               # layer B: 1,000 a camera; and every entry of it that stands on the lines
            q = fit["B"][cy + J.WIN0:cy + J.WIN0 + J.WINH, cx:cx + 256]
            for e in range(1, 16):
                self.use[st][(q == e).any(1), e] += 1000
        for (st, kind, f, yl), c in grid.items():               # layer A's things of the walk: bank 1
            typ = next(k for k, v in layers["gridbox"].items() if v[0] == kind)
            _, w, h, dx, dy = layers["gridbox"][typ]
            img = np.stack(layers["patW"])[layers["grid"][typ][f]].transpose(0, 2, 1, 3).reshape(8 * h, 8 * w)
            for j in range(8 * h):
                if 0 <= yl + dy + j < J.WINH:
                    b = np.bincount(img[j], minlength=16)
                    self.use[st][yl + dy + j, 16:32] += c * b
        last = robot_last(layers["robots"])
        for (st, yl), c in robots.items():                      # the robots: bank 3's entries, each from their first line to its last, hit or not
            for e in range(1, 16):
                self.use[st][max(0, yl - 119):max(0, min(J.WINH, yl + last[e] + 1)), 48 + e] += c
        self.last = last
        for u in self.use.values():
            u[:, [0, 16, 32, 48]] = 0

    def themselves(self, n, r, yl):
        """The record that a turret has at this place: its own, or TURTOP's on the HUD's lines."""
        a = self.bk.at_of["TURRET"]
        if isinstance(n, str) or not a <= n < a + 7:
            return r
        px, bank, fl, ox, oy = self.bk.recs[r][0]
        return r if TUR[0] <= yl + oy and yl + oy + 15 <= TUR[1] else self.bk.named["TURTOP"][n - a]

    def name(self, n):
        if isinstance(n, str):
            return n.split("+")[0]
        for t, q in self.bk.sets.items():
            if q["at"] <= n < q["at"] + len(q["tab"]):
                return f"{t:02X}"
        return next((k for k, a in sorted(self.bk.at_of.items(), key=lambda q: -q[1]) if a <= n < a + len(self.bk.named[k])), str(n))

    def number(self, n):
        if isinstance(n, str):
            t, i = n.split("+")
            return self.bk.named[t][int(i)]
        return self.bk.ent[n]


def robot_last(R):
    """The last line, from a robot's place, that shows each of its bank's entries, plain or hit, in any picture."""
    out, pens, green = [-999] * 16, R["col"]["pens"], R["col"]["green"]
    for k, img in RB.pictures().items():
        e = pens[img]
        for y in np.flatnonzero(img.any(1)):
            for v in np.unique(e[y][e[y] > 0]).tolist():
                for q in (v, int(green[v])):
                    out[q] = max(out[q], int(y) - RB.OY)
    return out


def mid(play, fb, late, room):
    """MID's runs: what the top group's lines had of banks 2 and 1, back in the play's colours, an entry a line from line 33 on, in the order that
    leaves the fewest of the play's pixels in the HUD's; of the best the one that has the dome robots' entry back first, then the turrets'. late:
    bank 1 from the first lift on. Returns the runs, the pixels x ticks left, the first lines on which a turret and a dome robot may be themselves."""
    tur = {int(e) for r in play.bk.named["TURRET"] for px, b, *_ in play.bk.recs[r] for e in np.unique(px[px > 0])}
    base = [(2, (1, 2, 3)), (2, (5, 6)), (2, (9, 10, 11)), (2, (13, 14, 15))] + [(1, (e,)) for e in BLUES.values()]
    assert 1 + sum(2 + 3 * len(g) for _, g in base) <= room
    best = None
    for order in itertools.permutations(base):
        k, cost, own, dome = 0, 0, 0, 0
        for b, g in order:
            for e in g:
                cost += int(play.top[H4.MID_LINE:H4.MID_LINE + 1 + k, 16 * b + e].sum())
                own = k if b == 2 and e in tur else own
                dome = k if (b, e) == (1, 4) else dome
                k += 1
        if best is None or (cost, own + dome) < best[0]:
            best = ((cost, own + dome), order, own, dome)
    (cost, _), order, own, dome = best
    bank = {1: late, 2: fb[2]}
    line = H4.MID_LINE + 1 + own + LATE
    assert line <= TUR[0], line
    return [(b, g[0], [[int(v) for v in bank[b][e]] for e in g]) for b, g in order], cost, line, H4.MID_LINE + 1 + dome + LATE


LATE = 2                                                       # an interrupt that waits is a line or two late


def low(play, out, low1, fb, robots):
    """The bottom group: F (POWER alone, its bar blue), G (the fight: POWER and ENEMY, all thirteen pens), Fred (F with the red bar). F and Fred have
    pens for ENEMY too, for in the fight they hold from camera y WALK_CY on down: bank 1's reds that no scene changes, as the cells' part 1 (Fred
    shows ENEMY's bar in POWER's own five, which are the arcade's reds then). robots: bank 3's colours in the fight."""
    pens = M3.pens_of_low(low1)
    pad_w = (1, 1, [int(v) for v in fb[1][1]], [int(v) for v in fb[1][2]])                 # a write that changes nothing (and the next entry's)
    res, pad = {}, 13 - len(H5.BAR_ENT)
    for name, pen in (("F", lambda p: p), ("Fred", lambda p: H5.RED_OF[p])):
        ent = {p: (2, e) for p, e in H5.LETTER_ENT.items()}
        red = lambda p: (1, S.FIRE[int(V.nearest(V.shown(np.array(pens[p]))[None], np.asarray(fb[1])[list(S.FIRE)])[0])])        # noqa: E731
        ent[H4.ENEMY_PEN] = red(H4.ENEMY_PEN)
        for p, e in H5.BAR_ENT.items():
            ent[p] = (2, e)
            ent[H5.RED_OF[p]] = (2, e) if name == "Fred" else red(H5.RED_OF[p])
        writes = [pad_w[:3]] * pad + [(2, e, list(pens[pen(p)])) for p, e in H5.BAR_ENT.items()]
        for k, p in enumerate(H5.BAR_ENT):
            assert M3.LOW_LINE + 3 + pad + k <= min(H4.FIRST[p], H4.FIRST[H5.RED_OF[p]]), (name, p)
        res[name] = H5._res(writes, ent, (2, 1), 0, play.use["F"], [4], pad)
    res["G"] = fight_low(play.use["G"], pens, pad_w, robots)
    inc = ["; build/v9k/r8/r8low.inc: generated by tools/v9k/oc3/oc3_hud.py: round 8's bottom HUD group in the form of round 5's n3low.inc: the walk (0),",
           "; the fight (1: ENEMY's letters and bar with POWER's, from the robots' layer on, while the camera's y is under N8_FIGHT_CY) and the walk's with",
           "; the red bar (R8LOW_RED: in the walk's place while POWER is under 8 points; its cells are the walk's). No stretch goes by the camera's x:",
           "; r8low_from has no use but its form's",
           f"R8LOW_N: equ {len(STRETCHES) - 1}                    ; the stretches", f"R8LOW_RED: equ {STRETCHES.index('Fred')}                  ; the red run's number in r8low_run",
           "r8low_run:                      ; each one's LOW run (its address)", "        dw " + ",".join(f"r8low_l{s}" for s in STRETCHES),
           "r8low_pb:                       ; each one's cell banks: part 0, part 1",
           "        db " + ",".join(f"{res[s]['banks'][0]},{res[s]['banks'][1]}" for s in STRETCHES), "r8low_from:", "        dw 0,7FFFh"]
    for s in STRETCHES:
        rb = M3.run_bytes(res[s]["runs"])
        assert len(rb) <= M3.LOW_MAX, (s, len(rb))
        inc += [f"r8low_l{s}:".ljust(32) + f"; {s}: {len(rb)} B, " + " ".join(f"{b}:{e}" for b, e, _ in res[s]["writes"]), "        db " + ",".join(str(v) for v in rb)]
    inc += ["        ds (64 - ($ & 63)) & 63, 0", "r8low_nib:                      ; per stretch 64 B: part 0 high, low, part 1 high, low (pen -> entry)"]
    for s in STRETCHES:
        inc += ["        db " + ",".join(str(v) for v in t) for t in res[s]["nib"]]
    (out / "r8low.inc").write_text("\n".join(inc) + "\n")
    (out / "r8low.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


SPARE = 3                                                      # the lines between a write of LOW and the first that shows its colour, as every other round's bands have them


def fight_low(use, pens, pad_w, robots):
    """The fight's run: all thirteen pens in bank 3, whose entries the robots' feet show down to line 188. In force from line 184 + k on, k with the two
    pads counted, and SPARE lines or more before the first that shows it: the three entries that the feet leave first go first, the rest in the fewest
    runs. (oc2b) Twelve are written: from line 187 on, the first that the feet leave free, one a line, all thirteen would leave two lines for ENEMY's
    pink, and an interrupt of the V9958 that comes right before the band holds it back for as many (tools/v9k/oc2b/r8band.py). So the pen that is
    nearest one of the robots' own colours, the grey of the letters' edges, takes that one as it stands: a level of 31 darker."""
    last = {e: int(np.flatnonzero(use[:, 48 + e]).max()) if use[:, 48 + e].any() else -1 for e in range(1, 16)}
    _, own, stays = min((int(np.abs(np.subtract(robots[e], pens[p])).max()), p, e) for p in H4.FIRST for e in range(1, 16) if min(pens[p]) >= 4)
    assert np.abs(np.subtract(robots[stays], pens[own])).max() <= 1, (own, stays)
    order = [p for p in sorted(H4.FIRST, key=lambda p: (H4.FIRST[p], p)) if p != own]
    at = lambda k: M3.LOW_LINE + 1 + ROOM_PADS + k                                                                  # noqa: E731
    best, free = None, [e for e in range(1, 16) if e != stays]
    for head in itertools.permutations(free, 3):
        if any(last[e] >= at(k) for k, e in enumerate(head)):
            continue
        rest = [e for e in free if e not in head]
        for drop in itertools.combinations(rest, len(rest) + 3 - len(order)):
            es = [e for e in rest if e not in drop]
            es = [e for e in es if e > head[-1]] + [e for e in es if e < head[-1]]                        # (on from the head's last)
            seq = list(head) + es
            if any(last[e] >= at(k) for k, e in enumerate(seq)):
                continue
            n = 1 + sum(b != a + 1 for a, b in zip(seq, seq[1:]))
            if best is None or n < best[0]:
                best = (n, seq)
    assert best, ("no order leaves the robots' feet alone", last)
    seq = best[1]
    ent = {p: (3, e) for p, e in zip(order, seq)}
    ent[own] = (3, stays)
    assert all(at(k) + SPARE <= H4.FIRST[p] for k, p in enumerate(order))
    b1 = [pad_w, (1, 2, pad_w[3])]
    writes = [w[:3] for w in b1[:ROOM_PADS]] + [(3, e, list(pens[p])) for p, e in zip(order, seq)]
    return H5._res(writes, ent, (3, 3), 0, use, [], ROOM_PADS)


def icon_inc(out):
    """r8hud.inc: weapon 3's HUD icon, round 4's bytes under round 8's names (the arcade's text palettes are the same)."""
    s = (C.G4 / "jy3hud.inc").read_text()
    a = "build/v9k/game4/jy3hud.inc: generated by tools/v9k/jy3/jy3_hud.py: weapon 3's HUD icon on map 4"
    assert a in s
    s = s.replace(a, "build/v9k/r8/r8hud.inc: round 4's jy3hud.inc (tools/v9k/jy3/jy3_hud.py) under round 8's names: weapon 3's HUD icon")
    (out / "r8hud.inc").write_text(s.replace("M4_WP", "N8_WP").replace("m4_wp", "n8_wp"))


RUNS = C.ALL + ("n8w", "n8w3", "n8d1", "n8d2", "n8d3", "n8d4", "n8d5", "n8d6", "n8go", "n8o")

if __name__ == "__main__":
    import oc3_bank0 as B0
    import oc3_layers as LY
    f = B0.fit()
    b = S.place(S.build(f))
    L = LY.build(f, b)
    ST.prepare(b)
    p = Play(b, f, L)
    print("ticks", p.ticks, "numbers shown", len(p.count), "records", len(p.new))
    for s in "FG":
        u = p.use[s]
        for k in range(1, 4):
            print(s, k, "last line by entry:", " ".join(f"{e}:{int(np.nonzero(u[:, 16 * k + e])[0].max()) if u[:, 16 * k + e].any() else -1}" for e in range(1, 16)))
        print("   pixels x ticks from line 192 in bank 2:", {e: int(u[192:, 32 + e].sum()) for e in range(1, 16) if u[192:, 32 + e].any()})
        print("   BAR_ENT by whom, from line 184:", {k: v for k, v in p.low_by[s].items() if k[1] == 2 and k[2] in H5.NOT_BELOW})
        print("   bank 3 by whom, from line 184:", {k: v for k, v in collections.Counter((q[0], q[1]) for q in p.low_by[s].elements() if q[1] == 3).items()} if s == "G" else "")
    print("on lines 0-45 by whom and bank:", dict(p.top_by))
    fb, late = S.banks_of(b, 0), S.banks_of(b, 1)[1]
    runs_, cost_, line_, dome_ = mid(p, fb, late, 52)
    print("MID", [(q, e, len(c)) for q, e, c in runs_], "pixels x ticks left", cost_, "a turret itself from line", line_, "a dome robot from", dome_)
    import mkv9map2 as M2
    E1, h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
    tmp_ = C.WORK / "oc3_runs/lowtry"
    tmp_.mkdir(exist_ok=True)
    r = low(p, tmp_, M2.runs_of(h1, E1["V9_SW_LOW"], E1["V9_SW_CAR"]), fb)
    for s in STRETCHES:
        print(s, {k: r[s][k] for k in ("banks", "ent", "lines", "slack", "least_slack", "cost", "black")})
