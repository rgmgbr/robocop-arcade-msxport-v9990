"""Step fx73 (2026-12-31, the user's order): round 1's ED-209 is hit where he is drawn, touches RoboCop as his pose stands, and is reached by his fist in a jump, by the arcade's own boxes and rules
(until test ROM 72 its boxes were 80 % of them, the MSX2 edition's, its touch that of one pose, its punch left out, and a beaten one, smoking, went on hurting him). With a build tree; each check is
also given a wrong input, and must refuse it.

- Tables: the lists in the ROM's sources are the arcade program's, by his frame; the MSX2 text keeps its 80 %;
- Rules: the port's own code (msx/ed209.asm ed_hits, ed_touch, ed_fist) in the small machine beside the arcade's rules (tools/v9k/fx73/edfight.py): on MAME's recordings, every tick, and on
  60,000 moments by chance about him, with what he loses, his knock-back, the flash, the spark and the shots left;
- Fight: round 1 played to him: beaten, he goes through RoboCop and costs him nothing; beside him a jump with the attack is a punch, and costs him 4."""
import os
import random
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/fx73")]
import edfight as E  # noqa: E402
from test_eq1w import newest  # noqa: E402

PRE = newest()
if PRE and "ed_shot_m:" not in Path(PRE + ".far.labels").read_text():
    PRE = None                                                              # (a build from before this step)
SIM = PRE and __import__("machine").library()
TAB = ROOT / "build/conv/ed209_tab.inc"
RUNS = Path(os.environ.get("FX73_RUNS") or Path.home() / "msxports-work/v9k/r73_runs/mame")
NAMES = "c1 c2 c3 k1 s1 s2 d1 d2".split()                                   # (three fights by chance, one shot down, two that smoke long, two that he loses)
READY = SIM and E.PROG.exists()


def patched(*changes):
    """the build with bytes of its far bank changed: (label, offset, old, new)"""
    import machine
    b = machine.Build(PRE)
    f = b.far(1)
    for name, off, old, new in changes:
        at = b.g["FAR_BANK"] * 8192 + f[name] - 0xA000 + off
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        assert bytes(b.buf[at:at + len(old)]) == old, (name, bytes(b.buf[at:at + len(old)]).hex())
        b.buf[at:at + len(new)] = new
    return b


