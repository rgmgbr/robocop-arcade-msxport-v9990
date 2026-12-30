"""The volumes (hs2, docs/HW_OPL4.md rule E5): tools/v9k/hs1/hsvol.py's verdict on a played game's log passes map 1's volumes on every
passage and refuses each way of leaving them; and the driver sets the OPL4's mix in one way only, whatever the passage.
(eq1s, its rule G4) And no round goes on without music longer than map 1 does before its boss."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/v9k/hs1"))
import hsvol  # noqa: E402

ST = "opl_on 42 op_on 1 op_tune 5 op_fade 0 op_fdt 0 op_lvl 00 round %d map 2"


def log(round_=4, mix=("1B", "00"), tl="0A", state=None, phrase="01", effect="06 2 13", shell="21"):
    """a small game: a start-up, map 1's tune, a voice, ED-209's shell (fx72), an effect; the same on another round, with that round's volumes as given"""
    out, t = ["1.00000 M wav"], 2.0
    for r, m, a, s, p, e, z in ((1, ("1B", "00"), "0A", ST % 1, "01", "06 2 13", "21"), (round_, mix, tl, state or ST % round_, phrase, effect, shell)):
        out += [f"{t:.5f} M init {ST % r}", f"{t:.5f} w F8 00", f"{t:.5f} w F9 00", f"{t:.5f} w F8 {m[0]}", f"{t:.5f} w F9 {m[1]}",
                f"{t + .1:.5f} M done {ST % r}", f"{t + 1:.5f} M cmd 06 {ST % r}", f"{t + 1:.5f} 0 43 {a}", f"{t + 1:.5f} 0 B0 2A",
                f"{t + 2:.5f} M state {s}", f"{t + 3:.5f} M phrase 48 {s}", f"{t + 3:.5f} w 50 FF", f"{t + 3:.5f} w 50 {p}",
                f"{t + 3:.5f} w 68 80", f"{t + 3.5:.5f} M phrase 28 {s}", f"{t + 3.5:.5f} w 51 FF", f"{t + 3.5:.5f} w 51 {z}", f"{t + 3.5:.5f} w 69 80",
                f"{t + 4:.5f} V {e}", f"{t + 9:.5f} M cmd FF {s}"]
        t += 10
    return "\n".join(out) + "\n"


