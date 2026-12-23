"""Step ck8b (2026-12-23): round 8's sound as a player hears it. The recordings that it was judged by stay out of the repository; what they found is held here.

- the last fight with both robots alive: the olive robot's cannon rumbles for 1.5 s in the arcade, on a voice of its own. In the one slot of the effects ED-209's stomp cuts it after 0.5 s; on the olive robot's
  next stride, 8 or 9 ticks later, that stomp's loud 0.2 s are over, and the rest of the rumble ($36) takes the slot back (msx/boss6l.asm b6s4), as it does behind round 7's boss's own stomp.
- the round's end without an OPL4: STAGE CLEAR's jingle has the one slot for 5.67 s with a high priority, and the shutter's sound $30 is asked for 5.47 s after the jingle began, as in the arcade: it was refused, and
  the picture closed in silence. From the clear's VBL 512 on the jingle keeps nobody out (msx/v9k/v9boss8.asm b6_clr); the last fifth of a second that it loses is all but silent.
Each check is also given a wrong input, and must refuse it."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/ocs"), str(ROOT / "tools/v9k/oc2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far29.labels").exists() and "b6s4:" in Path(PRE + ".far29.labels").read_text()):
    PRE = None                                                              # (a build from before the rest of his shots)
RUNS = Path(os.environ.get("JY_RUNS") or Path.home() / "msxports-work/v9k/oc1_runs/mame")
if (RUNS / "n8q/trace.txt").exists():
    os.environ["JY_RUNS"] = str(RUNS)
SIM = PRE and __import__("machine").library()


@unittest.skipUnless(PRE and SIM and (RUNS / "n8q/trace.txt").exists(), "no build with the fight's rules, or not step oc1's recordings")
class Rumble(unittest.TestCase):
    def fight(self, build=None):
        """(how long each rest of the cannon's sound is heard, how long each stomp that it ends), in the fight of a player who only stands there (MAME's keys, an OPL4)"""
        import r8snd
        v = [s for s in r8snd.heard(PRE, "n8q", r8snd.Rom(PRE), opl=1, build=build)[1] if s.tick > 2480]
        return [s.heard or 0 for s in v if s.cmd == 0x36], [s.heard for s in v if s.cmd == 0x20 and s.end == 0x36]

    def test_the_cannon_after_the_other_s_stomp(self):
        rest, stomps = self.fight()
        self.assertEqual(len(rest), 8)                                      # (one a round of 164 ticks: of its two cannon shots the one that a stomp follows in time)
        self.assertGreater(min(rest), 0.25)
        self.assertGreater(len(stomps), 5)
        self.assertGreater(min(stomps), 0.2)                                # (never a stomp's loud part)

    def test_the_stomp_left_alone_is_told(self):
        from machine import Build
        b, lab = Build(PRE), labels(PRE + ".far29.labels")
        at = lab["FAR29_BANK"] * 8192 + lab["b6s4"] - 0xA000
        at = b.buf[at:at + 48].index(b"\xfe\x20\x3e\x1f") + at
        b.buf[at + 1] = 0xFF
        self.assertEqual(max(self.fight(b)[0]), 0)


@unittest.skipUnless(PRE and SIM and "b6c_l:" in Path(PRE + ".far53.labels").read_text(), "no build with round 8's own shutter")
class Shutter(unittest.TestCase):
    def end(self, opl, build=None):
        """the round played to its clear and the front in the small machine: (seconds from the jingle's request to the shutter's, how long the shutter's sound is heard)"""
        import machine
        import r8pilot
        import r8snd
        m = r8snd.r7snd.Ear(build or machine.Build(PRE), opl, noise=5)
        m.run(until=8.0)
        machine.enter(m, 8)
        m.stop_at("sfx", fn=lambda q: None)
        c = r8pilot.Course8(m, "clear")
        self.assertTrue(c.play(), c.log)
        end = m.t + 11.0                                                    # (the jingle comes 3.7 s after the last robot, the shutter 5.5 s after that)
        while m.t < end - 0.001:                                            # (every tick is a stop of its own)
            m.run(until=end)
        line = machine.LN / machine.S
        jingle = max(t for t, a in m.asks if a == 0x3B)
        shut = min(t for t, a in m.asks if a == 0x30 and t > jingle)
        return shut - jingle, sum((p[5] - p[4]) * line for p in m.plays() if p[0] == 0x30 and p[4] * line > jingle)

    def test_the_shutter_is_heard(self):
        for opl in (0, 1):
            after, heard = self.end(opl)
            self.assertTrue(5.40 < after < 5.55, (opl, after))              # (the arcade's 327 frames)
            self.assertGreater(heard, 0.8, opl)

    def test_a_jingle_that_keeps_it_out_is_told(self):
        from machine import Build
        b, lab = Build(PRE), labels(PRE + ".far53.labels")
        at = lab["FAR53_BANK"] * 8192 + lab["b6_clr"] - 0xA000
        self.assertEqual(bytes(b.buf[at + 3:at + 5]), b"\xfe\x02")
        b.buf[at + 4] = 0xFF
        self.assertEqual(self.end(0, b)[1], 0)


if __name__ == "__main__":
    unittest.main()