@unittest.skipUnless(TAB.exists() and E.PROG.exists(), "no build tree")
class Tables(unittest.TestCase):
    @staticmethod
    def rows(text):
        return [[int(v) for v in ln.split("db")[1].split(",")] for ln in text.splitlines() if " db " in ln]

    def wrong(self, t):
        """what differs from the arcade's in the text T of ed209_tab.inc"""
        rom, bad = E.Arcade(), []
        v9, v8 = {}, {}
        for name in ("ed_box_hd", "ed_bobs"):
            m = re.search(name + r":.*?\n\s+if V9K\n(.*?)\n\s+else\n(.*?)\n\s+endif", t, re.S)
            v9[name], v8[name] = map(self.rows, m.groups())
        m = re.search(r"if V9K\ned_tchi:.*?\n(.*?)\ned_touch_boxes:.*?\n(.*?)\n\s+else\ned_touch_boxes:.*?\n(.*?)\n\s+endif", t, re.S)
        at, lists, small = map(self.rows, m.groups())
        flat = [v for r in lists for v in r]
        for f in range(8):
            if [(dx, dy + v9["ed_bobs"][0][f], w, h) for dx, dy, w, h, *_ in v9["ed_box_hd"]] != rom.hit[f]:
                bad.append(f"hits, frame {f + 1}")
            i = at[0][f % 4]
            if [tuple(flat[i + 1 + 4 * k:i + 5 + 4 * k]) for k in range(flat[i])] != rom.touch[f]:
                bad.append(f"touch, frame {f + 1}")
        for big, few in ((v9["ed_box_hd"], v8["ed_box_hd"]), (v9["ed_bobs"], v8["ed_bobs"]), (rom.touch[0], small)):
            if len(big) != len(few) or any(abs(a * 0.8 - b) > 0.5 for p, q in zip(big, few) for a, b in zip(p, q)):
                bad.append("the MSX2 edition's")
        return bad

    def test_they_are_the_arcade_s(self):
        t = TAB.read_text()
        self.assertEqual(self.wrong(t), [])
        self.assertEqual(self.wrong(t.replace("db 3,0,12,36,12", "db 3,0,12,35,12")), ["touch, frame 2", "touch, frame 6"])
        self.assertEqual(self.wrong(t.replace("db 7,-74,20,16", "db 7,-74,20,15")), [f"hits, frame {f}" for f in range(1, 9)] + ["the MSX2 edition's"])
        self.assertIn("the MSX2 edition's", self.wrong(t.replace("db 2,-69,13,10", "db 3,-86,16,12")))

    @unittest.skipUnless(PRE, "no build with this step's code")
    def test_weapon_1_s_boxes(self):
        """(the shots of his three-way gun: $CB96, by their direction)"""
        def wrong(b):
            f, bank, bad = b.far(1), bytes(b.buf[b.g["FAR_BANK"] * 8192:][:8192]), []
            for way in range(16):
                a = f["ed_w1i"] - 0xA000 + way % 8
                a += bank[a]
                got = [tuple(v - (v >> 7 << 8) for v in bank[a + 1 + 4 * k:a + 5 + 4 * k]) for k in range(bank[a])]
                if got != rom.shot(1, way):
                    bad.append(way)
            return bad
        rom = E.Arcade()
        self.assertEqual(wrong(patched()), [])
        self.assertEqual(wrong(patched(("ed_w1a", 3, "08", "06"))), [4, 12])


