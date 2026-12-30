"""Step fx72 (2026-12-30): ED-209's shots are heard (a player on test ROM 71: "os tiros do ed209 nao tem som"). The command is $28, one of the arcade's YM2203's voices; the port asked for it, and its
one slot of the effects, which RoboCop's gun and ED-209's stomp hold for nearly the whole fight, refused it or cut it, and it stood 11 to 16 dB under the boss's tune where the ear looks for it.
Now an OPL4 with 256 KiB of wave RAM or more plays it on its wave part, beside everything else (msx/opl4/oki.asm OK_SHL); elsewhere it has the priority of his gun and the stomp, at the arcade's
level against the tune (tools/v9k/fx72/mkshell.py). With a build tree. Each check is also given a wrong input, and must refuse it.

- Level: the row and the phrase's byte are the rule's (tools/opl4/okiwave.py's, on the capture), and the played log's check knows the level (tools/v9k/hs1/hsvol.py);
- Way: whose the request is, on every set-up; its registers and its countdown, which is by a neighbour's row: never short of its samples;
- Fight: round 1's fight in the small machine, RoboCop shooting: with an OPL4 every shell begins and lasts to the next, and no other effect is touched; without one most of them begin.
  (Round 2's van and the turrets of rounds 7 to 9 ask for the same command; round 9's ED-209: tests/test_ots.py.)"""
import collections
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/om4"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/hs1"), str(ROOT / "tools/v9k/fx72"), str(ROOT / "tools")]
from test_eq1w import labels, newest  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None
PRE = newest()
if PRE and "OK_SHL:" not in Path(PRE + ".snd.labels").read_text():
    PRE = None                                                              # (a build from before this step)
SIM = PRE and __import__("machine").library()
CAP, CONV = ROOT / "build/mame/sfx", ROOT / "build/conv"
SHELL, PAIR, STOMP, GUN, ASKED = 0x28, 0x50, 0x20, 0x07, 0x55               # its command, the row that its countdown reads, the stomp, his gun, what msx/bullets.asm eb_fire asks for
RATE = 7849.9
UP = int(re.search(r"^OPL_UP:\s+equ\s+(\d+)", (ROOT / "msx/equ.inc").read_text(), re.M)[1])


@unittest.skipUnless(PRE, "no build with this step's code")
class Level(unittest.TestCase):
    def setUp(self):
        self.rom = Path(PRE + ".rom").read_bytes()
        self.main, self.snd = labels(PRE + ".labels"), labels(PRE + ".snd.labels")

    def at(self, name, n, off=0):
        a = self.main["SND_BANK"] * 8192 + self.snd[name] - 0x8000 + off
        return self.rom[a:a + n]

    def row(self, c):
        return self.at("sfx_tab", 8, 8 * c)

    def test_the_log_s_check_has_its_level(self):
        import hsvol
        b, = self.at("oki_tab", 1, 18)
        self.assertEqual(b >> 6, 1)                                         # the hostages' slot: none of them in a fight with an ED-209
        self.assertEqual(hsvol.LEVEL[SHELL], 4 * ((b & 63) - UP) + 1)
        self.assertGreater((b & 63) - UP, 0)                                # (under the voices' full scale)

    @unittest.skipUnless(np and (CAP / "sound.wav").exists() and (CONV / "oki_tab.inc").exists(), "no capture (make sfx)")
    def test_it_is_the_rule_s(self):
        import mkshell
        r = self.row(SHELL)
        tl2, vol, n = mkshell.levels(CAP, CONV, list(r))
        self.assertEqual((self.at("oki_tab", 1, 18)[0] & 63, r[7], r[6]), (tl2, vol, 1))
        self.assertEqual(n + 64, r[3] | r[4] << 8)
        louder = list(r)                                                    # (another sound's samples in its row: another level)
        louder[:5] = self.row(STOMP)[:5]
        self.assertNotEqual(mkshell.levels(CAP, CONV, louder)[:2], (tl2, vol))

    def test_the_countdown_s_row_is_long_enough(self):
        """okc1 reads the length from the row of $3E + 18, $50: up to 2 VBLs more on its zero, never one less"""
        size = lambda c: self.row(c)[3] | self.row(c)[4] << 8                # noqa: E731
        self.assertTrue(0 <= size(PAIR) - size(SHELL) <= 256, (size(PAIR), size(SHELL)))


