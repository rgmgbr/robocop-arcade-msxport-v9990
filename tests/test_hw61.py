"""hw61 (2026-12-22): test ROM 60's faults that step EQ2 found.

- BEST PLAYERS' column RD: the arcade shows the round's place in the game's order ($3CA2 puts $3CE2[map] where $1DC5E takes RD from): 03 for the junk yard (the
  code's map 4), 04 for the narcotics factory (map 3). m2_rec's own code is run for every map.
- round 5, two things that touch him in one tick: the first decides to which side he is thrown;
- the bottom HUD group on the roof of round 5 (n3low.inc's stretch R): no entry of a palette bank changes its colour while somebody or something above it still
  shows that entry. The sprites' banks against the last lines measured in the arcade's walks (nf3_hud.py ROOF_LAST), the scenery's bank 0 against the whole
  picture under every place of the camera; ROOF_LAST itself against nothing here (its walks are MAME's). The engine is told which stretch has a second bank.
- the palette writes of the windows of rounds 2, 4 and 5 hold no interrupt off for more than two lines;
- the effects' ring (msx/sound.asm) is whole under every phase of the two video chips, which drift against each other on a real machine: the bank's own code in
  a small Z80 with a clock (tools/v9k/hw61/ring.py), the V9990's interrupts holding the V9958's off for as long as the longest band of colours."""
import ast
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/hw61")]
import ring  # noqa: E402
import z80mini  # noqa: E402
from test_eq1w import Built, labels, newest  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
G3, G4 = BUILD / "v9k/game3", BUILD / "v9k/game4"
SRC = (ROOT / "tools/v9k/nf3/nf3_hud.py").read_text()


def roof_last():
    s = re.search(r"(?ms)^ROOF_LAST = (\{.*?\}\})$", SRC)
    return eval(s[1], {})                                       # noqa: S307  (this file's own literal)


class Order(unittest.TestCase):
    def test_rd(self):
        p = newest()
        if not p:
            self.skipTest("no build with its label files")
        far = labels(p + ".far34.labels")
        if "m2rd" not in far:
            self.fail("m2_rec without the table's 3 and 4 (test ROM 60's or older)")
        code = Path(p + ".far34.bin").read_bytes()
        a, b = far["m2_rec"] - 0xA000, far["m2rd"] - 0xA000
        self.assertEqual(code[b], 0x32)                         # ld (hs_rd),a
        got = []
        for m in range(9):
            mem = bytearray(65536)
            mem[0xA000:0xA000 + len(code)] = code
            mem[far["m2rd"] + 3] = 0xC9                         # (a ret behind it)
            mem[far["st_map"]] = m
            cpu = z80mini.Z80(_Ram(mem))
            cpu.call(far["m2_rec"])
            got.append(mem[far["hs_rd"]])
        self.assertEqual(got, [0, 1, 2, 4, 3, 5, 6, 7, 8])      # $3CE2
        self.assertLessEqual(len(code), 8192)
        self.assertLess(b - a, 16)


class _Ram:
    def __init__(self, raw):
        self.raw = raw

    def rd(self, a):
        return self.raw[a & 0xFFFF]

    def wr(self, a, v):
        self.raw[a & 0xFFFF] = v