@unittest.skipUnless(READY, "no build with this step's code, or not the arcade's set")
class Rules(unittest.TestCase):
    port = None

    @classmethod
    def setUpClass(cls):
        cls.rom, cls.port = E.Arcade(), E.Port(PRE)

    @unittest.skipUnless(all((RUNS / n / "trace.txt").exists() for n in NAMES), "not MAME's recordings (tools/v9k/fx73/edhits.lua)")
    def test_every_tick_of_mame_s(self):
        said, seen = [], E.collections.Counter()
        for n in NAMES:
            run = E.Run(RUNS / n)
            for judge in (self.port.tick, lambda *a: E.rule(self.rom, *a)):
                ticks, what, bad = E.compare(run, judge, say=said.append)
                self.assertEqual(bad, {}, (n, said[:6]))
            seen.update(what, ticks=ticks)
        self.assertGreater(seen["ticks"], 17000)
        self.assertGreater(min(seen[k] for k in ("shots", "punches", "touches", "ticks it smokes")), 100, seen)

    def moment(self, r):
        """one by chance: (ED-209, RoboCop, his shots, what else stood)"""
        e = dict(x=r.randrange(1600, 1872), y=479, f=r.randrange(1, 9), face=r.randrange(2), hp=r.choice((1, 2, 4, 5, 22)), cool=r.choice((0, 0, 0, 1, 24)), mark=r.randrange(2), sm=r.choice((0,) * 9 + (1, 4)))
        if e["sm"]:
            e["hp"] = 0
        st = r.choice((0, 0, 1, 1, 1, 4))
        d = r.choice((0, 2, 4, 6, 8)) if st != 1 else r.choice((0, 2, 6))
        h = dict(x=e["x"] + r.randrange(-100, 101), y=480 if st == 0 else r.randrange(440, 481), st=st, d=d, a=r.choice((1, 2, 2, 3, 5, 6, 6, 7)), fl=r.choice((0, 1, 2, 2, 32, 34)), sc=r.choice((0,) * 9 + (1, 2, 3)))
        shots = []
        for _ in range(r.randrange(4)):
            w = r.randrange(2)
            shots.append((w, r.randrange(16) if w else r.choice((0, 2, 4, 12, 14)), e["x"] + r.randrange(-45, 46), e["y"] - r.randrange(40, 115)))
        return e, h, shots, dict(invul=r.choice((0, 0, 0, 9)), knock=r.choice((0, 0, 0, 17)), energy=r.choice((40, 40, 10, 3)))

    def differ(self, port, seed, n):
        """how many of N moments the port's code makes otherwise than the arcade's rules, and the first ones"""
        r, bad, free = random.Random(seed), [], port.g.get("INVULN")                                               # (a cheat build that costs him nothing: the rest as ever)
        for _ in range(n):
            e, h, shots, k = self.moment(r)
            want, got = E.rule(self.rom, e, h, shots), port.tick(e, h, shots, **k)
            hurt = want["touch"] and not k["invul"]
            want.update(knock=32 if hurt and not k["knock"] else k["knock"], kfrom=e["x"] if hurt and not k["knock"] else 0, energy=max(0, k["energy"] - 10) if hurt and not free else k["energy"],
                        flash=2 * (want["hp"] < e["hp"]), spark=0x80 if want["mark"] > e["mark"] else 0xCB if want["spent"] else 0, fly=len(shots) - len(want["spent"]))
            if e["sm"]:
                want.update(cool=got["cool"], mark=got["mark"])
            if got != want:
                bad.append(({k: (got[k], v) for k, v in want.items() if got[k] != v}, e, h, shots, k))
        return len(bad), bad[:3]

    def test_moments_by_chance(self):
        self.assertEqual(self.differ(self.port, 73, 60000), (0, []))

    def test_a_fault_is_told(self):
        """the ROM's bytes changed: each must be seen in 4,000 moments"""
        for what, *c in (("a touch box a pixel narrower", ("ed_touch_boxes", 3, "24", "23")), ("one frame's list for another", ("ed_tchi", 1, "0d", "00")), ("the pause a tick short", ("et3", 1, "18", "17")),
                         ("a punch of 3", ("edf2", 15, "3e04", "3e03")), ("a punch without its mark", ("edf2", 6, "34", "00")), ("a body's box a line lower", ("ed_box_hd", 7, "b6", "b7")),
                         ("weapon 1 with weapon 0's boxes", ("ed_shot_m", 3, "fe10", "fe00")), ("the first box of a shot alone", ("esm3", 11, "10f3", "0000")),
                         ("a beaten one that hurts", ("ed_touch", 4, "c0", "00")), ("a knock of 31", ("et3", 23, "3620", "361f"))):
            n, _ = self.differ(E.Port(PRE, patched(*c)), 74, 4000)
            self.assertGreater(n, 0, what)


