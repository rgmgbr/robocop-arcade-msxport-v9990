"""Step nf2 (2026-12-19): round 5, the narcotics factory (the code's map 3), goes on from round 4, which stays as it was. Every check here is
also given a wrong input, and must refuse it.

- round 4's guard (tools/v9k/nf2/r4same.py): one line of the play, one picture's part, the run's length and its end each count; the machine's
  times do not;
- with a build tree, map 3's page 0 as FAR41 lays it (msx/v9k/v9r5.asm): its pieces do not meet, and the rooms that msx/v9k/v9ram5.inc gives to the
  next steps meet none of them, nor one another; tools/v9k/nf2/r5rooms.tcl, which proves them free in play, fills those very rooms;
- its own routines in a small Z80 (tools/v9k/nf0/z80mini.py): the camera's scroll and the late flight's switch at every place, the scene by x and
  height, the bit that puts an entry behind layer A;
- FAR41's entries stand in FAR35's order, so that the parts that both rounds share reach the right one;
- layer A's columns in the ROM (tools/v9k/nf2/mkv9p5.py) are nf3's, with and without the late flight;
- tools/v9k/nf2/r5lay.py on a frame made from nf3's data: equal, and one wrong name, a wrong scroll, scene or colour is told."""
import contextlib
import importlib.util
import io
import json
import os
import re
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = Path(os.environ.get("BUILD") or ROOT / "build")
ROM, G3, G5 = BUILD / "rom", BUILD / "v9k" / "game3", BUILD / "v9k" / "game5"
V9 = ROOT / "msx" / "v9k"
sys.path[:0] = [str(ROOT / "tools/v9k/nf0"), str(ROOT / "tools/v9k/nf2"), str(ROOT / "tools/v9k/m2d")]
import r4same  # noqa: E402
import z80mini  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None


def built():
    """the newest V9990 build's prefix that has map 3's bank, or None"""
    f = [p for p in ROM.glob("game_v9k*.far41.labels") if p.with_name(p.name[:-len(".far41.labels")] + ".rom").exists()] if ROM.is_dir() else []
    return ROM / max(f, key=lambda p: p.stat().st_mtime).name[:-len(".far41.labels")] if f else None