class Knock(unittest.TestCase):
    """round 5: two things that touch him in one tick (the falling beams): the first decides to which side he is thrown ($57E8: $FFB3C7 is written only while it
    is 0). FAR44's own touch (th_t) runs, his body and the touch boxes answered by the test."""
    @classmethod
    def setUpClass(cls):
        cls.p = newest()
        if not cls.p:
            raise unittest.SkipTest("no build with its label files")
        cls.lab = labels(cls.p + ".far44.labels")
        cls.code = Path(cls.p + ".far44.bin").read_bytes()

    def thrown(self, touchers, knock=32, before=None):
        """(his distance, the x he is thrown away from) after a tick of these: [x, touching]"""
        lab, mem = self.lab, bytearray(65536)
        mem[0xA000:0xA000 + len(self.code)] = self.code
        rec, now = 0xD000, {}
        mem[rec:rec + 28] = bytes(28)
        mem[rec + 8:rec + 10], mem[rec + 13] = b"\x01\x01", knock             # its touch boxes, its knock-back's distance; no loss, no bounce

        def put(name, v, n=2):
            mem[lab[name]:lab[name] + n] = v.to_bytes(n, "little")
        put("r_state", 0, 1), put("r_seq", 0, 1), put("r_knock", 0, 1), put("r_kfrom", 0), put("rx", 1139)
        if before:
            put("r_knock", before[0], 1), put("r_kfrom", before[1])

        def classes(c):
            c.r["A"] = 0x0B

        def touch(c):
            c.zf = int(not now["on"])
        cpu = z80mini.Z80(_Ram(mem))
        cpu.sp = 0xF000
        cpu.traps = {lab["th_cls"]: classes, lab["robo_body"]: lambda c: None, lab["th_fr"]: lambda c: None, lab["th_any"]: touch, lab["robo_loss"]: lambda c: None}
        for x, on in touchers:
            now["on"] = on
            put("en_x", x), put("en_bounce", 0), put("en_cool", 0, 1)
            cpu.iy = rec
            cpu.call(lab["th_t"])
            self.assertEqual(mem[lab["en_cool"]], 24 if on else 0)              # (its own pause begins whoever decides)
        return mem[lab["r_knock"]], int.from_bytes(mem[lab["r_kfrom"]:lab["r_kfrom"] + 2], "little")

    def test_the_first_decides(self):
        self.assertEqual(self.thrown([(1130, True), (1145, True)]), (32, 1130))         # MAME, walk h21 tick 2930: to the right
        self.assertEqual(self.thrown([(1145, True), (1130, True)]), (32, 1145))
        self.assertEqual(self.thrown([(1130, False), (1145, True)]), (32, 1145))
        self.assertEqual(self.thrown([(1130, True), (1145, False)]), (32, 1130))
        self.assertEqual(self.thrown([(1145, True)], before=(32, 1100)), (32, 1100))    # (one that waits for a pending change of state)
        self.assertEqual(self.thrown([(1145, True)], knock=0), (0, 0))


