"""Step jy2 (2026-12-18): the room made in the ROM of the V9990 edition, and round 4 reached. RoboCop's V9958 blob cut to
its head (tools/v9k/jy2/sprhead.py) on blobs made here; tools/stublint.py's rule for the cut banks and the later maps'
pictures; the readers of round 4's runs (ramown.py, r4new.py); the builder's far bank among the blobs: each made to fail
once on purpose."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/v9k/jy2"))
import sprhead  # noqa: E402
import stublint  # noqa: E402

EQ = {"SPR_COMPS": 4, "SPR_LOOK": 12, "SPR_BODY": 76, "SPR_SHOTS": 92}
END = EQ["SPR_SHOTS"] + 18 * 48
INC = "".join(f"{k}:  equ {v}\n" for k, v in EQ.items())


def blob(banks: int = 3) -> bytearray:
    """a small blob of the same format: 4 compositions, the lookups, the shots, the records from END on"""
    b = bytearray(banks * 8192)
    for k in range(4):
        off = END + 40 * k
        b[3 * k:3 * k + 3] = bytes((0, off & 255, off >> 8))
    for i in range(EQ["SPR_LOOK"], EQ["SPR_SHOTS"]):
        b[i] = 0xFF if i % 7 == 0 else i % 4
    b[END:] = bytes((i * 7 + 1) & 255 for i in range(len(b) - END))
    return b


class SprHead(unittest.TestCase):
    def test_the_head_ends_after_the_shots(self):
        self.assertEqual(sprhead.head_len(bytes(blob()), EQ), END)

    def test_a_record_in_the_head_is_refused(self):
        b = blob()
        b[1:3] = (END - 1).to_bytes(2, "little")
        self.assertRaises(ValueError, sprhead.head_len, bytes(b), EQ)

    def test_a_lookup_past_the_compositions_is_refused(self):
        b = blob()
        b[EQ["SPR_LOOK"] + 1] = 4
        self.assertRaises(ValueError, sprhead.head_len, bytes(b), EQ)

    def test_parts_out_of_order_are_refused(self):
        self.assertRaises(ValueError, sprhead.head_len, bytes(blob()), dict(EQ, SPR_BODY=8))

    def test_the_tool_cuts_and_counts_the_banks(self):
        with tempfile.TemporaryDirectory() as t:
            src, out = Path(t) / "spr.bin", Path(t) / "o" / "head.bin"
            src.write_bytes(bytes(blob()))
            src.with_suffix(".inc").write_text(INC)
            cmd = [sys.executable, "-I", str(ROOT / "tools/v9k/jy2/sprhead.py"), str(src), str(out), "--banks"]
            self.assertEqual(subprocess.run(cmd + ["2"], capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), bytes(blob())[:END])
            self.assertEqual(out.with_suffix(".inc").read_text(), INC)
            self.assertEqual(subprocess.run(cmd + ["3"], capture_output=True).returncode, 1)    # (the Makefile's room)


class RoomLint(unittest.TestCase):
    """stublint's part of the room: each fails once on purpose"""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="jy2_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        shutil.copytree(ROOT / "msx", self.tmp / "msx")
        self.mk = self.tmp / "Makefile"
        self.mk.write_text((ROOT / "Makefile").read_text())

    def verdict(self):
        lt = stublint.Lint(self.tmp / "msx", self.mk, self.tmp / "nobuild")
        lt.run()
        return lt.verdict()

    def test_the_copy_is_clean(self):
        self.assertEqual(self.verdict(), ([], [], []))

    def test_each_of_the_pictures_must_be_a_stub(self):
        for name in stublint.JY2_STUBS:
            text = (ROOT / "Makefile").read_text()
            here = f"--blobhi {name}=$(if $(filter 1,$(V9K_ROM)),@)"
            self.assertEqual(text.count(here), 1, name)
            self.mk.write_text(text.replace(here, f"--blobhi {name}="))
            self.assertIn(name, self.verdict()[2])

    def test_the_sprite_blob_must_be_cut(self):
        text = self.mk.read_text()
        here = "spr_head.bin --blob $(if $(filter 55,$(LAB)),ROOMA="       # (jy4: map 4's data in ROOMA's banks)
        self.assertEqual(text.count(here), 1)
        self.mk.write_text(text.replace(here, here.replace("spr_head", "robocop_spr")))
        self.assertIn("SPR's cut", self.verdict()[2])

    def test_a_live_read_past_the_head_fails(self):
        p = self.tmp / "msx" / "boom.asm"
        p.write_text(p.read_text() + "\njy2_neg:\n        ld a,(hl)\n        add a,SPR_BANK\n        jp map8\n")
        self.assertEqual([(f, r, t) for f, _, r, t in self.verdict()[0]], [("boom.asm", "jy2_neg", "SPR_BANK+")])

    def test_a_loader_without_its_gate_fails(self):
        p = self.tmp / "msx" / "crane.asm"
        s = p.read_text()
        self.assertEqual(s.count("        if V9K                  ; (jy2)"), 1)
        p.write_text(s.replace("        if V9K                  ; (jy2)", "        if 0                    ; (jy2)"))
        self.assertIn("CRN3_BANK", [t for *_, t in self.verdict()[0]])


