"""Step ck7a (2026-12-23): round 7's boss past the window's right edge (msx/v9k/v9boss7.asm b7_cam, msx/v9k/v9mach7.asm m7_end). He walks up to 64 dots past it and comes back. While he hides
nobody, what gives way on a full line gives way as without him: the explosions, the grenades and the shots go behind everybody else. Before this step nothing did while he lived, wherever he stood,
and with people coming in during his fight the crate and a robot by the right edge lost their lines to two explosions, up to eight ticks in a row.

- A player who shot nobody on the way and stands still in the fight: in the pictures with him past the edge no man, no machine and no crate loses a line of his sprites; some explosions do; every
  picture is the model's in every dot (tools/v9k/om2/r7pix.py). With b7_cam's mark put back the crate and a robot lose lines again, and the model says so;
- the edge that the ROM has is the model's."""
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/sim"), str(ROOT / "tools/v9k/om2")]
from test_eq1w import labels, newest  # noqa: E402

PRE = newest()
if PRE and not (Path(PRE + ".far46.labels").exists() and "b7c8" in labels(PRE + ".far46.labels")):
    PRE = None                                                              # (a build from before this step)
SIM = (shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")) and importlib.util.find_spec("numpy")
GIVE = ("$0E", "EBD", "EB", "BOMB", "GR", "SPARK", "SHELL", "FLAME", "LOB", "LOBF", "FB", "FBF", "FBF2")    # the explosions, the grenades and the shots with their sparks
END = 1760


@unittest.skipUnless(PRE and SIM, "no build with the boss's edge, no C compiler or no numpy")
class Edge(unittest.TestCase):
    def fight(self, patch=None, old=False):
        """(the check, {who lost lines with him past the edge: in how many pictures}, the pictures with him there past the edge) over the first 380 ticks of the fight; OLD: the model as it was
        before this step, in which nothing gives way while he lives"""
        import numpy as np
        import r7pix
        from r7pilot import Course
        who, past = {}, []

        class Lost(r7pix.Check):
            def hides(self, p):
                return bool(self.boss(p)) if old else super().hides(p)

            def table7(self, p, objs, cam, blink, nhud, back):
                real, exp, ns = super().table7(p, objs, cam, blink, nhud, back)
                if not self.boss(p) or super().hides(p):
                    return real, exp, ns
                past.append(p.tick)
                n, at, lost = np.zeros(256, int), 0, set()
                for i, (y, _, _, a) in enumerate(np.frombuffer(bytes(p.e(0x3400, 4 * ns)), np.uint8).reshape(-1, 4).astype(int)):
                    rows = (y + 1 + np.arange(16)) & 255
                    n[rows] += 1
                    if i < nhud or a & 0x10:
                        continue
                    if at < len(exp) and (n[rows[rows < 212]] > 16).any():
                        lost.add(self.kind(objs[exp[at][5]][0]))
                    at += 1
                for k in lost:
                    who[k] = who.get(k, 0) + 1
                return real, exp, ns

        class Still(Course):
            def step(self):
                return self.go_to(self.n, 3000, "punch") if not self.ed else "" if self.n < END else None
        c = Lost(PRE)
        if patch:
            patch(c.build)
        c.course("clear", 1376, opl=1, noise=5, pilot=Still)                # (he is made at tick 1376)
        return c, who, past

    def test_past_the_edge_the_explosions_give_way(self):
        c, who, past = self.fight()
        self.assertEqual([q[:4] for q in c.res if q[3]], [])
        self.assertEqual((dict(c.err), c.lg.notes), ({}, ""))
        self.assertGreater(len(c.res), 250)                                 # (the course is there: 307 pictures up to test ROM 71, 300 since the turrets' shells are the OPL4's, fx72)
        self.assertGreater(len(past), 50, "he is never past the edge")
        self.assertGreater(who.get("$0E", 0), 2, "no line is full while he is past the edge")
        self.assertEqual({k: v for k, v in who.items() if k not in GIVE}, {})

    def test_with_the_mark_as_it_was(self):
        lab = labels(PRE + ".far46.labels")

        def stays(b):
            at = lab["FAR46_BANK"] * 8192 + lab["b7c8"] - 0xA000 - 5
            self.assertEqual(bytes(b.buf[at:at + 3]), bytes((0x3E, 2, 0x32)))
            b.buf[at + 1:at + 2] = b"\1"
        self.assertNotEqual(dict(self.fight(stays)[0].err), {})             # (the model says so)
        c, who, _ = self.fight(stays, True)
        self.assertEqual(dict(c.err), {})
        self.assertGreater(min(who.get("SOL", 0), who.get("ROBOT", 0)), 1, who)     # (the crate and a robot, as it was)

    def test_the_edge_is_the_models(self):
        import inspect
        import r7pix
        lab = labels(PRE + ".far46.labels")
        self.assertIn("< %d\n" % lab["B7_EDG"], inspect.getsource(r7pix.Check.hides))


if __name__ == "__main__":
    unittest.main()
