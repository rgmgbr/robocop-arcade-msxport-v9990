#!/usr/bin/env python3
"""r8pix.py PREFIX RUN... (oc2b, 2026-12-23): round 8's own pictures against oc3's model, dot by dot (tools/v9k/om2/r7pix.py for the code's map 6).

    r8pix.py PREFIX RUN... [--from A] [--to B] [--step N] [--noise N] [--opl 0|1] [--gate] [--die] [--bad OUT.png] [--show N] [--arcade] [--after S]
        RUN: a MAME run of step oc1's (n8n ...: $OC_RUNS, or ~/msxports-work/v9k/oc1_runs/mame), played in the small machine by its own keys
        (tools/v9k/oc4/r8cmp.py play), or a course of tools/v9k/oc2/r8pilot.py (clear, quiet, idle, lifts, back, die_*); the options as r7pix.py's

For every picture the ROM builds: the list that the rules' bytes ask for, by oc3's numbers (build/archive/oc3/format.md), front to back, written here anew, not
taken from what the engine drew: its pieces against the sprite table, each entry's place, cell, bank and side of layer A, in order, none missing, none too many;
the beams, the spikes, the scenery, the scene and the HUD's stretch by the same bytes; and every dot of the V9990's frames that show it (drawn line by line, with
the palette's bands as they were written) against the picture of tools/v9k/oc3/v9pic8.py. And at every picture: the code that lies in the holes of the keys' map
is whole; what the queue of names held never passed its end.
As a module: Check(prefix).play(run, ...) or .course(mode, ...) -> self; .res = [(picture, tick, camera, dots that differ, ...)]."""
import argparse
import collections
import ctypes as C
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("OC_RUNS", Path.home() / "msxports-work/v9k/oc1_runs/mame"))
os.environ.setdefault("OC_RUNS", str(RUNS))
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/om1_runs/mame"))             # (r7pix.py's own imports ask for it)
sys.path[:0] = [str(HERE), str(HERE.parent / "oc4"), str(HERE.parent / "oc3"), str(HERE.parent / "oc2"), str(HERE.parent / "oc1"), str(HERE.parent / "om2"), str(HERE.parent / "oc5")]
import r7pix  # noqa: E402
import v9pic8  # noqa: E402
from v9pic4 import HUD  # noqa: E402
import j4chk  # noqa: E402
import n4chk  # noqa: E402
from robpix import Robots  # noqa: E402
from machine import Build, Machine, enter  # noqa: E402

SEG, RULES, P0 = r7pix.SEG, r7pix.RULES, r7pix.P0
GRID = {0x17: "spike", 0x18: "laser"}
GF = {r: k for k, r in enumerate((20, 21, 22, 8, 9, 10, 5, 6, 7, 11, 12, 13))}          # msx/v9k/v9pic8.asm m8_grp: the place of a beam's or a spike's record in m8_gf
WALL = {1, 2, 0x0F, 0x1C, 0x1D, 0x2B}                           # who of the crowd stands behind layer A's beams and spikes


def fixed_records(rom, m=6):
    """ff_m6 of build/rom/ff_tab.inc: (type, x, y) by record (ot2b: map 7's, ff_m7)"""
    t = (rom / "ff_tab.inc").read_text()
    n, rows = re.search(rf"^ff_m{m}:\s+db (\d+)\n((?:\s+d[bw] .*\n)+)", t, re.M).groups()
    v = [[int(k) for k in re.findall(r"\d+", ln)] for ln in rows.splitlines()]
    out = [(v[i][0], v[i + 1][0], v[i + 1][1]) for i in range(0, 3 * int(n), 3)]
    assert len(out) == int(n) and {q[0] for q in out} == {0x17, 0x18, 0x1F}
    return out


