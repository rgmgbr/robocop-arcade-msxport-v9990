"""Step jy5 (2026-12-18): round 4's rules (the junk yard). What its code takes for granted in other files is still so there, and
its readers notice a wrong run.

- the sources: the crowd gate's list of who never waits (msx/v9k/v9gate4.asm g4_nv) is the map's own records; each type's room is
  in order and as high as it says; the places msx/v9k/v9gate4.asm r4_on writes to in the RAM copy of page 1 hold the bytes that it
  puts back on every other map (with a build tree: BUILD, else build/);
- rounds 1 and 2 run test ROM 54's bytes at test ROM 54's places, but for map 4's own (tools/v9k/jy5/r12code.py): a few
  instructions more a tick change what map 2's crowd gate decides;
- with a build tree: the types' rooms hold every picture of jy3's records; the two sounds lie in their two banks, whole, with
  quiet ends;
- the readers: tools/v9k/jy5/r12same.py tells two rounds apart by one byte; tools/v9k/jy5/r5pics.py counts a sprite table as the V9990 does, and tells who loses a line; tools/v9k/jy5/r5log.py
  finds a record never made."""
import os
import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM = BUILD / "rom"
sys.path.insert(0, str(ROOT / "tools/v9k/jy5"))
import r12code  # noqa: E402
import r12same  # noqa: E402
import r5log  # noqa: E402
import r5pics  # noqa: E402

GATE = (ROOT / "msx/v9k/v9gate4.asm").read_text()
THREE = {0xC3, 0xCD, 0x01, 0x11, 0x21, 0x31, 0x22, 0x2A, 0x32, 0x3A, 0x3E}        # jp, call, ld rr,nn, ld to or from (nn); ld a,n
NEVER = {(0x1D, 2), (0x12, 1), (0x12, 2), (0x05, 1)}            # who never waits: the ledges' throwers, the slabs, the motorcycle


def number(t):
    t = t.strip()
    return int(t[:-1], 16) if t.endswith("h") else int(t)


def code(text):
    return "\n".join(ln.split(";")[0] for ln in text.split("\n"))


def rooms():
    """{type: (lines from its y: first, how many, (the growth: first, lines, sprites), [(lines, sprites)])} of g4_tab"""
    src = code(GATE)
    out = {}
    for t, lab in re.findall(r"db\s+(0[0-9A-F]+h)\s+dw\s+(g4_\w+)", src[src.index("g4_tab:"):]):
        m = re.search(rf"^{lab}:((?:\s+db\s[^\n]*\n)+)", src, re.M)
        v = [number(x) for x in ",".join(re.findall(r"db\s+([^\n]*)", m[1])).split(",")]
        rows = list(zip(v[6::2], v[7::2]))
        if len(rows) != v[0]:
            raise ValueError(lab)
        out[int(t[:-1], 16)] = (v[1], v[2], tuple(v[3:6]), rows)
    return out