class Volumes(unittest.TestCase):
    def verdict(self, **k):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "vol.txt").write_text(log(**k))
            return hsvol.verdict([hsvol.Run(d)])

    def test_map_1s_volumes_pass_on_another_round(self):
        for r in (2, 3, 4, 5):
            self.assertEqual(self.verdict(round_=r), [])

    def test_each_way_of_leaving_them_is_refused(self):
        faded, low = (ST % 4).replace("op_fade 0", "op_fade 7"), (ST % 4).replace("op_lvl 00", "op_lvl 0A")
        for name, k in {"the music's mix lower": {"mix": ("36", "00")}, "the voices' mix lower": {"mix": ("1B", "09")}, "a carrier softer": {"tl": "14"},
                        "the tune starts faded": {"state": faded}, "the carriers' offset": {"state": low}, "a voice not full": {"phrase": "15"},
                        "an effect at the old volume": {"effect": "06 2 2"}, "a voice silent": {"phrase": "FF"}, "the shell at a voice's level": {"shell": "01"},
                        "the shell silent": {"shell": "FF"}}.items():
            with self.subTest(name):
                self.assertTrue(self.verdict(**k), "the check passes " + name)

    def test_a_boss_who_comes_long_after_the_fade_is_refused(self):
        """map 1's fade and its boss's tune 64 ticks later pass; a round that waits for the boss after its fade does not (test ROM 59's map 2: 62 s)"""
        def run(after, tail=()):
            out = log(round_=2).splitlines()[:-1]
            out += [f"30.00000 M cmd FE {ST % 2}", "30.70000 0 B0 2A", *([f"{30 + after:.5f} M cmd 02 {ST % 2}", f"{30 + after:.5f} 0 43 0A", f"{30 + after:.5f} 0 B0 2A"]
                    if after else []), *tail]
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "vol.txt").write_text("\n".join(out) + "\n")
                r = hsvol.Run(d)
                return hsvol.verdict([r]), hsvol.stretches(r)
        end = [f"99.00000 M state {ST % 2}"]
        for n in (2.10, 2.14):
            bad, s = run(n, end)
            self.assertEqual(bad, [])
            self.assertAlmostEqual(s[-1][3], n)
        for n in (2.6, 5.0, 62.17, None):                                   # (None: the log ends in the wait)
            bad, s = run(n, end)
            self.assertEqual(len(bad), 1, bad)
            self.assertIn("map 2", bad[0])
            self.assertAlmostEqual(s[-1][3], n or 69.0)

    def test_a_jingle_long_after_the_boss_is_refused(self):
        """map 1's 3.75 s from the stop to the jingle pass; more do not; a stop with no tune after it in its round (the texts' black) is no fault"""
        for gap, round_, bad in ((1.60, 2, 0), (3.75, 2, 0), (4.5, 2, 1), (30.0, 2, 1), (9.4, 3, 0), (None, 2, 0)):
            out = log(round_=2).splitlines()[:-1] + [f"30.00000 M cmd FF {ST % 2}"]
            if gap:
                out += [f"{30 + gap:.5f} M cmd 0B {ST % round_}", f"{30 + gap:.5f} 0 43 0A", f"{30 + gap:.5f} 0 B0 2A"]
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "vol.txt").write_text("\n".join([*out, f"99.00000 M state {ST % 2}"]) + "\n")
                got = [b for b in hsvol.verdict([hsvol.Run(d)]) if "between its stop" in b]
            self.assertEqual(len(got), bad, (gap, round_, got))

    def test_the_table_of_the_effects_volumes_is_the_drivers(self):
        s = (ROOT / "msx/sound.asm").read_text()
        row = re.search(r"^fx_up:\s+db ([\d,]+)", s, re.M).group(1)
        self.assertEqual([int(x) for x in row.split(",")], hsvol.UP)

    def test_the_mix_is_set_in_the_start_up_alone(self):
        """F8h and F9h written with map 1's values, by the start-up's two files and the watch's repeat of it, by nobody else (the wave
        part's ports have one owner: tests/test_hs1.py Ports) but a test build's sound key F2, which a player presses (tests/test_eq1k.py)"""
        equ = (ROOT / "msx/equ.inc").read_text()
        self.assertRegex(equ, r"(?m)^OPL_BAL:\s+equ 0\b")
        self.assertRegex(equ, r"(?m)^OPL_MIX:\s+equ 01Bh\+")
        player = (ROOT / "msx/opl4/player.asm").read_text()
        self.assertRegex(player, r"(?m)^OP_LVL:\s+equ 10\*OPL_BAL\b", "the carriers' offset (op_lvl): 0 with OPL_BAL 0, on every round")
        found = {}
        for f in sorted((ROOT / "msx").rglob("*.asm")) + sorted((ROOT / "msx").rglob("*.inc")):
            if "probe" in str(f.relative_to(ROOT)):
                continue
            for line in f.read_text(errors="replace").splitlines():
                code = line.split(";")[0]
                if re.search(r"\bld\s+(de,0F[89][0-9A-F]{2}h|d,0F[89]h)", code) and "opl4" in str(f):
                    found.setdefault(f.name, []).append(re.sub(r"\s+", " ", code.strip()))
        self.assertEqual(found, {"okiload.asm": ["ld de,0F800h+OPL_MIX", "ld de,0F900h", "ld de,0F81Bh"], "player.asm": ["ld de,0F81Bh", "ld de,0F900h"],
                                 "pwdet.asm": ["ld de,0F800h+OPL_MIX"],         # (the watch's, for a chip that had stopped answering)
                                 "pwmon.asm": ["ld d,0F8h"]})


if __name__ == "__main__":
    unittest.main()
