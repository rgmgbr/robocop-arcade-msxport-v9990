"""Step oc5 (2026-12-23): round 8's last fight on the V9990, the olive robot $2A and ED-209 $2C at once: their rules (msx/boss6l.asm's `if V9K`, msx/v9k/v9boss8.asm).
Every check here is also given a wrong input, and must refuse it.

- their boxes, muzzles, explosions' places and death script in the ROM are the arcade program's own, at full size;
- what stands behind their rules in the bank, which rounds 1 to 7 run too, keeps its address;
- played in the small machine (tools/v9k/sim) by the keys of MAME's recordings (step oc1's; n8h, his fist, is tools/v9k/oc5/fists.py's): every word of both robots, every shot of theirs,
  every sound, the ENEMY bar, the hits on him, the points and the clear, tick by tick (tools/v9k/oc5/fight8.py);
- each of the olive robot's cannon shots is heard though the one slot of the effects plays the stomps (tools/v9k/ocs/r8snd.py);
- the fight with his last life: GAME OVER, then a new game and round 8 again."""
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/oc5"), str(ROOT / "tools/v9k/oc2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far29.labels").exists() and "B6L_END" in Path(PRE + ".far29.labels").read_text()):
    PRE = None                                                              # (a build from before the fight's own rules)
RUNS = Path(os.environ.get("JY_RUNS") or Path.home() / "msxports-work/v9k/oc1_runs/mame")
FISTS = Path.home() / "msxports-work/v9k/oc5_runs/mame"
ARCADE = ROOT / "build/arcade/maincpu.bin"
if (RUNS / "n8n/trace.txt").exists():
    os.environ["JY_RUNS"] = str(RUNS)
SIM = PRE and __import__("machine").library()


def rows(b, n, k=2):
    """n rows of k signed bytes"""
    v = [x - 256 * (x > 127) for x in b[:n * k]]
    return [tuple(v[i:i + k]) for i in range(0, n * k, k)]


@unittest.skipUnless(PRE, "no build with the fight's rules")
class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab, cls.rom = labels(PRE + ".far29.labels"), Path(PRE + ".rom").read_bytes()

    def at(self, name, rom=None):
        return (rom or self.rom)[self.lab["FAR29_BANK"] * 8192 + self.lab[name] - 0xA000:]

    def unlike(self, rom=None):
        """the tables that are not the arcade program's"""
        b, bad = ARCADE.read_bytes(), []
        w = lambda a, n: struct.unpack(f">{n}h", b[a:a + 2 * n])                # noqa: E731
        p = lambda a: struct.unpack(">I", b[a:a + 4])[0]                        # noqa: E731

        def boxes(a):
            n = w(a, 1)[0] + 1
            return [w(a + 2 + 8 * i, 4) for i in range(n)]
        for t in (0x2A, 0x2C):                                                  # (one table for both, in both tables of tables)
            hit, touch = p(0xD334 + 4 * (t - 1)), p(0xCCD0 + 4 * (t - 1))
            for f in range(8):
                g = f & 3
                if rows(self.at("b6_bhd", rom)[8 * min(g, 2):], 2, 4) != boxes(p(hit + 4 * f)):
                    bad.append(f"${t:02X}'s hit boxes, frame {f + 1}")
                at = self.at("b6_tchi", rom)[g]
                n = self.at("b6_tch", rom)[at]
                if rows(self.at("b6_tch", rom)[at + 1:], n, 4) != boxes(p(touch + 4 * f)):
                    bad.append(f"${t:02X}'s touch, frame {f + 1}")
        gun = [w(0xBE06 + 4 * f, 2) for f in range(8)]
        for name, want in (("c6_gun_at", gun), ("a6_lobt", [(x - 40, y - 34) for x, y in gun]), ("c6_muzzle", [w(0xBE26 + 4 * i, 2) for i in range(3)]),
                           ("a6_shot", [struct.unpack("bb", b[0x6F92 + 4 * f:0x6F94 + 4 * f]) for f in range(8)]), ("b6_boom", [w(0x5206 + 4 * i, 2) for i in range(32)])):
            if rows(self.at(name, rom), len(want)) != want:
                bad.append(name)
        if self.at("b6_dtab", rom)[:32] != b[0x50BD:0x50BD + 64:2] or b[0x50BC:0x50BC + 64:2] != b"\xf2" * 32:
            bad.append("b6_dtab")
        if self.at("c6_aims", rom)[:64] != b[0xBDC6:0xBDC6 + 64]:
            bad.append("c6_aims")
        return bad

    @unittest.skipUnless(ARCADE.exists(), "no arcade program")
    def test_the_arcades_own(self):
        self.assertEqual(self.unlike(), [])
        for name, off in (("b6_bhd", 9), ("b6_tch", 2), ("c6_gun_at", 5), ("a6_lobt", 0), ("c6_muzzle", 4), ("a6_shot", 15), ("b6_boom", 63), ("b6_dtab", 28), ("c6_aims", 33)):
            r = bytearray(self.rom)
            r[self.lab["FAR29_BANK"] * 8192 + self.lab[name] - 0xA000 + off] ^= 1
            self.assertTrue(self.unlike(bytes(r)), name)

    def test_what_stands_behind_them(self):
        """restart's clear, the lifts, the cages' meeting, map 7's kid: where rounds 1 to 7 have always had them"""
        self.assertEqual((self.lab["B6L_END"], self.lab["x_rs_clr"]), (0xA823, 0xA823))
        self.assertLessEqual(self.lab["b6_tch"] + 60, 0xA823)
        text = (ROOT / "msx/boss6l.asm").read_text()
        self.assertIn("error \"msx/boss6l.asm: the V9990 edition's text is longer", text)