@unittest.skipUnless(READY, "no build with this step's code, or not the arcade's set")
class Fight(unittest.TestCase):
    """the game itself, round 1 played to ED-209's walk (held right with shots, a jump where he stands still, his energy kept)"""
    @classmethod
    def setUpClass(cls):
        import machine
        cls.M, cls.at = machine, {}

    def to_him(self, build=None):
        m = self.at.get(build)
        if m is None:
            m = self.M.Machine(build or self.M.Build(PRE))
            m.run(until=6)
            self.M.enter(m, 1)
            end = m.t + 60
            while not m.peek("t_run") and m.t < end:
                m.run(0.05)
            end, k, last, still = m.t + 240, 0, 0, 0
            f = m.b.far(1)
            while not (m.peek("ED_PH") == 2 and m.peek(f["ex_act"]) == 1 and m.peek(f["ex_x"], 2) < 1800) and m.t < end:
                x = m.peek("rx", 2)
                still, last = still + 1 if x == last else 0, x
                way = 8 if x < 1660 else 4 if (k // 45) % 2 and x > 1600 else 8 if x < 1720 else 0
                m.poke("r_energy", 40)
                if m.peek("ED_PH") == 2:
                    m.poke(f["ex_hp"], 22)
                m.joystick(way | (0x10 if k % 6 < 2 else 0) | (0x20 if still > 25 and x < 1600 and k % 20 < 4 else 0))
                m.run(1 / 30)
                k += 1
            self.assertLess(m.t, end, "no ED-209")
            self.at[build] = m
        return m.clone()

    def beaten(self, build=None):
        """(how many ticks he overlaps the smoking one's body, what he loses, his knock-backs) from its last energy to its end; no shells in the air"""
        m = self.to_him(build)
        g, f, rom = m.b.g, m.b.far(1), E.Arcade()
        m.joystick(0)
        m.poke(f["ex_hp"], 0)
        m.poke("rx", (x := m.peek(f["ex_x"], 2) - 60) & 255, x >> 8)
        over = loss = knocks = 0
        end = m.t + 40
        while m.peek("ED_PH") == 2 and m.t < end:
            for i in range(20):                                             # (its shells of before)
                m.poke(g["eb_tab"] + 16 * i, 0)
            m.poke("r_energy", 40)
            m.run(1 / 60)
            loss += 40 - m.peek("r_energy")
            knocks += m.peek("r_knock") != 0
            if m.peek(f["ex_sm"]):
                e = dict(x=m.peek(f["ex_x"], 2), y=m.peek(f["ex_y"], 2), f=m.peek(f["ex_f"]), face=m.peek(f["ex_face"]))
                h = dict(x=m.peek("rx", 2), y=m.peek("ry", 2), st=m.peek("r_state"), d=m.peek("r_dir"))
                over += any(E.over(E.body(h), b) for b in E.at(e, rom.touch))
        self.assertLess(m.t, end, "it does not leave")
        return over, loss, knocks

    def test_beaten_he_hurts_no_more(self):
        over, loss, knocks = self.beaten()
        self.assertGreater(over, 10)
        self.assertEqual((loss, knocks), (0, 0))
        old = patched(("ed_touch", 4, "c0", "00"))                          # (as until test ROM 72)
        over, loss, knocks = self.beaten(old)
        self.assertGreater(knocks, 0)
        self.assertEqual(loss > 0, not old.g.get("INVULN"))

    def jump(self, away=0, build=None):
        """(ED-209's loss, whether he punched, his shots) in a jump straight up at 50 px (AWAY more) from it, with the attack on the way up"""
        m = self.to_him(build)
        g, f = m.b.g, m.b.far(1)
        m.joystick(0)
        for _ in range(30):                                                 # (his shots gone)
            m.poke("r_energy", 40)
            m.run(1 / 30)
        x = m.peek(f["ex_x"], 2) - 50 - away
        m.poke("rx", x & 255, x >> 8)
        m.poke("r_aim", 2)
        m.poke("r_dir", 2)
        m.poke(f["ex_hp"], 22)
        punched = shots = 0
        for k in range(60):
            m.poke("r_energy", 40)
            m.poke(f["ex_cool"], 24)                                        # (its touch kept out of the count)
            m.joystick((0x20 if k < 6 else 0) | (0x10 if k > 11 else 0))
            m.run(1 / 60)
            punched |= m.peek("r_f236") >> 1 & 1
            shots = max(shots, m.peek("r_nshots"))
        return 22 - m.peek(f["ex_hp"]), punched, shots

    def test_a_punch_in_a_jump(self):
        self.assertEqual(self.jump(), (4, 1, 0))
        loss, punched, shots = self.jump(away=60)                           # (too far: a shot)
        self.assertEqual((punched, shots > 0), (0, True))
        self.assertNotEqual(self.jump(build=patched(("ed_touch", 9, "c4", "01"))), (4, 1, 0))                       # (no fist: as until test ROM 72)


if __name__ == "__main__":
    unittest.main()
