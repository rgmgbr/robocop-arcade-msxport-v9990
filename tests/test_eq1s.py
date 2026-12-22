"""Step eq1s (2026-12-21): the wait for the boss with its music, in map 1's order (docs/HW_OPL4.md G4), run in a small Z80 (tools/v9k/nf0/z80mini.py) from
the newest V9990 build's own banks (or the build that EQ1S_BUILD names: a prefix; test ROM 59's fails here, as it must).

The boss point's tick (map 2's van, round 4's vehicles, round 5's crane) runs with an invented crowd: the round's tune plays on while anybody still waits;
its fade is asked in the tick in which nobody does; the boss comes with its tune 63 ticks later; with nobody waiting at the boss point, the arcade's ticks."""
import os
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools/v9k/nf0"))
sys.path.insert(0, str(ROOT / "tools/v9k/hs1"))
import hsnext  # noqa: E402
import startup  # noqa: E402
import z80mini  # noqa: E402

FADE, BOSS = 0xFE, 2
LATE = 150                      # the ticks that map 1's ED-209 may wait for room after its fade (msx/v9k/v9gate.asm G_EDIN), and the van


def built():
    if os.environ.get("EQ1S_BUILD"):
        return os.environ["EQ1S_BUILD"]
    d = ROOT / "build" / "rom"
    f = [p for p in d.glob("game_v9k*.far34.labels") if p.with_name(p.name[:-len(".far34.labels")] + ".rom").exists()] if d.is_dir() else []
    return str(max(f, key=lambda p: p.stat().st_mtime))[:-len(".far34.labels")] if f else None


class World:
    def __init__(self, bank):
        self.raw = bytearray(65536)
        self.raw[0xA000:0xC000] = bank

    def rd(self, a):
        return self.raw[a]

    def wr(self, a, v):
        if 0xA000 <= a < 0xC000:
            raise ValueError(f"a write into the bank at {a:04X}h")
        self.raw[a] = v

    def w16(self, a, v):
        self.raw[a], self.raw[a + 1] = v & 255, v >> 8


