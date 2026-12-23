#!/usr/bin/env python3
"""r7pix.py PREFIX RUN... (om2b, 2026-12-22): round 7's own pictures against om3's model, dot by dot.

    r7pix.py PREFIX RUN... [--from A] [--to B] [--step N] [--noise N] [--opl 0|1] [--gate] [--die] [--bad OUT.png] [--show N] [--arcade]
        RUN: a MAME run of step om1's ($JY_RUNS), played in the small machine (tools/v9k/sim) by its own keys (tools/v9k/om4/r7cmp.py play); --step: every N-th
        picture is drawn by the model, the table of every one is looked at; --bad: a sheet of the first pictures that differ (the machine, the model, where);
        --arcade: beside it the model's picture of MAME's own tick: how many of the ROM's are equal to it in every dot, and the two lists one by one

For every picture the ROM builds: the list that the rules' bytes ask for, by om3's numbers (build/archive/om3/format.md), front to back, written here anew, not
taken from what the engine drew: its pieces against the sprite table, each entry's place, cell and bank, in order, none missing, none too many; and every dot of
the V9990's frames that show it (the small machine draws them line by line, with the palette's bands as they were written) against the model's picture
(tools/v9k/om3/v9pic7.py) of that list, its camera and the HUD's characters made from the rules' bytes. A line's sprites past the 16th are lost in both.
As a module: Check(prefix).play(run, ...) -> self; .res = [(picture, tick, camera, dots that differ, entries that differ)]."""
import argparse
import collections
import ctypes as C
import os
import re
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "om4"), str(HERE.parent / "om3"), str(HERE.parent / "om1"), str(HERE.parent / "nf4"), str(HERE.parent / "jy4"), str(HERE.parent / "sim")]
import n4chk  # noqa: E402
import j4chk  # noqa: E402
import r7cmp  # noqa: E402
import v9pic7  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402

SEG, RULES = 9, 15                                              # msx/v9k/v9boot.asm R4_SEG: page 0 while a picture is built; msx/v9k/v9ram4.inc R4_RUL: while a tick runs
CX0, CX1 = 256, 1536
TANK = 6                                                        # the gun kind of the flamethrower's men
FIXED = ((535, 383), (439, 351), (583, 383), (727, 479), (743, 479), (759, 479), (1031, 335), (1095, 335), (1159, 335), (1383, 335), (1431, 335), (1479, 335), (1543, 335))
SPIKES = (3, 4, 5)                                              # the arcade's fixed fighters by record: the spikes $17, the others the turrets $1F
LIGHTS = ((1047, 775, 4), (1247, 959, 0), (1423, 1135, 0))      # $1B on the bridge, y 431: x, the camera as it comes (measured), its first picture past N7_BOX
P0 = 0x10000                                                    # the place of the crowd's second run of slots (RULES' page 0) in Pic.m


class Slots:
    """The arcade's object table followed on the port's own bytes, a picture at a time: the lowest 8 of its 30 slots. A new object takes the first free slot; the first slot is drawn
    first, furthest behind. In a tick: the spawner's new ones (the scenery, the robots, the fixed fighters, the men; in the round's first tick the car, a man, a turret, the men, a
    turret), then whoever has ended frees its slot, then the grenades and explosions that came. A grenade that burst keeps its slot 2 ticks more. Whoever holds a slot before the
    boss's as he is made stands behind him (back: the men's blocks, the robots 0 and 1; None: everybody, no low slot being free)."""
    SCENE = ((295, 0, 424), (983, 656, 1496), (1495, 1167, 9999), (1047, 775, 1176), (1247, 960, 1375), (1423, 1136, 9999))       # x; it is there from one camera x to another

    def __init__(self, c):
        self.c, self.held, self.known, self.far, self.first, self.made, self.back = c, [None] * 8, set(), 0, True, False, ()

    def there(self, p):
        """{who is there: his x}, in the spawner's order"""
        L, c = self.c.L, self.c
        self.far, out = max(self.far, p.w(L["cam_x"]) + 256), {}
        for i, (x, a, b) in enumerate(self.SCENE):
            if a <= self.far < b:
                out["scene", i] = x
        for i in range(2):
            if p.b(L["RBM_AT"] + 2 * (L["SL_LEN"] - 1) + i):
                out["robot", i] = 0
        for r in sorted(range(len(FIXED)), key=lambda r: r == 9):
            if r == 9:
                for a in c.slots():
                    if p.b(a):
                        out["man", a] = 0
            if 0 < p.b(L["FF_ST"] + r) <= L["FF_SLOTS"]:
                out["fixed", r] = 0
        for i in range(20):
            if p.b(L["eb_tab"] + 16 * i) >= 64:
                out["grenade", i] = 0
        for i in range(8):
            if p.b(L["EX7"] + 8 * i):
                out["explosion", i] = p.w(L["EX7"] + 8 * i + 2)
        return out

    def step(self, p):
        if self.made:
            return
        now = self.there(p)
        new = [k for k in now if k not in self.known]
        men = [k for k in new if k[0] == "man"]
        if self.first and men:
            head = [("scene", 0)] + men[:1] + [("fixed", 0)] + men[1:] + [("fixed", 1)]
            new, self.first = [k for k in head if k in new] + [k for k in new if k not in head], False
        late = [k for k in new if k[0] in ("grenade", "explosion")]
        self.known = set(now)
        for k in new:
            if k not in late:
                self.take(k)
        if p.b(self.c.L["ED_PH"]) == 2:
            self.made = True
            mine = self.held.index(None) if None in self.held else None
            self.back = None if mine is None else {k[1] for k, _ in self.held[:mine] if k and k[0] in ("man", "robot")}
            return
        for i, h in enumerate(self.held):
            if h is None or h[0] in now:
                continue
            if h[0] is not None:                                # (its end)
                k, h[0] = h[0], None
                if k[0] == "grenade":
                    x = p.w(self.c.L["eb_tab"] + 16 * k[1] + 3)
                    h[1] = 2 * any(abs(now[q] - x) <= 8 for q in late if q[0] == "explosion")
            else:
                h[1] -= 1
            if not h[1]:
                self.held[i] = None
        for k in late:
            self.take(k)

    def take(self, k):
        if None in self.held:
            self.held[self.held.index(None)] = [k, 0]

    def bytes(self):
        """as the ROM has them (msx/v9k/v9boss7.asm b7_lw)"""
        men = self.c.slots()
        at = {"scene": 0, "robot": 9, "fixed": 11, "grenade": 52, "explosion": 72}
        return bytes(0 if h is None else 0xF0 + h[1] if h[0] is None else 1 + (24 + men.index(h[0][1]) if h[0][0] == "man" else at[h[0][0]] + h[0][1]) for h in self.held)


