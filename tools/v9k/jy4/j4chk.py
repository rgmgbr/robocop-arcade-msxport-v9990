#!/usr/bin/env python3
"""j4chk.py (jy4, 2026-12-18): map 4's pictures of a run (tools/v9k/jy4/j4run.tcl) against jy3's model.

    j4chk.py RUN ROM [--hooks] [--bad OUT.png] [--pics A-B]
        RUN: the run's folder (j4.bin, j4.jyb); ROM: the ROM's prefix (its labels); --hooks: the ROM draws the machines too
        (step jy6's: their places and order by tools/v9k/jy6/jy6chk.py's rules); --bad: a sheet of the frames that differ (the
        machine, the model, the difference)

For every picture: the list of objects that the rules' bytes ask for (build/archive/jy5/iface.md's blocks by jy3's numbers,
format.md), front to back, written here anew, not taken from what the engine drew; its pieces, as the model makes them, against
the sprite table: each entry's place, cell and bank, in order, none missing, none too many. LINECNT is the table's count.
For the frames: every pixel of the V9990's picture (tools/v9k/jy4/fastp1.py) against the model's (tools/v9k/jy3/v9pic4.py) of that
list, its camera and the HUD's characters made from the rules' bytes; the same with the memory at the frame's last line (a
tear). And the HUD's own sprites in every frame, the arena's too (its picture is step jy7's: tools/v9k/jy7/j7cmp.py)."""
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / "tools/v9k/jy3"))
sys.path.insert(0, str(K / "tools/v9k/jy4"))
sys.path.insert(0, str(K / "tools/v9k"))
import fastp1  # noqa: E402
import v9pic4  # noqa: E402

TORSOS = [0x48, 0, 1, 2, 3, 4, 0x15, 0x16, 0x17]


def labels(prefix, *far):
    out = {}
    for f in [f"{prefix}.labels"] + [f"{prefix}.far{n}.labels" for n in far]:
        for ln in open(f):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m:
                out.setdefault(m[1], int(m[2], 16))
    return out


class Pic:
    """A picture's record: n, t0, t1, the start's bytes b(a), w(a), m(a, n), the end's e(a, n)."""

    def __init__(self, n, t0, t1, d):
        self.n, self.t0, self.t1, self.d = n, t0, t1, d

    def m(self, a, n=1):
        for base, size, at in ((0xC000, 0x4000, 0), (0, 256, 0x4000), (0x1B80, 128, 0x4100), (0x3900, 256, 0x4180)):
            if base <= a < base + size:
                return self.d[at + a - base:at + a - base + n]
        raise KeyError(hex(a))

    ram = m                                                     # (jy6chk.py's name)

    def e(self, a, n=1):
        for base, size, at in ((0x3100, 512, 0x4280), (0x3400, 512, 0x4480), (0x3900, 256, 0x4680), (0x3D00, 256, 0x4780)):
            if base <= a < base + size:
                return self.d[at + a - base:at + a - base + n]
        raise KeyError(hex(a))

    def b(self, a):
        return self.m(a)[0]

    def w(self, a):
        return int.from_bytes(self.m(a, 2), "little")


def pictures(path):
    raw, at, out = Path(path).read_bytes(), 0, []
    while at < len(raw):
        assert raw[at:at + 4] == b"J4P1", at
        n, k, t0, t1 = struct.unpack_from("<Hidd", raw, at + 4)
        at += 26
        out.append(Pic(n, t0, t1, zlib.decompress(raw[at:at + k])))
        at += k
    return out


def s8(v):
    return v - 256 if v > 127 else v


def s16(v):
    return v - 65536 if v > 32767 else v


class Data(v9pic4.Data):
    """The model with the lives of the state (its own are the arcade's 1UP's place, always 2): the digits of the score and of HI come
    as 90xxh."""
    lives = 2

    def glyph(self, name):
        if name == "GL_TOP_0032":
            name = f"GL_TOP_003{self.lives}"
        elif name.startswith("GL_TOP_90"):
            name = "GL_TOP_00" + name[-2:]
        return super().glyph(name)

    arena = False                                               # (M4_AR: step jy7's switch, off in a ROM without it)

    def stretch(self, cx):
        k = [i for i, x in enumerate(self.low_from) if cx >= x][-1]
        return len(self.low_from) - 1 if self.arena else min(k, len(self.low_from) - 2)

    def scene(self, cx):
        return super().scene(cx if self.arena else min(cx, self.scenes[-1][0] - 1))