@unittest.skipUnless(built(), "no build tree")
class Wait(unittest.TestCase):
    """one round's boss point, tick by tick: a crowd function sets who waits before each tick"""
    @classmethod
    def setUpClass(cls):
        cls.pre = built()
        cls.rom = Path(cls.pre + ".rom").read_bytes()
        cls.main = startup.labels(cls.pre + ".labels")

    def play(self, far, tick, spawn, after, crowd, ticks=2400):
        """[(tick, request)], the tick of the boss: the boss's own routines are traps"""
        lab = {**self.main, **startup.labels(f"{self.pre}.{far}.labels")}
        w = World(self.rom[lab[far.upper() + "_BANK"] * 8192:][:8192])
        z = z80mini.Z80(w)
        w.w16(lab["cam_x"], 1000)
        w.w16(lab["st_cam_max"], 1000)
        if far == "far11":
            w.w16(lab["cam_y"], lab["B4_CAMY"])
        came, asked = [], []
        z.traps[lab["fx_far"]] = lambda c: self.far(c, lab, w)
        z.traps[lab[spawn]] = lambda c: came.append(self.t)
        for n in after:
            z.traps[lab[n]] = lambda c: None
        for self.t in range(ticks):
            crowd(self.t, w, lab)
            z.n, z.sp = 0, 0xF000
            z.call(lab[tick])
            if w.raw[lab["mus_q"]]:
                asked.append((self.t, w.raw[lab["mus_q"]]))
                w.raw[lab["mus_q"]] = 0
            if came:
                break
        return asked, came[0] if came else None, w, lab

    def far(self, c, lab, w):
        """msx/isr.asm fx_far: only the gate's v9g_blog is asked for here: the records apart join the queue (its room: 8), its answer map 1's"""
        self.assertEqual((c.r["A"], c.pair("HL")), (lab["FAR24_BANK"], lab["g_blogf"]))
        for i in range(7):
            if w.raw[lab["sp_ap"] + i] and w.raw[lab["sp_q"]] < 8:
                w.raw[lab["sp_ap"] + i] = 0
                w.raw[lab["sp_q"]] += 1
        c.cf = int(w.raw[lab["sp_q"]] > 0 or any(w.raw[lab["sp_ap"]:lab["sp_ap"] + 7]) or self.walks(w, lab, range(lab["sl_blk"], lab["sl_blk"] + 1), 0))

    @staticmethod
    def walks(w, lab, at, by):
        for a in at:
            x = w.raw[a + lab["en_x"] - lab["en_on"]] | w.raw[a + lab["en_x"] - lab["en_on"] + 1] << 8
            if w.raw[a] and 0 < x - 1000 - 256 + 16 <= 288 + by:
                return True
        return False

    def judge(self, asked, came, free, name, late=0):
        """the requests of a wait that was over in tick `free`: the fade in it, the boss with its tune 63 ticks later (late: the most ticks it may still wait)"""
        self.assertEqual([q for _, q in asked], [FADE, BOSS], name)
        self.assertEqual(asked[0][0], free, name + ": the fade")
        self.assertEqual(asked[1][0], came, name)
        self.assertTrue(63 <= came - free <= 63 + late, f"{name}: the boss {came - free} ticks after the fade")

    ROUNDS = {"map 2": ("far8", "x_vb_tick", "vn_init", ("van_life",)), "round 4": ("far11", "x_b4_tick", "b4_init", ("b4_life", "b4_want")),
              "round 5": ("far25", "x_vb_tick", "kr_init", ("cr_life",))}

    @staticmethod
    def waits(rnd, w, lab, n, k=0):
        """n records wait: round 5's own list; else in queue k, those over 8 of the street's apart"""
        if rnd == "round 5":
            w.raw[lab["W5_N"]] = n
            return
        w.raw[lab["sp_q"] + k * lab["SPQ_LEN"]] = min(n, 8)
        for i in range(7):
            w.raw[lab["sp_ap"] + i] = int(i < n - 8)

    def test_nobody_waits(self):
        """the arcade's ticks: the fade at the boss point, the boss with its tune 63 ticks later"""
        for rnd, r in self.ROUNDS.items():
            with self.subTest(rnd):
                asked, came, _, _ = self.play(*r, lambda t, w, lab: None)
                self.judge(asked, came, 0, rnd)

    def test_the_tune_plays_on_while_a_record_waits(self):
        rnd_ = random.Random(1)
        for rnd, r in self.ROUNDS.items():
            for free in [1, 2, 40, 62, 63, 64, 65, 200, 1999] + [rnd_.randrange(1, 2000) for _ in range(6)]:
                for k, n in ((0, 1), (0, 8), (0, 12)) + (((1, 2), (2, 1)) if rnd == "round 4" else ()):
                    with self.subTest(rnd, free=free, queue=k, records=n):
                        asked, came, _, _ = self.play(*r, lambda t, w, lab: self.waits(rnd, w, lab, n * (t < free), k))
                        self.judge(asked, came, free, rnd)

    def walker(self, w, lab, slot, x, typ=0x2B, var=0):
        at = {"street": lab["sl_blk"], "field": lab["fo_blk"] + lab["SL_LEN"] * 4, "crowd": lab["XS_B2"] + lab["SL_LEN"] * 8, "crowd 2": lab["XS_BB"]}[slot]
        w.raw[at] = int(x is not None)
        w.raw[at + lab["en_type"] - lab["en_on"]] = typ
        w.raw[at + lab["en_var"] - lab["en_on"]] = var
        w.w16(at + lab["en_x"] - lab["en_on"], (x or 0) + 1000 + 256)

    def test_map_2s_walkers(self):
        """on the window, or just beside it (made in this very tick), in any slot: the tune plays on; VAN_BLW ticks at most from the van's own moment"""
        r = self.ROUNDS["map 2"]
        for slot in ("street", "field", "crowd", "crowd 2"):
            for x in (-16, -15, 0, 200, 272, 288, 304):
                for typ, var in ((0x2B, 0), (0x09, 1), (0x01, 1), (0x1D, 1)):
                    with self.subTest(slot, x=x, typ=typ):
                        asked, came, _, _ = self.play(*r, lambda t, w, lab: self.walker(w, lab, slot, x if t < 77 else None, typ, var))
                        self.judge(asked, came, 77, "a walker")
        for x, typ, var in ((-17, 0x2B, 0), (305, 0x2B, 0), (100, 0x01, 4), (100, 0x1D, 2), (100, 0x02, 1)):               # far off, up high, no walker
            with self.subTest(x=x, typ=typ, var=var):
                asked, came, _, _ = self.play(*r, lambda t, w, lab: self.walker(w, lab, "crowd", x, typ, var))
                self.judge(asked, came, 0, "nobody")
        for slot in ("street", "crowd"):                                    # one who never goes
            asked, came, _, _ = self.play(*r, lambda t, w, lab: self.walker(w, lab, slot, 100))
            self.judge(asked, came, 63 + 1800, "a walker who stays")         # (and he does not hold the van again after the fade)

    def test_every_place_is_looked_at(self):
        """one alone in any place: on round 4 each of the seven for the records apart (msx/v9k/v9gate.asm SP_APN: they join the queue in the records'
        order, not the places'; on map 2 they have joined it before it is looked at), on map 2 each of the crowd's 22 slots"""
        places = [("round 4", "apart", "sp_ap", i, 1, 7) for i in range(7)]
        places += [("map 2", slot, lab, i, 41, n) for slot, lab, n in (("street", "sl_blk", 2), ("field", "fo_blk", 5), ("crowd", "XS_B2", 9), ("crowd 2", "XS_BB", 6))
                   for i in range(n)]
        self.assertEqual(self.main["SL_LEN"], 41)
        for rnd, what, name, i, size, n in places:
            def crowd(t, w, lab):
                at = lab[name] + size * i
                w.raw[at] = int(t < 40)
                if size > 1:
                    w.raw[at + lab["en_type"] - lab["en_on"]] = 0x2B
                    w.w16(at + lab["en_x"] - lab["en_on"], 200 + 1000 + 256)
            with self.subTest(rnd, what=what, place=f"{i} of {n}"):
                asked, came, _, _ = self.play(*self.ROUNDS[rnd], crowd)
                self.judge(asked, came, 40, rnd)

    def test_a_walker_who_comes_after_the_fade(self):
        """map 1's last wait: LATE ticks at most"""
        r = self.ROUNDS["map 2"]
        for a, b, want in ((10, 60, 63), (10, 63, 63), (10, 100, 100), (60, 9999, 63 + LATE)):
            asked, came, _, _ = self.play(*r, lambda t, w, lab: self.walker(w, lab, "crowd", 100 if a <= t < b else None))
            self.judge(asked, came, 0, "after the fade", LATE)
            self.assertEqual(came, want)

    def test_the_old_order_is_refused(self):
        with self.assertRaises(AssertionError):
            self.judge([(0, FADE), (500, BOSS)], 500, 500, "test ROM 59's")
        with self.assertRaises(AssertionError):
            self.judge([(0, FADE), (500, BOSS)], 500, 0, "test ROM 59's")


