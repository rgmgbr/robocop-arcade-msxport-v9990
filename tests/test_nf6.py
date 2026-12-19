"""Step nf6 (2026-12-19): the crane of round 5 (the code's map 3) on the V9990. Every check here is also given a wrong input, and must refuse it.

- the rules' bytes: the drawer (msx/v9k/v9boss5r.asm) reads the places that msx/crane.asm writes;
- in a small Z80 (tools/v9k/nf0/z80mini.py), from the newest build's own banks:
  - the ball's tick (bl_tick) at every angle and radius against the arcade's sum: its table at $A496, the radius x it / 256, rounded down;
  - the chain: every link where the ball would be at its radius, the last one first in the table, the ball behind them;
  - the cab's names in layer A's ring: its 12 x 14 at two places, a row a picture, nothing else of the memory touched; the switch with the
    crane's first picture and not before; the layer's scroll at every place of the cab; the green of a hit and when there is none;
- its rules as built: the voice $4D three times while it lives and none once it dies; a blow's loss, the kill; the clock that stands from the
  end of that tick on; the clear's start; the stage's clear of a tick with page 0 on the picture's segment (on the rules' page STAGE CLEAR did
  not come: 0 frames of 337);
- the crane's end: its 32 explosions at the ticks and the places of MAME's trace (step nf1's run n5n: skipped without it or without numpy, which
  the shared venv's python has: ~/.venvs/msxports/bin/python)."""
import importlib.util
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM, G5 = BUILD / "rom", BUILD / "v9k" / "game5"
CRANE, BOSS = ROOT / "msx" / "crane.asm", ROOT / "msx" / "v9k" / "v9boss5r.asm"
ARC = BUILD / "arcade" / "maincpu.bin"
RUNS = Path(os.environ.get("JY_RUNS") or Path.home() / "msxports-work/v9k/nf1_runs/mame")
os.environ.setdefault("JY_RUNS", str(RUNS))
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/jy1")]
import z80mini  # noqa: E402

BANK = 0x2000


