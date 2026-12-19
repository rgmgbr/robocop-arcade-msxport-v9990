#!/usr/bin/env python3
"""jy6chk.py (jy6, 2026-12-18): map 4's pictures of a run (tools/v9k/jy6/jy6run.tcl) against jy3's model.

    jy6chk.py RUN ROM [--over]     RUN: the run's folder (j6.bin, sNNNNN.* frames); ROM: the ROM's prefix (its labels);
                                   --over: who stands on the lines past 16, by place of the camera

For every picture of the run:
  1. the machines drawn (presses, slabs, weapon 3's shots, the fireballs, the lift, the rollers, the magnets) are those that the
     rules' bytes of the tick ask for, by the formulas of build/archive/jy3/format.md written again here, at their places: none
     missing, none too many, none late;
  2. their depth: the order of the list (RANK below);
  3. the sprite table is the one the model makes of the list: every entry's place, cell and palette bank, the gantries'
     covering cells by the model's rule where the engine puts them; LINECNT is the table's. A solid may be out of the table
     whole, by map 2's props rule (msx/v9k/v9gate.asm s16_sol), only when its lines pass 16 with it, in the picture or in one
     of the S16_HOLD before it; such a picture's list is taken without it.
For the frames (V9990 pictures as shown): every pixel against tools/v9k/jy3/v9pic4.py's picture of the same list, the HUD's
sprites' squares left out (jy4's)."""
import collections
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(K / "tools/v9k/jy3"))
sys.path.insert(0, str(K / "tools/v9k/bn2"))
sys.path.insert(0, str(K / "tools/v9k/jy4"))
import v9pic4  # noqa: E402

GAME = 20000
N_RAM = 256 + 0xB00 + 0xA00 + 256
N_END = 512 + 512 + 256 + 256


def labels(prefix, *far):
    out = {}
    for f in [f"{prefix}.labels"] + [f"{prefix}.far{n}.labels" for n in far]:
        for ln in Path(f).read_text().splitlines():
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m:
                out.setdefault(m[1], int(m[2], 16))
    return out


def line(y):
    """An entry's first line from its byte 0 (the line before it)."""
    y = y + 1 & 255
    return y - 256 if y > 240 else y


class Pic:
    """A picture: n (v9_npic after it), t0, t1, objs [(kind, green, number, ax, ay, nsat)], ram(addr, size), end(addr, size)."""

    def __init__(self, n, t0, t1, objs, ram, end):
        self.n, self.t0, self.t1, self.objs, self._r, self._e = n, t0, t1, objs, ram, end

    def ram(self, a, n=1):
        if a < 256:
            at = a
        elif 0xC000 <= a < 0xCB00:
            at = 256 + a - 0xC000
        elif 0xD600 <= a < 0xD700:
            at = 256 + 0xB00 + 0xA00 + a - 0xD600
        else:
            assert 0xE000 <= a < 0xEA00, hex(a)
            at = 256 + 0xB00 + a - 0xE000
        return self._r[at:at + n]

    def b(self, a):
        return self.ram(a)[0]

    def w(self, a):
        return int.from_bytes(self.ram(a, 2), "little")

    def end(self, a, n=1):
        for base, size, at in ((0x3100, 512, 0), (0x3400, 512, 512), (0x3900, 256, 1024), (0x3D00, 256, 1280)):
            if base <= a < base + size:
                return self._e[at + a - base:at + a - base + n]
        raise KeyError(hex(a))

    def ew(self, a):
        return int.from_bytes(self.end(a, 2), "little")


def pictures(path):
    """The run's pictures; each new game's numbers have GAME more (jy6run.tcl)."""
    raw = Path(path).read_bytes()
    at, out, base, last = 0, [], 0, 0
    while at < len(raw):
        assert raw[at:at + 4] == b"J6P1", at
        n, k, t0, t1 = struct.unpack_from("<HHdd", raw, at + 4)
        if n < last:
            base += GAME
        last = n
        n += base
        at += 24
        objs = []
        for i in range(k):
            kind, g, num, ax, ay, ns = struct.unpack_from("<BBHhhB", raw, at + 12 * i)
            objs.append((kind, g, num, ax, ay, ns))
        at += 12 * k
        out.append(Pic(n, t0, t1, objs, raw[at:at + N_RAM], raw[at + N_RAM:at + N_RAM + N_END]))
        at += N_RAM + N_END
    return out