def names(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", path.read_text(), re.M)}


def built(known=False):
    """the newest V9990 build's files, or None; known: the newest that r12code has a record for (a cheat's build after it must not hide it)"""
    f = [p for p in ROM.glob("game_v9k*.far36.labels") if not known or r12code.kind(p.name[:-len(".far36.labels")])] if ROM.is_dir() else []
    return max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far36.labels")] if f else None


class Gate(unittest.TestCase):
    def test_the_rooms_rows_fill_their_lines(self):
        r = rooms()
        self.assertEqual(sorted(r), [0x01, 0x02, 0x08, 0x09, 0x0F, 0x1D, 0x2B])
        for t, (first, lines, grow, rows) in r.items():
            self.assertEqual(sum(a for a, b in rows), lines, hex(t))
            self.assertTrue(-128 <= first < 0 < first + lines <= 14 or t == 0x02, hex(t))
            self.assertLessEqual(max(b for a, b in rows) + grow[2], 6, hex(t))

    @unittest.skipUnless((ROM / "spawn4.bin").exists(), "no build tree")
    def test_who_never_waits(self):
        src = code(GATE)
        nv = [number(x) for x in ",".join(re.findall(r"db\s+([^\n]*)", src[src.index("g4_nv:"):src.index("g4_nve:", src.index("g4_nv:"))])).split(",")]
        d = (ROM / "spawn4.bin").read_bytes()
        recs = [(d[i], d[i + 1]) for i in range(0, len(d) - 16, 17)]
        self.assertEqual(sorted(nv), [i for i, r in enumerate(recs[:62]) if r in NEVER])
        gated = {t for t, v in recs[:62]} - {t for t, v in NEVER if t != 0x1D}
        self.assertEqual(gated & set(range(0x40)) - set(rooms()), {0x03, 0x04, 0x19, 0x1A, 0x1B, 0x21})     # (the pair; the port's machines)

    @unittest.skipUnless(built(), "no build tree")
    def test_the_places_changed_in_page_1_go_back(self):
        n = built()
        lab, l36 = names(ROM / f"{n}.labels"), names(ROM / f"{n}.far36.labels")
        one, far = (ROM / f"{n}.code.bin").read_bytes(), (ROM / f"{n}.far36.bin").read_bytes()
        at = l36["j4_hook"] - 0xA000 - 2
        seen = []
        for k in range(l36["J4_HOOKS"]):
            place, own, new = struct.unpack_from("<H3s3s", far, at + 8 * k)
            self.assertEqual(one[place - 0x4000:place - 0x4000 + 3], own, hex(place))
            seen.append(place)
        self.assertIn(lab["spt_n"], seen)
        self.assertEqual(one[lab["spt_q"] + 6 - 0x4000:][:3], b"\xcd" + struct.pack("<H", lab["g_hook"]))
        size = l36["j4_end"] - l36["j4_img"]
        self.assertLessEqual(l36["J4_AT"] + size, lab["en_emit"])
        self.assertGreaterEqual(l36["J4_AT"], lab["rs_s8"])

    @unittest.skipUnless(built(), "no build tree")
    def test_map_4s_places_in_the_ram_copies(self):
        """r4_ram's places in RAM2, RAM3 and the overlay: an instruction of three bytes in the ROM, and another that map 4 puts
        (or a ld (nn),rr of four, where map 4 puts a jp: nothing comes back to the byte behind it; jy10's T4_SD)"""
        n = built()
        lab, l36 = names(ROM / f"{n}.labels"), names(ROM / f"{n}.far36.labels")
        far, two, ov = ((ROM / f"{n}.{x}.bin").read_bytes() for x in ("far36", "ram2", "ramx"))
        at, end = l36["r4_tab"] - 0xA000, l36["r4_tabe"] - 0xA000
        self.assertEqual((end - at) % 5, 0)
        for i in range(at, end, 5):
            place, new = struct.unpack_from("<H3s", far, i)
            own = two[place - 0xD680:][:3] if 0xD680 <= place < 0xE000 else two[0x980 + place - 0xEA00:][:3] if 0xEA00 <= place < 0xF200 \
                else ov[place - 0xC300:][:3]
            if own[0] == 0xED and own[1] in (0x43, 0x53, 0x63, 0x73):
                self.assertEqual((new[0], place), (0xC3, lab["X4_SDI"]), hex(place))
            else:
                self.assertIn(own[0], THREE, hex(place))
            self.assertIn(new[0], THREE, hex(place))
            if own[0] == 0x3E:                                  # (ld a,n: the third byte is the next instruction's)
                self.assertEqual((own[0], own[2]), (new[0], new[2]), hex(place))
            self.assertNotEqual(own, new, hex(place))

    @unittest.skipUnless(built(True), "no build tree, or cheats' builds alone")
    def test_rounds_1_and_2_run_test_rom_54s_bytes(self):
        self.assertEqual(r12code.check(ROM / built(True)), [], "a byte that rounds 1 and 2 run has changed: if it was meant, tools/v9k/jy5/r12same.tcl "
                         "(both rounds whole against test ROM 54) and then tools/v9k/jy5/r12code.py --put")

    @unittest.skipUnless((BUILD / "v9k/game4").is_dir() and (ROM / "spawn4.bin").exists(), "no build tree")
    def test_the_rooms_hold_every_picture(self):
        sys.path.insert(0, str(ROOT / "tools/v9k/jy3"))
        try:
            import g4_replay
            most = g4_replay.type_rooms()
        except (ImportError, FileNotFoundError, OSError) as e:
            self.skipTest(f"jy3's records: {e}")
        for t, (first, lines, grow, rows) in rooms().items():
            have = {}
            y = first
            for a, b in rows:
                for _ in range(a):
                    have[y] = b
                    y += 1
            for dy, c in most[t].items():
                self.assertEqual(have.get(dy, 0), c, f"type {t:02X}, line {dy}")


class Sounds(unittest.TestCase):
    @unittest.skipUnless((BUILD / "v9k/r4sfx/r4s.bin").exists() and (ROM / "sfx_tabv.inc").exists(), "no build tree")
    def test_the_two_sounds(self):
        d = (BUILD / "v9k/r4sfx/r4s.bin").read_bytes()
        self.assertEqual(len(d), 2 * 8192)
        rows = {}
        for ln in (ROM / "sfx_tabv.inc").read_text().splitlines():
            m = re.match(r"\s+db (\d)\+\(R4S_BANK-SFX_BANK\)&255,(\d+),(\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\s+; \$(\w\w)", ln)
            if m:
                rows[int(m[9], 16)] = [int(v) for v in m.groups()[:8]]
        self.assertEqual(sorted(rows), [0x0E, 0x26])
        spans = []
        for c, (bank, lo, hi, nl, nh, used, pri, vol) in rows.items():
            at, n = bank * 8192 + (hi - 0xA0) * 256 + lo, nl + 256 * nh
            play = []                                           # (a bank plays A000h-B7FFh, then the next one's start)
            while len(play) < n:
                self.assertLess(at, len(d))
                play.append(at)
                at += 1 if at % 8192 < 0x17FF else 8192 - 0x17FF
            s = [d[a] - 256 if d[a] > 127 else d[a] for a in play]
            spans += play
            self.assertGreater(max(map(abs, s)), 40, hex(c))
            self.assertLess(max(map(abs, s[-16:])), 4, hex(c))
            self.assertTrue(1 <= vol <= 15 and pri >= 1, hex(c))
        self.assertEqual(len(spans), len(set(spans)))           # (neither plays the other's bytes)


class Readers(unittest.TestCase):
    def test_two_rounds_are_told_apart_by_one_byte(self):
        row = "{0} 46.{0:07d} R 384 480 0 2 40 3 0 256 0000{0:04x} 260b429d 81367040 c38c494d 5c221372 ce465ba4 489ec287 52d77444"
        with tempfile.TemporaryDirectory() as t:
            a, b = Path(t) / "a", Path(t) / "b"
            for d, n in ((a, 0), (b, 0)):
                d.mkdir()
                rows = [row.format(i) for i in range(1, 121)]
                if d is b:
                    rows[99] = rows[99].replace("260b429d", "260b429e")
                (d / "rs_log.txt").write_text("\n".join(rows) + "\nEND fl_go, flow 1\n")
            import contextlib
            import io
            o = io.StringIO()
            with contextlib.redirect_stdout(o):
                same, other = r12same.compare(a, a), r12same.compare(a, b)
            self.assertEqual((same, other), (0, 1))
            self.assertIn("the first, tick 100: slots 260b429d / 260b429e", o.getvalue())
            x, y = (r12same.digest(*r12same.load(d)) for d in (a, b))
            self.assertEqual([i for i, (p, q) in enumerate(zip(x["blocks"], y["blocks"])) if p != q], [1, 2])

    @staticmethod
    def table(sprites):
        return "".join(f"{(y - 1) & 255:02x}{0:02x}{x & 255:02x}{(x >> 8) & 3:02x}" for x, y in sprites)

    def test_the_table_is_read_as_the_v9990_reads_it(self):
        e = r5pics.entries(self.table([(0, 0), (300, 20), (-8, 100)]))
        self.assertEqual([(y, x) for y, x, p, f in e], [(0, 0), (20, 300), (100, -8)])

    def run_log(self, sprites, extra=""):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "r4_log.txt"
            h = self.table(sprites)
            p.write_text("B 0\nT 5 50.0 10 - 400 735 0 0 0 0 512 0 0 0 0 40 3 1 30 80 5 0 0\n"
                         f"O 5 C8 43 1 456 735 1 0 0 3 0\nJ 5 17 185 16 {len(sprites)}\nJW 5 {h}\n" + extra)
            out = []
            argv, sys.argv = sys.argv, ["r5pics.py", "--rows", "9", "--holds", "9", str(t)]
            try:
                import contextlib
                import io
                b = io.StringIO()
                with contextlib.redirect_stdout(b):
                    r5pics.main()
                out = b.getvalue()
            finally:
                sys.argv = argv
        return out

    def test_the_seventeenth_loses(self):
        out = self.run_log([(8 * i, 180) for i in range(16)] + [(192, 180)])            # (the thug at x 456: 200 on the window)
        self.assertIn("crowd A 1", out)
        self.assertNotIn("other A", out.split("who loses lines")[1].split("\n")[0])

    def test_a_hold_is_listed(self):
        out = self.run_log([(0, 0)] * 17, "W 5 0 24 18 720 0\nw 9 0 24 33 700\n")
        self.assertIn("1 held, 33 refusals", out)
        self.assertIn("record 24", out)

    def test_a_record_never_made(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "r4_log.txt").write_text("".join(f"N 1 {r} 8 0\n" for r in range(62) if r != 31))
            lg = r5log.Log(t)
            self.assertIn("never [31]", r5log.line(lg))


if __name__ == "__main__":
    unittest.main()
