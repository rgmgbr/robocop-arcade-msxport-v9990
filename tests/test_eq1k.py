"""Step eq1k (2026-12-21): the test ROMs' three sound keys (msx/opl4/pwmon.asm mn_key), run from the built ROM in a small Z80 against a model of the OPL4,
the keyboard and the turbo R's own video chip. F1 asks for one loud phrase, F2 makes the music's mix a step louder, F3 sets the chip up from nothing and
plays the tune from its start; a key held counts once; without an OPL4, and without a key, nothing is written that the monitor did not write before."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools/v9k/hs1"))
import startup  # noqa: E402


def built():
    """the newest test build's prefix (it has the monitor), or None"""
    if os.environ.get("HS1_BUILD"):
        p = os.environ["HS1_BUILD"]
        return p if "mn_key" in Path(p + ".far16.labels").read_text() else None
    d = ROOT / "build" / "rom"
    f = [p for p in d.glob("game_v9k*.far16.labels") if "mn_key" in p.read_text()] if d.is_dir() else []
    return str(max(f, key=lambda p: p.stat().st_mtime))[:-len(".far16.labels")] if f else None


@unittest.skipUnless(built(), "no test build with the sound keys")
class Keys(unittest.TestCase):
    def setUp(self):
        self.p = built()
        self.chip, self.m, self.c, self.main = startup.run(self.p)
        self.far = startup.labels(self.p + ".far16.labels")
        self.m.bank[1] = self.main["FAR16_BANK"]
        self.raw = self.m.raw
        self.raw[self.main["sh_a"]] = self.main["FAR16_BANK"]
        self.raw[self.far["pw_tune"]] = 4               # a tune plays: its number, op_on, the ring of requests empty
        self.raw[self.far["pw_on"]] = 1
        self.raw[self.main["mus_q"]] = 0
        self.raw[self.main["sfx_qh"]] = self.raw[self.main["sfx_qt"]] = 6
        self.raw[self.far["MN_F"]] = self.raw[self.far["MN_I"]] = 0
        self.down, self.ppi, self.rows = set(), 0x5B, []  # the keys held (bits of row 6); port AAh as the main program left it
        self.vram, self.va, self.latch = {}, 0, None
        out, inp = self.c.out, self.c.inp
        self.c.out = lambda p, v: self.port_out(p, v) or out(p, v)
        self.c.inp = lambda p: self.port_in(p) if p in (0xA9, 0xAA, 0x98) else inp(p)
        self.on = self.raw[self.main["opl_on"]]
        self.chip.w.clear()

    def port_out(self, p, v):
        if p == 0xAA:
            self.ppi = v
        elif p == 0x99:
            if self.latch is None:
                self.latch = v
            else:
                self.va, self.latch = (v & 0x3F) << 8 | self.latch, None
        elif p == 0x98:
            self.vram[self.va] = v
            self.va += 1

    def port_in(self, p):
        if p == 0xAA:
            return self.ppi
        if p == 0x98:                                                                    # (the log's next line is kept in the VRAM)
            self.va += 1
            return self.vram.get(self.va - 1, 0)
        self.rows.append(self.ppi & 15)
        return 0xFF & ~sum(1 << b for b in self.down) if self.ppi & 15 == 6 else 0x00      # (every other row: all down, to be ignored)

    def ticks(self, n, *keys):
        self.down = set(keys)
        for _ in range(n):
            self.c.sp, self.c.iff = 0xCFC0, 1
            self.c.call(self.far["mn_tick"])
            self.assertEqual(self.ppi, 0x5B, "the keyboard's row is not put back")
            self.assertEqual(self.c.iff, 1, "the interrupts are left off")

    def log(self):
        return "".join(chr(self.vram.get(a, 32)) for a in range(16 * 40, 25 * 40))

    def mix(self):
        return self.chip.reg[0xF8]

    def test_no_key(self):
        self.ticks(240)
        self.assertEqual({(a, r) for a, r, _ in self.chip.w}, {("w", 0x37)}, "without a key only the monitor's own write test")
        self.assertEqual(set(self.rows), {6})
        self.assertGreaterEqual(len(self.rows), 55, "the keys are looked at every 4th tick")
        self.assertNotIn("KEY", self.log())

    def test_f1_asks_for_one_loud_phrase(self):
        self.ticks(40, 5)
        q = self.main["sfx_qb"]
        self.assertEqual((self.raw[q + 6], self.raw[self.main["sfx_qt"]], self.raw[self.main["sfx_qh"]]), (0x4A, 7, 6))
        self.assertIn("KEY1 1B 04 01", self.log())
        self.ticks(8)
        self.ticks(8, 5)
        self.assertEqual((self.raw[q + 7], self.raw[self.main["sfx_qt"]]), (0x4A, 0), "the ring wraps")
        self.raw[self.main["sfx_qh"]] = 1                                                # full: the request is dropped
        self.ticks(8)
        self.ticks(8, 5)
        self.assertEqual(self.raw[self.main["sfx_qt"]], 0)
        self.assertEqual({(a, r) for a, r, _ in self.chip.w}, {("w", 0x37)})

    def test_f2_is_a_step_louder(self):
        seen = [self.mix()]
        for _ in range(4):
            self.ticks(50, 6)                                                            # held: one step
            self.ticks(8)
            seen.append(self.mix())
        self.assertEqual(seen, [0x1B, 0x12, 0x09, 0x00, 0x1B])
        self.assertEqual({(a, r) for a, r, _ in self.chip.w}, {("w", 0x37), ("w", 0xF8)})
        self.assertIn("KEY2 09 04 01", self.log())

    def test_f3_sets_the_chip_up_and_starts_the_tune_again(self):
        self.ticks(8, 6)                                                                 # a louder mix first: F3 puts the game's back
        self.ticks(8)
        self.raw[self.far["pw_bk"]] = 0x15
        self.chip.w.clear()
        self.ticks(4, 7)
        self.assertIn("KEY3 1B 04 01", self.log())
        w = [x for x in self.chip.w if x[:2] != ("w", 0x37)]
        self.assertEqual(w[:2], [("1", 5, 0), ("1", 5, 3)], "105h from 0: NEW and NEW2 anew")
        self.assertEqual(self.mix(), 0x1B)
        self.assertEqual(self.raw[self.main["mus_q"]], 5, "the tune's own request")
        self.assertEqual(self.raw[self.far["pw_bk"]], 0x15, "the boot's black box is left alone")
        self.assertEqual(self.raw[self.main["opl_on"]], self.on, "the memory's size is kept")
        fresh, _, _, _ = startup.run(self.p)                                             # the start-up's own writes, with the phrases there
        new, old = {x[:2]: x[2] for x in w}, {x[:2]: x[2] for x in fresh.w}
        late = {k for k in old if k[0] == "w" and (2 < k[1] < 7 or k[1] == 0x37)}        # (the load's memory reads; the monitor's own write test)
        self.assertEqual({k: v for k, v in old.items() if k not in late and new.get(k) != v}, {}, "every register as the start-up leaves it")
        for name, fade in (("held on", 0), ("a fade under way", 3)):
            self.raw[self.main["mus_q"]], self.raw[self.far["pw_fdt"]] = 0, fade
            self.ticks(40, 7)
            self.assertEqual(self.raw[self.main["mus_q"]], 0, name)
            self.ticks(8)

    def test_nothing_without_an_opl4(self):
        for kind in (0, 1, 3):
            self.setUp()
            self.raw[self.main["opl_on"]] = kind
            self.ticks(60, 5, 6, 7)
            self.assertEqual([x for x in self.chip.w if x[:2] != ("w", 0x37)], [], f"opl_on {kind}")
            self.assertEqual(self.raw[self.main["sfx_qt"]], 6)
            self.assertNotIn("KEY", self.log())


if __name__ == "__main__":
    unittest.main()