class Bank(World):
    """the sound's bank at 8000h, in RAM"""
    def __init__(self, bank):
        self.raw = bytearray(65536)
        self.raw[0x8000:0xA000] = bank


@unittest.skipUnless(built(), "no build tree")
class Sound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pre = built()
        cls.rom = Path(pre + ".rom").read_bytes()
        cls.lab = {**startup.labels(pre + ".labels"), **startup.labels(pre + ".snd.labels")}

    def line(self, at, flags):
        """the V9958's register writes of msx/sound.asm's routine at `at`, no effect playing or asked for"""
        lab, wrote = self.lab, []
        w = Bank(self.rom[lab["SND_BANK"] * 8192:][:8192])
        w.raw[lab["cpu_r8"]] = 1
        w.raw[lab["st_flags"]] = flags
        z = z80mini.Z80(w, lambda p, v: wrote.append((p, v)))
        z.sp = 0xF000
        z.call(lab[at])
        self.assertEqual({p for p, _ in wrote} - {0x99}, set(), at)
        v = [v for _, v in wrote]
        return list(zip(v[1::2], v[::2]))

    def test_the_line_register_is_map_1s_on_every_map(self):
        """st_flags bit 0, the maps that scroll up and down on the MSX2 (rounds 2, 4 and 5): R#19 stays on the split's line, as on map 1"""
        self.assertEqual(self.line("x_pcm_split", 0), [(0x80 + 19, self.lab["SPLIT_R19E"])])
        for at in ("x_pcm_split", "x_pcm_vbl"):
            for flags in (1, 3, 0x81):
                with self.subTest(at, flags=flags):
                    self.assertEqual(self.line(at, flags), self.line(at, 0))

    def test_the_name_entrys_letter(self):
        """the arcade's $2D: msx/far15.asm asks for it, and its row leads to samples inside its bank's playable part, let down to nothing"""
        self.assertRegex((ROOT / "msx/far15.asm").read_text(), r"ld a,02Dh[^\n]*\n\s+call sfx\n")
        lab = self.lab
        at = lab["SND_BANK"] * 8192 + lab["sfx_tab"] - 0x8000
        bank, lo, hi, nl, nh, used, pri, vol = self.rom[at + 8 * 0x2D:][:8]
        bank, first, n = (lab["SFX_BANK"] + bank) & 255, hi << 8 | lo, nh << 8 | nl
        self.assertGreater(n, 64, "no sound")
        self.assertTrue(0xA000 <= first and first + n == 0xB7C0, f"{first:04X}h, {n} bytes")
        pcm = [b - 256 * (b > 127) for b in self.rom[bank * 8192 + first - 0xA000:][:n]]
        self.assertGreater(max(map(abs, pcm[:800])), 30, "silence")
        self.assertEqual(pcm[-64:], [0] * 64)
        self.assertLess(max(map(abs, pcm[-164:-64])), 8, "cut short")
        self.assertEqual((used, pri), (4, 1))                                                   # his punch's voice and the lowest priority, the arcade's
        self.assertTrue(1 <= vol <= 15)
        code = Path(built() + ".far27.bin")
        self.assertLessEqual(code.stat().st_size, first - 0xA000, "over FAR27's code")