@unittest.skipUnless((G3 / "n3low.json").exists(), "no build/v9k/game3")
class Roof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = json.loads((G3 / "n3low.json").read_text())
        cls.r = cls.js["R"]
        cls.lines = {(int(k.split(":")[0]), int(k.split(":")[1])): y for k, y in cls.r["lines"].items()}

    def late(self, lines):
        """the entries that change while they still show, by the measured last lines"""
        last = roof_last()
        return {k: (y, last[k[0]][k[1]]) for k, y in lines.items() if k[0] and last[k[0]].get(k[1], -1) >= y}

    def test_sprites(self):
        self.assertEqual(self.late(self.lines), {})
        # test ROM 60's run, all of it in bank 1: nine of its entries change too early
        old = "1:8 1:14 1:10 1:4 1:13 1:6 1:3 1:7 1:5 1:11 1:12 1:15 1:9".split()
        was = self.late({(1, int(k[2:])): 184 + n for n, k in enumerate(old)})
        self.assertEqual(sorted(e for _, e in was), [3, 4, 5, 7, 9, 11, 12, 14, 15])

    def test_scenery(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest("no numpy")
        z = np.load(G3 / "fit3.npz", allow_pickle=True)
        img = np.where(z["front"] > 0, z["front"], z["back"])
        x0, x1, y0 = self.r["from_cx"], 1536, 256               # the camera's places there: y 256 is the highest, and what shows only goes up from it
        w = img[y0 + 36:y0 + 36 + 212, x0:x1 + 256]
        for (b, e), y in self.lines.items():
            if b == 0:
                at = np.nonzero((w == e).any(1))[0]
                self.assertLess(int(at.max()) if len(at) else -1, y, e)

    def test_the_windows_black(self):
        """a window that closes or opens shows the black pen (T5_pens.inc: the entry of the scene's bank 0 nearest black) down to line 211, the bands' interrupts
        on: no run of the bottom group writes it (hw61's first tables: the lowest 16 lines of the roof's black turned pink)"""
        pens = [int(v) for v in re.search(r"(?m)^n5_pens: db (.*)$", (BUILD / "v9k/game5/T5_pens.inc").read_text())[1].split(",")]
        self.assertEqual(len(pens), 3)
        for s, scenes in (("F", (0, 1)), ("Fred", (0, 1)), ("R", (2,))):
            for b, e, _ in self.js[s]["writes"]:
                self.assertFalse(b == 0 and e in {pens[k] for k in scenes}, (s, e))

    def test_two_banks(self):
        self.assertEqual({s: r["banks"][0] == r["banks"][1] for s, r in self.js.items()}, {"F": True, "R": False, "Fred": True})
        red = {str(p) for p in (7, 10, 11, 13, 14)}
        for p, (b, e) in self.r["ent"].items():
            self.assertEqual(b, self.r["banks"][p in red], p)   # a block has a second sprite only while the red bar shows in it
        q = lambda f, k: int(re.search(rf"(?m)^{k}: equ (\d+)", f.read_text())[1])                               # noqa: E731
        inc = BUILD / "rom/v9p5.inc"
        if not inc.exists():
            self.skipTest("no build/rom/v9p5.inc")
        self.assertEqual(q(inc, "V5_LOWP2") ^ q(BUILD / "rom/T4_m4_hudq.inc", "M4_LOWP2"), 1 << 1)


class Line(Built):
    """v9pal2.inc: a text's two colours go out one in a line's blank each, by the bands' own writer in page 0, with the interrupts on round each of them; no palette
    write of rounds 2, 4 and 5's windows waits for a frame with the interrupts off (an effect under way lost its refills: EQ2)"""

    def test_two_entries_in_two_lines_blanks(self):
        image = Path(self.p + ".far31.bin").read_bytes()
        for bank, at in ((34, "m2_rdyc"), (37, "s4_rdyc")):
            with self.subTest(bank):
                c, m, chip = self.cpu(bank)
                m.raw[0x100:0x100 + len(image)] = image
                hr, log = [0], []
                line = [0x20] * 3 + [0] * 7 + [0x20] * 9 + [0] * 8 + [0x20] * 40    # P#5's looks: a blank cut by the first look, a picture, the blank ...

                def inp(p, c=c):
                    if p != 0x65:
                        return 0
                    hr[0] += 1
                    v = line[(hr[0] - 1) % len(line)]
                    log.append(("look", v))
                    return v

                def out(p, v, c=c):
                    log.append((p, v, c.iff))
                c.inp, c.out = inp, out
                c.iff, c.sp = 1, 0xCFCE
                c.setp("HL", self.far[bank][at])
                c.call(self.far[bank]["v9_2pal"])
                self.assertEqual((c.iff, c.pair("HL"), c.sp), (1, self.far[bank][at] + 6, 0xCFCE))
                want = self.bin[bank][self.far[bank][at] - 0xA000:][:6]
                self.assertEqual([x for x in log if x[0] != "look"], [(0x64, 14, 0), (0x63, 248, 0), *((0x61, v, 0) for v in want[:3]), (0x64, 14, 0), (0x63, 252, 0), *((0x61, v, 0) for v in want[3:])])
                for k in [i for i, x in enumerate(log) if x[0] == 0x61][::3]:
                    looks = [x[1] for x in log[:k] if x[0] == "look"]
                    self.assertEqual(looks[-2:], [0, 0x20], "not right behind a rise of HR")

    def test_black_at_once(self):
        for bank, at in ((34, "m2_zero"), (37, "s4_zero")):
            for iff in (0, 1):
                with self.subTest((bank, iff)):
                    c, m, chip = self.cpu(bank)
                    c.iff = iff
                    c.setp("HL", self.far[bank][at])
                    c.r["A"], c.r["B"] = 20, 48
                    c.call(self.far[bank]["v9_pald"])
                    self.assertEqual((chip.log, chip.pal, c.iff), ([(14, 20)], [0] * 48, iff))


class Over1(Built):
    """round 1's GAME OVER (msx/v9k/v9boot.asm v9b_over) and the way to the front behind it (v9b_fblk): rule 15 of docs/HW_V9990.md, as in the other rounds"""

    def run_it(self, name):
        c, m, chip = self.cpu(30)
        l30, log = self.far[30], chip.log
        for k in ("vo_wait", "vo_umap", "vo_bmap", "vo_txt", "vb_palw", "vf_ce"):
            c.traps[l30[k]] = lambda z, k=k: log.append((k, z.r["A"], z.r["B"]))
        c.traps[self.lab["sfx"]] = lambda z: log.append(("sfx", z.r["A"], 0))
        c.iff = int(name == "v9b_over")
        c.call(l30[name])
        return c, m, log

    def test_a_whole_frame_between_the_display_off_and_the_page(self):
        c, m, log = self.run_it("v9b_over")
        k = log.index((8, 2))
        self.assertEqual([x[0] for x in log[:k]], ["vo_wait"])
        self.assertEqual((log[0][2], log[k + 1][0], log[k + 1][2]), (120, "vo_wait", 2))          # two of the V9958's frames: a whole one of the V9990's
        self.assertEqual(log[k + 2:k + 8], [(9, 0), (17, 0), (18, 0), (19, 0), (20, 0), (15, self.far[30]["VO_BLACK"])])
        self.assertEqual([x[0] for x in log[k + 8:-2]], ["vb_palw", "sfx", "vo_umap", "vo_bmap", "vo_txt"])         # (vb_palw's wait keeps the interrupts off
        self.assertEqual(log[k + 9][1], 0x30)                                                                       # for up to a frame: the sound begins behind it)
        self.assertEqual((log[-2], log[-1][0], log[-1][2]), ((8, 0x82), "vo_wait", 240))
        self.assertEqual((m.raw[self.lab["V9_HOLD"]], c.iff), (2, 1))

    def test_the_black_before_the_fronts_registers(self):
        c, m, log = self.run_it("v9b_fblk")
        self.assertEqual(log[0], ("vb_palw", 0, 48))
        self.assertEqual([x[0] for x in log[1:20]], list(range(6, 25)))
        self.assertEqual(log[20][0], "vf_ce")


class Ring(unittest.TestCase):
    """the effects' samples as the SCC plays them, against the ROM's"""
    @classmethod
    def setUpClass(cls):
        p = newest()
        if not p or "PCM_NEV:" not in Path(p + ".labels").read_text():
            raise unittest.SkipTest("no build with its label files and this step's code")
        cls.p, cls.b = p, ring.Build(p)

    def phases(self, **k):
        """{phase: wrong samples} of an effect's first frames"""
        k = {"frames": 7, **k}
        got = {}
        for ph in range(0, ring.FRAME, k.pop("step", 6)):
            h = ring.play(self.b, phase=ph, **k)
            self.assertGreater(h.heard, 0.6 * (k["frames"] - 1) * 131)
            if h.bad:
                got[ph] = len(h.bad)
        return got

    def test_whole_at_every_phase(self):
        self.assertEqual(self.phases(step=1, frames=4), {})
        self.assertEqual(self.phases(step=5), {})
        self.assertEqual(self.phases(cmd=0x30, tick=40, step=9), {})        # (the shutter; the music longer)

    def test_no_band_and_no_music(self):
        self.assertEqual(self.phases(bands=(), tick=1, step=60), {})

    def test_what_is_too_long_is_told(self):
        self.assertTrue(self.phases(bands=((30, 45),)))                     # (a hold no reserve bears)
        rom = bytearray(self.b.rom)                                         # half of the ring's reserve gone
        at = self.b.lab["SND_BANK"] * 8192 + self.b.lab["pst"] - 0x8000
        k = rom.index(bytes([0x3E, self.b.lab["PCM_LD"]]), at, at + 64)
        rom[k + 1] = 20
        b = ring.Build(self.p)
        b.rom, was = bytes(rom), self.b
        type(self).b = b
        try:
            self.assertTrue(self.phases())
        finally:
            type(self).b = was

    def test_a_long_wait_leaves_the_ring_in_step(self):
        """the interrupts off for more than the ring holds: old samples play meanwhile, then the effect goes on where it was, the ring as full as before"""
        h = ring.play(self.b, frames=7, phase=0, bands=((100, 90),))
        seen = [p for _, p, _ in h.ear.ring]
        self.assertTrue(all(0 <= p < 32 for p in seen))
        L = self.b.lab
        t = [e[3] for e in h.events][-1]
        now = int((t - h.ear.zeros[-1]) / ring.SAMPLE)
        k = h.ear.m.raw[L["pcm_s"] + 7] - 0x40
        self.assertIn((k - now) % 32, {(L["PCM_LD"] - n) % 32 for n in range(4)})

    def test_the_schedule(self):
        """six refills: the lines between them make a frame, every line interrupt is where its entry says, none further apart than 43 lines (50 Hz: 57) but the
        VBL's, and the last one where the split's routine takes it"""
        L, s = self.b.lab, self.b.lab["SND_BANK"] * 8192
        n = L["PCM_NEV"]
        for name, frame, off in (("pcm_sch", 262, 34), ("pcm_schp", 313, 34), ("pcm_schf", 262, 0), ("pcm_schfp", 313, 0)):
            with self.subTest(name):
                t = self.b.rom[s + L[name] - 0x8000:][:2 * n]
                gap, r19 = t[0::2], t[1::2]
                self.assertEqual(sum(gap), frame)
                line = 212
                for g, r in list(zip(gap, r19))[:-2]:
                    line = (line + g) % frame
                    self.assertEqual((line + off) % 256, r)
                self.assertEqual((r19[-2], r19[-1]), (0, r19[0]))
                self.assertLessEqual(max(gap[1:] if frame == 262 else gap[2:]), 43 if frame == 262 else 57)
                self.assertEqual((line + gap[-2]) % frame, L["SPLIT_R19E"] - 34 if off else L["FR_R19S"])

    def test_a_band_at_an_effects_start(self):
        """a V9990 band's routine (17 lines, the interrupts off) at every microsecond of an effect's start: the ring as full as ever after it (between position
        0 and the clock's first reading it would stay 8 samples short to the effect's end)"""
        at = next(t for t in ring.play(self.b, frames=3, bands=()).ear.zeros[::-1])
        L = self.b.lab
        for us in range(-40, 60):
            h = ring.play(self.b, frames=3, phase=0, bands=(((at + us) / ring.LINE, 17),))
            t, k = h.events[-1][3], h.ear.m.raw[L["pcm_s"] + 7] - 0x40
            self.assertIn((k - int((t - h.ear.zeros[-1]) / ring.SAMPLE)) % 32, {(L["PCM_LD"] - n) % 32 for n in range(4)}, us)

    def test_a_voice_goes_with_the_musics_tick(self):
        """(msx/opl4/oki.asm ok_play) the OPL4's phrases: none at the VBL, all in the tick right after it, before the tune's own, in their order; what is not
        the OPL4's stays the SCC's: a shot, a voice without wave RAM. (ots: $4B is the OPL4's with 128 KiB of it too, in $4F's place: tests/test_ots.py)"""
        L = self.b.lab
        slot = lambda cmd: self.b.rom[L["SND_BANK"] * 8192 + L["oki_tab"] - 0x8000 + cmd - 0x3E] >> 6                                       # noqa: E731
        for opl, asked, want, scc in ((0x0A, (0x3E, 0x0A, 0x46, 0x48), (0x3E, 0x46, 0x48), 1), (0x0A, (0x4B,), (0x4B,), 0), (0x06, (0x4B, 0x3E), (0x4B, 0x3E), 0),
                                      (0x02, (0x3E,), (), 1), (0x0A, (0x63, 0x50), (), 1)):
            with self.subTest((opl, asked)):
                c = ring.Ear(self.b, [])
                r, seen = c.m.raw, []
                r[L["pcm_s"] + 8], r[L["opl_on"]] = 0x40, opl
                for i, q in enumerate(asked):                   # (the ring's end in the middle of them)
                    r[L["sfx_qb"] + (6 + i & 7)] = q
                r[L["sfx_qh"]] = r[L["ok_qh"]] = 6
                r[L["sfx_qt"]] = 6 + len(asked) & 7
                r[L["pcm_tab"]:L["pcm_tab"] + 2] = L["pcm_sch"].to_bytes(2, "little")
                r[L["ISR_RAM"]:L["ISR_RAM"] + 3] = bytes([0xC3, 0x34, 0x12])
                c.traps.update({L["wv_w"]: lambda c: seen.append((c.r["D"], c.r["E"], c.iff)), L["opl_tick"]: lambda c: seen.append("tune"),
                                L["ok_tick"]: lambda c: seen.append("ends")})
                c.traps.pop(L["x_snd_tick"])
                c.sp, c.iff = 0xC800, 0
                c.call(L["j_pcm_vbl"])
                self.assertEqual((seen, c.iff, r[L["pcm_s"] + 0] == 3), ([], 0, bool(scc)))
                for _ in range(2):                              # (once each)
                    c.iff = 1
                    c.call(L["x_snd_tick"])
                keyed = [x for x in seen if x in ("tune", "ends") or x[0] >> 3 == 1 or x[0] >> 3 == 0x68 >> 3 and x[1] == 0x80]
                self.assertEqual(keyed, [y for q in want for y in ((8 + slot(q), 0x80 + q - 0x3E, 0), (0x68 + slot(q), 0x80, 0))] + ["tune", "ends"] * 2)
                self.assertEqual((len(seen), c.iff, r[L["ok_qh"]]), (7 * len(want) + 4, 1, r[L["sfx_qt"]]))

    def test_the_ticks_end_refills_everywhere(self):
        """(msx/sound.asm x_snd_run) a refill at the music tick's start, if the last one is 1 to 2 ms old, and one at its end: with the interrupts on and the gate
        at ISR_RAM in a round and in the shooting range (pcm_fr 2: msx/v9k/v9bonus.asm b9_go), with them off and the routine's own bytes left alone in the
        front (1); none at 50 Hz, none amid another refill. The tune's own part begins with the interrupts on and the main program's bank at A000h"""
        L = self.b.lab
        own, gate = 0x1234, L["V9_GATE"]
        for fr, pal, at, old, want in ((0, 0, own, 2, [(1, gate)]), (2, 0, own, 2, [(1, gate)]), (1, 0, own, 2, [(0, own)]), (0, 1, own, 2, []),
                                       (2, 1, own, 2, []), (0, 0, gate, 2, []), (0, 0, own, 1, [(1, gate)]), (1, 0, own, 0, [(0, own)])):
            with self.subTest((fr, pal, at == gate, old)):
                c, seen = ring.Ear(self.b, []), []
                r = c.m.raw
                isr = lambda: r[L["ISR_RAM"] + 1] | r[L["ISR_RAM"] + 2] << 8                                                                       # noqa: E731
                r[L["pcm_s"]], r[L["pcm_fr"]], r[L["pcm_pal"]] = 1, fr, pal
                r[L["ISR_RAM"] + 1], r[L["ISR_RAM"] + 2] = at & 255, at >> 8
                r[L["SND_RUN"]], r[L["sh_a"]], r[L["pcm_t0"] + 1] = 1, 0x25, -old & 255                                                             # (the timer begins at 0)
                write, bank = c.write, [0x25]
                c.write = lambda a, v: bank.append(v) if a == 0xB000 else write(a, v)                                                              # noqa: B023, E731
                c.traps[L["x_snd_tick"]] = lambda c: seen.append(("tune", c.iff, bank[-1]))                                                        # noqa: B023

                def refill(c):
                    seen.append((c.iff, isr()))                 # noqa: B023
                    c.write(0xB000, 0x3C)                       # (its own bank)
                c.traps[L["ps_ref60"]] = refill
                c.sp, c.iff = 0xC800, 1
                c.call(L["j_snd_tick"])
                self.assertEqual((seen, isr(), c.iff, r[L["SND_RUN"]]), ((want if old > 1 else []) + [("tune", 1, 0x25)] + want, at, 0, 0))

    def test_an_effects_end_leaves_the_music_alone(self):
        """(msx/sound.asm ps_free) channel 2 is the effects' alone: at an effect's end no voice of a tune is asked to be written again (the tick could be amid that
        as the next effect takes the channel: silence over a shot); no tune has a voice with a sound there"""
        L = self.b.lab
        c = ring.Ear(self.b, [])
        r = c.m.raw
        for i in range(8):
            r[L["mus_v"] + i * L["MV_SIZE"] + L["MV_CH"]] = i
        r[L["pcm_own"]], r[L["pcm_s"]], r[L["pcm_s"] + L["PS_OWN"]], r[L["pcm_s"] + L["PS_CH"]] = 4, 2, 4, 2
        c.sp, c.iff, c.ix = 0xC800, 0, L["pcm_s"]
        was = bytes(r[L["mus_v"]:L["mus_v"] + 8 * L["MV_SIZE"]])
        c.call(L["ps_free"])
        self.assertEqual((r[L["pcm_own"]], r[L["pcm_s"]], r[L["mus_chg"]], bytes(r[L["mus_v"]:L["mus_v"] + 8 * L["MV_SIZE"]])), (0, 0, 0, was))
        tunes = [n for n in ast.walk(ast.parse((ROOT / "tools/msxmusic.py").read_text())) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Tune"]
        self.assertGreater(len(tunes), 8)
        for n in tunes:
            self.assertEqual((len(n.args[1].elts), n.args[1].elts[2].value), (5, None), n.args[0].value)

    def test_no_old_phrase_after_the_registers_anew(self):
        """(msx/opl4/player.asm oi_fm) the watch's repair and the sound keys write the OPL's registers again amid a game: no phrase of the ring plays again"""
        L = self.b.lab
        c = ring.Ear(self.b, [])
        r, seen = c.m.raw, []
        r[L["opl_on"]], r[L["sfx_qh"]], r[L["sfx_qt"]], r[L["ok_qh"]] = 0x0A, 5, 5, 5
        for i in range(8):
            r[L["sfx_qb"] + i] = 0x3E + i
        c.traps[L["op_quiet"]] = lambda c: None
        c.traps[L["okc1"]] = lambda c: seen.append(c.r["E"])
        c.sp, c.iff = 0xC800, 1
        c.call(L["oi_fm"])
        c.call(L["ok_play"])
        self.assertEqual((seen, r[L["ok_qh"]]), ([], 5))

    def test_the_frames_interrupt_waits_for_a_refills_end(self):
        """V9_GATE lets the V9990's line interrupt into a refill, not its frame's (the whole blank's work, 4 ms); the shooting range's own gate alike"""
        far = labels(self.p + ".far30.labels")
        code = Path(self.p + ".far30.bin").read_bytes()
        self.assertEqual(code[far["v9_gate"] - 0xA000:][:7], bytes([0xF5, 0xDB, 0x66, 0xE6, 2, 0xC2, self.b.lab["V9_DISP"] & 255]))
        far = labels(self.p + ".far9.labels")
        code = Path(self.p + ".far9.bin").read_bytes()
        to = far["b9i0"] + far["B9D"]                           # (the range's routine as it runs; its gate's bytes go to V9_GATE too: b9_ion)
        self.assertEqual(code[far["b9_gt"] - 0xA000:far["b9i1"] - 0xA000], bytes([0xF5, 0xDB, 0x66, 0xE6, 2, 0xC2, to & 255, to >> 8, 0xF1, 0xED, 0x4D]))
        copy = bytes([0x21, far["b9_gt"] & 255, far["b9_gt"] >> 8, 0x11, self.b.lab["V9_GATE"] & 255, self.b.lab["V9_GATE"] >> 8, 1, 11, 0, 0xED, 0xB0])
        self.assertIn(copy, code[far["b9_ion"] - 0xA000:][:80])


if __name__ == "__main__":
    unittest.main()