@unittest.skipUnless(PRE and SIM and (RUNS / "n8n/trace.txt").exists(), "no build with the fight's rules, or not step oc1's recordings")
class Fight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import fight8
        cls.F = fight8

    def play(self, run, patch=None, **k):
        """({what differs from MAME's: how often}, the line) with the ROM's bytes changed by {(bank's label file, label, offset): (old bytes, new bytes)}"""
        b = self.F.Build(PRE)
        for (f, name, off), (old, new) in (patch or {}).items():
            lab = labels(f"{PRE}.far{f}.labels")
            at = lab[f"FAR{f}_BANK"] * 8192 + lab[name] - 0xA000 + off
            self.assertEqual(bytes(b.buf[at:at + len(old)]), old, name)
            b.buf[at:at + len(new)] = new
        dirs = self.F.RUNDIR, os.environ["JY_RUNS"]
        try:
            if run == "n8h":
                self.F.RUNDIR = self.F.occom.J.RUNS = FISTS
                os.environ["JY_RUNS"] = str(FISTS)
            line, bad, out = self.F.fight(PRE, run, build=b, **k)
        finally:
            self.F.RUNDIR = self.F.occom.J.RUNS = dirs[0]
            os.environ["JY_RUNS"] = dirs[1]
        return bad, line

    def test_tick_by_tick(self):
        """both shot down; he stands still among all their shots; weapon 3; what may differ: an explosion that finds no free place in the arcade's full table of objects"""
        for run, kills, may in (("n8n", "(3812, 1000), (4284, 6000)", {}), ("n8q", "", {}), ("n8x", "(2694, 1000), (2750, 6000)", {}), ("n8w3", "(2536, 6000), (2688, 1000)", {"explosion": 5})):
            bad, line = self.play(run)
            self.assertEqual(bad, may, line)
            self.assertIn(f"kills [{kills}]", line)

    @unittest.skipUnless((FISTS / "n8h/trace.txt").exists(), "not the recording of his fist (tools/v9k/oc5/fists.py)")
    def test_his_fist(self):
        bad, line = self.play("n8h")
        self.assertEqual(bad, {"explosion": 2}, line)
        self.assertIn("'$0B': 17", line)
        bad, line = self.play("n8h", {(29, "h6f2", 1): (b"\x28", b"\x18")}, b=2480)    # (no blow lands)
        self.assertTrue(bad, line)

    def test_a_fault_is_told(self):
        """the ROM's bytes changed: what the comparison must see"""
        for what, (f, name, off, old, new), want, end in (
                ("a cannon shot a line too high", (29, "a6_shot", 1, "cc", "cb"), "shot 8", 3900),
                ("a shell from beside its muzzle", (29, "c6_muzzle", 4, "fa", "f9"), "shot 5", 3700),
                ("a cell of the bar as large as $2A alone would have it", (53, "b6v_on", 41, "3e03", "3e06"), "bar", 4260),
                ("the camera still locked in the robots' own tick", (53, "b6v_on", 55, "32f9e8", "21f9e8"), "the locks", 3700),
                ("the green for one tick", (29, "b6_damage", 4, "fd360002", "fd360001"), "$2C green", 3700),
                ("one energy more", (29, "x_b6_init", 36, "3e1e", "3e1f"), "$2C energy", 3700),
                ("voices twice as often", (29, "b6_voice", 5, "e60f", "e607"), "sound $4E", 3700),
                ("the touch again after 23 ticks", (29, "h6u3", 3, "fd360218", "fd360217"), "$2C cool", 3700)):
            bad, line = self.play("n8n", {(f, name, off): (bytes.fromhex(old), bytes.fromhex(new))}, b=end)
            self.assertIn(want, bad, (what, line, bad))

    def test_every_shot_of_2a_is_heard(self):
        """its cannon ($0A) and its lob ($14), four ticks after its own stomp in the one slot of the effects, with an OPL4 (without one the voices share that slot); he only stands there"""
        sys.path.insert(0, str(ROOT / "tools/v9k/ocs"))
        import r8snd
        rom, b = r8snd.Rom(PRE), self.F.Build(PRE)

        def shots():
            return [s.heard or 0 for s in r8snd.heard(PRE, "n8q", rom, opl=1, build=b)[1] if s.cmd in (0x0A, 0x14) and s.tick > 2480]
        got = shots()
        self.assertEqual(len(got), 24)                                      # (eight of its rounds of 164 ticks: cannon, cannon, lob)
        self.assertGreater(min(got), 0.4)
        lab = labels(PRE + ".far29.labels")
        at = lab["FAR29_BANK"] * 8192 + lab["b6_pj"] - 0xA000
        at = b.buf[at:at + 96].index(b"\xfe\x20\x3e\x1f") + at
        b.buf[at + 1] = 0xFF                                                # (the stomp never stopped)
        self.assertLess(min(shots()), 0.4)

    def test_his_last_life(self):
        """lost between the robots: GAME OVER, the front, and round 8 again to its end with both of them whole"""
        import machine
        import r8pilot
        m = machine.Machine(machine.Build(PRE), 1, noise=5)
        m.run(until=8.0)
        machine.enter(m, 8)
        c = r8pilot.Course8(m, "die_boss")
        read = c.read

        def last():
            read()
            m.poke("lives", 1)
        c.read = last
        self.assertFalse(c.play(), c.log)
        self.assertTrue(any(x.startswith("dies at tick") for x in c.log) and "map 0" in c.log[-1], c.log)
        self.assertEqual([r.hp for r in c.robots], [50, 30], c.log)
        m.run(8.0)
        machine.enter(m, 8)
        c = r8pilot.Course8(m, "clear")
        read, first, fell = c.read, [], {}

        def note():
            read()
            if c.robots and not first:
                first.extend((r.x, r.y, r.f, r.act, r.hp, r.die) for r in c.robots)
            for k, r in enumerate(c.robots):
                if not r.hp:
                    fell.setdefault(k, c.n)
        c.read = note
        self.assertTrue(c.play(), c.log)
        self.assertEqual(first, [(735, 480, 0, 0, 50, 0), (287, 480, 0, 0, 30, 0)], c.log)
        self.assertEqual((sorted(fell), m.peek("lives"), m.notes()), ([0, 1], 3, ""))


if __name__ == "__main__":
    unittest.main(warnings="ignore")