class Data(v9pic7.Data):
    """The model with the lives of the state (its own are the arcade's 1UP's place, always 2) and TIME's red pen under 0:30."""
    lives = 2

    def glyph(self, name):
        if name == "GL_TOP_0032":
            name = f"GL_TOP_003{self.lives}"
        elif name.startswith("GL_TOP_90"):
            name = "GL_TOP_00" + name[-2:]
        return super().glyph(name)

    def colours(self, state, hud=True):
        out = super().colours(state, hud)
        if hud and state.get("red"):
            e, at = self.e, 1
            for b, e0, cols in self.run("V9_SW_BLANK", "V9_SW_MID"):
                k = e["V9_TCOL"] - at - 3
                if 0 <= k < 3 * len(cols):
                    col = out[: self.o["N7_BL_MID"], 16 * b + e0 + k // 3]
                    col[:, 1:] = [e["V9_TRED"] & 255, e["V9_TRED"] >> 8]
                at += 2 + 3 * len(cols)
        return out


class Pic:
    """The memory as a picture's drawing starts (m, b, w) and as it is shown (e: segment 9's)."""

    def __init__(self, n, tick, page3, seg, rules):
        self.n, self.tick, self.p3, self.s, self.r, self.end = n, tick, page3, seg, rules, None

    def m(self, a, n=1):
        return (self.r[a - P0:a - P0 + n] if a >= P0 else self.p3[a - 0xC000:a - 0xC000 + n] if a >= 0xC000 else self.s[a:a + n])

    def e(self, a, n=1):
        return self.end[a:a + n]

    def b(self, a):
        return self.m(a)[0]

    def w(self, a):
        return int.from_bytes(self.m(a, 2), "little")


class Check(n4chk.Check):
    each = ()

    def __init__(self, prefix):
        self.prefix = str(prefix)
        self.build = Build(self.prefix)
        self.L = dict(self.build.g)
        self.L.update({k: v for k, v in j4chk.labels(self.prefix).items() if k not in self.L})
        self.d = Data()
        self.testid = str(self.L["V9_TESTID"])
        self.o, self.e = self.d.o, self.d.e
        self.spoil, self.crate, self.hooks, self.c6, self.closing = None, {}, False, None, False
        h, at = Path(f"{self.prefix}.rom").read_bytes()[self.L["V9H7_BANK"] * 8192:], self.e["V9_ETYPE"]       # (the ROM's own: tools/v9k/om2/mkv9p7.py sets $02's flash in it)
        self.ety = {t: (h[at + 4 * t] | h[at + 4 * t + 1] << 8, h[at + 4 * t + 2], h[at + 4 * t + 3]) for t in range(64)}
        self.lift = [j4chk.s8(int(v) & 255) for v in v9pic7.asm_words((HERE.parents[2] / "build/rom/T5_m4_lift.inc").read_text(), "m4_lift")]
        self.en = {k: self.L[f"en_{k}"] - self.L["en_on"] for k in ("type", "x", "y", "frame", "face", "hid", "pal", "flash", "f1e", "land", "dead", "act")}
        self.err, self.first = collections.Counter(), {}
        self.seen = collections.Counter()
        self.hurt9 = j4chk.labels_inc(HERE.parents[2] / "build/rom/far31x.inc")["hurt9"]
        self.X = j4chk.labels_inc(HERE.parents[2] / "build/rom/far31x.inc")
        self.born = {}

    # --- the list, front first: [number, x, y, flags 1 green]
    def slots(self):
        L, n = self.L, self.L["SL_LEN"]
        return [L["sl_blk"] + n * i for i in range(2)] + [L["fo_blk"] + n * i for i in range(5)] + [L["XS7_A"] + n * i for i in range(9)] \
            + [P0 + L["XS_BB"] + n * i for i in range(6)] + [L["XS7_B"] + n * i for i in range(6)]

    def objects(self, p):
        L, o, e, E = self.L, self.o, self.e, self.en
        N = lambda n: o["N7_" + n]                                                                           # noqa: E731
        out, self.said = [], {}                                 # (said: what stands where in it, but the men of the crowd and RoboCop)

        def put(what, n, x, y, fl=0):
            self.seen[what] += 1
            self.said[len(out)] = what
            out.append([n, x, y, fl])
        for i in range(7, -1, -1):                              # the explosions: in front of the flights
            a = L["EX7"] + 8 * i
            if 1 <= p.b(a) <= 6:
                put("explosion", self.ety[0x0E][0] + 6 * (p.b(a) - 1), p.w(a + 2), p.w(a + 4))
        self.ncov = len(out)
        kinds = p.m(L["shot_kind3"], 32)                        # his shots: weapons 0 and 1, then 2 and 3
        special = []
        for i in range(L["NSHOTS"]):
            a = L["shots"] + L["SHOT_LEN"] * i
            c, x, y = p.b(a), p.w(a + 2), p.w(a + 5)
            if c == 0xFF:
                continue
            if 8 <= c < 16:
                special.append(("weapon 2", N("W2") + 2 * (c - 8), x, y))
            elif 48 <= c < 64:
                special.append(("weapon 3", N("W3") + 6 * (c - 48) + min(p.b(a + 7) >> 1, 5), x, y))
            elif kinds[c & 31] < 5:
                put("weapon 1" if c >= 16 else "weapon 0", e["V9_W1_BASE"] + c - 16 if 16 <= c < 32 else e["V9_SH_BASE"] + kinds[c & 31], x, y)
        if p.b(L["pk_f"]) >= 0xC0:                              # a shot spent in this tick, at its last place
            c = p.b(L["sk_c"])
            put("weapon 1 spent" if c >= 16 else "weapon 0 spent", e["V9_W1_BASE"] + c - 16 if c >= 16 else e["V9_SH_BASE"] + kinds[c], p.w(L["pk_x"]), p.w(L["pk_y"]))
        for q in special:
            put(*q)
        tk, gren = p.b(L["cr_tk"]), []
        for i in reversed(range(20)):                           # the enemies' bullets, the last slot first: its muzzle flash, then the bullet, or its spark
            a = L["eb_tab"] + 16 * i
            t, d, x, y, sp = p.b(a), p.b(a + 1), p.w(a + 3), p.w(a + 6), p.b(a + 12)
            if not t:
                continue
            if t >= 64:                                         # (msx/v9k/v9ram7.inc GR_FLY, GR_ROLL: a grenade, its picture in +1)
                if 16 <= d < 20 and not sp:
                    gren.insert(0, [e["V9_GR_BASE"] + d - 16, x, y + 7, 0])
                continue
            if t in (3, 5, 6):
                self.fire(p, i, a, t, d, x, y, sp, tk, put)
                continue
            if t >= 7:
                self.boss_fire(p, i, t, d, x, y, sp, tk, put)
                continue
            if sp:
                put("spark", N("SPARK") + (5 <= d <= 8), x, y)
                continue
            if d >= 16:
                continue
            m = p.b(a + 13)
            if m < 2:
                vx, vy = j4chk.s16(p.w(a + 8)), j4chk.s16(p.w(a + 10))
                fx = int.from_bytes(p.m(a + 2, 3), "little") - (m + 1) * vx >> 8
                fy = int.from_bytes(p.m(a + 5, 3), "little") - (m + 1) * vy >> 8
                put("flash", e["V9_EBF_BASE"] + d, fx, fy)
            put("bullet", e["V9_EBD_BASE"] + d, x, y)
        v = p.b(L["pk_vis"])                                    # his punch's spark
        if v & 0x20 and not p.b(L["pk_f"]) & 0x80:              # or that of a shot that flew up: upside down
            put("spark up", N("SPARK") + 2, p.w(L["pk_x"]) - 1, p.w(L["pk_y"]) - 1)
        elif v:
            x, y = p.w(L["pk_x"]), p.w(L["pk_y"])
            if v & 8:
                q = p.m(L["shot_vel3"] + 4 * p.b(L["sk_c"]), 4)
                x, y = x + j4chk.s8(q[1]), y + j4chk.s8(q[3])
            put("punch", e["V9_EB_BASE"] + 8, x, y)
        for a in (L["DBM_S0"], L["DBM_S1"], L["DBM_S2"], L["DBM_S3"]):          # the robots' bombs: in flight, in the tick of the burst's start (on the ground its place is 24 higher by then), in it
            if p.b(a) != L["DBM_T"]:
                continue
            if p.b(L["J7_SQ"]) & 3:                             # (unseen while the shots wait: he draws his gun or puts it away)
                self.seen["bomb unseen"] += 1
                continue
            x, y, calls, w = p.w(a + 3), p.w(a + 6), p.b(a + 10), p.b(a + 11)
            if w & 0x80 and calls:
                put("bomb's burst", self.ety[0x0E][0] + 6 * (calls >> 2) + 1, x - 1, y + 23)
            else:
                put("bomb", N("BOMB") + (w >> 1 & 1), x, y + (24 if w & 0x80 and not w & 0x40 else 0))
        self.groups = [[0, self.ncov], None, [self.ncov, len(out)]]                                          # (what gives way: gives_way)
        self.seen["RoboCop"] += len(me := self.robocop(p)) > 0
        out += me
        self.groups[1] = [len(out), len(out) + len(gren)]
        for q in gren:
            put("grenade", *q)
        for r in SPIKES:
            if f := self.fixed(p, r):
                put("spike", N("SPIKE") + f - 1, *FIXED[r])
        for (x, at, first), k in zip(LIGHTS, p.light):
            if k is not None:
                put("light" if first else "dial", N("BOX") + first + k, x, 431)
        behind = self.seats.back if self.boss(p) else ()        # (None: everybody)
        self.back_at = len(out) if behind is None else None     # the list's first object behind him
        behind = behind or ()
        live = [a for a in self.slots() if p.b(a) and not p.b(a + E["hid"])]
        seen = []

        def men(who):
            for a in who:
                t = p.b(a + E["type"])
                q = bytes(p.m(a + E["type"], E["face"] - E["type"] + 1)) + bytes(p.m(a + E["pal"], E["f1e"] - E["pal"] + 1))
                if p.b(a + E["dead"]) and q in seen:                # (msx/v9k/v9r5.asm m4_vis: a dead man in another's very picture and place)
                    continue
                seen.append(q)
                if t in (1, 2) and p.b(a + E["f1e"]) == TANK:       # the flamethrower's men
                    g = 1 if p.b(a + E["flash"]) else 0
                    put(f"flamethrower ${t:02X}" + " green" * g, N(f"TANK{t}") + 2 * (p.b(a + E["frame"]) - 1) + (p.b(a + E["face"]) & 1), p.w(a + E["x"]), p.w(a + E["y"]), g)
                else:
                    self.seen["gun kind 6 of another type"] += p.b(a + E["f1e"]) == TANK
                    self.man(p, a, out)
        men([a for a in live if a not in behind])
        for r in range(len(FIXED)):
            if r not in SPIKES and (f := self.fixed(p, r)):
                put("turret" + " green" * p.hit[r], N("TURRET") + f - 1, *FIXED[r], int(p.hit[r]))
        n = L["SL_LEN"] - 1

        def robots(who):
            for i in who:                                       # the robots: a block of a slot's bytes from its type on, their first bytes behind the two
                a = L["RBM_AT"] - 1 + n * i
                if p.b(L["RBM_AT"] + 2 * n + i) and not p.b(a + E["hid"]):
                    g, x, y, k = int(p.b(a + E["flash"]) == 1), p.w(a + E["x"]), p.w(a + E["y"]), p.b(a + E["f1e"])
                    if 9 <= k < 13:
                        put("robot's fire" + " green" * g, N("RFIRE") + k - 9, x, y, g)
                    if 1 <= p.b(a + E["frame"]) <= 9:
                        put("robot" + " green" * g, N("ROBOT") + p.b(a + E["frame"]) - 1, x, y, g)
        robots([i for i in (0, 1) if i not in behind])
        if p.w(L["cam_x"]) + 256 < 336:
            put("car", N("CAR") + (p.b(L["an_phase"]) & 3), 295, 479)
        if self.back_at is None:
            self.back_at = len(out)
        men([a for a in live if a in behind])
        robots([i for i in (0, 1) if i in behind])
        for q in self.solids(p):
            put("solid", *q)
        return out

    def fixed(self, p, r):
        """a fixed fighter's picture, 1 on; 0: none (waiting, gone, down)"""
        L, s = self.L, p.b(self.L["FF_ST"] + r)
        return p.b(L["FF_S"] + L["FF_LEN"] * (s - 1) + 3) if 0 < s <= L["FF_SLOTS"] else 0

    def watch(self, p):
        """What the rules' bytes tell only by the pictures before: at every picture, in order. The turrets' hits: green in the tick of a hit that leaves it alive and the next one. The
        lights' steps: each from its second picture on, 5 ticks each (not those in which he draws his gun), from the picture that finds the camera at its trigger."""
        L = self.L
        p.hit = [False] * len(FIXED)
        for r in range(len(FIXED)):
            if not self.fixed(p, r) or r in SPIKES:
                continue
            e = p.b(L["FF_S"] + L["FF_LEN"] * (p.b(L["FF_ST"] + r) - 1) + 4)
            if e < self.energy.get(r, 0):
                self.struck[r] = p.tick
            self.energy[r] = e
            p.hit[r] = 0 <= p.tick - self.struck.get(r, -9) < 2
        self.clock, self.at = self.clock + (0 if p.b(L["r_seq"]) & 3 else p.tick - self.at), p.tick
        p.light = []
        for i, (x, at, first) in enumerate(LIGHTS):
            if p.w(L["cam_x"]) + 256 < at:
                self.came.pop(i, None)
                p.light.append(None)
            else:
                p.light.append(((self.clock - self.came.setdefault(i, self.clock)) // 5 + 1) % 4)
        self.births(p)
        self.seats.step(p)
        p.seats = self.seats.bytes()

    def births(self, p):
        """The fireballs' ticks and first places, by their slots. +13 counts a shot's moves only to 2: under that it is new, and so is one that was not in the picture before."""
        was, tk, p.born = self.born, p.b(self.L["cr_tk"]), {}
        for i in range(20):
            a = self.L["eb_tab"] + 16 * i
            d, m = p.b(a + 1), p.b(a + 13)
            if p.b(a) not in (3, 7, 8) or p.b(a + 12) or d > 8 and p.b(a) != 7:
                continue
            vx, vy = (int.from_bytes(p.m(a + q, 2), "little", signed=True) for q in (8, 10))
            fx, fy = int.from_bytes(p.m(a + 2, 3), "little") - vx, int.from_bytes(p.m(a + 5, 3), "little") - vy
            if p.b(a) == 7:                                     # (the lob falls: each move's vy 64 more than the last)
                fy += 64 * m * (m + 1) // 2
            p.born[i] = was[i] if i in was and m >= 2 else (tk - m - 1 & 255, (fx - m * vx >> 8, fy - m * vy >> 8))
        self.born = p.born

    def fire(self, p, i, a, t, d, x, y, sp, tk, put):
        """An enemy's shot past the gunmen's bullets: the sniper's fireball (3), a turret's shell (5), a flame (6)."""
        N = lambda n: self.o["N7_" + n]                                                                      # noqa: E731
        if sp and t != 6:
            put("shell's spark" if t == 5 else "fireball's spark", N("SPARK") + (5 <= d <= 8), x, y)
        elif t == 5 and d < 16:
            put("shell", N("SHELL") + d, x, y)
        elif t == 6 and d < 9:
            put("flame", N("FLAME") + 6 * d + next(k for k, last in enumerate((4, 6, 8, 10, 12, 255)) if p.b(a + 14) <= last), x, y)
        elif t == 3 and d < 9:
            n = tk - p.born[i][0] & 255
            if n <= 4:
                put("fireball's flash", N("FBF" if n <= 2 else "FBF2") + d, *p.born[i][1])
            put("fireball", N("FB") + 6 * d + min(max(0, n - 2) // 3, 5), x, y)

    # --- the boss (om5b): layer A, his shots, who stands behind him
    def boss(self, p):
        """[x, y, facing, frame, flash] by his rules' bytes (msx/boss5.asm B5O), or None: from the tick after the one that makes him to his last explosion's. No flash with a window"""
        L = self.L
        o = L["tc_slot"] + 448
        if p.w(L["cam_x"]) + 256 != CX1 or p.b(L["ED_PH"]) != 2 or p.b(o + 59) == 0xFF or not 1 <= p.b(o + 4) <= 8:
            return None
        return [p.w(o), p.w(o + 2), p.b(o + 5) & 1, p.b(o + 4), int(p.b(o + 19) > 0 and not p.b(L["V9_HOLD"]) and not p.b(L["flow"]))]

    def boss_fire(self, p, i, t, d, x, y, sp, tk, put):
        """His shots: the lob (7, directions 11 and 13), the cannon's ball (8, directions 0 and 8: the sniper's pictures)."""
        N = lambda n: self.o["N7_" + n]                                                                      # noqa: E731
        if sp:
            put("lob's spark" if t == 7 else "cannon's spark", N("SPARK") + (5 <= d <= 8), x, y)
            return
        n, at = tk - p.born[i][0] & 255, p.born[i][1]
        if t == 7:
            if n <= 8:
                put("lob's flash", N("LOBF") + (n - 1) // 2 + 4 * (d == 11), at[0], at[1] + 2)
            put("lob", N("LOB") + (tk + 1 >> 1 & 1) + 2 * (d == 11), x, y)
        else:
            if n <= 4:
                put("cannon's flash", N("FBF" if n <= 2 else "FBF2") + d, *at)
            put("cannon", N("FB") + 6 * d + min(max(0, n - 2) // 3, 5), x, y)

    def hides(self, p):
        """(ck7a) whether he hides somebody: past the window's right edge, but for 7 columns of his box at the most (B7_EDG), what gives way on a full line gives way as without him"""
        b = self.boss(p)
        return bool(b) and -8 * self.o["N7_BW"] < b[0] + self.d.bdx[8 * b[2] + b[3] - 1] - p.w(self.L["cam_x"]) - 256 < 248

    def behind(self, objs):
        """which objects of the list stand behind him: the solids, and those before them that hold a slot before his in the arcade's table (Slots)"""
        return [i >= self.back_at for i in range(len(objs))]

    def robocop(self, p):
        L, o = self.L, self.o
        if p.b(L["r_invul"]) and p.n & 1 and not p.b(L["V9_HOLD"]):
            return []
        b = p.b(L["r_body"])
        green = 1 if p.b(self.hurt9) else 0
        x, y, left = p.w(L["rx"]), p.w(L["ry"]), p.b(L["r_left"]) & 1
        if b != 0xFF:
            return [[f"BODY+{(b - 0x1E) * 2 + left}", x, y, green]] if 0x1E <= b < 0x48 else []
        li, t = p.b(L["r_legs"]) - 0x0A, p.b(L["r_torso"])
        if not 0 <= li <= 10 or t not in j4chk.TORSOS:
            return []
        ti, fl = j4chk.TORSOS.index(t), p.b(L["r_flh"]) & 1
        if ti >= 6 and li < 8 and not p.b(L["r_aim"]):          # a punch while he aims up: legs $12 as the arcade's; "left" there is the torso a line lower, by the walk's phase
            self.seen["punch, the aim up"] += 1
            li, left = 8, li >> 1 & 1
        if p.b(L["wp_cur"]) == 3 and 1 <= ti <= 5:
            out = [[o["N7_BLAST"] + ti - 1, x, y + self.lift[li], green]] if fl else []
            return out + [[o["N7_ROBO3"] + (li * 5 + ti - 1) * 2 + left, x, y, green]]
        return [[f"ROBO+{((li * 9 + ti) * 2 + fl) * 2 + left}", x, y, green]]

    def solids(self, p):
        """The crates, what they hold and what lies in the open, with its label ($FE)."""
        L, o = self.L, self.o
        out = j4chk.Check.solids(self, p)
        who, tick = self.who, p.b(L["cr_tk"])
        for i in range(p.b(L["cr_jk"] + 1)):
            a = L["PAL_RAM"] + L["SDR_OBJ"] + 16 * i
            st = p.b(L["H_BLK"] + L["SDO_ST"] + i)
            mk = p.b(L["H_BLK"] + L["SDO_MK"] + i)
            if p.b(a + 1) == 1 and p.b(a + 2) == 0xFE and st and mk & 0x80 and not tick & 8 \
                    and not (p.b(L["H_BLK"] + L["SDO_PT"] + 2 * i + 1) & 0x80 and tick & 4):
                self.seen["label of the weapon in the open"] += 1
                at = sum(1 for k in who if k < i)
                out.insert(at, [o["M4_MARK"] + (mk & 7), p.w(a + L["SO_X"]), p.w(a + L["SO_Y"]), 0])
                who.insert(at, i)
        return out

    def covers(self, p, objs, cam, blink):
        """The flights' covering cells: one for each that a piece of somebody behind the flight touches, behind the explosions, in front of the rest."""
        new = []
        for k, (x0, x1) in enumerate(((674, 1040), (1185, 9999))):          # (the flights on the window: their 7 columns of 16 dots at x 929 and 1440)
            if not x0 <= cam[0] <= x1:
                continue
            cells, hit = self.d.cov[k], set()
            for n, x, y, fl in objs[self.ncov:]:
                for px, bank, bl, ox, oy in self.d.rec(self.d.number(n)):
                    if bl and not blink:
                        continue
                    if not (-15 <= x + ox - cam[0] <= 255 and -15 <= y + oy - cam[1] - 36 <= 211):
                        continue
                    for j, (cx, cy, no) in enumerate(cells):
                        if abs(cx - x - ox) < 16 and abs(cy - y - oy) < 16:
                            hit.add(j)
            new += [[self.o["N7_COVER"] + cells[j][2], cells[j][0], cells[j][1], 0] for j in sorted(hit)]
        self.seen["covering cells"] += len(new)
        objs[self.ncov:self.ncov] = new
        for g in self.groups[1:]:
            g[0], g[1] = g[0] + len(new), g[1] + len(new)
        return objs

    def tops(self, p, n):
        """the first lines of the table's first n entries, those off the window left out"""
        sat = np.frombuffer(bytes(p.e(0x3400, 4 * n)), np.uint8).reshape(-1, 4)
        return [(y + 1 & 255) - 256 * ((y + 1 & 255) >= 212) for y in sat[(sat[:, 3] & 0x10) == 0, 0].astype(int)]

    def gives_way(self, p, objs, cam, blink, tops=None):
        """(om4d; msx/v9k/v9mach7.asm m7_end) Where a line of the table has more than 16 sprites, the explosions, the grenades and the shots of both sides (their sparks, the
        robots' bombs) stand behind everything else, each group for itself when a piece of it stands on such a line, the shots last of all; before them the objects of
        self.each (round 8's dome robots' fires, tools/v9k/oc2b/r8pix.py), each for itself. TOPS: the first lines of a list longer than the table, whose shots go in any case"""
        n = np.zeros(272, int)
        for y in self.tops(p, p.e(0x3915)[0]) if tops is None else tops:
            n[y + 16:y + 32] += 1
        n = n[16:228]
        if bytes(p.e(self.X["LINECNT"], 212)) != bytes(n.astype(np.uint8)):
            self.bad("the lines' counts", p)
        if (n.max() <= 16 and tops is None) or self.hides(p):   # (while the boss hides somebody who stands behind him is last and stays last)
            return objs
        def on(o):
            return any((n[max(0, q[1]):max(0, q[1] + 16)] > 16).any() for q in self.pieces(o[0], o[1] - cam[0], o[2] - cam[1] - 36, blink))
        go = [i for i in self.each if on(objs[i])]              # (round 8's: before the others, each for itself)
        if go:
            self.seen["the robots' fire gives way"] += 1
        for name, (a, b) in zip(("the explosions", "the grenades", "the shots"), self.groups):
            if any(on(o) for o in objs[a:b]) or tops is not None and name == "the shots":
                self.seen[name + " give way"] += 1
                go += range(a, b)
        return [q for i, q in enumerate(objs) if i not in set(go)] + [objs[i] for i in go]

    def text(self, p):
        return n4chk.Check.text(self, p)

    # --- the table: (x, y, cell, bank) of each entry behind the HUD's against the list's pieces
    def table7(self, p, objs, cam, blink, nhud, back):
        ns = p.e(0x3915)[0]
        sat, key = p.e(0x3400, 500), struct.unpack("<256H", bytes(p.e(0x3100, 512)))
        real = []
        for i in range(nhud, ns):
            y, s, x, at = sat[4 * i:4 * i + 4]
            if at & 0x10:
                real.append(None)
                continue
            y, xx = y + 1 & 255, x + 256 * (at & 3)
            real.append((xx - 1024 if xx >= 512 else xx, y - 256 if y > 240 else y, 0xFFF if key[s] >= 0xFF00 else key[s] & 0xFFF, at >> 6 | (at & 0x20) >> 3))
        exp = []
        for i, (n, x, y, f) in enumerate(objs):
            for q in self.pieces(n, x - cam[0], y - cam[1] - 36, blink):
                green = f & 1
                up = q[3] == 2 and not green and q[1] < self.o["N7_TMAP_Y"] and self.d.his(n)
                exp.append((q[0], q[1], q[2], (2 if green else 1 if up else q[3]) + 4 * back[i], green or up, i))       # (+ 4: behind layer A)
        return [q for q in real if q], exp, ns

    def shows(self, p, q):
        """whether a piece of an object lies in the window"""
        return bool(list(self.pieces(q[0], q[1] - p.w(self.L["cam_x"]) - 256, q[2] - p.w(self.L["cam_y"]) - 36, p.n & 1)))

    def letters7(self, p, first, ns):
        """STAGE CLEAR's sprites' places (msx/v9k/v9text.asm sc_hud: the first behind the HUD's, whose cells are in no key's slot)"""
        if p.b(self.L["ED_PH"]) < 3:
            return []
        sat, key = p.e(0x3400, 500), struct.unpack("<256H", bytes(p.e(0x3100, 512)))
        return [(sat[4 * i + 2], sat[4 * i] + 1) for i in range(17, ns) if key[sat[4 * i + 1]] >= 0xFF00 and not sat[4 * i + 3] & 0x30 and sat[4 * i] + 1 in (92, 108)]

    # --- the play
    def begin(self, run, a, b, step, bad):
        self.run_name, self.res, self.sheet, self.arc = run, [], [], collections.Counter()
        self.pics, self.shown, self.buf, self.cap0, self.nwin = {}, [], None, None, []
        self.a, self.bb, self.step, self.nbad, self.tk, self.twice, self.cr = a, b, step, bad or 0, 0, 0, -1
        self.energy, self.struck, self.came, self.clock, self.at, self.new = {}, {}, {}, 0, 0, 10 ** 6
        self.seats = Slots(self)
        self.b7_lw = int(re.search(r"^b7_lw:\s+equ \$(\w+)", Path(self.prefix + ".far46.labels").read_text(), re.M)[1], 16)
        self.depth = collections.Counter()

    def course(self, mode, a=1, b=10 ** 6, step=1, noise=0, opl=0, bad=None, after=0.0, pilot=None, machine=None):
        """a course of tools/v9k/om2/r7pilot.py (the crowd's gate on, as it is played), or of another PILOT's, in a new machine or the one given, and AFTER seconds of what comes behind it"""
        from r7pilot import Course
        self.begin(mode, a, b, step, bad)
        self.arcm = None
        m = machine or Machine(self.build, opl, noise=noise)
        m.run(until=max(8.0, m.t))
        enter(m, 7)
        c = (pilot or Course)(m, mode, fill=mode != "idle")
        keys = c.step

        def tick():
            self.poke(m, c.n)
            return keys()
        c.step = tick
        self.lg = r7cmp.Log()
        c.play()

        def on(_):                                              # (the ticks go on when the course is over)
            self.tk += m.peek("st_map") == 5
            return False
        m.stop_at("tk_go", None, on)
        end = m.t + after
        while m.t < end:
            m.run(1.0)
            if m.L.m_get(m.m, 7) - self.cap0 >= self.WIN - self.TAIL:
                self.flush(m)
                self.open(m)
        self.flush(m, True)
        self.lg.n, self.lg.notes, self.lg.end, self.lg.m = c.n, m.notes(), "; ".join(c.log), m
        return self

    def play(self, run, a=1, b=None, step=1, gate=False, noise=0, opl=0, die=False, bad=None, arcade=False, tr=None):
        from omcom import J
        tr = tr or J.Run(run).trace
        if die:                                                 # (the arcade's 34 still ticks after its continue are not the port's)
            new = r7cmp.death(tr)[1]
            tr = {n - (r7cmp.DRAW if n > new else 0): q for n, q in tr.items() if not new < n <= new + r7cmp.DRAW}
        self.begin(run, a, b or max(tr), step, bad)
        self.new = new if die else self.new
        self.alias, self.looks = {}, {}
        self.arcm, self.arcs, self.both, self.alone, self.alonex, self.orders, self.orderx = None, [], collections.Counter(), collections.Counter(), {}, collections.Counter(), {}
        if arcade:
            import om3_state as ST
            ST.from_data(self.d)
            self.arcm = ST.Moments(run)
        self.lg = r7cmp.play(self.prefix, tr, gate=gate, until=self.bb, opl=opl, noise=noise, poke=self.poke, build=self.build, die=die)
        self.flush(self.lg.m, True)
        return self

    WIN, TAIL = 520, 220                                        # frames kept at a time, and those left free at a tick's start: his death's windows are one tick

    def poke(self, m, n):
        """at every tick's start: the breaks set at the first; the frames looked at when the room for them is full"""
        v = m.peek("cr_tk")                                     # (an interrupt that comes at tk_go itself returns there: the break stops twice in one tick; cr_tk tells)
        self.twice += n > 3 and v == self.cr
        self.cr, self.tk = v, n - self.twice
        if n == 1:
            ram = np.ctypeslib.as_array(C.cast(m.L.m_ptr(m.m, 9), C.POINTER(C.c_uint8)), (256 * 1024,))
            self.ram = ram
            top = bytes(m.peek(0xC000 + 64 * i) for i in range(256))
            self.seg3 = next(s for s in range(16) if bytes(ram[s * 16384:(s + 1) * 16384:64]) == top)
            self.head = bytes(ram[SEG * 16384 + self.X["v9_pic"]:SEG * 16384 + self.X["v9_pic"] + 4])
            m.L.m_cap.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_void_p]
            m.stop_at(self.at_build(), None, self.building)
            m.stop_at(self.at_shown(), None, self.showing)
        if n >= self.a and self.buf is None:
            self.open(m)
        elif self.buf is not None and m.L.m_get(m.m, 7) - self.cap0 >= self.WIN - self.TAIL:
            self.flush(m)
            if n <= self.bb:
                self.open(m)

    def open(self, m):
        self.cap0 = m.L.m_get(m.m, 7) + 1
        self.buf = np.zeros((self.WIN, 212, 256), "<u2")
        m.L.m_cap(m.m, self.cap0, self.cap0 + self.WIN, self.buf.ctypes.data)

    def page0(self, m, a, n=4):
        return bytes(m.peek(a + i) for i in range(n)) == bytes(self.ram[SEG * 16384 + a:SEG * 16384 + a + n])

    def at_build(self):
        """m4_pic behind its wait for the blank (m4p1: the push of IX and IY)"""
        b = bytes(self.ram[SEG * 16384 + self.X["v9_pic"]:SEG * 16384 + self.X["v9_pic"] + 48])
        return self.X["v9_pic"] + b.index(b"\xdd\xe5\xfd\xe5")

    def at_shown(self):
        """the blank's write of the sprite table (msx/v9k/v9r.asm vq_nd: ld a,3, ld de,0FE00h, call wadr_i). Not its ld (v9_shown),hl: the music that a V9958 interrupt has left
        waiting plays before that, with an OPL4 for more than a frame, and a second blank inside it shows the same picture once more"""
        b, q = bytes(self.ram[SEG * 16384:SEG * 16384 + 0x1900]), b"\x3E\x03\x11\x00\xFE\xCD"
        assert b.count(q) == 1
        return b.index(q)

    def snap(self, s):
        return bytes(self.ram[s * 16384:(s + 1) * 16384])

    def building(self, m):
        if self.page0(m, self.X["v9_pic"]):
            n = m.peek(self.X["v9_npic"], 2)
            self.pics[n] = Pic(n, self.tk, self.snap(self.seg3), self.snap(SEG), self.snap(RULES))
            self.watch(self.pics[n])
        return False

    def showing(self, m):
        if self.page0(m, self.X["v9_pic"]):
            n = m.peek(self.X["v9_npic"], 2) - 1 & 0xFFFF
            fr, ln = m.L.m_get(m.m, 7), m.L.m_get(m.m, 6)
            if n in self.pics and not any(k == n for _, k, _ in self.shown):
                self.pics[n].end = self.snap(SEG)
                self.shown.append((fr + (1 if ln >= 200 else 0), n, ln))
        return False

    def flush(self, m, last=False):
        """the pictures whose frames are all in the room, looked at"""
        if self.buf is None:
            return
        end = min(m.L.m_get(m.m, 7), self.cap0 + self.WIN)
        q = self.shown + [(end, None, 0)]
        for (f0, n, ln), (f1, _, _) in zip(q, q[1:]):
            if f0 < self.cap0 or f1 > end or n not in self.pics or f0 >= f1:
                continue
            p = self.pics[n]
            if not self.a <= p.tick <= self.bb or n % self.step:
                continue
            self.look(p, self.buf[f0 - self.cap0:f1 - self.cap0])
        self.shown = self.shown[-3:]
        keep = {n for _, n, _ in self.shown} | {n for n in self.pics if n > max([k for _, k, _ in self.shown] or [0])}
        self.pics = {k: v for k, v in self.pics.items() if k in keep}
        self.buf = None

    KINDS = ("COVER", "FBF2", "FBF", "FB", "SPARK", "SOL", "MARK", "CAR", "W2", "W3", "ROBO3", "ROBOT", "RFIRE", "BOMB", "TANK1", "TANK2", "FLAME", "TURRET", "SHELL", "SPIKE", "BOX", "LOBF", "LOB", "BLAST")

    def kind(self, n):
        """an object's number in words"""
        if isinstance(n, str):
            return "RoboCop"
        o, e = self.o, self.e
        at = sorted([(o["N7_" + k], k) for k in self.KINDS] + [(v, k[3:-5]) for k, v in e.items() if k.endswith("_BASE") and k not in ("V9_ED_BASE", "V9_EDG_BASE", "V9_SM_BASE", "V9_W2_BASE", "V9_EXPL_BASE", "V9_CAR_BASE")]
                    + [(q[0], f"${t:02X}") for t, q in self.ety.items() if q[2] & 0x80] + [(o["N7_ROBO3"], "RoboCop"), (o["N7_ROBO3"] + 110, "?"), (o["N7_COVER"] + 60, "?")])
        return [k for v, k in at if v <= n][-1]

    def lists(self, t, s, objs):
        """the list of the port's bytes beside that of MAME's own cells (om3_state.py): what is in both, what in one alone, and whether what is in both stands in one order"""
        def same(q):                                            # (numbers whose pictures are the same dots are one, the first of them met, wherever their origin lies in them)
            k = q[0], q[3] & 1
            if k not in self.alias:
                a = np.zeros((2, 208, 208), np.uint8)
                for pl, bk, bl, ox, oy in reversed(list(self.d.rec(self.d.number(q[0])))):
                    c = self.d.cell(pl) if not k[1] else self.d.gmap[bk][self.d.cell(pl)]
                    w = a[1 if bl else 0, 144 + oy:160 + oy, 96 + ox:112 + ox]
                    w[c > 0] = ((2 if k[1] else bk) << 4 | c)[c > 0]
                on = a.any(0)
                ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
                if not len(ys):
                    ys = xs = np.array([0])
                w = a[:, ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
                n, ax, ay = self.looks.setdefault((w.shape, w.tobytes()), (q[0], xs[0], ys[0]))
                self.alias[k] = n, int(xs[0] - ax), int(ys[0] - ay), (int(xs[0]) - 96, int(ys[0]) - 144, w.shape[2], w.shape[1])
            n, dx, dy, (x, y, w, h) = self.alias[k]
            x, y = q[1] + x - s["cam"][0], q[2] + y - s["cam"][1] - 36
            return (n, q[1] + dx, q[2] + dy, k[1]) if -w < x < 256 and -h < y < 212 else None
        a, b = ([v for v in map(same, w) if v] for w in (s["objs"], objs))
        ca, cb = collections.Counter(a), collections.Counter(b)
        for q in (ca & cb).elements():
            self.both[self.kind(q[0])] += 1
        for what, only in (("MAME's alone", ca - cb), ("the ROM's alone", cb - ca)):
            for q in only.elements():
                k = what, self.kind(q[0])
                self.alone[k] += 1
                self.alonex.setdefault(k, []).append((t, q))
        common = ca & cb
        def seq(v):
            left, out = collections.Counter(common), []
            for q in v:
                if left[q]:
                    left[q] -= 1
                    out.append(q)
            return out
        x, y = seq(a), seq(b)
        self.orders["lists"] += 1
        if x != y:
            i = next(i for i, (u, v) in enumerate(zip(x, y)) if u != v)
            k = self.kind(x[i][0]), self.kind(y[i][0])
            self.orders[k] += 1
            self.orderx.setdefault(k, []).append((t, x[i], y[i]))

    def beside(self, t, s, objs, back, boss):
        """the boss of the port's bytes beside MAME's: where he is, his picture, his flash; who of those in both lists stands behind him"""
        a, b = s["boss"], boss
        if a or b:
            k = "the boss: " + ("the same" if a == b else "none in MAME" + " (not on the window)" * (b[0] >= CX1 + 256 + 43) if not a else "none in the ROM" if not b else "but the flash" if a[:4] == b[:4] else "another place or picture")
            self.arc[k] += 1
            if a != b:
                self.alonex.setdefault(k, []).append((t, a, b))
        if a and b:
            q = {tuple(o[:3]): (f, i) for i, (o, f) in enumerate(zip(s["objs"], s["behind"]))}
            for o, f in zip(objs, back):
                if tuple(o[:3]) in q and self.shows_at(o, s["cam"]):
                    g = q[tuple(o[:3])][0]
                    k = f"{self.kind(o[0])} {'behind' if g else 'in front'}" + (", not so in the ROM" if bool(g) != bool(f) else "")
                    self.depth[k] += 1
                    if bool(g) != bool(f):
                        self.alonex.setdefault(k, []).append((t, o))

    def shows_at(self, o, cam):
        return bool(list(self.pieces(o[0], o[1] - cam[0], o[2] - cam[1] - 36, 0)))

    def bad(self, what, p, more=""):
        self.err[what] += 1
        self.first.setdefault(what, []).append((p.tick, more))

    def look(self, p, frames):
        cam = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
        blink = p.n & 1
        objs = self.objects(p)
        boss, k = self.boss(p), len(objs)
        back = self.behind(objs) if boss else [False] * k
        objs = self.covers(p, objs, cam, blink)
        back[self.ncov:self.ncov] = [False] * (len(objs) - k)
        if boss:
            self.seen["the boss" + " green" * boss[4]] += 1
        whose = {id(q): f for q, f in zip(objs, back)}
        objs = self.gives_way(p, objs, cam, blink)
        back = [whose[id(q)] for q in objs]
        if self.spoil:                                          # (tests/test_om2b.py: a fault put into the list, which the check must find)
            self.spoil(objs)
        if p.seats != p.e(self.b7_lw, 8) and not self.seats.made:
            self.bad("the arcade's slots", p, f"{p.e(self.b7_lw, 8).hex(' ')} for {p.seats.hex(' ')}")
        hold = p.b(self.L["V9_HOLD"])
        st = {"cam": list(cam), "objs": objs, "behind": back, "blink": blink, "text": self.text(p), "red": self.red(p), "boss": boss}
        st["clear"] = p.e(self.build.far(34)["V9P_HUDC"] + 3)[0] == 27                            # (the HUD's call is FAR34's sc_hud: FAR_AT+27)
        hud = self.d.hud(st)
        ns = p.e(0x3915)[0]
        real, exp, ns = self.table7(p, objs, cam, blink, len(hud) + len(self.letters7(p, len(hud), ns)), back)
        k = next((i for i in range(max(len(real), len(exp))) if i >= len(real) or i >= len(exp) or real[i][:2] != exp[i][:2] or real[i][3] != exp[i][3]
                  or not (exp[i][4] or real[i][2] in (exp[i][2], 0xFFF))), None)
        if k is not None:
            self.bad("the table", p, f"entry {k} of {len(real)} for {len(exp)}: {real[k] if k < len(real) else None} for {exp[k][:4] + (objs[exp[k][5]],) if k < len(exp) else None}; camera {cam}")
        m = self.d.draw(st, limit=16)
        c = m.banks[np.arange(212)[:, None], m.ent]
        want = (c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2]).astype(np.uint16)
        letters = self.letters7(p, len(hud), ns)
        if letters:
            self.seen["STAGE CLEAR"] += 1
        nd = []
        for f in frames:
            d = f != want
            for x, y in letters:
                d[max(0, y):y + 16, max(0, x):x + 16] = False
            if d.any() and not f[d].any() and (hold or p.b(self.L["r_state"]) == 6 or letters or self.closing):      # a window's frame (his death's, the new life's, the round's end): the picture and black, nothing else
                self.nwin.append(p.tick)
                d[:] = False
            nd.append(int(d.sum()))
            if (letters or self.closing or p.b(self.L["r_state"]) == 6 and not p.b(self.L["lives"])) and not f.any():   # (closed: what comes next is the front's, or another picture)
                break
        if hold and p.tick <= 1:                                # (the round's first picture stands ready behind PLAYER 1 READY?: from its opening on)
            k9 = len(nd)
            while k9 and not nd[k9 - 1]:
                k9 -= 1
            nd = nd[k9:] or [0]
        self.res.append((p.n, p.tick, cam, max(nd), k, len(frames), hold, int(m.count.max())))
        t = p.tick + 1                                          # (the port's state before its tick n is MAME's after tick n; this picture is of the state after it)
        t += r7cmp.DRAW if t > self.new else 0
        if self.arcm and t in self.arcm.run.ticks and t in self.arcm.run.own:
            self.arc["ticks"] += 1
            s = self.arcm.state(t)
            s["text"], s["blink"], s["red"], s["clear"] = st["text"], blink, st["red"], st["clear"]
            q = self.d.draw(s, limit=16)
            c = q.banks[np.arange(212)[:, None], q.ent]
            n = int((frames[-1] != (c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2])).sum())
            self.arc["equal"] += not n
            self.arcs.append((t, n))
            self.lists(t, s, objs)
            self.beside(t, s, objs, back, boss)
        if max(nd) and len(self.sheet) < self.nbad:
            self.sheet.append((p.tick, cam, frames[int(np.argmax(nd))].copy(), want))


def rgb(p):
    return (np.stack([p >> 10 & 31, p >> 5 & 31, p & 31], -1).astype(int) * 255 // 31).astype(np.uint8)


def sheet(rows, out):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (3 * 258, 226 * len(rows)))
    dr = ImageDraw.Draw(im)
    for i, (n, cam, a, w) in enumerate(rows):
        d = a != w
        for j, q in enumerate((rgb(a), rgb(w), np.where(d[..., None], np.array([255, 0, 255]), rgb(a) // 3).astype(np.uint8))):
            im.paste(Image.fromarray(q), (258 * j, 226 * i + 12))
        dr.text((2, 226 * i), f"tick {n} camera {cam}: {int(d.sum())} dots; the machine, the model, where", fill=(255, 255, 0))
    im.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+", help="or a course of tools/v9k/om2/r7pilot.py: clear, quiet, idle, die_*")
    ap.add_argument("--after", type=float, default=0.0)
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--show", type=int, default=6)
    ap.add_argument("--bad", type=Path)
    for k in ("gate", "die", "arcade"):
        ap.add_argument("--" + k, action="store_true")
    z = ap.parse_args()
    fail = 0
    for run in z.runs:
        c = Check(z.prefix)
        if run in ("clear", "quiet", "idle") or run.startswith("die_"):
            c.course(run, z.a, z.b or 10 ** 6, z.step, z.noise, z.opl, 8 if z.bad else 0, z.after)
        else:
            c.play(run, z.a, z.b, z.step, z.gate, z.noise, z.opl, z.die, 8 if z.bad else 0, z.arcade)
        r = c.res
        bad = [q for q in r if q[3]]
        cams = [q[2][0] for q in r]
        print(f"{run}: ticks {c.a}-{c.lg.n}: {len(r)} pictures ({sum(q[5] for q in r)} frames), camera {min(cams, default=0)}-{max(cams, default=0)}: {len(r) - len(bad)} equal to the model in every dot, "
              f"{len(bad)} not; lines over 16 in {sum(q[7] > 16 for q in r)}, the most {max((q[7] for q in r), default=0)}" + (f"; ended: {c.lg.end}" if c.lg.end else "") + (f"; notes: {c.lg.notes[:200]}" if c.lg.notes else ""))
        for q in bad[:z.show]:
            print(f"    tick {q[1]} camera {q[2]}: {q[3]} dots")
        if c.nwin:
            print(f"  {len(c.nwin)} frames of windows, each dot the picture's or black: ticks {sorted(set(c.nwin))}"[:300])
        for k, v in c.err.items():
            print(f"  WRONG {k}: {v}; first", *[f"\n      {t}: {w}" for t, w in c.first[k][:z.show]])
        if c.arc:
            print(f"  equal to the model's picture of MAME's own tick: {c.arc['equal']} of {c.arc['ticks']}")
            print("  in both lists:", dict(sorted(c.both.items())))
            for k, v in sorted(c.alone.items()):
                print(f"    {k[0]}: {k[1]} {v}; first", *c.alonex[k][:z.show // 2])
            for k, v in sorted(c.arc.items()):
                if k.startswith("the boss"):
                    print(f"    {k} {v}", *(c.alonex[k][:z.show] if k in c.alonex else ()))
            if c.depth:
                print("  beside him in both lists:", dict(sorted(c.depth.items())))
                for k in sorted(c.depth):
                    if k.endswith("in the ROM"):
                        print("   ", k, *c.alonex[k][:z.show])
            print("  the first that stands in another order:", {f"{k[0]} before {k[1]} in MAME" if k != "lists" else k: v for k, v in c.orders.most_common(8)})
            for k in [k for k, _ in c.orders.most_common(5) if k != "lists"]:
                print("   ", *c.orderx[k][:z.show // 2])
        print("  seen:", dict(sorted(c.seen.items())))
        if z.bad and c.sheet:
            sheet(c.sheet, z.bad.with_name(f"{z.bad.stem}_{run}{z.bad.suffix}"))
        fail += bool(bad or c.err)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