class Data(v9pic4.Data):
    """The model, with the HUD's entries of the engine's own table: counted on their lines, not drawn. Its last HUD stretch is the
    arena's: the engine has it, as the last scene, from the arena's switch on (M4_AR, step jy7), not from the camera's end alone."""
    entries = ()
    arena = 0

    def stretch(self, cx):
        return min(super().stretch(cx), len(self.low_from) - (1 if self.arena else 2))

    def number(self, n):
        return int(n[4:]) if isinstance(n, str) and n.startswith("REC+") else super().number(n)

    def hud(self, state):
        return [(x, y, np.zeros((16, 16), np.int64)) for x, y in self.entries]


class Check:
    def __init__(self, run, rom):
        self.dir = run and Path(run)                           # (None: no run, tests/test_jy6.py's own pictures)
        self.L = labels(rom, 14)
        self.d = Data()
        self.o = self.d.o
        self.pics = pictures(self.dir / "j6.bin") if run else []
        self.born = {}                                         # a fireball's first tick by its place
        self.tight, self.nout, self.nfull, self.hold = {}, 0, 0, self.s16_hold()  # the last picture whose lines passed 16 with a solid in
        g = json.loads((K / "build/v9k/game4/v9game4.json").read_text())
        self.types = sorted((v["entab"], "$" + k) for k, v in g["types"].items())      # the enemies' first numbers
        o = self.o
        self.gcov = [[int(v) for v in v9pic4.asm_words(re.sub(r"M4_GCOV\+(\d+)", lambda m: str(o["M4_GCOV"] + int(m[1])), self.d.inc),
                                                       f"m4_gcov{k}")[1:]] for k in (0, 1)]

    def s16_hold(self):
        m = re.search(r"^S16_HOLD:\s*equ\s+(\d+)", "\n".join(f.read_text() for f in (K / "msx/v9k").glob("v9ram*.inc")) +
                      (K / "msx/v9k/v9gate.asm").read_text(), re.M)
        return int(m[1])

    def bad(self, what, p, more=""):
        self.err[what] += 1
        self.first.setdefault(what, []).append((p.n, more))

    # --- 1. what the rules ask for: {class: [(number, x, y)]}
    def machines(self, p):
        L, o = self.L, self.o
        out = []
        blocks = [L["sl_blk"] + 41 * i for i in range(2)] + [L["fo_blk"] + 41 * i for i in range(5)] + [L["XS_B2"] + 41 * i for i in range(9)] + \
            [4 + 41 * i for i in range(6)]
        of = {k: L[f"en_{k}"] - L["en_on"] for k in ("type", "x", "y", "hid")}
        for a in blocks:
            if p.b(a) and p.b(a + of["type"]) == 0x12 and not p.b(a + of["hid"]):
                out.append(("slab", o["M4_SLAB"], p.w(a + of["x"]), p.w(a + of["y"])))
        for k in range(2):
            a = L["PRS"] + 11 * k
            x, y = p.w(a + 1), p.w(a + 3)
            if 1 <= p.b(a) <= 4:
                out += [("press", o["M4_PMID"] + (y == 670), x, y), ("press", o["M4_PCAP"] + max(0, y - 735), x, y),
                        ("press", o["M4_PROD"] + max(0, (751 - y) >> 4), x, 670), ("press", o["M4_PCOL"] + y - 670, x, 670)]
        for i in range(3):
            a = L["shots"] + 8 * i
            c = p.b(a)
            if 48 <= c < 64:
                out.append(("w3", o["M4_W3"] + 6 * (c - 48) + min(p.b(a + 7) >> 1, 5), p.w(a + 2), p.w(a + 5)))
        tk = p.b(L["cr_tk"])
        for i in range(20):
            a = L["eb_tab"] + 16 * i
            if p.b(a) != 3:
                self.born.pop(i, None)
                continue
            x, y, d = p.w(a + 3), p.w(a + 6), p.b(a + 1)
            if p.b(a + 12):
                out.append(("bullet", o["M4_SPARK"] + (5 <= d <= 8), x, y))
                self.born.pop(i, None)
                continue
            vx, vy = (int.from_bytes(p.ram(a + q, 2), "little", signed=True) for q in (8, 10))
            fx, fy = int.from_bytes(p.ram(a + 2, 3), "little") - vx, int.from_bytes(p.ram(a + 5, 3), "little") - vy
            if i not in self.born or self.born[i][2] != d:     # (seen first: its ticks so far are its moves, +13 of them and one)
                m = p.b(a + 13)
                self.born[i] = (tk - m - 1 & 255, (fx - m * vx >> 8, fy - m * vy >> 8), d)
            n = tk - self.born[i][0] & 255
            if n <= 4:
                out.append(("bullet", o["M4_FBF"] + d) + self.born[i][1])
            out.append(("bullet", o["M4_FB"] + 6 * d + min(max(0, n - 2) // 3, 5), x, y))
        if p.b(L["LF_RAM"]):
            out.append(("lift", o["M4_LIFT"], p.w(L["LF_RAM"] + 2), p.w(L["LF_RAM"] + 4)))
        for i in range(p.b(L["cr_jk"] + 1)):
            a = L["PAL_RAM"] + 96 + 16 * i
            if p.b(a + 1) == 3:
                f = p.b(L["H_BLK"] + 41 + i)
                out += [("roller", o["M4_ROLL"] + f, 567, 719), ("roller", o["M4_ROLL"] + 4 + (f + 1 & 3), 679, 719)]
                break
        for i in range(3):
            a = L["LF_RAM"] + 56 + 8 * i
            if p.b(a) in (1, 2):
                out.append(("magnet", o["M4_MAG"], p.w(a + 4), p.w(a + 2) + o["M4_MAG_DY"]))
        return out

    def mine(self, n):
        if isinstance(n, str):
            return None
        o = self.o
        for nm, a, b in (("slab", "M4_SLAB", "M4_PMID"), ("press", "M4_PMID", "M4_ROLL"), ("roller", "M4_ROLL", "M4_MAG"),
                         ("magnet", "M4_MAG", "M4_LIFT"), ("lift", "M4_LIFT", "M4_VEH"), ("w3", "M4_W3", "M4_FB"), ("bullet", "M4_FB", "M4_GCOV"),
                         ("cover", "M4_GCOV", "M4_VCOV")):
            if o[a] <= n < o[b]:
                return nm
        return None

    def pieces(self, p, n, ax, ay, blink):
        """[(x, y, place, bank)] of a number's record on the window, as put_s keeps them."""
        out = []
        for place, bank, flash, ox, oy in self.d.rec(self.d.number(n)):
            if flash and not blink:
                continue
            if -15 <= ax + ox <= 255 and -15 <= ay + oy <= 211:
                out.append((ax + ox, ay + oy, place, bank))
        return out

    def picture(self, p):
        """(the list with the covering cells as the model has them, the expected entries)."""
        L, o = self.L, self.o
        cx, cy = p.ew(0x3911), p.ew(0x3913)
        blink = (p.n - 1) & 1
        # (G_ON: the hit flash's green; its bit 7 is RoboCop's head in the top HUD band, M4_TMAP's: the model sees to it by itself)
        lst = [(("REC+%d" % n) if kind else n, int(0 < g < 128), ax, ay) for kind, g, n, ax, ay, ns in p.objs if kind or self.mine(n) != "cover"]
        drawn = [(n, ax, ay) for n, g, ax, ay in lst if not isinstance(n, str) and self.mine(n)]
        # 1
        want = self.machines(p)
        seen = lambda q: bool(self.pieces(p, q[0], q[1], q[2], True))                                                # noqa: E731
        w = [(n, x - cx, y - cy) for c, n, x, y in want]
        spark = range(o["M4_SPARK"], o["M4_SPARK"] + 4)
        a, b = collections.Counter(q for q in w if q[0] not in spark and seen(q)), collections.Counter(q for q in drawn if seen(q))
        if a != b:
            self.bad("a machine missing, late or too many", p, f"asked {dict(a - b)} drawn {dict(b - a)}")
        stars = collections.Counter(q for q in w if q[0] in spark and seen(q))      # (the engine's other bullets end in the same ones)
        here = collections.Counter((n, ax, ay) for n, g, ax, ay in lst)
        if stars - here:
            self.bad("a fireball's star missing", p, str(dict(stars - here)))
        self.nstar += sum(stars.values())
        for c in {self.mine(q[0]) for q in b}:
            self.seen[c] += 1
        for q in b:
            c = self.mine(q[0])
            self.nums[c].add(q[0])
            self.at[c].add((q[1] + cx, q[2] + cy))
        # 2
        rank = []
        for i, (n, g, ax, ay) in enumerate(lst):
            c = None if isinstance(n, str) else self.mine(n)
            rank.append({"slab": 1, "press": 2, "w3": 4, "bullet": 5, "lift": 7, "roller": 9, "magnet": 12}.get(c) if c else self.other(n))
        rr = [r for r in rank if r is not None]
        if rr != sorted(rr):
            self.bad("the order", p, str(list(zip(lst, rank))))
        # 3: the covering cells
        at = max([i + 1 for i, r in enumerate(rank) if r is not None and r <= 2] or [0])
        out = []
        for k in (0, 1):
            if p.b(L["PRS"] + 11 * k) == 5:
                continue
            t, hit = self.gcov[k], set()
            for n, g, ax, ay in lst[at:]:
                for x, y, place, bank in self.pieces(p, n, ax, ay, blink):
                    for j in range(0, len(t), 3):
                        if abs(t[j] - cx - x) < 16 and abs(t[j + 1] - cy - y) < 16:
                            hit.add(j)
            out += [(t[j + 2], 0, t[j] - cx, t[j + 1] - cy) for j in sorted(hit)]
        whole = lst[:at] + out + lst[at:]
        self.cov[len(out)] += 1
        ent = []
        for i, (n, g, ax, ay) in enumerate(whole):
            ent += [q + (g, i) for q in self.pieces(p, n, ax, ay, blink)]
        return whole, ent, (cx, cy), blink

    def other(self, n):
        """Where the engine's other objects stand: the explosions and HELP 0, his shots 3, the enemies' bullets 5, RoboCop 6, the grenades 8."""
        if isinstance(n, str):
            return 6
        e, o = self.d.e, self.o
        if n < 18 or n == o["M4_HELP"]:
            return 0
        if e["V9_SH_BASE"] <= n < e["V9_SH_BASE"] + 5 or e["V9_W1_BASE"] <= n < e["V9_W1_BASE"] + 16:
            return 3
        if e["V9_EBD_BASE"] <= n < e["V9_EBD_BASE"] + 16:
            return 5
        if e["V9_GR_BASE"] <= n < e["V9_GR_BASE"] + 4:
            return 8
        if o["M4_SOL"] <= n < o["M4_SOL"] + 16 or o["M4_MARK"] <= n < o["M4_MARK"] + 5:
            return 14
        return None

    def left_out(self, p, whole, ent, real, first):
        """The solids (with their marker) the props rule keeps out of the table: their places in whole; wrong when their lines had
        room with them in this picture and in the S16_HOLD before it."""
        cx, o = p.ew(0x3911), self.o
        of = collections.defaultdict(list)
        for e in ent:
            of[e[5]].append(e)
        sol = lambda n: not isinstance(n, str) and (o["M4_SOL"] <= n < o["M4_SOL"] + 16 or o["M4_MARK"] <= n < o["M4_MARK"] + 5)      # noqa: E731
        groups, i = [], 0
        while i < len(whole):
            n, g, ax, ay = whole[i]
            if sol(n) and n >= o["M4_MARK"] and i + 1 < len(whole) and sol(whole[i + 1][0]) and whole[i + 1][0] < o["M4_MARK"]:
                groups.append((i, i + 1))
                i += 1
            elif sol(n):
                groups.append((i,))
            i += 1
        cnt = np.zeros(256, int)
        cnt[:] = 0
        sat = p.end(0x3400, 500)
        for i in range(first):
            if not sat[4 * i + 3] & 0x10:
                y = line(sat[4 * i])
                cnt[max(0, y):min(212, y + 16)] += 1
        inside = {i for g in groups for i in g}
        at = 0
        for i in range(len(whole)):
            if i not in inside:
                at += len(of[i])
                if self.mine(whole[i][0]) != "cover":          # (the covering cells come after the solids' gate)
                    for e in of[i]:
                        cnt[max(0, e[1]):min(212, e[1] + 16)] += 1
        gone = set()
        def key(i):                                             # (a marker's number steps: its place tells it; the flying drum moves)
            n, g, ax, ay = whole[i]
            return "drum" if n - o["M4_SOL"] in (14, 15) else ("mark" if n >= o["M4_MARK"] else n, ax + cx)
        here = lambda es, k: bool(es) and [e[:2] for e in es] == [r[:2] for r in real[k:k + len(es)]]                    # noqa: E731
        for g in groups:
            # a marker and the solid after it: one solid's two pictures (in or out together) or two solids at one place
            alone = [(i,) for i in g]
            es = [e for i in g for e in of[i]]
            if not es:
                continue
            most = cnt.copy()
            for e in es:
                most[max(0, e[1]):min(212, e[1] + 16)] += 1
            over = max(most[max(0, e[1]):min(212, e[1] + 16)].max() for e in es) > 16
            for part in [g] if here(es, at) else alone:
                es = [e for i in part for e in of[i]]
                if not es:
                    continue
                keys = [key(i) for i in (part if here([e for i in g for e in of[i] if i not in part], at) else g)]
                if over:
                    self.tight.update((k, p.n) for k in keys)
                if here(es, at):
                    at += len(es)
                    for e in es:
                        cnt[max(0, e[1]):min(212, e[1] + 16)] += 1
                    continue
                if p.end(0x3915)[0] == 125:                     # (the table full: whoever comes last is cut)
                    self.nfull += 1
                    return gone
                gone |= set(part)
                self.nout += 1
                if p.n - max(self.tight.get(k, -99) for k in keys) > self.hold:
                    self.bad("a solid left out with room", p, str(keys))
        return gone

    def table(self, p, whole, ent):
        ns = p.end(0x3915)[0]
        first = p.objs[0][5] if p.objs else ns
        sat = p.end(0x3400, 500)
        key = struct.unpack("<256H", p.end(0x3100, 512))
        got = []
        for i in range(first, ns):
            y, s, x, at = sat[4 * i:4 * i + 4]
            if at & 0x10:
                got.append(None)
                continue
            xx = x + 256 * (at & 3)
            got.append((xx - 1024 if xx >= 512 else xx, line(y), key[s] & 0xFFF, at >> 6, at >> 5 & 1))
        real = [g for g in got if g]
        self.out = self.left_out(p, whole, ent, real, first)
        exp = [e for e in ent if e[5] not in self.out][:125 - first]
        if len(real) != len(exp):
            self.bad("the table's entries", p, f"{len(real)} for {len(exp)}")
        for g, w in zip(real, exp):
            copy = g[2] >> 8 == 15 and (g[2] & 255) == (4 * (w[2] + 1) & 255)   # (r4_grn: SLOTKEY FFh and its entry's low byte)
            head = w[3] == 2 and not w[4] and w[1] < self.o["M4_TMAP_Y"] and g[3] == 1 and copy
            if g[:2] != w[:2] or not (g[2:4] == w[2:4] or head or w[4] and g[3] == 2 and copy):
                self.bad("an entry of the table", p, f"{g} for {w}")
                break
        cnt = np.zeros(256, int)
        for i in range(ns):
            y, at = sat[4 * i], sat[4 * i + 3]
            if not at & 0x10:
                y = line(y)
                cnt[max(0, y):min(212, y + 16)] += 1
        if (np.frombuffer(p.end(0x3D00, 212), np.uint8) != cnt[:212]).any():
            self.bad("LINECNT", p)
        return first, ns, cnt[:212]

    def start(self):
        self.err, self.first = collections.Counter(), {}
        self.seen, self.cov = collections.Counter(), collections.Counter()
        self.nums, self.at = collections.defaultdict(set), collections.defaultdict(set)
        self.lines, self.most, self.nstar, self.narena = [], collections.Counter(), 0, 0

    def run(self):
        self.start()
        out = {}
        for p in self.pics:
            if p.b(self.L["ED_PH"]):                            # (the boss's arena: step jy7's, tools/v9k/jy7)
                self.narena += 1
                continue
            whole, ent, cam, blink = self.picture(p)
            first, ns, cnt = self.table(p, whole, ent)
            whole = [q for i, q in enumerate(whole) if i not in self.out]
            self.most[ns] += 1
            self.lines.append((p.n, cam, int(cnt.max()), whole, first, cnt))
            out[p.n] = (p, whole, cam, blink, first)
        self.done = out
        return out

    def totals(self):
        o = self.o
        return {"press": o["M4_ROLL"] - o["M4_PMID"], "slab": 1, "roller": 8, "magnet": 1, "lift": 1, "w3": 5 * 6, "bullet": 9 * 6 + 9 + 2}

    def who(self, n):
        """(the fullest line of picture n, its sprites, {who: how many of them})."""
        p, whole, (cx, cy), blink, first = self.done[n]
        cnt = next(l[5] for l in self.lines if l[0] == n)
        y = int(cnt.argmax())
        by = collections.Counter()
        sat = p.end(0x3400, 500)
        by["HUD"] = sum(1 for i in range(first) if not sat[4 * i + 3] & 0x10 and 0 <= y - line(sat[4 * i]) < 16)
        for q, g, ax, ay in whole:
            k = sum(1 for e in self.pieces(p, q, ax, ay, blink) if 0 <= y - e[1] < 16)
            if k:
                by[self.name(q)] += k
        return y, int(cnt.max()), by

    def name(self, n):
        """An object's name: a machine's class, one of the engine's others, or the enemy's type by his ENTAB numbers."""
        if self.mine(n):
            return self.mine(n)
        k = self.other(n)
        if k is not None:
            return {0: "explosion, HELP", 3: "his shots", 5: "bullets", 6: "RoboCop", 8: "grenades", 14: "solids"}[k]
        return next((t for a, t in reversed(self.types) if a <= n), "crowd")

    def over(self, limit=16, step=64):
        """The pictures with a line past the limit by the camera's place: [(camera, pictures, the most, who stands there then)]."""
        at = collections.defaultdict(list)
        for n, cam, m, w, f, cnt in self.lines:
            if m > limit:
                at[cam[0] // step * step].append((m, n))
        out = []
        for c in sorted(at):
            m, n = max(at[c])
            y, k, by = self.who(n)
            most = collections.Counter()
            for _, q in at[c]:
                for nm, v in self.who(q)[2].items():
                    most[nm] = max(most[nm], v)
            out.append((c, len(at[c]), m, n, y, by, most))
        return out

    def model(self, n):
        """(the model's picture n, 5 bits; its Picture; the HUD's squares, jy4's, left out of a comparison; its state)."""
        p, whole, (cx, cy), blink, first = self.done[n]
        s = {"cam": [cx, cy - 36], "objs": [[q, ax + cx, ay + cy, g] for q, g, ax, ay in whole], "blink": blink,
             "nop": [k for k in (0, 1) if p.b(self.L["PRS"] + 11 * k) == 5]}
        if p.b(self.L["wp_cur"]) == 3:
            s["text"] = [[4, 0, 0x2074]]
        sat = p.end(0x3400, 500)
        hud, at = np.zeros((212, 256), bool), []
        for i in range(first):
            y, sl, x, a = sat[4 * i:4 * i + 4]
            if not a & 0x10:
                hud[max(0, line(y)):max(0, line(y) + 16), x:x + 16] = True
                at.append((x, line(y)))
        self.d.entries = at
        m = self.d.draw(s, limit=16)
        return (m.rgb.astype(int) + 4) * 31 // 255, m, hud, s

    def frames(self, limit=0):
        """The frames taken at some pictures (bnshot.tcl), every pixel. A frame's memory is read at its first line; the blank's last
        names may go in during its first lines (notes: vram N FIRST LAST): rows past those lines that differ are told apart, "late"."""
        import shot
        names = sorted(self.dir.glob("s*.v9state"))[:limit or None]
        res = []
        for f in names:
            n = int(f.read_text().split()[3])
            pre = str(f)[:-8]
            if n not in self.done or not Path(pre + ".v9r13").exists():        # (cut off by the run's end)
                continue
            pic, notes = shot.frame(pre)
            want, m, hud, s = self.model(n)
            d = (pic != want).any(2) & ~hud
            last = notes["vram"][2]
            late = last >= 0 and d.any() and not d[:last + 2].any()
            res.append((n, int(d.sum()), d, pic, want, m, pre, notes, hud, s, late))
        return res

    def burst(self, path):
        """Every V9990 frame of a stretch (tools/v9k/jy4/burst.tcl): [(frame, its picture, pixels wrong, pixels that come right
        only with the memory of the frame's last line, their first row)]. The picture is the one of those about its count that fits best."""
        import fastp1
        out, models = [], {}
        for i, f in enumerate(fastp1.burst(path)):
            k = int.from_bytes(f["m"][0x3902:0x3904], "little")
            p0, p1 = (fastp1.draw(f[v], f["segs"])[0] for v in ("v0", "v1"))
            best = None
            for n in (g * GAME + k + j for g in range(self.pics[-1].n // GAME + 1) for j in (-1, 0, 1)):
                if n not in self.done:
                    continue
                if n not in models:
                    models[n] = self.model(n)
                want, m, hud, s = models[n]
                d0, d1 = ((q != want).any(2) & ~hud for q in (p0, p1))
                bad, late = d0 & d1, d0 & ~d1
                r = (int(bad.sum()), int(late.sum()), int(late.any(1).argmax()) if late.any() else -1, n)
                if best is None or r[:2] < best[:2]:
                    best = r
            if best:
                out.append((i, best[3], best[0], best[1], best[2]))
        return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    c = Check(argv[1], argv[2])
    c.run()
    print(f"{len(c.pics) - c.narena} pictures (and {c.narena} in the arena, step jy7's); with a machine of each kind: {dict(c.seen)}; "
          f"covering cells a picture: {sorted(c.cov.items())}")
    print("the entries at most:", sorted(c.most.items())[-3:], "; solids left out by the props rule:", c.nout,
          "; pictures with the table full:", c.nfull)
    over = [(n, cam, m) for n, cam, m, w, f, cnt in c.lines if m > 16]
    print(f"pictures with a line over 16: {len(over)}", over[:8])
    tot = c.totals()
    print("numbers drawn:", ", ".join(f"{k} {len(c.nums[k])} of {tot[k]}" for k in tot), "; magnets at x", sorted({x for x, y in c.at["magnet"]}),
          "; stars", c.nstar, "; lift y", [f(y for x, y in c.at["lift"]) for f in (min, max)] if c.at["lift"] else "-")
    if "--over" in argv:
        for cam, k, m, n, y, by, most in c.over():
            print(f"  camera {cam}-{cam + 63}: {k} pictures over 16, the most {m} (picture {n}, line {y}): {dict(by)}; the most of each {dict(most)}")
    for k, v in c.err.items():
        print(f"  WRONG: {k}: {v}; first {c.first[k][:3]}"[:1500])
    r = c.frames()
    late = [(q[0], q[1], "written to line %d, rows from %d" % (q[7]["vram"][2], int(q[2].any(1).argmax()))) for q in r if q[1] and q[10]]
    bad = [(q[0], q[1]) for q in r if q[1] and not q[10]]
    print(f"{len(r)} frames, {len(r) - len(bad) - len(late)} equal in every pixel; {len(late)} read before the blank's last names were in: "
          f"{late[:8]}; {len(bad)} differ: {bad[:40]}")
    for f in sorted(c.dir.glob("*.jyb")):
        b = c.burst(f)
        wrong = [q for q in b if q[2]]
        back = [(x[0], x[1], y[1]) for x, y in zip(b, b[1:]) if y[1] < x[1]]
        print(f"{f.name}: {len(b)} V9990 frames in a row, pictures {b[0][1]}-{b[-1][1]}; {len(wrong)} with a wrong pixel {wrong[:6]}; "
              f"names still coming below the beam in {[(q[0], q[3], q[4]) for q in b if q[3]][:6]}; back to an older picture: {back}")
        bad += wrong
    return 1 if c.err or bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