@unittest.skipUnless(PRE, "no build with this step's code")
class Way(unittest.TestCase):
    """msx/opl4/oki.asm ok_its and okc1 in a small Z80"""
    @classmethod
    def setUpClass(cls):
        cls.L = labels(PRE + ".snd.labels")
        n = labels(PRE + ".labels")["SND_BANK"]
        cls.bank = Path(PRE + ".rom").read_bytes()[n * 8192:][:8192]

    def machine(self, bank=None):
        import test_fx58
        w = test_fx58.Mem()
        w.raw[0x8000:0xA000] = bank or self.bank
        c = test_fx58.Cpu(w)
        c.sp, c.iff = 0xF000, 1
        return c, w

    def whose(self, q, opl_on, bank=None):
        """the phrase that request Q is, None when it is not the OPL4's"""
        c, w = self.machine(bank)
        w.raw[self.L["opl_on"]], c.r["C"] = opl_on, q
        c.call(self.L["ok_its"])
        return c.r["E"] if c.cf else None

    def ways(self, bank=None):
        """{opl_on: (the shell asked for as a projectile's, by its command, the first voice, the last one, his gun, the row behind the voices)}"""
        return {on: tuple(self.whose(q, on, bank) for q in (ASKED, SHELL, 0x3E, 0x4F, GUN, PAIR)) for on in (1, 2, 3, 6, 0x0A, 0x16, 0x42)}

    def test_whose_it_is(self):
        want = {on: (None,) * 6 for on in (1, 2, 3)}                        # (no wave RAM: every one the SCC's)
        want[6] = (None, None, 0, 17, None, None)                           # (128 KiB: the voices alone)
        for on in (0x0A, 0x16, 0x42):
            want[on] = (18, 18, 0, 17, None, None)
        self.assertEqual(self.ways(), want)
        at = self.L["ok_its"] - 0x8000
        k = self.bank.index(b"\xfe\x55", at, at + 16)                       # cp 55h
        self.assertNotEqual(self.ways(self.bank[:k + 1] + b"\x54" + self.bank[k + 2:]), want)
        k = self.bank.index(b"\x11\x12\x0a", at, at + 4)                    # ld de,0A00h + OK_SHL
        self.assertNotEqual(self.ways(self.bank[:k + 2] + b"\x06" + self.bank[k + 3:]), want)

    def test_nobody_else_asks_with_its_numbers(self):
        """55h is a projectile's type 5 alone: pq_pseudo gives $28 for it and for no other request"""
        a = self.L["pq_pseudo"] - 0x8000
        self.assertEqual([0x50 + i for i, c in enumerate(self.bank[a:a + 20]) if c == SHELL], [ASKED])

    def test_its_registers(self):
        for q in (ASKED, SHELL):
            c, w = self.machine()
            regs, cnt, at = [], self.L["ok_cnt"], self.L["opl_on"]
            w.raw[at], w.raw[self.L["sfx_qb"]], w.raw[self.L["sfx_qh"]] = 0x0A, q, 1
            w.raw[cnt:cnt + 4] = bytes(4)
            c.traps = {self.L["wv_w"]: lambda k: regs.append((k.r["D"], k.r["E"])), self.L["sr_now"]: lambda k: None}
            c.call(self.L["ok_play"])
            o = self.bank[self.L["oki_tab"] - 0x8000 + 18]
            self.assertEqual(regs, [(0x51, 0xFF), (0x69, 0), (0x39, 0xE3), (0x21, 0x65), (9, 0x92), (0x51, 4 * ((o & 63) - UP) + 1), (0x69, 0x80)])
            row = self.bank[self.L["sfx_tab"] - 0x8000 + 8 * SHELL:]
            vbls = (row[3] | row[4] << 8) / RATE * 60                       # its samples' and zeros'
            self.assertTrue(vbls < w.raw[cnt + 1] < 1.25 * vbls + 5, (vbls, bytes(w.raw[cnt:cnt + 4])))