def labels(path):
    out = {}
    for m in re.finditer(r"(?m)^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text()):
        out.setdefault(m[1], int(m[2], 16))
    return out


# --- round 4's guard
class Guard(unittest.TestCase):
    PLAY = ["B t 1.0 lives 3"] + [ln for n in range(1, 121) for ln in (f"T {n} {20 + n * 0.033:.3f} {600 + 2 * n} - {600 + n} 712 1", f"O {n} 1 3 0 {900 - n} 712 2")]
    PIC = {"p0050": dict.fromkeys(r4same.PARTS, "00"), "e00.4": dict.fromkeys(r4same.PARTS, "00")}

    def run_of(self, lines, pics=None):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "r4_log.txt").write_text("\n".join(lines) + "\n")
            g = r4same.digest(d)
        g["pictures"] = json.loads(json.dumps(pics or self.PIC))
        return g

    def setUp(self):
        self.want = self.run_of(self.PLAY + ["Q 120 flow 1 t 24.0"])

    def test_the_times_do_not_count(self):
        late = [re.sub(r"^T (\d+) (\S+) (\d+)", lambda m: f"T {m[1]} {float(m[2]) + 0.5:.3f} {int(m[3]) + 7}", ln) for ln in self.PLAY] + ["Q 120 flow 1 t 31.0"]
        self.assertEqual(r4same.judge("x", self.want, self.run_of(late)), [])

    def test_the_play_counts(self):
        for k, new in ((2 * 60 + 2, "O 61 1 3 0 840 712 2"), (2 * 60 + 1, "T 61 22.013 722 R 661 712 1"), (2 * 100, None)):
            p = list(self.PLAY)
            p[k:k + 1] = [new] if new else []
            out = r4same.judge("x", self.want, self.run_of(p + ["Q 120 flow 1 t 24.0"]))
            self.assertEqual([ln[:20] for ln in out], ["x: the play differs,"], (k, new))
            self.assertIn("within ticks 51-100", out[0])

    def test_the_length_and_the_end_count(self):
        out = r4same.judge("x", self.want, self.run_of(self.PLAY[:-40] + ["Q 100 no flow in 900 ticks: ends t 24.0"]))
        self.assertEqual(len(out), 2, out)

    def test_the_pictures_count(self):
        p = json.loads(json.dumps(self.PIC))
        p["p0050"]["cells"] = "01"
        self.assertEqual(r4same.judge("x", self.want, self.run_of(self.PLAY + ["Q 120 flow 1 t 24.0"], p)), ["x: picture p0050 differs in its cells"])
        del p["p0050"]
        self.assertEqual(len(r4same.judge("x", self.want, self.run_of(self.PLAY + ["Q 120 flow 1 t 24.0"], p))), 1)

    def test_a_pictures_neighbour_is_told_not_asked(self):
        """(fx58) two pictures of a run at most, and only where their numbers in the run differ"""
        def run(nums, cells):
            g = self.run_of(self.PLAY + ["Q 120 flow 1 t 24.0"], {k: dict.fromkeys(r4same.PARTS, "00") | {"cells": cells} for k in ("p0050", "p0060", "p0070")})
            g["shown"] = dict(zip(("p0050", "p0060", "p0070"), nums))
            return g
        want = run((40, 50, 60), "00")
        with contextlib.redirect_stdout(io.StringIO()) as told:
            self.assertEqual(len(r4same.judge("x", want, run((41, 50, 60), "01"))), 2)          # p0050 its neighbour; the other two count
        self.assertEqual(told.getvalue().count("its neighbour"), 1)
        self.assertEqual(len(r4same.judge("x", want, run((41, 51, 61), "01"))), 3)              # three: no accident
        self.assertEqual(r4same.judge("x", want, run((41, 51, 61), "00")), [])

    def test_the_record(self):
        d = json.loads(r4same.DATA.read_text())
        self.assertEqual({r: (d[r]["ticks"], len(d[r]["pictures"])) for r in d}, {"clear": (2722, 38), "quiet": (2518, 25)})


# --- FAR41's entries
def entries(text):
    """an engine's jump table: the routines' names in order, from the bank's start to the table's check"""
    t = text[text.index("\n        org FAR_AT"):]
    t = t[:t.index("\n        if ", 10)]
    return [m[1] for m in re.finditer(r"(?m)^(?:\w+:)?\s+jp (\w+)", t)]


class Entries(unittest.TestCase):
    KNOWN = {("r4t_con", "r4_none"), ("r4t_cof", "r4_none"), ("r4t_lcl", "r5t_lcl")}     # the arrest's, round 4's alone; the rules' page out
    #                                                                                      and back, each round's own

    def wrong(self, a, b):
        return [(x, y) for x, y in zip(a, b) if x != y and (x, y) not in self.KNOWN] + ([("length", len(a), len(b))] if len(a) != len(b) else [])

    def test_the_order(self):
        a, b = (entries((V9 / f).read_text()) for f in ("v9map4.asm", "v9map5.asm"))
        self.assertGreater(len(a), 15)
        self.assertEqual(self.wrong(a, b), [])
        self.assertTrue(self.wrong(a, b[:8] + [b[9], b[8]] + b[10:]))
        self.assertTrue(self.wrong(a, b[:-1]))


# --- page 0 as FAR41 lays it
class Mem:
    def __init__(self):
        self.b = bytearray(0x10000)

    def rd(self, a):
        return self.b[a & 0xFFFF]

    def wr(self, a, v):
        self.b[a & 0xFFFF] = v & 255

    def w(self, a, v):
        self.wr(a, v)
        self.wr(a + 1, v >> 8)

    def r(self, a):
        return self.rd(a) | self.rd(a + 1) << 8