def built():
    """the newest V9990 build's prefix that has the crane's bank, or None"""
    f = [p for p in ROM.glob("game_v9k*.far42.labels") if p.with_name(p.name[:-len(".far42.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return ROM / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far42.labels")] if f else None


def labels(path):
    out = {}
    for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text()):
        out.setdefault(m[1], int(m[2], 16))
    return out


class Cpu(z80mini.Z80):
    def step(self):
        op = self.m.rd(self.pc)
        if op in (0x2F, 0x37, 0x3F):                             # cpl, scf, ccf
            self.imm()
            if op == 0x2F:
                self.r["A"] ^= 255
            else:
                self.cf = 1 if op == 0x37 else 1 - self.cf
        else:
            super().step()

    def ed(self, op):
        rr = ("BC", "DE", "HL", "SP")[op >> 4 & 3]
        if op == 0x44:
            a = self.r["A"]
            self.r["A"] = -a & 255
            self.cf, self.zf, self.sf = int(a > 0), int(a == 0), (-a & 255) >> 7
        elif op & 0xCF == 0x4B:
            a = self.imm2()
            self.setp(rr, self.m.rd(a) | self.m.rd(a + 1) << 8)
        elif op & 0xCF == 0x43:
            a, v = self.imm2(), self.pair(rr)
            self.m.wr(a, v & 255)
            self.m.wr(a + 1, v >> 8)
        else:
            super().ed(op)


class Machine:
    """64 KB of memory with one far bank of the build at its place; calls out of it are noted and answered at once."""

    def __init__(self, rom, far):
        self.L = labels(f"{rom}.labels")
        self.F = labels(f"{rom}.far{far}.labels")
        raw = Path(f"{rom}.rom").read_bytes()
        n = self.L[f"FAR{far}_BANK"]
        self.at = self.L["FAR_AT"]
        self.mem = bytearray(b"\xA5" * 0x10000)                  # (what nobody has written is no zero)
        self.mem[self.at:self.at + BANK] = raw[n * BANK:(n + 1) * BANK]
        self.cpu = Cpu(self, self.out)
        self.stubs, self.ports, self.vram, self.ptr = {}, [], {}, 0

    def out(self, port, v):
        if port == 0x60:                                         # (V9_VRAM)
            self.vram[self.ptr] = v
            self.ptr += 1
        else:
            self.ports.append((port, v))

    def rd(self, a):
        return self.mem[a & 0xFFFF]

    def wr(self, a, v):
        a &= 0xFFFF
        if self.at <= a < self.at + BANK:
            raise ValueError(f"a write into the ROM at {a:04X}h")
        self.mem[a] = v

    def w(self, a, v=None):
        if v is None:
            return self.mem[a] | self.mem[a + 1] << 8
        self.mem[a], self.mem[a + 1] = v & 255, v >> 8 & 255

    def call(self, at):
        c = self.cpu
        c.sp, c.n = 0xFF00, 0
        c.push(0xFFFF)
        c.pc = at
        while c.pc != 0xFFFF:
            if c.pc in self.stubs:
                self.stubs[c.pc](c)
                c.pc = c.pop()
                continue
            if not self.at <= c.pc < self.at + BANK:
                raise ValueError(f"a call of {c.pc:04X}h")
            c.step()
            if c.n > 200_000:
                raise ValueError("no end")


class Names(unittest.TestCase):
    def equates(self, text):
        e = {"tc_slot": 0}
        for m in re.finditer(r"(?m)^(\w+):\s+equ (\w+)(?:\+(\d+))?\s", text):
            if m[2] in e:
                e[m[1]] = e[m[2]] + int(m[3] or 0)
        return e

    def differ(self, a, b):
        a, b = self.equates(a), self.equates(b)
        want = {"VN", "cn_on", "cn_x", "cn_fl", "bl_on", "bl_ang", "bl_r", "bl_px", "bl_py", "bl_x", "bl_y", "bl_tx", "bl_ty", "VR_BLK"}
        self.assertLessEqual(want, set(a) & set(b))
        return {k for k in want if a[k] != b[k]}

    def test_the_same_places(self):
        a, b = CRANE.read_text(), BOSS.read_text()
        self.assertEqual(self.differ(a, b), set())
        self.assertEqual(self.differ(a, b.replace("bl_r:      equ VN+25", "bl_r:      equ VN+24")), {"bl_r"})


@unittest.skipUnless(built() and ARC.exists(), "no build tree")
class Chain(unittest.TestCase):
    PX, PY = 1700, 295

    def setUp(self):
        self.T = struct.unpack(">65H", ARC.read_bytes()[0xA496:0xA496 + 130])
        self.rom = built()
        self.B, self.R = Machine(self.rom, 42), Machine(self.rom, 25)
        self.o = labels_inc(G5 / "v9p5.inc")

    def place(self, a, r):
        d = a if a < 64 else 128 - a
        dx, dy = r * self.T[64 - d], r * self.T[d]
        return self.PX + (dx >> 8 if a < 64 else -dx >> 8), self.PY + (dy >> 8)

    def ball(self, a, r, m=None):
        """bl_tick to the angle a with the radius r; its place, and the two values it leaves for the drawing"""
        m = m or self.R
        F = m.F
        m.stubs = {m.L["sfx"]: lambda c: None}
        for k, v in (("bl_on", 1), ("bl_age", 5), ("bl_r", r), ("bl_side", 3)):
            m.mem[F[k]] = v
        for k, v in (("bl_px", self.PX), ("bl_py", self.PY), ("bl_spd", 0x28 if a >= 64 else -0x28), ("bl_ang", a << 8)):
            m.w(F[k], v)
        m.call(F["bl_tick"])
        self.assertEqual(m.w(F["bl_ang"]) >> 8, a)
        return (m.w(F["bl_x"]), m.w(F["bl_y"])), (m.w(F["bl_tx"]), m.w(F["bl_ty"]))

    def drawn(self, a, r, at, t, m=None):
        m = m or self.B
        F, out = m.F, []
        m.stubs = {0x0FD7: lambda c: out.append((c.pair("BC"), c.pair("HL"), c.pair("DE")))}
        for k, v in (("bl_on", 1), ("bl_r", r), ("bl_ang", 0x77)):
            m.mem[F[k]] = v
        m.mem[F["bl_ang"] + 1] = a
        m.mem[m.L["ED_PH"]] = 2
        for k, v in (("bl_px", self.PX), ("bl_py", self.PY), ("bl_x", at[0]), ("bl_y", at[1]), ("bl_tx", t[0]), ("bl_ty", t[1])):
            m.w(F[k], v)
        m.call(F["c5_l3"])
        return out

    def wrong(self, angles, radii, B=None):
        bad = []
        for a in angles:
            for r in radii:
                at, t = self.ball(a, r)
                want = [(self.o["N3_LINK"], x - 11, y - 11) for x, y in (self.place(a, 8 * i) for i in range(r // 8 - 1))][::-1] + [(self.o["N3_BALL"], *self.place(a, r))]
                if at != self.place(a, r) or self.drawn(a, r, at, t, B) != want:
                    bad.append((a, r))
        return bad

    def test_every_angle_and_radius(self):
        self.assertEqual(self.o["N3_BALL"], 2943)
        self.assertEqual(self.wrong(range(0, 128), (88, 91, 96, 104, 111, 112, 120, 127, 128, 136)), [])

    def test_none_before_the_crane_nor_without_the_ball(self):
        m = self.B
        at, t = self.ball(40, 96)
        self.assertEqual(len(self.drawn(40, 96, at, t)), 12)
        for k, v in ((m.L["ED_PH"], 1), (m.F["bl_on"], 0)):
            out = []
            m.stubs = {0x0FD7: lambda c: out.append(1)}
            m.mem[m.L["ED_PH"]], m.mem[m.F["bl_on"]] = 2, 1
            m.mem[k] = v
            m.call(m.F["c5_l3"])
            self.assertEqual(out, [])

    def test_a_wrong_step_is_told(self):
        m = Machine(self.rom, 42)
        i = m.F["c5_mul"]
        self.assertEqual(m.mem[i], 0x29)
        m.mem[i] = 0                                             # (the links 4 px apart)
        self.assertGreater(len(self.wrong(range(0, 128, 16), (88, 136), m)), 10)


def labels_inc(path):
    out = {}
    for m in re.finditer(r"(?m)^(\w+):?\s+equ\s+(\w+)", Path(path).read_text()):
        v = m[2]
        try:
            out.setdefault(m[1], int(v[:-1], 16) if v[-1] in "hH" else int(v))
        except ValueError:
            pass
    return out


@unittest.skipUnless(built() and (G5 / "T5_cab3.inc").exists(), "no build tree")
class Cab(unittest.TestCase):
    def setUp(self):
        self.o = labels_inc(G5 / "v9p5.inc")
        w = [int(v[:-1], 16) if v[-1] in "hH" else int(v) for ln in (G5 / "T5_cab3.inc").read_text().splitlines()
             for v in re.findall(r"[0-9][0-9A-Fa-f]*h\b|\b\d+\b", ln.split(";")[0].split("dw")[-1]) if "dw" in ln.split(";")[0]]
        self.cab = [w[i:i + 168] for i in (0, 168)]
        self.assertEqual(len(w), 336)
        self.m = self.fresh()

    def fresh(self):
        m = Machine(built(), 42)

        def wadr(c):
            m.ptr = c.r["A"] << 16 | c.pair("DE")
        m.stubs = {m.L["r0_wadr"] if "r0_wadr" in m.L else m.F["r0_wadr"]: wadr}
        self.k = dict(m.L, **m.F)
        for a in (self.k["M4_AR"], self.k["c5_ld"], self.k["c5_r13"], self.k["c5_r13s"], self.k["cn_on"], self.k["cn_fl"], self.k["flow"],
                  self.k["V9_HOLD"], self.k["r_state"]):
            m.mem[a] = 0
        return m

    def pic(self, m, ph, x=1855, on=0, fl=0, **kw):
        k = self.k
        m.mem[k["ED_PH"]], m.mem[k["cn_on"]], m.mem[k["cn_fl"]] = ph, on, fl
        m.w(k["cn_x"], x)
        m.w(k["nxreg"], 0x3F07)
        m.w(k["M2_NYREG"], 292)
        for a, v in kw.items():
            m.mem[k[a]] = v
        m.call(k["c5_cam"])
        for a in kw:
            m.mem[k[a]] = 0
        return (m.mem[k["nxreg"]] | m.mem[k["nxreg"] + 1] << 3, m.w(k["M2_NYREG"]), m.mem[k["c5_r13"]], m.mem[k["M4_AR"]])

    def names(self, m):
        """the whole ring as written, None where nothing was"""
        out = {}
        for a, v in m.vram.items():
            out.setdefault(a - 0x7C000 >> 1, [None, None])[a & 1] = v
        return {q: lo | hi << 8 for q, (lo, hi) in out.items()}

    def want(self):
        return {64 * ((r + at) % 64) + 34 + c: self.cab[g][12 * r + c] for g, at in ((0, 40), (1, 8)) for r in range(14) for c in range(12)}

    def test_the_names(self):
        m = self.m
        for i in range(63):
            n = len(m.vram)
            self.assertEqual(self.pic(m, 1), (0x1FF, 292, 0, 0))
            self.assertEqual(len(m.vram) - n, 48 if i < 14 else 0)
        self.assertEqual(self.names(m), self.want())
        self.assertEqual(self.pic(m, 2, on=1), (0, 292, 0, 1))
        self.assertEqual(self.names(m), self.want())
        bad = self.want()
        bad[64 * 40 + 34 + 5] ^= 1
        self.assertNotEqual(self.names(m), bad)

    def test_the_names_at_once_when_the_crane_is_there(self):
        m = self.m
        self.pic(m, 1)
        self.assertEqual(self.pic(m, 2, on=1)[3], 1)
        self.assertEqual(self.names(m), self.want())

    def test_the_scroll(self):
        m = self.m
        self.pic(m, 2, on=1)
        for on in (1, 2):
            for x in range(1620, 1870):
                self.assertEqual(self.pic(m, 2, x, on), (max(0, 1855 - x), 292, 0, 1))
        self.assertEqual(self.pic(m, 2, 1700, 3)[0], 0)
        self.assertEqual(self.pic(m, 3, 1700, 0)[0], 0)

    def test_the_green(self):
        m = self.m
        self.pic(m, 2, on=1)
        g = (155, (292 + 256) % 512, self.o["P4_R13"] + 2, 1)
        self.assertEqual(self.pic(m, 2, 1700, 1, 2), g)
        self.assertEqual(self.pic(m, 2, 1700, 2, 1), g)
        plain = (155, 292, 0, 1)
        self.assertEqual(self.pic(m, 2, 1700, 1, 0), plain)
        self.assertEqual(self.pic(m, 2, 1700, 1, 2, r_state=6), plain)          # (a window closes next: R#13 0)
        self.assertEqual(self.pic(m, 2, 1700, 1, 2, flow=1), plain)
        self.assertEqual(self.pic(m, 2, 1700, 1, 2, V9_HOLD=1), plain)
        self.assertNotEqual(self.pic(m, 2, 1700, 1, 2, r_state=4), plain)


def deaths(text):
    """cr_die's rows: tick, dx, dy"""
    t = text[text.index("\ncr_die:"):text.index("CR_DIE_N:")]
    v = [((int(a) + 128) & 255) - 128 if i % 3 else int(a) for i, a in
         enumerate(re.sub(r"(-?\d+)&255", r"\1", re.sub(r";.*", "", t).split("cr_die:")[1].replace("db", ",").replace("\n", "")).replace(" ", "").strip(",").split(","))]
    return [tuple(v[i:i + 3]) for i in range(0, len(v), 3)]


@unittest.skipUnless(built(), "no build tree")
class Rules(unittest.TestCase):
    """the cab's tick and its losses in the bank as built, what they call outside answered at once"""
    def setUp(self):
        self.m = Machine(built(), 25)

    def voices(self, on, ages, m=None):
        m = m or self.m
        out = []
        m.stubs = {m.F[k]: lambda c: None for k in ("cn_turn", "cn_pivot", "cr_pump", "cn_hits", "cr_boom", "op_kill")}
        for a in ages:
            m.stubs[m.L["sfx"]] = lambda c: out.append((a, c.r["A"]))
            for k, v in (("cn_on", on), ("cn_fl", 0), ("bl_on", 1)):
                m.mem[m.F[k]] = v
            for k, v in (("cn_vx", 0), ("cn_age", a - 1), ("cn_dt", 20)):
                m.w(m.F[k], v)
            m.call(m.F["cf_cab"])
            self.assertEqual(m.w(m.F["cn_age"]), a)
        return out

    def test_the_voice(self):
        ages = [*range(40, 256), 49 + 256, 113 + 256, 241 + 256]
        self.assertEqual(self.voices(1, ages), [(49, 0x4D), (113, 0x4D), (241, 0x4D)])
        self.assertEqual(self.voices(2, ages), [])              # (dying: MAME n5y, killed in its 177th tick, says nothing in the 241st)
        m = Machine(built(), 25)
        i = m.mem.index(bytes((0x3A, *struct.pack("<H", m.F["cn_on"]), 0x3D, 0xB4)), m.F["cfc4"])      # ld a,(cn_on) / dec a / or h
        m.mem[i + 3] = 0xAF                                     # (xor a: whatever it does)
        self.assertEqual(self.voices(2, ages, m), [(49, 0x4D), (113, 0x4D), (241, 0x4D)])

    def blow(self, hp, loss, m=None):
        """a loss: the cab's energy and the bar's after it, its state, its flash, the points asked"""
        m = m or self.m
        pts = []
        m.stubs = {m.L["score_de"]: lambda c: pts.append(c.pair("DE"))}
        for k, v in (("cn_on", 1), ("cn_hp", hp), ("cn_fl", 0)):
            m.mem[m.F[k]] = v
        m.cpu.r["A"] = loss
        m.call(m.F["cn_damage"])
        return m.mem[m.F["cn_hp"]], m.mem[m.L["b_hp"]], m.mem[m.F["cn_on"]], m.mem[m.F["cn_fl"]], pts

    def test_the_losses(self):
        self.assertEqual(self.blow(30, 1), (29, 29, 1, 2, []))
        self.assertEqual(self.blow(5, 4), (1, 1, 1, 2, []))
        for hp, loss in ((1, 1), (4, 4), (3, 12)):              # the kill: dying, 2,500 points
            self.assertEqual(self.blow(hp, loss), (0, 0, 2, 2, [0x2500]))
        m = Machine(built(), 25)
        i = m.mem.index(bytes((0x11, 0x00, 0x25)), m.F["cn_damage"])
        m.mem[i + 2] = 0x20
        self.assertEqual(self.blow(1, 1, m)[4], [0x2000])

    def tick(self, on, dies, m=None):
        """a tick of the fight, the cab killed in it or not: the clock as the operator finds it and after the tick, the enemies' shots left"""
        m = m or self.m
        F, seen = m.F, []

        def cab(c):
            if dies:
                m.mem[F["cn_on"]] = 2
                m.w(F["cn_dt"], 0)
        m.stubs = {m.L["en_wait"]: lambda c: setattr(c, "zf", 1), F["cf_cab"]: cab, F["cf_ball"]: lambda c: None,
                   F["cf_op"]: lambda c: seen.append(m.mem[m.L["t_run"]])}
        m.mem[F["cn_on"]], m.mem[m.L["t_run"]] = on, 1
        m.w(F["cn_dt"], 7)
        for i in range(m.L["EB_N"]):
            m.mem[m.L["eb_tab"] + m.L["EB_LEN"] * i] = 1
        m.call(F["cr_life"])
        return seen[0], m.mem[m.L["t_run"]], sum(m.mem[m.L["eb_tab"] + m.L["EB_LEN"] * i] for i in range(m.L["EB_N"]))

    def test_the_clock(self):
        n = self.m.L["EB_N"]
        self.assertEqual(self.tick(1, False), (1, 1, n))
        self.assertEqual(self.tick(1, True), (1, 0, 0))         # (the operator's last shot is still heard: MAME n5ku, tick 4798)
        m = Machine(built(), 25)
        i = m.mem.index(bytes((0x78, 0x32, *struct.pack("<H", m.L["t_run"]))), m.F["cr_life"])
        self.assertLess(i, m.F["cf_cab"])
        m.mem[i] = 0x7C                                         # (ld a,h: not 0)
        self.assertNotEqual(self.tick(1, True, m)[1], 0)

    def clear(self, m, ph):
        """the end's start: its phase, ENEMY's bar, the events sent, the sounds and the tune asked"""
        L, out = m.L, []
        m.stubs = {L["sfx"]: lambda c: out.append(c.r["A"])}
        m.mem[L["ED_PH"]], m.mem[L["clr_ev"]], m.mem[L["b_on"]], m.mem[L["mus_q"]] = ph, 7, 1, 0x55
        m.call(m.F["cr_end"])
        return m.mem[L["ED_PH"]], m.mem[L["b_on"]], m.mem[L["clr_ev"]], out, m.mem[L["mus_q"]]

    def test_the_clears_start(self):
        stop = self.m.L["MQ_STOP"]
        self.assertEqual(self.clear(self.m, 2), (3, 1, 0, [1], stop))               # (ENEMY stays to the closing)
        self.assertEqual(self.clear(self.m, 3), (3, 1, 7, [], 0x55))                # (once)
        m = Machine(built(), 25)
        i = m.mem.index(bytes((0x32, *struct.pack("<H", m.L["ED_PH"]))), m.F["cr_end"])
        m.mem[i:i + 3] = bytes(3)
        self.assertNotEqual(self.clear(m, 2)[0], 3)

    def test_stage_clears_page(self):
        """The stage's clear of a tick runs with page 0 on the picture's segment: STAGE CLEAR's call is written there (msx/v9k/v9gate5.asm t5_ec)."""
        def way(m):
            F, L = m.F, m.L
            w = lambda op, a: bytes((op, *struct.pack("<H", a)))                                          # noqa: E731
            at, hook = F["t5_img"] + F["t5_ec"] - F["T5_AT"], bytes(m.mem[F["j5_hook"]:F["j5_hke"]])
            rows = {struct.unpack("<H", hook[i:i + 2])[0]: (hook[i + 2:i + 5], hook[i + 5:i + 8]) for i in range(0, len(hook), 8)}
            return (bytes(m.mem[at:at + 9]) == w(0xCD, F["T5_09"]) + w(0xCD, L["ed_clr"]) + w(0xC3, F["T5_15"])
                    and rows.get(L["clear_far2"] + 5) == (w(0xCD, L["ed_clr"]), w(0xCD, F["t5_ec"])))
        m = Machine(built(), 43)
        self.assertTrue(way(m))
        m.mem[m.F["t5_img"] + m.F["t5_ec"] - m.F["T5_AT"] + 1] ^= 1
        self.assertFalse(way(m))


class End(unittest.TestCase):
    @unittest.skipUnless((RUNS / "n5n").is_dir() and importlib.util.find_spec("numpy"), "no captures of step nf1, or no numpy")
    def test_the_explosions(self):
        import jycom
        jycom.STAGE = 3
        tr = jycom.Run("n5n").trace if hasattr(jycom, "Run") else {}
        t0 = next(t for t in sorted(tr) if any(o["type"] == 0x16 and o["dying"] for o in tr[t]["objs"].values()))
        seen, had = [], {}
        for t in range(t0 - 1, t0 + 125):
            now = {(s, o["x"], o["y"]): o["frame"] for s, o in tr[t]["objs"].items() if o["type"] == 0x0E}
            cab = next((o for o in tr[t]["objs"].values() if o["type"] == 0x16), None)
            for k in now:
                if cab and (k not in had or now[k] < had[k]):
                    seen.append((t - t0, k[1] - cab["x"], k[2] - cab["y"]))
            had = now
        rows = deaths(CRANE.read_text())
        self.assertEqual(len(rows), 32)
        k = seen[0][0] - rows[0][0]
        self.assertEqual([(t - k, x, y) for t, x, y in seen], rows)
        self.assertNotEqual([(t - k, x + 1, y) for t, x, y in seen], rows)


if __name__ == "__main__":
    unittest.main()