class Check:
    def __init__(self, run, rom, hooks=False):
        self.dir, self.L = Path(run), labels(rom)
        self.d = Data()
        self.testid = str(self.L["V9_TESTID"]) if self.L.get("V9_TESTID") else re.search(r"test(\d+)", str(rom) + " test54")[1]
        self.o, self.e = self.d.o, self.d.e
        self.hooks = hooks
        h = self.d.h
        at = self.e["V9_ETYPE"]
        self.ety = {t: (h[at + 4 * t] | h[at + 4 * t + 1] << 8, h[at + 4 * t + 2], h[at + 4 * t + 3]) for t in range(64)}
        self.lift = [s8(int(v) & 255) for v in v9pic4.asm_words(self.d.inc, "m4_lift")]
        self.en = {k: self.L[f"en_{k}"] - self.L["en_on"] for k in ("type", "x", "y", "frame", "face", "hid", "pal", "flash", "f1e", "land", "dead")}
        self.tk = (0, 0)                                        # the taker's flash: the tick it ends at, on
        self.err, self.first = collections.Counter(), {}
        self.c6 = None
        if hooks:
            sys.path.insert(0, str(K / "tools/v9k/jy6"))
            import jy6chk
            self.c6 = jy6chk.Check(None, rom)
            self.c6.start()

    def bad(self, what, p, more=""):
        self.err[what] += 1
        self.first.setdefault(what, []).append((p.n, more))

    # --- the list of a picture, front first: [number, x, y, flags] in the world (flags 1 green)
    def enemy(self, p, a, flash=None):
        E = self.en
        t = p.b(a + E["type"])
        base, nf, fl = self.ety.get(t, (0, 0, 0))
        f = p.b(a + E["frame"]) - 1 & 255
        if t >= 64 or not fl & 0x80 or f >= nf:
            return None
        on = p.b(a + E["flash"]) if flash is None else flash
        green, pv = 0, 0
        if fl & 1:
            pal = p.b(a + E["pal"])
            if on:
                if fl & 0x20:
                    green = 1
                pv = 2 if not fl & 0x20 else 0
            if on and fl & 0x20:
                pv = 2                                          # (its records keep their palettes there: set 2's are the plain ones)
            elif not on:
                pv = 1 if pal == 12 else 3 if fl & 0x40 and not ((2 * pal) ^ fl) & 0x1E else 0
        k = p.b(a + E["f1e"])
        return [base + ((pv * nf + f) * 3 + (k if k < 3 else 0)) * 2 + (p.b(a + E["face"]) & 1), p.w(a + E["x"]), p.w(a + E["y"]), green]

    def objects(self, p):
        L, o, e, E = self.L, self.o, self.e, self.en
        out = []
        # list 4: the explosions, HELP
        for i in range(7, -1, -1):
            a = L["EX4"] + 8 * i
            if 1 <= p.b(a) <= 6:
                out.append([self.ety[0x0E][0] + 6 * (p.b(a) - 1), p.w(a + 2), p.w(a + 4), 0])
        hos = L["H_BLK"]
        here = p.b(L["h_rec"]) == 0xFF
        if here and p.b(hos) and p.b(hos + E["type"]) == 4 and p.b(hos + E["land"]):
            out.append([o["M4_HELP"], p.w(hos + E["x"]), p.w(hos + E["y"]), 0])
        n0 = len(out)
        # his shots
        kinds = p.m(L["shot_kind3"], 32)
        for i in range(L["NSHOTS"]):
            a = L["shots"] + L["SHOT_LEN"] * i
            c = p.b(a)
            if c == 0xFF or kinds[c & 31] >= 5 or 48 <= c < 64:
                continue
            out.append([e["V9_W1_BASE"] + c - 16 if 16 <= c < 32 else e["V9_SH_BASE"] + kinds[c & 31], p.w(a + 2), p.w(a + 5), 0])
        n1 = len(out)
        # the enemies' bullets: the bullet or its spark, then its muzzle flash
        gren, at = [], []                                       # (at: each bullet's rank, 5 and its place in eb_tab)
        for i in range(20):
            a = L["eb_tab"] + 16 * i
            at += [5 + (i - 1) / 100] * (len(out) - n1 - len(at))
            t, d = p.b(a), p.b(a + 1)
            if not t:
                continue
            x, y = p.w(a + 3), p.w(a + 6)
            sp = p.b(a + 12)
            if 16 <= d < 20 and (not sp or t == 6):
                gren.append([e["V9_GR_BASE"] + d - 16, x, y + 7, 0])
            if t == 3 or t >= 7:
                continue
            if sp and t != 6:
                out.append([o["M4_SPARK"] + (5 <= d <= 8), x, y, 0])
                continue
            if d >= 16:
                continue
            out.append([e["V9_EBD_BASE"] + d + (16 if t == 5 else 0), x, y, 0])
            m = p.b(a + 13)
            if t <= 2 and not sp and m < 2:
                vx, vy = s16(p.w(a + 8)), s16(p.w(a + 10))
                fx = int.from_bytes(p.m(a + 2, 3), "little") - (m + 1) * vx >> 8
                fy = int.from_bytes(p.m(a + 5, 3), "little") - (m + 1) * vy >> 8
                out.append([e["V9_EBF_BASE"] + d, fx, fy, 0])
        at += [5.19] * (len(out) - n1 - len(at))
        # his punch's spark
        v = p.b(L["pk_vis"])
        if v:
            x, y = p.w(L["pk_x"]), p.w(L["pk_y"])
            if v & 8:
                q = p.m(L["shot_vel3"] + 4 * p.b(L["sk_c"]), 4)
                x, y = x + s8(q[1]), y + s8(q[3])
            out.append([e["V9_EB_BASE"] + 8, x, y, 0])
        rank = [0] * n0 + [3] * (n1 - n0) + at + [5.5] * (len(out) - n1 - len(at))
        out += self.robocop(p)
        rank += [6] * (len(out) - len(rank)) + [8] * len(gren)
        out += gren
        # the crowd
        sl = L["SL_LEN"]
        slots = [L["sl_blk"] + sl * i for i in range(2)] + [L["fo_blk"] + sl * i for i in range(5)] + \
            [L["XS_B2"] + sl * i for i in range(9)] + [4 + sl * i for i in range(6)] + ([hos] if here else []) + [L["AR_BLK"]]
        live = [a for a in slots if p.b(a) and (not p.b(a + E["hid"]) or p.b(a + E["type"]) == 5)]
        for t in (6, 5):
            out += [self.enemy(p, a) for a in live if p.b(a + E["type"]) == t]
        seen = []                                               # (jy8, msx/v9k/v9r4.asm m4_vis: a dead man in another's very picture and place)
        for a in live:
            t = p.b(a + E["type"])
            if t not in (3, 5, 6, 0x12):
                q = p.m(a + E["type"], E["face"] - E["type"] + 1) + p.m(a + E["pal"], E["f1e"] - E["pal"] + 1)
                if p.b(a + E["dead"]) and q in seen:
                    continue
                seen.append(q)
                out.append(self.enemy(p, a))
        a = L["sl_blk"]
        if p.b(a) and p.b(a + E["type"]) == 3:
            tick = p.b(L["cr_tk"])
            if p.b(L["tk_fl"]) and self.tkp != p.n:
                self.tk = (tick + 2 & 255, 1)
            on = 1 if self.tk[1] and (self.tk[0] - tick - 1 & 255) < 2 else 0
            if not on:
                self.tk = (0, 0)
            out.append(self.enemy(p, a, on))
        # the police car
        rank += [10] * (len(out) - len(rank))
        cx = p.w(L["cam_x"]) + 256
        if cx < 336:
            out.append([e["V9_CAR_BASE"] + (p.b(L["an_phase"]) & 3), 295, 735, 0])
        rank += [13] * (len(out) - len(rank))
        out += self.solids(p)
        rank += [14] * (len(out) - len(rank))
        lst = [(r, q) for r, q in zip(rank, out) if q]
        return self.machines(p, lst) if self.c6 else [q for _, q in lst]

    def machines(self, p, lst):
        """The list (rank, object) with the machines at their places in it, and the gantries' covering cells behind the presses (jy6chk.py)."""
        c = self.c6
        rank = {"slab": 1, "press": 2, "w3": 4, "bullet": 5, "lift": 7, "roller": 9, "magnet": 12}
        ms = [(rank[k], [n, x, y, 0]) for k, n, x, y in c.machines(p)]
        balls = iter([i for i, q in enumerate(ms) if q[0] == 5])                      # a fireball (its flash before it) by its place in eb_tab
        for i in range(20):
            if p.b(self.L["eb_tab"] + 16 * i) == 3:
                j = next(balls)
                if 0 <= ms[j][1][0] - self.o["M4_FBF"] < 9:
                    ms[j] = (5 + i / 100, ms[j][1])
                    j = next(balls)
                ms[j] = (5 + i / 100, ms[j][1])
        lst = sorted(lst + ms, key=lambda q: q[0])
        cx, cy, at = p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]) + 36, sum(r <= 2 for r, _ in lst)
        cov = []
        for k in (0, 1):
            if p.b(self.L["PRS"] + 11 * k) == 5:
                continue
            t, hit = c.gcov[k], set()
            for _, (n, x, y, _) in lst[at:]:
                for px, py, _, _ in self.pieces(n, x - cx, y - cy, p.n & 1):
                    hit |= {j for j in range(0, len(t), 3) if abs(t[j] - cx - px) < 16 and abs(t[j + 1] - cy - py) < 16}
            cov += [[t[j + 2], t[j], t[j + 1], 0] for j in sorted(hit)]
        return [q for _, q in lst[:at]] + cov + [q for _, q in lst[at:]]

    def arena(self, p):
        """Whether the picture is the arena's (M4_AR, msx/v9k/v9ram4.inc, as it leaves it: the next one's at its start): the model's
        last HUD stretch then too."""
        self.d.arena = bool((self.next.get(p.n) or p).b(0x1B8A))
        return self.d.arena

    def robocop(self, p):
        L, o = self.L, self.o
        if p.b(L["r_invul"]) and p.n & 1 and not p.b(L["V9_HOLD"]):  # (jy8: always there in the new life's first picture, the window's)
            return []
        green = 1 if p.m(0x3900, 256)[self.hurt9] else 0
        x, y, left = p.w(L["rx"]), p.w(L["ry"]), p.b(L["r_left"]) & 1
        b = p.b(L["r_body"])
        if b != 0xFF:
            return [[f"BODY+{(b - 0x1E) * 2 + left}", x, y, green]] if 0x1E <= b < 0x48 else []
        li = p.b(L["r_legs"]) - 0x0A
        if not 0 <= li <= 10:
            return []
        if p.b(L["ED_PH"]) and p.b(L["AR_ST"]) == 6:
            return [[o["M4_POSE"] + 2 * li + left, x, y, green]]
        t = p.b(L["r_torso"])
        if t not in TORSOS:
            return []
        ti, fl = TORSOS.index(t), p.b(L["r_flh"]) & 1
        if p.b(L["wp_cur"]) == 3 and 1 <= ti <= 5:
            out = [[o["M4_BLAST"] + ti - 1, x, y + self.lift[li], green]] if fl else []
            return out + [[o["M4_ROBO3"] + (li * 5 + ti - 1) * 2 + left, x, y, green]]
        return [[f"ROBO+{((li * 9 + ti) * 2 + fl) * 2 + left}", x, y, green]]

    def solids(self, p):
        L, o = self.L, self.o
        out, who = [], []
        self.who = who                                                           # (each one's index, the flying drum's 17: jy8/j8sol.py)
        st = lambda i: p.b(L["H_BLK"] + L["SDO_ST"] + i)                                                     # noqa: E731
        pt = lambda i: p.b(L["H_BLK"] + L["SDO_PT"] + 2 * i + 1)                                             # noqa: E731
        tick = p.b(L["cr_tk"])
        ob = lambda i: L["PAL_RAM"] + L["SDR_OBJ"] + 16 * i                                                  # noqa: E731
        place = lambda i: (p.w(ob(i) + L["SO_X"]), p.w(ob(i) + L["SO_Y"]))                                   # noqa: E731
        blink = lambda i: pt(i) & 0x80 and tick & 4                                                         # noqa: E731
        for i in range(p.b(L["cr_jk"] + 1)):
            a = ob(i)
            kind = p.b(a + 1)
            if kind >= 2:
                continue
            if kind == 0 and p.b(a + 2) != 0xFF:
                k, mk = p.b(a + 2), p.b(L["H_BLK"] + L["SDO_MK"] + i)
                if mk & 0x80 and not tick & 8:
                    at = None
                    if st(i):
                        at = None if mk & 0x40 else place(i)
                    elif mk & 0x40 and st(k) and not blink(k):
                        at = place(k)
                    if at:
                        out.append([o["M4_MARK"] + (mk & 7), *at, 0])
                        who.append(i)
            if not st(i) or p.b(a + L["SO_HID"]) or (kind == 1 and blink(i)):
                continue
            green = 1 if p.b(L["m3_flt"]) and p.b(L["m3_fli"]) == i + 1 else 0
            out.append([o["M4_SOL"] + (p.b(a) & 15), *place(i), green])
            who.append(i)
        a = L["PAL_RAM"] + L["SDR_DF"]
        if p.b(a):
            out.append([o["M4_SOL"] + 14 + (p.b(a + 5) & 1), p.w(a + 1), p.w(a + 3), 0])
            who.append(17)
        return out

    # --- the HUD's characters as the arcade has them (msx/v9k/v9hud.asm: their rules), the test ROM's number over 1UP
    def text(self, p):
        L, out = self.L, []
        out += [[2, 1 + i, 0x9030 + int(c)] for i, c in enumerate(self.testid)]
        out.append([2, 12, 0x81])
        sc = p.m(L["score"], 4).hex()
        hi = sc if int(sc) >= 50000 else "00050000"
        for s, row, col in ((hi, 2, 20), (sc, 3, 10)):
            s = s.lstrip("0").rjust(2, "0")
            for i, c in enumerate(reversed(s)):
                out.append([row, col - i, 0x9030 + int(c)])
        self.d.lives = min(9, max(0, p.b(L["lives"]) - 1))
        out += [[4, 15, 0x6100], [4, 16, 0x6101], [4, 17, 0x6102]]
        s = p.b(L["t_sec"])
        out += [[5, 14, 0x6030 + (p.b(L["t_min"]) & 15)], [5, 15, 0x603A], [5, 16, 0x6030 + (s >> 4)], [5, 17, 0x6030 + (s & 15)]]
        w, n = p.b(L["wp_cur"]), p.b(L["wp_ammo"])
        ic = {0: [(26, 0x10C6), (27, 0x10C4)], 1: [(26, 0x7072), (27, 0x7070)], 3: [(24, 0x207A), (25, 0x2078), (26, 0x2076), (27, 0x2074)]}.get(w, [])
        for c, v in ic + [(28, 0x20AA)] + ([(29, 0x20C2), (30, 0x20C0)] if n & 0x80 else [(29, 0x20AC + 2 * (n >> 4)), (30, 0x20AC + 2 * (n & 15))]):
            out += [[4, c, v], [5, c, v + 1]]
        e = p.b(L["r_energy"])
        out += [[29, 9 + i, 0x5084 + i] for i in range(4)] + self.bar(29, 13, e, max(1, p.b(L["r_emax"]) >> 3), 0x4064 if e >= 8 else 0x2064)
        if p.b(L["b_on"]):
            out += [[30, 8 + i, v] for i, v in enumerate((0x2045, 0x204E, 0x2045, 0x204D, 0x2059))]
            h, st = p.b(L["b_hp"]), p.b(L["b_step"])
            out += [[30, 13 + i, 0x2064] for i in range(8) if h and (i == 0 or h >= (i + 1) * st)]
        return out

    @staticmethod
    def bar(row, col, n, cells, full):
        out = []
        for i in range(cells):
            k = min(8, max(0, n - 8 * i))
            out.append([row, col + i, full if k == 8 else full + 8 - k if k else (full & 0xFF00) + 0x8F])
        return out

    def prepare(self, pics):
        self.hurt9 = self.L9["hurt9"] - 0x3900

    def pieces(self, n, ax, ay, blink):
        out = []
        for place, bank, flash, ox, oy in self.d.rec(self.d.number(n)):
            if flash and not blink:
                continue
            if -15 <= ax + ox <= 255 and -15 <= ay + oy <= 211:
                out.append((ax + ox, ay + oy, place, bank))
        return out

    def table(self, p, objs, cam, blink):
        """The sprite table against the list's pieces. Returns the HUD's count, the entries, the lines' counts."""
        ns, first = p.e(0x3915)[0], self.nhud
        sat = p.e(0x3400, 500)
        key = struct.unpack("<256H", p.e(0x3100, 512))
        got = []
        for i in range(first, ns):
            y, s, x, at = sat[4 * i:4 * i + 4]
            if at & 0x10:
                got.append(None)
                continue
            xx, y = x + 256 * (at & 3), y + 1 & 255
            got.append((xx - 1024 if xx >= 512 else xx, y - 256 if y > 240 else y, 0xFFF if key[s] >= 0xFF00 else key[s] & 0xFFF, at >> 6))
        real = [g for g in got if g]
        text = []                                               # STAGE CLEAR's letters, the first of the list (FAR34's, as on map 1)
        while real and real[0][2:] == (0xFFF, 1) and real[0][1] in (92, 108):
            text.append(real.pop(0))
        self.letters[p.n] = text
        exp = []
        for i, (n, x, y, f) in enumerate(objs):
            his = isinstance(n, str) or self.o["M4_ROBO3"] <= n < self.o["M4_ROBO3"] + 110 or n == self.o["M4_SOL"] + 5   # (or the sniper's rifle)
            for q in self.pieces(n, x - cam[0], y - cam[1] - 36, blink):
                green = f & 1
                up = q[3] == 2 and not green and q[1] < self.o["M4_TMAP_Y"] and his
                exp.append((q[0], q[1], 0xFFF if green or up else q[2], 2 if green else 1 if up else q[3], q[2], q[3], i))
        cnt = np.zeros(256, int)
        for i in range(ns):
            y, at = sat[4 * i], sat[4 * i + 3]
            if not at & 0x10:
                y = y + 1 & 255
                y = y - 256 if y > 240 else y
                cnt[max(0, y):min(212, y + 16)] += 1
        if (np.frombuffer(p.e(0x3D00, 212), np.uint8) != cnt[:212]).any():
            self.bad("LINECNT is not the table's", p)
        return real, self.late(p, exp, objs, cnt), cnt[:212], first

    def late(self, p, exp, objs, cnt):
        """(jy8, msx/v9k/v9pic4.asm r4_solb) The street's bullets and their flashes last in the table when one of the lines looked at in
        their pieces (four, 5 apart) has more than 16 sprites, the gantries' covers not yet among them."""
        o, his = self.o, self.bullet
        self.last = False
        bul = [q for q in exp if his(objs[q[6]][0])]
        if not bul or self.d.arena:
            return exp
        cov = np.zeros(256, int)
        for q in exp:
            if isinstance(objs[q[6]][0], int) and o["M4_GCOV"] <= objs[q[6]][0] < o["M4_VCOV"]:
                cov[max(0, q[1]):min(212, q[1] + 16)] += 1
        at = [y & 255 for q in bul for y in range(q[1], q[1] + 16, 5)]
        ns, last = p.e(0x3915)[0], p.e(0x39FF)[0] == p.e(0x3915)[0]
        if last and not any(cnt[y] > 16 for y in at if y < 212):
            self.bad("the bullets last, no line of theirs over 16", p)
        if not last and any(cnt[y] - cov[y] > 16 for y in at if y < 212) and ns + len(bul) < 126:
            self.bad("the bullets not last, a line of theirs over 16", p)
        self.last = last
        return [q for q in exp if not his(objs[q[6]][0])] + bul if last else exp

    def bullet(self, n):
        """an enemy's bullet, its muzzle flash, its spark, the sniper's fireball and its flash: what lies from g_ebs to g_ebe"""
        o, e = self.o, self.e
        return isinstance(n, int) and (0 <= n - e["V9_EBD_BASE"] < 32 or 0 <= n - e["V9_EBF_BASE"] < 16 or 0 <= n - o["M4_SPARK"] < 2
                                       or o["M4_FB"] <= n < o["M4_FBF"] + 9)

    def run(self, span=None):
        self.L9 = {k: v for k, v in labels_inc(K / "build/rom/far31x.inc").items()}
        pics = pictures(self.dir / "j4.bin")
        self.next = {a.n: b for a, b in zip(pics, pics[1:])}
        self.prepare(pics)
        self.tkp = -1
        self.done, self.lines, self.letters = {}, [], {}
        for p in pics:
            if span and not span[0] <= p.n <= span[1]:
                continue
            cam = (p.w(self.L["cam_x"]) + 256, p.w(self.L["cam_y"]))
            objs = self.objects(p)
            self.tkp = p.n
            blink = p.n & 1
            self.arena(p)
            sat = p.e(0x3400, 500)
            self.nhud = self.hud_n(p, cam)
            real, exp, cnt, first = self.table(p, objs, cam, blink)
            left = set() if self.c6 and self.arena(p) else self.match(p, objs, real, exp[:125 - first])
            if self.last:                                       # (the list as the table has it: the model's picture is drawn from it)
                order = sorted(range(len(objs)), key=lambda i: self.bullet(objs[i][0]))
                objs, left = [objs[i] for i in order], {k for k, i in enumerate(order) if i in left}
            self.done[p.n] = (p, cam, objs, blink, left)
            self.lines.append((p.n, cam, int(cnt.max()), cnt, len(real) + first))
            del sat
        return self.done

    def hud_n(self, p, cam):
        st = {"cam": list(cam), "text": self.text(p), "objs": []}
        h = self.d.hud(st)
        return len(h)

    def match(self, p, objs, real, exp):
        """real against exp. A solid may be left out whole (msx/v9k/v9gate.asm s16_sol: the props' rule). Returns the objects left out."""
        eq = lambda g, w: g[:2] == w[:2] and g[2:4] == w[2:4] or (w[2] == 0xFFF and g[:2] == w[:2] and g[2:4] == w[4:6])   # noqa: E731
        i, out, sol = 0, set(), range(self.o["M4_SOL"], self.o["M4_SOL"] + 16)
        marks = range(self.o["M4_MARK"], self.o["M4_MARK"] + 5)
        j = 0
        while j < len(exp):
            if i < len(real) and eq(real[i], exp[j]):
                i, j = i + 1, j + 1
                continue
            k = exp[j][6]
            n = objs[k][0]
            if isinstance(n, int) and (n in sol or n in marks) and (j == 0 or exp[j - 1][6] != k):
                out.add(k)
                while j < len(exp) and exp[j][6] == k:
                    j += 1
                continue
            self.bad("the table", p, f"entry {i} {real[i] if i < len(real) else None} for {exp[j]} of {objs[k]}")
            return out
        if j == len(exp) and i < len(real):
            self.bad("the table has more", p, f"{len(real) - i}: {real[i:i + 4]}")
        return out

    @staticmethod
    def layer(fr, k):
        """The first k sprites of a frame's table alone: bank x 16 + pen, the front one first, 0 none."""
        out, v = np.zeros((256 + 16, 256 + 16), np.int64), fr["v0"]
        for y, n, x, a in v[0x3FE00:0x3FE00 + 4 * k].reshape(k, 4).astype(int)[::-1]:
            b = v[0x30000 + 128 * (n & 0xF0) + 8 * (n & 15) + np.arange(16)[:, None] * 128 + np.arange(8)[None]]
            q = np.stack([b >> 4, b & 15], -1).reshape(16, 16).astype(np.int64)
            at = out[y + 1 & 255:(y + 1 & 255) + 16, x:x + 16]
            at[:] = np.where((q > 0) & (a & 0x13 == 0), q + (a >> 2 & 0x30), at)
        return out[:212, :256]

    @staticmethod
    def glyphs(hud):
        out = np.zeros((256 + 16, 256 + 16), np.int64)
        for x, y, q in hud[::-1]:
            at = out[y:y + 16, x:x + 16]
            at[:] = np.where(q > 0, q, at)
        return out[:212, :256]

    def frames(self):
        path = self.dir / "j4.jyb"
        self.nhudf, self.hudbad = 0, []
        res, last, kept = [], None, (None, None)
        for fr in frames(path):
            n = fr["n"]
            if n not in self.done:
                continue
            p, cam, objs, blink, left = self.done[n]
            self.arena(p)
            a, cnt = fastp1.draw(fr["v0"], fr["segs"])
            b = a if fr["v1"] is fr["v0"] else fastp1.draw(fr["v1"], fr["segs"])[0]
            st = {"cam": list(cam), "objs": [q for i, q in enumerate(objs) if i not in left], "blink": blink, "text": self.text(p)}
            if self.c6:
                st["nop"] = [k for k in (0, 1) if p.b(self.L["PRS"] + 11 * k) == 5]
            self.lives = p.b(self.L["lives"])
            hud = self.d.hud(st)
            self.nhudf += 1
            q = int((self.layer(fr, len(hud)) != self.glyphs(hud)).sum())
            if q and fr["segs"][0][1][8] & 0x80:
                self.hudbad.append((n, q))
            if self.c6 and self.arena(p):
                continue
            if kept[0] != n:                                    # (j4run.tcl's ::j4_rows: frames in a row of the same picture)
                kept = (n, self.d.draw(st, limit=16))
            m = kept[1]
            want = (m.rgb.astype(int) + 4) * 31 // 255
            d, t = (a != want).any(2), (a != b).any(2)
            for x, y, *_ in self.letters[n]:
                d[max(0, y):y + 16, max(0, x):x + 16] = False
            res.append((n, int(d.sum()), int(t.sum()), d, a, want, m, fr, cam))
            last = fr
        del last
        return res