class RamOwn(unittest.TestCase):
    """ramown.py: a byte that the renderer's side and the rules both write is an error unless SHARED names it"""

    def run_on(self, log):
        with tempfile.TemporaryDirectory(prefix="jy2_") as tmp:
            pre = Path(tmp) / "rom"
            names = {"V9_HOLD": 0xC700, "b4_x": 0xC701, "FAR30_BANK": 56, "FAR31_BANK": 57, "FAR33_BANK": 59, "FAR34_BANK": 60,
                     "FAR35_BANK": 14, "sl_blk": 0xC710, "SL_LEN": 41, "en_on": 0xC800, "en_hid": 0xC817, "en_flash": 0xC81E,
                     "tc_tile": 0xC900, "TC_SLOTS": 4}
            Path(f"{pre}.labels").write_text("".join(f"{k}:\tequ ${v:04x}\n" for k, v in names.items()))
            (Path(tmp) / "log.txt").write_text(log)
            r = subprocess.run([sys.executable, str(ROOT / "tools/v9k/jy2/ramown.py"), str(pre), str(Path(tmp) / "log.txt")],
                               capture_output=True, text=True)
            return r.returncode, r.stdout

    def test_what_both_write_by_design_passes(self):
        rc, out = self.run_on("C700 56 3 A100\nC700 fix 2 4100\nC701 46 9 A200\nR C701 fix 1 4200\n")
        self.assertEqual(rc, 0, out)
        self.assertIn("R C701", out)

    def test_anything_else_fails(self):
        for c in ("14", "p0", "60"):            # FAR35, page 0's renderer, FAR34
            rc, out = self.run_on(f"C701 {c} 1 A100\nC701 46 9 A200\n")
            self.assertEqual(rc, 1, out)
            self.assertIn("b4_x", out)

    def test_the_wider_runs_by_design_end_where_they_end(self):
        both = "".join(f"%04X 59 1 B500\n%04X 32 1 A500\n" % (a, a) for a in (0xC727, 0xC72E, 0xC750, 0xC900, 0xC901, 0xC907))
        self.assertEqual(self.run_on(both)[0], 0)
        for a in (0xC728, 0xC908):              # (the field after en_hid; the byte past both tables)
            rc, out = self.run_on(both + f"{a:04X} 59 1 B500\n{a:04X} 32 1 A500\n")
            self.assertEqual(rc, 1, out)

    def test_one_side_alone_passes(self):
        self.assertEqual(self.run_on("C701 46 9 A200\nC701 fix 1 4100\n")[0], 0)


class NewGame(unittest.TestCase):
    """r4new.py: a new game after round 4's end against a first one"""

    def run_on(self, a, b):
        with tempfile.TemporaryDirectory(prefix="jy2_") as tmp:
            for d, t in (("a", a), ("b", b)):
                (Path(tmp) / d).mkdir()
                (Path(tmp) / d / "rn_log.txt").write_text(t)
            return subprocess.run([sys.executable, str(ROOT / "tools/v9k/jy2/r4new.py"), f"{tmp}/a", f"{tmp}/b"],
                                  capture_output=True).returncode

    def test_the_same_game_passes_and_a_tick_that_differs_fails(self):
        log = "".join(f"{i} {i * 2} 688 0\n" for i in range(1, 9))
        self.assertEqual(self.run_on(log, log), 0)
        self.assertEqual(self.run_on(log, log.replace("5 10 688", "5 11 688")), 1)
        self.assertEqual(self.run_on(log, log.rsplit("8 16", 1)[0]), 1)       # a shorter game
        self.assertEqual(self.run_on("", ""), 1)                               # nothing compared is no proof


