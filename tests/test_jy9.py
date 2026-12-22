"""Step jy9 (2026-12-18): round 4's boss fight, its end and its sound, checked as a player sees and hears them. What its mends take for
granted.

- the claws' half pixels: every reader of a claw's place (the V9990's three and the rules' two) adds what the two fractions carry, as the
  arcade's claws have an x of their own; the tracks start at the arcade's frame;
- his green after a hit lasts as the arcade's: half the count when his legs and his torso are drawn apart;
- an explosion's room: the limits of msx/v9k/v9boss4.asm m7_xpl are 16 less what its own frames add;
- his shots: every one of a tick counts on a vehicle, and those past the map's right end stop on the street, as the arcade's;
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


class Flash(unittest.TestCase):
    """His green after a hit on round 4: the arcade counts $FFB25C down once for each part it draws of him, two with his legs and his torso"""
    def test_two_parts_are_green_for_half_the_count(self):
        c = code((ROOT / "msx/v9k/v9r4.asm").read_text())
        i = c.index("m4r_g: or a")
        self.assertEqual(c[i:i + 11], ["m4r_g: or a", "ret z", "ld c,a", "ld a,(r_body)", "inc a", "ld a,c", "ret nz", "cp 5", "sbc a,a", "inc a", "ret"])
        c = code(BOSS)
        i = c.index("m7_hld: call X31_orb_hurt")
        self.assertEqual(c[i + 1:i + 5], ["cp 5", "sbc a,a", "inc a", "ld (G_ON),a"])

    def test_a_lost_window_is_one_tick(self):
        c = code((ROOT / "msx/st3.asm").read_text())
        i = c.index("s3loss:")
        self.assertEqual(c[i + 1:i + 9], ["ld a,4*DAMAGE_X", "call robo_loss", "if V9K", "ld a,(r_hurt)", "cp 8", "jr nz,s3ls1", "ld a,5", "ld (r_hurt),a"])


class Explosions(unittest.TestCase):
    """m7_xpl's limits: 16 on a line less what the frames from the one it is judged in on add to it"""
    ROWS = {1: [(-41, 2), (-25, 2), (-9, 1)], 2: [(-47, 3), (-31, 3), (-15, 3)], 3: [(-44, 1), (-42, 1), (-32, 1), (-28, 1), (-26, 1), (-12, 1), (-10, 1)],
            4: [(-39, 2), (-23, 2), (-7, 1)], 5: [(-36, 1), (-35, 1), (-20, 1), (-19, 1)], 6: [(-36, 1), (-33, 1), (-20, 1), (-17, 1)]}

    def columns(self, f, q):
        return sum(n for y, n in self.ROWS[f] if y <= q < y + 16)

    def test_the_limits(self):
        t = [list(map(int, re.search(rf"(?m)^m7_xl{k}: db ([0-9,]+)", BOSS)[1].split(","))) for k in range(4)]
        at = range(-47, 9, 4)
        self.assertEqual([r.pop() for r in t], [0] * 4)
        for k, q in enumerate(at):
            grow = {f: max(self.columns(g, q) for g in range(f, 7)) - self.columns(f, q) for f in self.ROWS}
            self.assertLessEqual(t[1][k], 16 - grow[1], q)
            self.assertLessEqual(t[2][k], 16 - grow[2], q)
            self.assertLessEqual(t[0][k], 16 - 2 * grow[1], q)
            self.assertEqual(t[3][k], 16)

    def test_the_narrower_picture(self):
        """the fourth frame stands for the second and the third where the third column has no room: two columns from then on"""
        self.assertIn("M4_EXPL+18", BOSS)                           # (6 pieces a frame)
        self.assertEqual({f: max(self.columns(f, q) for q in range(-48, 9)) for f in self.ROWS}, {1: 2, 2: 3, 3: 3, 4: 2, 5: 2, 6: 2})

    def test_the_tables_room(self):
        """the entries kept for an explosion on the screen, the most from its frame on; those that a new one asks for, whole and two columns wide"""
        n = [sum(c for y, c in self.ROWS[f]) for f in range(1, 7)]
        most = [max(n[k:]) for k in range(6)]
        self.assertEqual(most, [9, 9, 7, 5, 4, 4])
        src = BOSS[BOSS.index("m7x4a:"):BOSS.index("m7x46:")]
        self.assertRegex(src, r"cp 4\n\s+jr nc,m7x4c\n\s+ld d,7\n\s+cp 3\n\s+jr z,m7x4c\n\s+ld d,9\n")
        self.assertIn("ld de,0500h", src)
        self.assertEqual(re.findall(r"(?m)^\s+sub (\d+)", src), ["9", "2", "5"])


class Shots(unittest.TestCase):
    """his shots in the fight, by MAME's keys (runs j4b and j4n of step jy1)"""
    def test_every_shot_of_a_tick_counts(self):
        """two arrows on a vehicle's cab in one tick: 19 to 17; only in the V9990's build: the MSX2 edition's bytes stay"""
        src = code(RULES[RULES.index("bhz_shot:"):RULES.index("bhz_punch:")])
        self.assertIn("call shot_hit", src)
        self.assertEqual(src[-7:], ["call g_damage", "ld a,(ix+GON)", "cp 1", "ret nz", "if V9K", "jr bhz_shot", "endif"])

    def test_the_street_past_the_maps_end(self):
        """an arrow to the right of the map (its seven screens end at 2048) ends on the street's line, 608, on round 4 alone"""
        far6 = (ROOT / "msx/far6.asm").read_text()
        src = code(far6[far6.index("x_sm_two:"):])
        i = src.index("cp 2048/256")
        self.assertEqual(src[i - 2:i + 9], ["if J4B", "ld a,(ix+3)", "cp 2048/256", "jr c,xsm4", "ld hl,-608", "ld e,(ix+5)", "ld d,(ix+6)", "add hl,de",
                                            "ret c", "xsm4:", "endif"])


class StageClear(unittest.TestCase):
    ENTRIES = (44, 39, 36)                                  # green, edge, shadow

    def test_the_borrowed_pens(self):
        text = (ROOT / "msx/v9k/v9text.asm").read_text()
        rows = [tuple(map(int, m)) for m in re.findall(r"(?m)^(?:sc_pens:)?\s+db (\d+), (\d+), (\d+), (\d+)\s", text[text.index("\nsc_pens:"):])[:3]]
        self.assertEqual(tuple(16 * rows[2][0] + p for p in rows[2][1:]), self.ENTRIES)
        back = code((ROOT / "msx/v9k/v9hud4.asm").read_text())      # (EQ1) by their places in the blank's runs: tests/test_eq1m.py has the ROM's
        self.assertEqual([k for k in back if "+M4_SCSW" in k], [f"ld hl,08000h+V9_SW_BLANK+M4_SCSW{e & 15}" for e in self.ENTRIES[1::-1]])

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