@unittest.skipUnless(PRE and SIM and np, "no build with this step's code, no C compiler or no numpy")
class Fight(unittest.TestCase):
    """round 1's fight in the small machine (its OPL4 has 256 KiB), 40 s of it, he shooting every 8 ticks or never"""
    @classmethod
    def setUpClass(cls):
        import machine
        import r7snd
        cls.M, cls.s, cls.rom, cls.build, cls.at = machine, r7snd, r7snd.Rom(PRE), machine.Build(PRE), {}

    def to_the_boss(self, opl, build):
        """round 1 played to ED-209 (held right with shots, a jump where he stands still, his energy kept)"""
        m = self.s.Ear(build, opl=opl)
        m.stop_at("sfx", None, lambda q: False)                             # (the lists of what is asked for and of the phrases)
        m.run(until=6)
        self.M.enter(m, 1)
        end = m.t + 60
        while not m.peek("t_run") and m.t < end:
            m.run(0.05)
        end, k, last, still = m.t + 240, 0, 0, 0
        while m.peek("ED_PH") == 0 and m.t < end:
            x = m.peek("rx", 2)
            still, last = still + 1 if x == last else 0, x
            way = 8 if x < 1660 else 4 if (k // 45) % 2 and x > 1600 else 8 if x < 1720 else 0
            m.poke("r_energy", 40)
            m.joystick(way | (0x10 if k % 6 < 2 else 0) | (0x20 if still > 25 and x < 1600 and k % 20 < 4 else 0))
            m.run(1 / 30)
            k += 1
        self.assertLess(m.t, end, "no ED-209")
        return m

    def fight(self, opl, shoots, build=None, sec=40):
        """{command: [how long each is heard, 0 when it never begins]} of the fight's shells, and [(command, its length played, its time)] of the slot's effects"""
        key = (opl, shoots, build, sec)
        if key in self.at:
            return self.at[key]
        m = self.to_the_boss(opl, build or self.build)
        t0, k, seen = m.t, 0, len(m.plays())
        a0, p0 = len(m.asks), len(m.phr)
        while m.t < t0 + sec:
            m.poke("r_energy", 40)
            m.poke(m.b.g["tc_slot"] + 15, 22)
            m.joystick(0x10 if shoots and k % 8 < 2 else 0)
            m.run(1 / 60)
            k += 1
        m.joystick(0)
        n = len(m.samples())
        slot = [(p[0], ((p[2] if p[2] > p[1] else n) - p[1]) / RATE, p[4]) for p in m.plays()[seen:]]
        asked = [t for t, a in m.asks[a0:] if a is not None and self.rom.cmd(a) == SHELL]
        full = (self.rom.row(SHELL)["n"] - 64) / RATE
        phr = [(t, c) for t, c in m.phr[p0:]]
        mine = [t for t, c in phr if c == SHELL]
        after = [min([u - t for u in mine if u > t] + [full]) for t in mine]
        self.at[key] = dict(asked=asked, every=collections.Counter(self.rom.cmd(a) for t, a in m.asks[a0:] if a is not None), slot=slot, waves=mine, heard=sum(after) + sum(min(d, full) for c, d, _ in slot if c == SHELL), begun=len(mine) + sum(c == SHELL for c, *_ in slot))
        return self.at[key]

    def test_with_an_opl4_every_shell_is_heard(self):
        full = (self.rom.row(SHELL)["n"] - 64) / RATE
        for shoots in (False, True):
            f = self.fight(1, shoots)
            self.assertGreater(len(f["asked"]), 30)
            self.assertEqual((f["begun"], len(f["waves"])), (len(f["asked"]),) * 2, shoots)
            self.assertFalse([c for c, *_ in f["slot"] if c == SHELL])      # (none of them in the slot)
            late = [min(t - a for a in f["asked"] if a <= t + 1e-6) for t in f["waves"]]
            self.assertLess(max(late), 0.034)                               # (the VBL's part, then the music's tick)
            # a volley: three shells 4 ticks apart, each cut by the next as on the arcade's one voice, the last one whole
            self.assertGreater(f["heard"], len(f["asked"]) / 3 * (full + 2 * 4 / 30) * 0.95)

    def without(self, *names, rows=()):
        """the build with ok_its deaf to these request numbers, and these commands' rows empty"""
        b = self.M.Build(PRE)
        lab = labels(PRE + ".snd.labels")
        bank = labels(PRE + ".labels")["SND_BANK"] * 8192 - 0x8000
        k = bytes(b.buf[bank + lab["ok_its"]:][:16])
        for q in names:
            b.buf[bank + lab["ok_its"] + k.index(bytes([0xFE, q])) + 1] = 0xFF
        for c in rows:
            b.buf[bank + lab["sfx_tab"] + 8 * c + 3] = b.buf[bank + lab["sfx_tab"] + 8 * c + 4] = 0
        return b

    def test_with_an_opl4_the_slot_is_as_if_there_were_none(self):
        """his gun's shots and the stomps: as many of a hundred begin, and as long, as in a game whose shells make no sound (another game: his shots end sooner or later)"""
        def slot(f):
            n, sec = collections.Counter(), collections.Counter()
            for c, d, _ in f["slot"]:
                n[c] += 1
                sec[c] += d
            return n, sec
        f, g = self.fight(1, True), self.fight(1, True, self.without(ASKED, SHELL, rows=[SHELL]))
        (n, sec), (n0, sec0) = slot(f), slot(g)
        self.assertEqual((n[SHELL], n0[SHELL]), (0, 0))
        for c, least in ((GUN, 100), (STOMP, 20)):
            self.assertGreater(min(f["every"][c], g["every"][c]), least)
            self.assertAlmostEqual(n[c] / f["every"][c], n0[c] / g["every"][c], delta=0.03)
            self.assertGreater(n[c], 0.95 * f["every"][c])
            self.assertAlmostEqual(sec[c] / n[c], sec0[c] / n0[c], delta=0.03)

    def test_without_one_most_begin(self):
        quiet, loud = self.fight(0, False), self.fight(0, True)
        self.assertGreaterEqual(quiet["begun"], 0.6 * len(quiet["asked"]), quiet["begun"])
        self.assertGreaterEqual(loud["begun"], 0.6 * len(loud["asked"]), loud["begun"])

    def test_the_old_rows_are_told(self):
        """test ROM 71's: priority 0 in the slot, and no phrase of it"""
        b = self.M.Build(PRE)
        main, lab = labels(PRE + ".labels"), labels(PRE + ".snd.labels")
        bank = main["SND_BANK"] * 8192 - 0x8000
        b.buf[bank + lab["sfx_tab"] + 8 * SHELL + 6] = 0
        f = self.fight(0, True, b)
        self.assertLess(f["begun"], 0.3 * len(f["asked"]))
        b = self.without(ASKED, SHELL)
        b.buf[bank + lab["sfx_tab"] + 8 * SHELL + 6] = 0
        f = self.fight(1, True, b)
        self.assertLess(f["begun"], 0.3 * len(f["asked"]))
        self.assertEqual(f["waves"], [])


if __name__ == "__main__":
    unittest.main()