class Data(v9pic8.Data):
    """The model with the lives of the state (its own are the arcade's 1UP's place, always 2) and TIME's red pen under 0:30."""
    lives = 2
    glyph = r7pix.Data.glyph

    def colours(self, state, hud=True):
        out = super().colours(state, hud)
        if hud and state.get("red"):
            e, at = self.e, 1
            for b, e0, cols in self.parse(self.swram(self.scene(state["cam"]), self.fight(state)), 0)[0]:
                k = e["V9_TCOL"] - at - 3
                if 0 <= k < 3 * len(cols):
                    col = out[: self.o["N8_BL_MID"], 16 * b + e0 + k // 3]
                    col[:, 1:] = [e["V9_TRED"] & 255, e["V9_TRED"] >> 8]
                at += 2 + 3 * len(cols)
        return out

    def flash(self, i):
        """how many pieces ROBO+i, a picture of RoboCop, has of his gun's flash: they stand in front, the rest is the picture without it"""
        if i not in self._flash:
            a, b = (super(Data, self).rec(super(Data, self).number(f"ROBO+{k}")) for k in (i, i & ~2))
            assert a[len(a) - len(b):] == b
            self._flash[i] = len(a) - len(b)
        return self._flash[i]
    _flash = {}

    def number(self, n):
        return n if isinstance(n, str) and n.startswith("FLASH") else super().number(n)

    def rec(self, r):
        """FLASH+i: the flash of ROBO+i alone"""
        if isinstance(r, str):
            i = int(r[6:])
            return super().rec(super().number(f"ROBO+{i}"))[:self.flash(i)]
        return super().rec(r)

    def sprites(self, state):
        """(oc8) state["most"]: what the table takes of a list that is longer"""
        return super().sprites(state)[:state.get("most")]

    def lines(self, p, limit=16):
        """(index of the sprite, its lines that the V9990 shows, its lines that it leaves out) in the table's order"""
        n = np.zeros(212 + 32, int)
        for x, y, q in p.hud:
            n[y + 16:y + 32] += 1
        for k, s in enumerate(p.sprites):
            at = slice(s[1] + 16, s[1] + 32)
            ln, inside = n[at] < limit, (np.arange(s[1], s[1] + 16) >= 0) & (np.arange(s[1], s[1] + 16) < 212)
            n[at] += 1
            yield k, ln & inside, ~ln & inside

    def draw(self, state, limit=None, hud=True):
        """The V9990 takes a dot's first sprite, then asks that one's bit 5: where it stands behind layer A the layer shows, whoever comes after it (the parent paints from
        the back: the same but where one without the bit comes after one with it, as the explosions do in a picture in which they give way)."""
        p = super().draw(state, limit, hud)
        beh = [s[6] for s in p.sprites]
        if limit and any(beh) and not all(beh[beh.index(True):]):
            front = self.layers(state)[0]
            free = np.ones(front.shape, bool)
            for x, y, q in p.hud if hud else ():
                free[y:y + 16, x:x + 16] &= q <= 0
            for k, ln, _ in self.lines(p, limit):
                x, y, place = p.sprites[k][:3]
                a0, a1, b0, b1 = max(0, y), min(212, y + 16), max(0, x), min(256, x + 16)
                m = (np.where(ln[:, None], self.cell(place), 0)[a0 - y:a1 - y, b0 - x:b1 - x] > 0) & free[a0:a1, b0:b1]
                free[a0:a1, b0:b1] &= ~m
                if beh[k]:
                    m &= front[a0:a1, b0:b1] > 0
                    p.ent[a0:a1, b0:b1][m] = front[a0:a1, b0:b1][m]
        return p


def glyph(self, name):                                          # (r7pix.Data's with this class's parent)
    if name == "GL_TOP_0032":
        name = f"GL_TOP_003{self.lives}"
    elif name.startswith("GL_TOP_90"):
        name = "GL_TOP_00" + name[-2:]
    return super(Data, self).glyph(name)


Data.glyph = glyph


class Check(Robots, r7pix.Check):
    ROUND, MAP, CAGES = 8, 6, 6                                 # (ot2b: tools/v9k/ot2b/r9pix.py has others)
    KINDS = ("FBF2", "FBF", "FB", "SPARK", "SOL", "MARK", "W2", "W3", "ROBO3", "ROBOT", "RFIRE", "BOMB", "TURRET", "SHELL", "LOBF", "LOB", "BLAST", "BAR", "CAGE", "EDFL", "TURTOP", "SOLF", "ROBTOP")

    def __init__(self, prefix):
        self.prefix = str(prefix)
        self.build = Build(self.prefix)
        self.L = dict(self.build.g)
        self.L.update({k: v for k, v in j4chk.labels(self.prefix).items() if k not in self.L})
        self.d = Data()
        self.testid = str(self.L["V9_TESTID"])
        self.o, self.e = self.d.o, self.d.e
        self.o["N7_COVER"], self.o["N7_CAR"] = 0xF000, 0xF100                                    # (no flight, no car on this map: numbers that nothing has)
        self.spoil, self.crate, self.hooks, self.c6, self.closing = None, {}, False, None, False
        self.drift, self.tint, self.tints = 0.0, collections.Counter(), []
        self.waits, self.regs = {}, {}
        rom = Path(f"{self.prefix}.rom").parent
        rom = rom if (rom / "ff_tab.inc").exists() else HERE.parents[2] / "build/rom"
        h, at = Path(f"{self.prefix}.rom").read_bytes()[self.L["V9H8_BANK"] * 8192:], self.e["V9_ETYPE"]
        self.ety = {t: (h[at + 4 * t] | h[at + 4 * t + 1] << 8, h[at + 4 * t + 2], h[at + 4 * t + 3]) for t in range(64)}
        self.lift = [j4chk.s8(int(v) & 255) for v in v9pic8.asm_words((rom / "T5_m4_lift.inc").read_text(), "m4_lift")]
        self.en = {k: self.L[f"en_{k}"] - self.L["en_on"] for k in ("type", "x", "y", "frame", "face", "hid", "pal", "flash", "f1e", "land", "dead", "act")}
        self.err, self.first = collections.Counter(), {}
        self.seen = collections.Counter()
        self.X = j4chk.labels_inc(rom / "far31x.inc")
        self.hurt9 = self.X["hurt9"]
        self.born = {}
        self.fixed_at = fixed_records(rom)
        self.S = self.build.far(50)                             # (FAR50's labels: msx/v9k/v9ram4.inc, v9ram8.inc: page 0's places)
        self.pen = self.build.far(53)["M8_PENF"]
        self.code, self.qmax, self.arn, self.lost = None, 0, collections.Counter(), collections.Counter()
        self.takes, self.longest = 125, 0

    # --- the list, front first: [number, x, y, flags 1 green]; self.beh: which of them stand behind layer A in the walk
    def objects(self, p):
        L, o, e, E = self.L, self.o, self.e, self.en
        N = lambda n: o["N8_" + n]                                                                           # noqa: E731
        out, self.said, self.beh = [], {}, []

        def put(what, n, x, y, fl=0, beh=False):
            self.seen[what + " green" * (fl & 1)] += 1
            self.said[len(out)] = what
            out.append([n, x, y, fl])
            self.beh.append(beh)
        for i in range(7, -1, -1):                              # the explosions
            a = L["EX7"] + 8 * i
            if 1 <= p.b(a) <= 6:
                put("explosion", self.ety[0x0E][0] + 6 * (p.b(a) - 1), p.w(a + 2), p.w(a + 4))
        self.ncov = len(out)
        kinds, special = p.m(L["shot_kind3"], 32), []           # his shots: weapons 0 and 1, then 2 and 3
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
        for i in reversed(range(20)):                           # the enemies' shots, the last slot first
            a = L["eb_tab"] + 16 * i
            t, d, x, y, sp = p.b(a), p.b(a + 1), p.w(a + 3), p.w(a + 6), p.b(a + 12)
            if not t:
                continue
            if t >= 64:                                         # (a grenade, its picture in +1)
                if 16 <= d < 20 and not sp:
                    gren.insert(0, [e["V9_GR_BASE"] + d - 16, x, y + 7, 0])
                continue
            if t in (3, 5):
                self.fire(p, i, a, t, d, x, y, sp, tk, put)
                continue
            if t >= 6:
                self.seen[f"shot {t}"] += 1
                self.big_fire(p, i, t, d, x, y, sp, tk, put)
                continue
            if sp:
                put("spark", N("SPARK") + (5 <= d <= 8), x, y)
                continue
            if d >= 16:
                continue
            m = p.b(a + 13)
            if m < 2:
                vx, vy = j4chk.s16(p.w(a + 8)), j4chk.s16(p.w(a + 10))
                put("flash", e["V9_EBF_BASE"] + d, int.from_bytes(p.m(a + 2, 3), "little") - (m + 1) * vx >> 8, int.from_bytes(p.m(a + 5, 3), "little") - (m + 1) * vy >> 8)
            put("bullet", e["V9_EBD_BASE"] + d, x, y)
        v = p.b(L["pk_vis"])                                    # his punch's spark, or that of a shot that flew up: upside down
        if v & 0x20 and not p.b(L["pk_f"]) & 0x80:
            put("spark up", N("SPARK") + 2, p.w(L["pk_x"]) - 1, p.w(L["pk_y"]) - 1)
        elif v:
            x, y = p.w(L["pk_x"]), p.w(L["pk_y"])
            if v & 8:
                q = p.m(L["shot_vel3"] + 4 * p.b(L["sk_c"]), 4)
                x, y = x + j4chk.s8(q[1]), y + j4chk.s8(q[3])
            put("punch", e["V9_EB_BASE"] + 8, x, y)
        for i in self.bombs():                                  # the dome robots' bombs and their bursts (r7pix.py: the same bytes, nine places)
            a = L[f"DBM_S{i}"]
            if p.b(a) != L["DBM_T"]:
                continue
            if p.b(L["J7_SQ"]) & 3:
                self.seen["bomb unseen"] += 1
                continue
            x, y, calls, w = p.w(a + 3), p.w(a + 6), p.b(a + 10), p.b(a + 11)
            if w & 0x80 and calls:
                put("bomb's burst", self.ety[0x0E][0] + 6 * (calls >> 2) + 1, x - 1, y + 23)
            else:
                put("bomb", N("BOMB") + (w >> 1 & 1), x, y + (24 if w & 0x80 and not w & 0x40 else 0))
        self.groups = [[0, self.ncov], None, [self.ncov, len(out)]]                                          # (what gives way: gives_way)
        him = self.robocop(p)
        for q in him:
            self.seen["RoboCop" + " green" * (q[3] & 1)] += 1
            out.append(q)
            self.beh.append(False)
        self.nrob = len(out)
        for i in self.cages():                                  # the lifts' cages
            a = L["LF_RAM"] + L["LF_LEN"] * i
            if p.b(a) & 0x80:
                put("cage", N("CAGE"), p.w(a + 2), p.w(a + 4))
        self.groups[1] = [len(out), len(out) + len(gren)]
        for q in gren:
            put("grenade", *q)
        for a in self.crowd(p):                                 # the dome robots among them, each behind its fire
            t = p.b(a + E["type"])
            if t == 0x1C:
                g, x, y, k = int(p.b(a + E["flash"]) == 1), p.w(a + E["x"]), p.w(a + E["y"]), p.b(a + E["f1e"])
                if 9 <= k < 13:
                    put("robot's fire", N("RFIRE") + k - 9, x, y, g, True)
                if 1 <= p.b(a + E["frame"]) <= 9:
                    put("robot", N("ROBOT") + p.b(a + E["frame"]) - 1, x, y, g, True)
                continue
            n = len(out)
            self.man(p, a, out)
            self.beh += [t in WALL] * (len(out) - n)
        for r, (t, x, y) in enumerate(self.fixed_at):           # the turrets
            if t == 0x1F and (f := self.fixed(p, r)):
                put("turret", N("TURRET") + f - 1, x, y, int(p.hit[r]), True)
        for q in self.solids(p):                                # the crates, what they hold, the bars
            put("bar" if N("BAR") <= q[0] < N("BAR") + 7 else "solid", *q, True)
        self.each = [self.nrob - 2] * (len(him) > 1) + [i for i, w in self.said.items() if w.startswith("robot's fire")]                 # (what gives way each for itself)
        return out

    def robocop(self, p):
        """(ot2b; msx/v9k/v9pic8.asm m8_flh) his gun's flash is a thing of its own in front of him, as weapon 3's blast is: it gives way on a full line, before the robots' fires"""
        out = super().robocop(p)
        if len(out) == 1 and str(out[0][0]).startswith("ROBO+") and int(out[0][0][5:]) & 2 and self.d.flash(i := int(out[0][0][5:])):
            out = [[f"FLASH+{i}"] + out[0][1:], [f"ROBO+{i & ~2}"] + out[0][1:]]
        return out

    def whole(self, objs):
        """the list with the flash in his picture again, as MAME's list has it"""
        i = next((q[0][6:] for q in objs if isinstance(q[0], str) and q[0].startswith("FLASH")), None)
        return objs if i is None else [[f"ROBO+{i}"] + q[1:] if q[0] == f"ROBO+{int(i) & ~2}" else q for q in objs if q[0] != f"FLASH+{i}"]

    def cages(self):
        return range(self.CAGES)

    def bombs(self):
        return range(self.L["DBM_N6"])

    def crowd(self, p):
        """the slots of the crowd that are drawn, front first: the first one's, but for a dead man in another's very picture and place"""
        E, seen, out = self.en, [], []
        for a in self.slots():
            if not p.b(a) or p.b(a + E["hid"]):
                continue
            q = bytes(p.m(a + E["type"], E["face"] - E["type"] + 1)) + bytes(p.m(a + E["pal"], E["f1e"] - E["pal"] + 1))
            if p.b(a + E["dead"]) and q in seen:
                continue
            seen.append(q)
            out.append(a)
        return out

    def solids(self, p):
        """The crates, what they hold and what lies in the open, with its label; at their places in the list the bars $11 (kind 2; their state is the frame, 1 to 6, 0 none: msx/solids.asm sd_bar)"""
        L = self.L
        out = r7pix.Check.solids(self, p)
        who = self.who
        for i in range(p.b(L["cr_jk"] + 1)):
            a = L["PAL_RAM"] + L["SDR_OBJ"] + 16 * i
            st = p.b(L["H_BLK"] + L["SDO_ST"] + i)
            if p.b(a + 1) == 2 and 1 <= st <= 6 and not p.b(a + L["SO_HID"]):
                at = sum(1 for k in who if k <= i)
                out.insert(at, [self.o["N8_BAR"] + st - 1, p.w(a + L["SO_X"]), p.w(a + L["SO_Y"]), 1 if p.b(L["m3_flt"]) and p.b(L["m3_fli"]) == i + 1 else 0])
                who.insert(at, i)
        return out

    def grid(self, p):
        """layer A's beams and spikes by the fixed fighters' bytes: those that touch the window"""
        out, S = [], self.S
        there, left = p.e(S["m8_gf"], 12), p.e(S["m8_left"])[0]
        for r, (t, x, y) in enumerate(self.fixed_at):
            if t not in GRID:
                continue
            f, top = self.fixed(p, r), y - p.w(self.L["cam_y"]) - 36 - (111 if t == 0x18 else 79)
            f = f if 1 <= f <= 5 else 0
            if top >= 212 or top + 16 * (7 if t == 0x18 else 5) <= 0:                                           # (off the window)
                continue
            if (g := there[GF[r]]) != f:                        # (v9pic8.asm m8_gr: a blank has time for so many; what waits comes with the next picture)
                self.seen[GRID[t] + " that waits for the next blank"] += 1
                if left >= (S["M8_LBEAM"] if t == 0x18 else S["M8_LSPIK"]) or self.waits.get(r) == p.tick - 1:
                    self.bad("the grid", p, f"record {r}: {g} for {f}, {left} lines left")
                self.waits[r], f = p.tick, g
            if f:
                self.seen[GRID[t]] += 1
                out.append([GRID[t], x, y, f])
        return out

    def watch(self, p):
        """the turrets' hits (r7pix.py: green in the tick of a hit that leaves it alive and the next one), the fireballs' births"""
        L = self.L
        p.hit = [False] * len(self.fixed_at)
        for r, (t, _, _) in enumerate(self.fixed_at):
            if t != 0x1F or not self.fixed(p, r):
                continue
            e = p.b(L["FF_S"] + L["FF_LEN"] * (p.b(L["FF_ST"] + r) - 1) + 4)
            if e < self.energy.get(r, 0):
                self.struck[r] = p.tick
            self.energy[r] = e
            p.hit[r] = 0 <= p.tick - self.struck.get(r, -9) < 2
        self.births(p)

    def hides(self, p):
        return False

    def places(self, p, objs, cam, fight):
        """the numbers that go by the place: a turret's piece and a dome robot on the HUD's lines, a solid while layer A is the robots'"""
        o, out = self.o, []
        for n, x, y, f in objs:
            if not isinstance(n, str) and o["N8_TURRET"] <= n < o["N8_TURRET"] + 7:
                (_, _, _, _, oy), = self.d.rec(self.d.number(n))
                if not o["N8_TUR_Y0"] <= y + oy - cam[1] - 36 <= o["N8_TUR_Y1"] - 15:
                    self.seen["turret in the HUD's lines"] += 1
                    n += o["N8_TURTOP"] - o["N8_TURRET"]
            elif not isinstance(n, str) and o["N8_ROBOT"] <= n < o["N8_ROBOT"] + 9:
                if y - cam[1] - 36 < o["N8_ROB_Y0"]:
                    self.seen["robot in the HUD's lines"] += 1
                    n += o["N8_ROBTOP"] - o["N8_ROBOT"]
            elif fight and not isinstance(n, str) and o["N8_SOL"] <= n < o["N8_SOL"] + 16:
                n += o["N8_SOLF"] - o["N8_SOL"]
            out.append([n, x, y, f])
        return out

    def begin(self, run, a, b, step, bad):
        self.run_name, self.res, self.sheet, self.arc = run, [], [], collections.Counter()
        self.pics, self.shown, self.buf, self.cap0, self.nwin = {}, [], None, None, []
        self.a, self.bb, self.step, self.nbad, self.tk, self.twice, self.cr = a, b, step, bad or 0, 0, 0, -1
        self.energy, self.struck, self.new = {}, {}, 10 ** 6
        self.waits, self.regs = {}, {}
        self.depth = collections.Counter()

    def poke(self, m, n):
        """(--drift: the two chips' frames slip past one another by so much of a line a tick, so that the V9958's interrupts come at every place of the V9990's frame;
        from --from on: the crowd's chances follow the time, and a recording's keys would lead him elsewhere before it)"""
        if self.drift and n >= self.a:
            m.L.m_shift(m.m, 0, int(self.drift * 2736))
        return super().poke(m, n)

    def arrive(self, m):
        enter(m, self.ROUND)

    @staticmethod
    def courses():
        from r8pilot import Course8
        return Course8

    @staticmethod
    def player():
        """who plays a recording by its keys, and who reads MAME's own tick"""
        import oc3_state as ST
        import r8cmp
        return r8cmp, ST

    def course(self, mode, a=1, b=10 ** 6, step=1, noise=0, opl=0, bad=None, after=0.0, pilot=None, machine=None, idle=20):
        """a course of tools/v9k/oc2/r8pilot.py (the crowd's gate on, as it is played), and AFTER seconds of what comes behind it, to round 8's end at the most: where round 9 begins
        (msx/v9k/v9map9.asm, step ot2) the pictures are another model's"""
        Course8 = self.courses()
        if mode.startswith("loose") and not pilot:
            from r8walk import Loose as pilot
        if mode.startswith(("melee", "deep")) and not pilot:
            import fightwalk
            pilot = fightwalk.Deep if mode[0] == "d" else fightwalk.Melee
        self.begin(mode, a, b, step, bad)
        self.arcm = None
        m = machine or Machine(self.build, opl, noise=noise)
        m.run(until=max(8.0, m.t))
        self.arrive(m)
        c = (pilot or Course8)(m, mode, fill=mode != "idle")
        keys = c.step

        def tick():
            self.poke(m, c.n)
            return keys()
        c.step = tick
        self.lg = r7pix.r7cmp.Log()
        if mode == "idle":
            c.play(limit=idle * 30)
        else:
            c.play()

        def on(_):
            self.tk += m.peek("st_map") == self.MAP
            return False
        m.stop_at("tk_go", None, on)
        end = m.t + after
        while m.t < end and m.peek("st_map") == self.MAP:
            m.run(0.25)
            if m.L.m_get(m.m, 7) - self.cap0 >= self.WIN - self.TAIL:
                self.flush(m)
                self.open(m)
        self.flush(m, True)
        self.lg.n, self.lg.notes, self.lg.end, self.lg.m = c.n, m.notes(), "; ".join(c.log), m
        return self

    def play(self, run, a=1, b=None, step=1, gate=False, noise=0, opl=0, die=False, bad=None, arcade=False, tr=None):
        r8cmp, ST = self.player()
        tr = tr or r8cmp.occom.J.Run(run).trace
        r7cmp = r7pix.r7cmp
        r8cmp.RUN[0] = run
        if die:
            new = r7cmp.death(tr)[1]
            new = 10 ** 6 if new is None else new                                                          # (his last life: no new one)
            tr = {n - (r7cmp.DRAW if n > new else 0): q for n, q in tr.items() if not new < n <= new + r7cmp.DRAW}
        self.begin(run, a, b or max(tr), step, bad)
        self.new = new if die else self.new
        self.alias, self.looks = {}, {}
        self.arcm, self.arcs, self.both, self.alone, self.alonex, self.orders, self.orderx = None, [], collections.Counter(), collections.Counter(), {}, collections.Counter(), {}
        if arcade:
            ST.from_data(self.d)
            self.arcm = ST.Moments(run)
        self.lg = r8cmp.play(self.prefix, tr, gate=gate, until=self.bb, opl=opl, noise=noise, poke=self.poke, build=self.build, die=die, force=arcade)
        self.flush(self.lg.m, True)
        return self

    def in_view(self, q, cam):
        """whether a beam's or a spike's picture has a pattern on the window"""
        names, dx, dy = self.d.grid[q[0]]
        at = [i for i in range(names.shape[1]) if names[q[3]][i].any()]
        return any(-8 < q[2] + dy + 8 * i - cam[1] - 36 < 212 for i in at) and -16 < q[1] + dx - cam[0] < 256

    def holes(self, p):
        """the code in the first hole of the keys' map (msx/v9k/v9ram8.inc) as it was laid; what the queue of names came to"""
        S = self.S
        code = p.e(S["M4_HR"], S["M8_R1E"] - S["M4_HR"])
        keep = [i for i in range(len(code)) if S["M7_E0"] != S["M4_HR"] + i and not S["H8_ROB"] <= S["M4_HR"] + i < S["H8_ROB"] + 3]
        code = bytes(code[i] for i in keep)
        self.code = self.code or code
        if code != self.code:
            self.bad("the code in the keys' map", p)
        n = int.from_bytes(p.s[S["m8_qp"]:S["m8_qp"] + 2], "little") - S["M8_NQ"]
        return n

    def gives_way(self, p, objs, cam, blink):
        """(oc8; msx/v9k/v9mach7.asm m7_end) as round 7's; and of a list longer than the table's 125 the shots stand last in any case, and what is past the 125th is left out"""
        first = p.e(self.S["M7_E0"])[0]                         # (the HUD's entries and the texts')
        put = [[q[1] for q in self.pieces(o[0], o[1] - cam[0], o[2] - cam[1] - 36, blink)] for o in objs]
        tops = sum(put, [])
        self.takes = 125 - first
        if len(tops) <= self.takes:
            return super().gives_way(p, objs, cam, blink)
        self.seen["a list longer than the table"] += 1
        self.longest = max(self.longest, first + len(tops))
        self.each = [i for i in self.each if first + sum(map(len, put[:i])) < 128]                           # (v9pic8.asm m8_fir)
        return super().gives_way(p, objs, cam, blink, self.tops(p, first) + tops)

    def showing(self, m):
        """(what the blank has given the V9990 by then: its registers, bank 3's runs)"""
        super().showing(m)
        if self.shown and (n := self.shown[-1][1]) in self.pics and n not in self.regs:
            self.regs = {n: bytes((C.c_uint8 * 32).from_address(m.L.m_ptr(m.m, 4))), **{k: v for k, v in self.regs.items() if k > n - 4}}
            self.pics[n].regs = self.regs[n]
        return False

    def regs_shown(self, p):
        """what the blank gave the V9990 with the picture: both layers' scroll, layer A's bank, bank 3's two runs"""
        r, o, S = p.regs, self.o, self.S
        return {"layer A's bank": r[13] & 3, "layer A's y": r[17] | (r[18] & 1) << 8, "layer B's y": r[21] | (r[22] & 1) << 8, "layer A's x": r[19] & 7 | r[20] << 3 & 511, "layer B's x": r[23] & 7 | r[24] << 3 & 511,
                "bank 3": b"".join(bytes(p.end[S["SWRAM"] + a:S["SWRAM"] + a + n]) for a, n in ((o["N8_B3AT0"], 3 * o["N8_B3N0"]), (o["N8_B3AT1"], 45 - 3 * o["N8_B3N0"])))}

    def layers(self, p, cam, fight):
        """both layers' scroll, layer A's bank and bank 3's colours go with the picture (build/archive/oc3/format.md 5): all in its own blank"""
        o = self.o
        want = {"layer A's bank": 3 if fight else 1, "layer A's y": cam[1] + (o["N8_RSCRY"] if fight else 36) & 511, "layer B's y": cam[1] + 36 & 511, "layer A's x": cam[0] - 256 & 511, "layer B's x": cam[0] - 256 & 511}
        if self.d.power({"cam": cam, "fight": fight}):                                           # (step oc7: POWER's rows stand still, in bank 2: msx/v9k/v9hud8.asm)
            want |= {"layer A's bank": 2, "layer A's y": self.build.far(53)["M8_PWS"], "layer A's x": 0}
        want["bank 3"] = bytes(int(v) for v in self.d.w("n8_b3robots" if fight else "n8_b3walk"))
        self.same(p, cam, want, self.pen)

    def same(self, p, cam, want, pen):
        """the picture's registers and bank 3 against WANT; PEN: bank 3's that is black while a window moves"""
        real = self.regs_shown(p)
        if pen and (p.b(self.L["V9_HOLD"]) or p.b(self.L["r_state"]) == 6 or self.closing):                 # (a window moves, or has just moved: its pen is black, msx/v9k/v9pic8.asm m8_win; the dots are held apart)
            i = 3 * (pen - 1)
            real["bank 3"] = real["bank 3"][:i] + (want["bank 3"][i:i + 3] if real["bank 3"][i:i + 3] == bytes(3) else real["bank 3"][i:i + 3]) + real["bank 3"][i + 3:]
        for k in real:
            if real[k] != want[k]:
                self.bad(k, p, f"{real[k]} for {want[k]}, camera {cam}")

    def group(self, p, hud, power, cam):
        """(step oc7) the HUD's entries lead the table; those that layer A shows are off the window in their places, their cells still named, and no other of the HUD's is"""
        self.seen["POWER in layer A" if power else "POWER in sprites"] += 1
        if p.e(self.S["m8_pw"])[0] != power:
            self.bad("who shows POWER", p, f"{p.e(self.S['m8_pw'])[0]} for {power}, camera {cam}")
        sat = [tuple(p.e(0x3400 + 4 * k, 4)) for k in range(len(hud))]                                       # (y less 1, cell, x, bank and flags)
        away = [h for h in hud if power and self.d.of_layer(h)]
        real = sorted((x, a >> 6, c >= 224) for y, c, x, a in sat if y == 0xE0 and a & 0x10)
        if real != sorted((h[0], 2, True) for h in away) or sorted((y, x) for y, c, x, a in sat if not a & 0x10) != sorted((h[1] - 1 & 255, h[0]) for h in hud if not any(h is q for q in away)):
            self.bad("the HUD's entries", p, f"{sat} for {[h[:2] for h in hud]}, layer A's {[h[:2] for h in away]}; camera {cam}")

    def part(self, p, cam):
        """what the layers hold, for the model: its fields; whether somebody may stand behind layer A"""
        S = self.S
        fight = bool(p.e(S["M4_AR"])[0])
        ask = p.b(self.L["ED_PH"]) >= 2 and cam[1] < self.o["N8_FIGHT_CY"]
        self.arn["the robots' layer" if fight else "the walk's layer"] += 1
        if fight != ask:
            self.arn["the walk's layer kept, the robots' rows not yet wiped"] += 1
            if fight or not p.b(S["m8_wp"]):                    # (as this picture began: its own last rows may be the last ones owed)
                self.bad("whose layer A is", p, f"{fight} for {ask}")
        self.layers(p, cam, fight)
        return {"grid": [] if fight else self.grid(p), "fight": fight, "robots": self.big(p) if fight else []}, not fight

    def look(self, p, frames):
        S = self.S
        cam = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
        blink = p.n & 1
        part, may = self.part(p, cam)
        fight, grid = part["fight"], part["grid"]
        objs = self.places(p, self.objects(p), cam, fight)
        k, near = len(objs), bool(p.e(S["m8_bh"])[0])
        whose = {id(q): f and may for q, f in zip(objs, self.beh)}
        self.what = {id(q): self.said.get(i, "RoboCop" if i < self.nrob else "the crowd") for i, q in enumerate(objs)}
        assert len(self.beh) == k
        him = objs[self.each[0]:self.nrob] if self.each and self.each[0] < self.nrob else []                 # (his gun's flash and he)
        objs = self.gives_way(p, objs, cam, blink)
        if him and not any(a is him[0] and b is him[1] for a, b in zip(objs, objs[1:])):
            self.seen["his gun's flash gives way"] += 1
        beh = [whose[id(q)] for q in objs]
        if self.spoil:                                          # (tests/test_oc2b.py: a fault put into the list, which the check must find)
            self.spoil(objs, grid)
        hold = p.b(self.L["V9_HOLD"])
        self.holes(p)
        st = {"cam": list(cam), "objs": objs, "behind": beh, **part, "blink": blink, "text": self.text(p), "red": self.red(p)}
        self.seen["TIME red"] += st["red"]
        self.seen["POWER red" + " in the fight" * fight] += p.b(self.L["r_energy"]) < 8
        st["most"] = self.takes
        st["clear"] = p.e(self.build.far(34)["V9P_HUDC"] + 3)[0] == 27                            # (the HUD's call is FAR34's sc_hud: FAR_AT+27)
        hud, power = self.d.whole_hud(st), self.d.power(st)
        self.group(p, hud, power, cam)
        ns = p.e(0x3915)[0]
        real, exp, ns = self.table7(p, objs, cam, blink, len(hud) + len(self.letters7(p, len(hud), ns)), [power or b and near for b in beh])
        exp = exp[:self.takes]
        k = next((i for i in range(max(len(real), len(exp))) if i >= len(real) or i >= len(exp) or real[i][:2] != exp[i][:2] or real[i][3] != exp[i][3]
                  or not (exp[i][4] or real[i][2] in (exp[i][2], 0xFFF))), None)
        if k is not None:
            self.bad("the table", p, f"entry {k} of {len(real)} for {len(exp)}: {real[k] if k < len(real) else None} for {exp[k][:4] + (objs[exp[k][5]],) if k < len(exp) else None}; camera {cam}")
        m = self.d.draw(st, limit=16)
        if m.count.max() > 16:                                  # who is lost past a line's 16th, by kind
            for what in {self.what[id(objs[m.sprites[i][5]])] for i, _, out in self.d.lines(m) if out.any()}:
                self.lost[what] += 1
        c = m.banks[np.arange(212)[:, None], m.ent]
        want = (c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2]).astype(np.uint16)
        at = np.arange(212)[:, None]                            # the play's dots that wear a colour which a band has put there for the HUD (the model's own: what the data cannot give)
        t = (m.play[at, m.ent] != c).any(-1) & (m.who != HUD)
        if t.any():
            for k, n in zip(*np.unique(m.who[t], return_counts=True)):
                what = self.what[id(objs[k - 1])] if k > 0 else "layer A" if k == -1 else "layer B" if k == -2 else "none"
                self.tint[what] += 1
                ys = np.flatnonzero((t & (m.who == k)).any(1))
                self.tints.append((p.tick, cam, what, int(n), f"lines {ys[0]}-{ys[-1]}"))
        letters = self.letters7(p, len(hud), ns)
        if letters:
            self.seen["STAGE CLEAR"] += 1
        nd, box = [], ""
        for f in frames:
            d = f != want
            for x, y in letters:
                d[max(0, y):y + 16, max(0, x):x + 16] = False
            if d.any() and not f[d].any() and (hold or p.b(self.L["r_state"]) == 6 or letters or self.closing):      # a window's frame (his death's, the new life's, the round's end): the picture and black, nothing else
                self.nwin.append(p.tick)
                d[:] = False
            nd.append(int(d.sum()))
            if d.any():
                ys, xs = np.flatnonzero(d.any(1)), np.flatnonzero(d.any(0))
                box = f"x {xs[0]}-{xs[-1]}, y {ys[0]}-{ys[-1]}"
            if (letters or self.closing or p.b(self.L["r_state"]) == 6 and not p.b(self.L["lives"])) and not f.any():   # (closed: what comes next is the front's, or another picture)
                break
        if hold and p.tick <= 1:                                # (the round's first picture stands ready behind PLAYER 1 READY?: from its opening on)
            k9 = len(nd)
            while k9 and not nd[k9 - 1]:
                k9 -= 1
            nd = nd[k9:] or [0]
        self.res.append((p.n, p.tick, cam, max(nd), k, len(frames), hold, int(m.count.max()), box))
        t = p.tick + 1                                          # (the port's state before its tick n is MAME's after tick n; this picture is of the state after it)
        t += r7pix.r7cmp.DRAW if t > self.new else 0
        if self.arcm and t in self.arcm.run.ticks and t in self.arcm.run.own:
            self.arc["ticks"] += 1
            s = self.arcm.state(t)
            s["text"], s["blink"], s["red"], s["clear"] = st["text"], blink, st["red"], st["clear"]
            q = self.d.draw(s, limit=16)
            c = q.banks[np.arange(212)[:, None], q.ent]
            n = int((frames[-1] != (c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2])).sum())
            self.arc["equal"] += not n
            self.arcs.append((t, n))
            def plain(n):                                       # (the numbers that go by the place, as MAME's list has them)
                for w, v, k in (("TURTOP", "TURRET", 7), ("ROBTOP", "ROBOT", 9), ("SOLF", "SOL", 16)):
                    if not isinstance(n, str) and "N8_" + w in self.o and self.o["N8_" + w] <= n < self.o["N8_" + w] + k:
                        return n - self.o["N8_" + w] + self.o["N8_" + v]
                return n
            self.lists(t, s, [[plain(q[0])] + q[1:] for q in self.whole(objs)])
            a, b = (collections.Counter(tuple(q) for q in w if self.in_view(q, cam)) for w in (s["grid"], grid))
            for what, q in (("the grid: in both", a & b), ("the grid: MAME's alone", a - b), ("the grid: the ROM's alone", b - a)):
                self.arc[what] += sum(q.values())
                if "alone" in what and q:
                    self.alonex.setdefault(what, []).append((t, *q))
        if max(nd) and len(self.sheet) < self.nbad:
            self.sheet.append((p.tick, cam, frames[int(np.argmax(nd))].copy(), want))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("runs", nargs="+", help="or a course of tools/v9k/oc2/r8pilot.py, or looseN (r8walk.py), or meleeN, deepN (tools/v9k/oc5/fightwalk.py)")
    ap.add_argument("--after", type=float, default=0.0)
    ap.add_argument("--idle", type=int, default=20)
    ap.add_argument("--from", dest="a", type=int, default=1)
    ap.add_argument("--to", dest="b", type=int)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--noise", type=int, default=0)
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.0)
    ap.add_argument("--show", type=int, default=6)
    ap.add_argument("--bad", type=Path)
    for k in ("gate", "die", "arcade"):
        ap.add_argument("--" + k, action="store_true")
    z = ap.parse_args()
    fail = 0
    for run in z.runs:
        c = Check(z.prefix)
        c.drift = z.drift
        if not run.startswith("n8"):
            c.course(run, z.a, z.b or 10 ** 6, z.step, z.noise, z.opl, 8 if z.bad else 0, z.after, idle=z.idle)
        else:
            c.play(run, z.a, z.b, z.step, z.gate, z.noise, z.opl, z.die, 8 if z.bad else 0, z.arcade)
        r = c.res
        bad = [q for q in r if q[3]]
        cams = [q[2][1] for q in r]
        print(f"{run}: ticks {c.a}-{c.lg.n}: {len(r)} pictures ({sum(q[5] for q in r)} frames), camera y {min(cams, default=0)}-{max(cams, default=0)}: {len(r) - len(bad)} equal to the model in every dot, "
              f"{len(bad)} not; lines over 16 in {sum(q[7] > 16 for q in r)}, the most {max((q[7] for q in r), default=0)}" + (f"; ended: {c.lg.end}" if c.lg.end else "") + (f"; notes: {c.lg.notes[:200]}" if c.lg.notes else ""))
        for q in bad[:z.show]:
            print(f"    tick {q[1]} camera {q[2]}: {q[3]} dots in {q[8]}")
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
                if k.startswith("the grid"):
                    print(f"    {k} {v}", *(c.alonex[k][:z.show] if k in c.alonex else ()))
            print("  the first that stands in another order:", {f"{k[0]} before {k[1]} in MAME" if k != "lists" else k: v for k, v in c.orders.most_common(8)})
        print("  layer A:", dict(c.arn))
        if c.tint:
            print("  the play in a colour of the HUD's, in pictures:", dict(sorted(c.tint.items())), "; the most dots:", sorted(c.tints, key=lambda q: -q[3])[:3])
        if c.lost:
            print("  past a line's 16th sprite, in pictures:", dict(sorted(c.lost.items())))
        print("  seen:", dict(sorted(c.seen.items())))
        if z.bad and c.sheet:
            r7pix.sheet(c.sheet, z.bad.with_name(f"{z.bad.stem}_{run}{z.bad.suffix}"))
        fail += bool(bad or c.err)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
