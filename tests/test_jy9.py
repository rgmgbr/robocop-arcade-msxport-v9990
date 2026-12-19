"""Step jy9 (2026-12-18): round 4's boss fight, its end and its sound, checked as a player sees and hears them. What its mends take for
granted.

- the claws' half pixels: every reader of a claw's place (the V9990's three and the rules' two) adds what the two fractions carry, as the
  arcade's claws have an x of their own; the tracks start at the arcade's frame;
- STAGE CLEAR on round 4 borrows two greens of a hit's flash and the black, and the weapon's colours put back the same two; with a build
  tree: those entries have one colour in every band, so what puts them back puts back the right ones wherever the window stands;
- the tunes for an OPL4: a tune's last tick is kept when it lets a key go and no command is near to cut it ($3C, the game over's), and
  dropped when one is."""
import importlib.util
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
BOSS = (ROOT / "msx/v9k/v9boss4.asm").read_text()
RULES = (ROOT / "msx/boss4.asm").read_text()
sys.path.insert(0, str(ROOT / "tools/opl4"))
import opl4music  # noqa: E402


def code(text):
    return [c for c in (re.sub(r"\s+", " ", ln.split(";")[0]).strip() for ln in text.split("\n")) if c]


def equ(text, name):
    return int(re.search(rf"(?m)^{name}:?\s+equ\s+(\d+)\b", text)[1])


class Claws(unittest.TestCase):
    def test_the_fractions(self):
        for n in ("GXF", "CXF", "GX", "CDX"):
            self.assertEqual(equ(BOSS, n), equ(RULES, n), n)

    def test_every_reader_of_a_claws_place_has_the_carry(self):
        c = code(BOSS)
        at = [i for i, ln in enumerate(c) if "(iy+CDX)" in ln]
        self.assertEqual([c[i] for i in at], ["m7_cdx: ld l,(iy+CDX)"])
        self.assertEqual(c[at[0] + 1:at[0] + 7], ["ld h,(iy+CDX+1)", "ld a,(ix+GXF)", "add a,(iy+CXF)", "ret nc", "inc hl", "ret"])
        self.assertEqual(sum(ln.endswith("call m7_cdx") for ln in c), 3)
        c = code(RULES)                                     # the bursts' places (clb1) and the boxes (sh_claw)
        n = 0
        for i, ln in enumerate(c):
            if ln == "ld a,(ix+GXF)" and c[i + 1] == "add a,(iy+CXF)":
                self.assertRegex(c[i + 2], r"^adc hl,(bc|de)$")
                n += 1
        self.assertEqual(n, 2)

    def test_the_tracks_first_frame(self):
        c = code(RULES[RULES.index("\nbi_grp:"):])
        self.assertEqual([ln for ln in c[:40] if "GTRK" in ln], ["ld (ix+GTRK),2"])


class StageClear(unittest.TestCase):
    ENTRIES = (44, 39, 36)                                  # green, edge, shadow

    def test_the_borrowed_pens(self):
        text = (ROOT / "msx/v9k/v9text.asm").read_text()
        rows = [tuple(map(int, m)) for m in re.findall(r"(?m)^(?:sc_pens:)?\s+db (\d+), (\d+), (\d+), (\d+)\s", text[text.index("\nsc_pens:"):])[:3]]
        self.assertEqual(tuple(16 * rows[2][0] + p for p in rows[2][1:]), self.ENTRIES)
        back = code((ROOT / "msx/v9k/v9hud4.asm").read_text())
        i = back.index("h4sb2: ld a,c")
        self.assertEqual({back[i + 1], back[i + 3]}, {f"cp {e}" for e in self.ENTRIES[:2]})

    @unittest.skipUnless(importlib.util.find_spec("numpy") and (BUILD / "v9k" / "game4").is_dir(), "no numpy or no build tree")
    def test_one_colour_in_every_band(self):
        sys.path.insert(0, str(ROOT / "tools/v9k/jy3"))
        import v9pic4
        d = v9pic4.Data()
        seen = {}
        for name in ("V9_SW_BLANK", "V9_SW_MID", "V9_SW_LOW"):
            at = d.e[name]
            runs, at = d.h[at], at + 1
            for _ in range(runs):
                first, n = d.h[at] >> 2, d.h[at + 1]
                for k in range(n // 3):
                    seen.setdefault(first + k, set()).add(bytes(d.h[at + 2 + 3 * k:at + 5 + 3 * k]))
                at += 2 + n
        for e in self.ENTRIES:
            self.assertLessEqual(len(seen.get(e, set()) | {bytes(d.pal[e >> 4, e & 15].astype("uint8"))}), 1, f"entry {e}: {seen.get(e)}")


class LastTick(unittest.TestCase):
    @staticmethod
    def tune(last, stop):
        """$3C: 20 ticks of 10 ms, channel 1's key on at tick 2, `last` in tick 20; the next command `stop` s after it"""
        ev = [(1.0 + 0.01 * k, 1, k, 1, "opl", 0x40, k) for k in range(20)]
        ev += [(1.0205, 1, 2, 1, "opl", 0xB1, 0x2A), (1.2, 1, 20, 1, "opl", *last)]
        ev.sort()
        return opl4music.tune_ticks(ev, [(0.999, 0, 0, 0x3C), (1.2 + stop, 1, 20 + int(100 * stop), 0x01)])[0x3C][0]

    def test_the_last_key_off_stays(self):
        t = self.tune((0xB1, 0x0A), 2.5)
        self.assertEqual((len(t), t[-1]), (21, [(0xB1, 0x0A)]))

    def test_the_last_tick_goes(self):
        self.assertEqual(len(self.tune((0xB1, 0x0A), 0.1)), 20)     # a command 0.1 s after it: it may cut the tick
        self.assertEqual(len(self.tune((0x40, 0x3F), 2.5)), 20)     # no key let go
        self.assertEqual(len(self.tune((0xB2, 0x0A), 2.5)), 20)     # one that was not on


if __name__ == "__main__":
    unittest.main()