class Cpu(z80mini.Z80):
    """the words between the memory and BC, DE, SP too"""

    def ed(self, op):
        if op & 0xC7 == 0x43:
            a, k = self.imm2(), ("BC", "DE", "HL", "SP")[op >> 4 & 3]
            if op & 8:
                self.setp(k, self.m.rd(a) | self.m.rd(a + 1) << 8)
            else:
                self.m.wr(a, self.pair(k) & 255)
                self.m.wr(a + 1, self.pair(k) >> 8)
        else:
            super().ed(op)


def lists(bank, at):
    """a list of pieces (msx/v9k/v9lay4.inc m4_lay): [(place, bytes)]"""
    out, i = [], at - 0xA000
    while True:
        p = struct.unpack_from("<H", bank, i)[0]
        if not p:
            return out
        n = struct.unpack_from("<H", bank, i + 2)[0]
        out.append((p, bank[i + 4:i + 4 + n]))
        i += 4 + n


def meets(a, b):
    """the pairs of [(name, from, past)] that share a byte (a list with itself: no thing with itself)"""
    return [(x[0], y[0]) for i, x in enumerate(a) for j, y in enumerate(b) if x[1] < y[2] and y[1] < x[2] and not (a is b and i >= j)]


@unittest.skipUnless(built(), "no build tree")
class Page0(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pre = built()
        rom = Path(f"{pre}.rom").read_bytes()
        cls.lab = labels(f"{pre}.far41.labels")
        bank = rom[cls.lab["FAR41_BANK"] * 8192:][:8192]
        cls.pieces = lists(bank, cls.lab["r4_ovl"])
        f37 = labels(f"{pre}.far37.labels")                                     # (step nf4's, which m4_endh goes on into)
        cls.floors = lists(rom[cls.lab["FAR37_BANK"] * 8192:][:8192], f37["m5_ovl"])
        cls.v5m = rom[cls.lab["V5M_BANK"] * 8192:][:8192]
        cls.at = [(f"{p:04X}h", p, p + len(d)) for p, d in cls.pieces]
        g = cls.lab
        cls.rooms = [("M5_R4", g["M5_R4"], g["M5_R4E"]), ("M5_R4B", g["M5_R4B"], g["M5_R4BE"]), ("M5_R6", g["M5_R6"], g["M5_R6E"]),
                     ("M5_R6B", g["M5_R6B"], g["M5_R6BE"]), ("M5_T4", g["M5_T4"], g["M5_W4"]), ("M5_W4", g["M5_W4"], g["M5_W6"]),
                     ("M5_W6", g["M5_W6"], 0x3100), ("m5_v4", g["m5_v4"], g["m5_ec"]), ("m5_v6", g["m5_v6"], g["M4_VAR"] + g["M4_VAR_N"])]

    def mem(self):
        m = Mem()
        for p, d in self.pieces + self.floors:
            m.b[p:p + len(d)] = d
        return m

    def test_the_pieces_do_not_meet(self):
        self.assertGreater(len(self.at), 20)
        self.assertEqual(meets(self.at, self.at), [])
        self.assertTrue(meets(self.at + [("x", self.at[0][2] - 1, self.at[0][2] + 1)], self.at[:1]))

    def test_the_rooms_are_free(self):
        self.assertEqual(meets(self.rooms, self.rooms), [])
        self.assertEqual(meets(self.rooms, self.at), [])
        own = [("the keys", self.lab["KEYMAP"], self.lab["KEYMAP"] + self.lab["P4_NKEY"]), ("nf2's", self.lab["M4_VAR"], self.lab["m5_bh"] + 1),
               ("the hooks", self.lab["H4_TAB"], self.lab["H4_TAB"] + 42), ("the lines' counts at a new life", 0x2F80, 0x3080)]
        self.assertEqual(meets([r for r in self.rooms if r[0] != "M5_T4"], own), [])
        moved = [(n, a - 64, b - 64) if n == "M5_W4" else (n, a, b) for n, a, b in self.rooms]          # (where the first form had it)
        self.assertTrue(meets(moved, own) and meets(moved, moved))

    def test_the_runs_fill_these_rooms(self):
        t = (ROOT / "tools/v9k/nf2/r5rooms.tcl").read_text()
        got = {(int(m[1], 16), int(m[2], 16) + 1) for m in re.finditer(r"\{nf[46]_\w+ 9 (0x\w+) (0x\w+)\}", t)}
        self.assertEqual(got, {(a, b) for n, a, b in self.rooms if n != "M5_T4"})

    def test_the_rooms_in_main_ram_keep_off_the_clear(self):
        """the crane's end sets the clear's event and time (msx/crane.asm), which lie between the tile cache's free bytes: the first form gave them away"""
        t = (ROOT / "tools/v9k/nf2/r5rooms.tcl").read_text()
        ram = [(m[1], int(m[2], 16), int(m[3], 16) + 1) for m in re.finditer(r"\{(\w+) - (0x\w+) (0x\w+)\}", t)]
        self.assertEqual(len(ram), 6)
        g = self.lab
        own = [(n, g[n], g[n] + k) for n, k in (("clr_ev", 1), ("clr_vt", 2), ("clr_vl", 1))]
        self.assertEqual(meets(ram, own), [])
        self.assertEqual(meets(ram, ram), [])
        self.assertEqual({n for _, n in meets([("D100h-D13Fh", 0xD100, 0xD140)], own)}, {"clr_ev", "clr_vt", "clr_vl"})

    def test_everybody_after_list_4_stands_behind_the_flights(self):
        g = self.lab
        for roof, first, n in ((0, 30, 90), (0, 0, 125), (0, 41, 41), (0, 50, 49), (1, 30, 90)):
            m = self.mem()
            m.wr(g["M4_AR"], roof)
            m.wr(g["m5_bh"], first)
            m.wr(g["nsat"], n)
            tab = bytes((7 * i) & 0xDF for i in range(500))
            m.b[g["SATBUF"]:g["SATBUF"] + 500] = tab
            c = Cpu(m)
            c.sp = 0xF000
            c.call(g["m4_endh"])
            want = bytearray(tab)
            for k in range(first, n):
                if not roof:
                    want[4 * k + 3] |= 0x20
            self.assertEqual(m.b[g["SATBUF"]:g["SATBUF"] + 500], want, (roof, first, n))
        self.assertNotEqual(want, tab[:120] + bytes([tab[120] | 1]) + tab[121:])

    def test_the_camera_and_the_late_flight(self):
        """both layers' scroll is the camera; the late flight's columns go out again once the window has come to x >= N3_LATE_X with y <= N3_LATE_Y"""
        g = self.lab
        c0, cn = g["N3_LATE_C"], g["N3_LATE_CN"]
        ring = {(32 + 2 * c0 + k) & 63 for k in range(2 * cn)}
        seen = set()
        for x in list(range(256, 1537, 37)) + [383, 384, 385, 1536]:
            for y in list(range(256, 655, 29)) + [511, 512, 513]:
                m = self.mem()
                m.w(g["cam_x"], x - 256)
                m.w(g["cam_y"], y)
                m.wr(g["m5_ec"], g["M5_ECX"])                                   # (flights 3 and 5 are there: tests/test_hw63d.py)
                for k in range(64):
                    m.wr(g["RING_F"] + k, k)
                c = Cpu(m)
                c.sp = 0xF000
                c.call(g["m4_cam"])
                self.assertEqual((m.r(g["camxw"]), m.r(g["camyw"])), (x, y + 36))
                for k in (0, 2):
                    self.assertEqual((m.rd(g["nxreg"] + k) + 8 * m.rd(g["nxreg"] + k + 1), m.r(g["M2_NYREG"] + k)), (x & 511, (y + 36) & 511))
                late = x >= 384 and y <= 512
                seen.add(late)
                self.assertEqual(m.rd(g["m5_late"]), g["V5_FLATE"] - c0 if late else 0, (x, y))
                self.assertEqual({k for k in range(64) if m.rd(g["RING_F"] + k) != k}, ring if late else set(), (x, y))
        self.assertEqual(seen, {False, True})

    def test_the_scene_by_x_and_height(self):
        import v9mt
        g = self.lab
        scn = v9mt.scn_bytes(G5 / "mt" / "v9k_scenes.inc")
        n = g["V5_NSCN"]
        keys = [(scn[80 * k] + 256 * scn[80 * k + 1], scn[80 * k + 2]) for k in range(n)]
        self.assertEqual(len(scn), 80 * n)

        def rule(x, y, keys):
            return [k for k, (kx, ky) in enumerate(keys) if k == 0 or x >= kx and (ky == 255 or (y + 36 - 292) >> 2 < ky)][-1]
        got, want = {}, {}
        for x in sorted({v + d for v, _ in keys for d in (-1, 0, 1) if v + d >= 256} | set(range(256, 1537, 64))):
            for y in sorted({4 * v + 256 + d for _, v in keys if v < 255 for d in (-5, -4, -1, 0, 1)} | set(range(256, 655, 16))):
                if not 256 <= y <= 655:
                    continue
                for roof in (0, 1):
                    m = self.mem()
                    m.b[g["SCNBUF"]:g["SCNBUF"] + len(scn)] = scn
                    m.wr(g["M4_AR"], roof)
                    m.w(g["camxw"], x)
                    m.w(g["camyw"], y + 36)
                    m.wr(g["X31_scn_cur"], 99)
                    m.wr(g["M4_F35"], 0xC9)                                     # (the HUD's stretch, FAR41's: C is its number)
                    c = Cpu(m)
                    c.sp = 0xF000
                    c.call(g["m4_scn"])
                    got[x, y, roof] = m.rd(g["X31_scn_cur"]), m.r(g["X31_scn_ptr"]), c.r["C"]
                    k = n - 1 if roof else rule(x, y, keys)
                    want[x, y, roof] = k, g["SCNBUF"] + 80 * k, int(x >= g["V5_HROOF"])
        self.assertEqual(got, want)
        self.assertEqual({k for k, *_ in got.values()}, set(range(n)))
        bad = {k: (rule(k[0], k[1], keys[:1] + [(keys[1][0] + 64, keys[1][1])] + keys[2:]), *v[1:]) for k, v in want.items() if not k[2]}
        self.assertNotEqual(bad, {k: v for k, v in got.items() if not k[2]})

    def test_layer_as_columns(self):
        """the tile map in the ROM: without the late flight, then its columns whole"""
        if not (G3 / "front3map.bin").exists():
            self.skipTest("no pictures of map 3")
        g = self.lab
        whole = (G3 / "front3map.bin").read_bytes()
        inc = (G3 / "v9k3.inc").read_text()
        r0, rn = (int(re.search(rf"(?m)^N3_LATE_{k}:\s+equ (\d+)", inc)[1]) for k in ("R", "RN"))
        at, c0, cn, fc, fl = g["V5_FMAP_A"] - 0x8000, g["N3_LATE_C"], g["N3_LATE_CN"], g["V5_FCOL"], g["V5_FLATE"]

        def wrong(bank):
            col = [bank[at + 32 * c:at + 32 * c + 32] for c in range(fc + cn)]
            out = []
            for c in range(96):
                w = whole[32 * c:32 * c + 32]
                late = c0 <= c < c0 + cn
                early = w[:r0] + bytes(rn) + w[r0 + rn:] if late else w
                if (col[c] if c < fc else bytes(32)) != early:
                    out.append((c, "early"))
                if late and col[fl + c - c0] != w:
                    out.append((c, "late"))
            return out
        self.assertEqual(wrong(self.v5m), [])
        bad = bytearray(self.v5m)
        bad[at + 32 * c0 + r0] ^= 1
        bad[at + 32 * fl] ^= 1
        self.assertEqual(wrong(bytes(bad)), [(c0, "early"), (c0, "late")])


# --- the layers' check
@unittest.skipUnless(np is not None and (G3 / "v9game3.json").exists() and (BUILD / "v9k/game4/cells4_0.zx0").exists(), "no pictures of map 3, or no numpy")
class Layers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("r5lay", ROOT / "tools/v9k/nf2/r5lay.py")
        cls.r5lay = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.r5lay)
        cls.data = cls.r5lay.P5.Data()
        cls.vram = bytearray(0x80000)
        for half, nm in ((0, "front3"), (0x40000, "back3")):
            p = cls.data.pats[nm].reshape(-1, 8, 8)
            for n in range(len(p)):
                for y in range(8):
                    at = half + (n >> 5) * 1024 + y * 128 + (n & 31) * 4
                    cls.vram[at:at + 4] = bytes(int(p[n, y, 2 * k]) << 4 | int(p[n, y, 2 * k + 1]) for k in range(4))

    def frame(self, cam, late, scn, d, scroll=(0, 0), colour=0):
        """the files of a frame at the arcade's camera CAM, with the late flight in or not"""
        x, y = cam[0] + scroll[0], cam[1] + 36 + scroll[1]
        v = bytearray(self.vram)
        for at, nm in ((0x7C000, "front3" if late else "early"), (0x7E000, "back3")):
            n = np.zeros((64, 64), "<u2")
            c = np.arange(x >> 3, (x >> 3) + 34)
            n[:, c % 64] = self.data.names[nm][:, np.minimum(c - 32, 191)]      # (the map begins at x 256)
            v[at:at + 8192] = n.tobytes()
        regs = [0] * 64
        regs[8] = 0x80
        for k in (17, 21):
            regs[k], regs[k + 1], regs[k + 2], regs[k + 3] = y & 255, y >> 8 & 1, x & 7, x >> 3 & 63
        pal = [0] * 256
        for i in range(1, 14):
            pal[4 * i:4 * i + 3] = [int(q) for q in self.data.scenes[scn][2][i]]
        pal[4 * 5] ^= colour
        p = str(Path(d) / "t00001")
        Path(p + ".v9vram").write_bytes(bytes(v))
        Path(p + ".v9regs").write_text(" ".join(map(str, regs)))
        Path(p + ".v9pal").write_text(" ".join(map(str, pal)))
        Path(p + ".v9state").write_text(f"n 1 cam {cam[0] - 256} {cam[1]} map 3 win 0 late {int(late)} scn {scn} cab - | x")
        return p

    def test_a_right_frame_and_four_wrong_ones(self):
        sc = self.data.scenes
        with tempfile.TemporaryDirectory() as d:
            for cam in ((256, 640), (700, 512), (1100, 384), (1400, 256)):
                late = cam[0] >= 384 and cam[1] <= 512
                k = [i for i, (kx, ky, _) in enumerate(sc) if cam[0] >= kx and (cam[1] + 36 - 292) // 4 < ky][-1]
                look = self.r5lay.look
                self.assertEqual(look(self.data, self.frame(cam, late, k, d)), [], cam)
                self.assertTrue(any("layer B" in ln for ln in look(self.data, self.frame(cam, late, k, d), spoil=True)), cam)
                self.assertTrue(any("scroll" in ln for ln in look(self.data, self.frame(cam, late, k, d, scroll=(16, 0)))), cam)
                self.assertTrue(any("scene" in ln for ln in look(self.data, self.frame(cam, late, (k + 1) % len(sc), d))), cam)
                self.assertTrue(any("colours [5]" in ln for ln in look(self.data, self.frame(cam, late, k, d, colour=1))), cam)
            cam = (700, 512)                                                    # (the late flight in the names, the state says not yet)
            p = self.frame(cam, True, 1, d)
            Path(p + ".v9state").write_text(Path(p + ".v9state").read_text().replace("late 1", "late 0"))
            self.assertTrue(any("layer A" in ln for ln in look(self.data, p)))


if __name__ == "__main__":
    unittest.main()