def labels_inc(path):
    out = {}
    for ln in open(path):
        m = re.match(r"X\d+_(\w+):?\s+equ\s+0?([0-9A-Fa-f]+)h", ln)
        if m:
            out[m[1]] = int(m[2], 16)
    return out


def frames(path):
    """burst.tcl's records one frame at a time, with the picture's number."""
    f, v, cur = open(path, "rb"), None, None
    while True:
        h = f.read(17)
        if len(h) < 17:
            return
        k, t, line, n = struct.unpack("<cdii", h)
        d = f.read(n)
        if k == b"R":
            if line == 0:
                cur = {"t": t, "segs": [], "v0": None, "v1": None}
            cur["segs"].append((line, d[:64], d[64:]))
        elif k == b"N":
            cur["n"] = struct.unpack("<H", d)[0]
        elif k == b"V":
            if n:
                v = np.frombuffer(zlib.decompress(d), np.uint8)
            cur["v0" if line == 0 else "v1"] = v
            if line:
                yield cur


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    c = Check(argv[1], argv[2], "--hooks" in argv)
    span = None
    if "--pics" in argv:
        a, b = argv[argv.index("--pics") + 1].split("-")
        span = int(a), int(b)
    c.run(span)
    over = [(n, cam, m) for n, cam, m, cnt, k in c.lines if m > 16]
    print(f"{len(c.done)} pictures; entries at most {max(k for *_, k in c.lines)}; a line over 16 in {len(over)}: the most "
          f"{max(m for _, _, m, _, _ in c.lines)}, {over[:5]}")
    for k, v in c.err.items():
        print(f"  WRONG: {k}: {v}; first {c.first[k][:4]}"[:1200])
    r = c.frames()
    bad = [(q[0], q[1]) for q in r if q[1]]
    tear = [(q[0], q[2]) for q in r if q[2]]
    print(f"{len(r)} frames, {len(r) - len(bad)} equal in every pixel; differ: {bad[:30]}; torn: {tear[:20]}; "
          f"the HUD's sprites in {c.nhudf} frames, {len(c.hudbad)} wrong: {c.hudbad[:20]}")
    if "--bad" in argv and bad:
        ims, names = [], []
        for n, k, t, d, a, want, m, fr, cam in [q for q in r if q[1]][:12]:
            ims += [a, want, np.where(d[..., None], np.array([31, 0, 31]), a // 3)]
            names += [f"{n} cam {cam} {k} px", "the model", "where"]
        fastp1.sheet(ims, names, 3, argv[argv.index("--bad") + 1])
    return 1 if c.err or bad or tear or c.hudbad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