@unittest.skipUnless(built(), "no build tree")
class Next(unittest.TestCase):
    """docs/HW_OPL4.md E6: a tune sounds the same whatever came before it: every key of its first two seconds, voice by voice, as after a whole start-up"""
    def test_every_way_of_the_game(self):
        got = hsnext.ways(built(), frames=120, before=200)
        self.assertEqual(len(got), len(hsnext.WAYS))
        for way, fresh, keys, first, shut in got:
            with self.subTest(way):
                self.assertGreater(len(keys), 20)
                self.assertIsNone(first)
                self.assertEqual(shut, 0, "a key struck with its carriers shut")

    def test_each_fault_is_seen(self):
        def lower(p):
            p.m.raw[p.lab["op_lvl"]] = 10                                   # the carriers' offset (test ROMs 35 to 38)
        way = [w for w in hsnext.WAYS if w[0] == 2 and w[3] == 11]
        for name, spoil in {"the carriers' offset": lower, "the mix": lambda p: p.reg.update({("w", 0xF8): 0x36}),
                            "a depth left on": lambda p: p.reg.update({("0", 0xBD): 0xC0}), "the four-operator voices off": lambda p: p.reg.update({("1", 4): 0})}.items():
            with self.subTest(name):
                self.assertIsNotNone(hsnext.ways(built(), 60, 60, way, spoil)[0][3])
        low = (0, "0", 0, 0, (0, 0x3F, 0, 0, 0, 0, 0x3F, 0, 0, 0, 0x30, 0, 0, 0, 0, 0, 0))
        self.assertTrue(hsnext.shut(low))
        self.assertFalse(hsnext.shut((*low[:4], (*low[4][:6], 0x0A, *low[4][7:]))))


if __name__ == "__main__":
    unittest.main()