class TileCacheOff(unittest.TestCase):
    """map 4's copy of the tile cache's hook (msx/v9k/v9map4.asm r4_tgi) is map 2's (msx/far6.asm tgi_img) but for the map"""

    @staticmethod
    def block(path, first, last, text=None):
        out, on = [], False
        for ln in (text or (ROOT / path).read_text()).splitlines():
            if ln.startswith(last + ":"):
                break
            on = on or ln.startswith(first + ":")
            if on:
                c = " ".join(ln.split(";")[0].replace(first + ":", "").split())
                if c:
                    out.append(c)
        return out

    def test_the_same_code(self):
        a = self.block("msx/far6.asm", "tgi_img", "tgi_end")
        b = self.block("msx/v9k/v9map4.asm", "r4_tgi", "r4_tge")
        self.assertGreater(len(a), 8)
        self.assertEqual([x for x in a if x != "cp 2"], [x for x in b if x != "cp 4"])
        self.assertEqual((a.count("cp 2"), b.count("cp 4")), (1, 1))
        worse = (ROOT / "msx/v9k/v9map4.asm").read_text().replace("jp po,tc_get", "jp pe,tc_get")
        self.assertNotEqual([x for x in a if x != "cp 2"], [x for x in self.block("", "r4_tgi", "r4_tge", worse) if x != "cp 4"])


class TakersRecord(unittest.TestCase):
    """msx/far6.asm tyq_m2 (the V9990 edition's way of a hostage's taker into the street slot): tr_of looks a type's record
    up, so A must be the type wherever it is entered (with the map's number there map 4's pair never came); and the bytes
    that the pairs' step reads are zeroed on every map (msx/sprinit_far.asm, msx/far7.asm x_si_h2)"""

    TYPE = ("ld a,(ix+0)", "ld a,(sl_blk+en_type-en_on)")

    @classmethod
    def wrong(cls, text):
        """the lines of tyq_m2 that enter tr_of with something else than a type in A"""
        out, a, on = [], False, False
        for ln in text.splitlines():
            c = " ".join(ln.split(";")[0].split())
            if c.startswith("tqm_f:"):
                break
            on = on or c.startswith("tyq_m2:")
            c = c.split(": ", 1)[-1] if ": " in c else c
            if not on or not c or c.endswith(":"):
                continue
            if c.startswith(("jp", "jr", "call")) and c.endswith("tr_of") and not a:
                out.append(c)
            if c.startswith(("ld a,", "xor a", "call ", "inc a", "dec a", "pop af")):
                a = c in cls.TYPE
        return out

    def test_a_is_the_type(self):
        src = (ROOT / "msx/far6.asm").read_text()
        self.assertEqual(self.wrong(src), [])
        self.assertIn("tyq_tk:", src)
        body = src[src.index("tyq_tk:"):].split("endif")[0]
        self.assertEqual([" ".join(x.split(";")[0].split()) for x in body.splitlines()[1:3]], ["ld a,(ix+0)", "jp tr_of"])
        self.assertEqual(len(self.wrong(src.replace("jp nz,tyq_tk", "jp nz,tr_of"))), 2)     # (as it was: both named)

    def test_the_pairs_bytes_are_zeroed_on_every_map(self):
        def code(path, first, n):
            src = (ROOT / path).read_text()
            lines = (" ".join(x.split(";")[0].split()) for x in src[src.index(first):].splitlines())
            return [x for x in lines if x][:n]
        self.assertEqual(code("msx/sprinit_far.asm", "ld bc,XS_Z2", 4), ["ld bc,XS_Z2", "dec a", "jr z,si_xs", "jp x_si_h2"])
        self.assertEqual(code("msx/far7.asm", "x_si_h2:", 8), ["x_si_h2:", "ld hl,h_rec2", "ld b,m3_pp+1-h_rec2", "xor a",
                                                             "sih1: ld (hl),a", "inc hl", "djnz sih1", "ld a,(st_map)"])


class FarAmongBlobs(unittest.TestCase):
    """tools/mkrom.py --blob FARn=!file.asm: only the next far bank's name is taken"""

    def run_on(self, name):
        cmd = [sys.executable, str(ROOT / "tools/mkrom.py"), "nothing", "1", "nothing.asm", "nothing.rom", "--far",
               "msx/far_a.asm", "--blob", f"{name}=!msx/v9k/b.asm"]
        return subprocess.run(cmd, capture_output=True, text=True, cwd=tempfile.gettempdir())

    def test_another_name_is_refused(self):
        r = self.run_on("FAR9")
        self.assertEqual((r.returncode, "the next far bank is" in r.stderr), (2, True), r.stderr[-300:])


if __name__ == "__main__":
    unittest.main()
