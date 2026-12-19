"""Step nf3: round 5's data for the V9990 (build/v9k/game3, `make -f Makefile -f tools/v9k/map3pic.mk v9game3`) keeps the form the drawing
steps read: build/archive/nf3/format.md. With a build tree (BUILD, else build/) that has rounds 4's and 5's data; skipped without it.

- the head: five banks and room behind it for the scenes' table, 1F80h-1FFFh free for the MT, no record across a bank or a hole, every record's
  keys in the store, every ENTAB number a record's but in the holes, where records stand;
- what rounds 4 and 5 share has one number (N3_x = M4_x, the types' bases) and the same palette banks 1 to 3, but for RoboCop's navy in
  bank 1 (NAVY), which nobody wears there but he, on the top HUD group's lines, and the car, whose run gives the entry its own colour;
- the store: the places of B's rows 18-25 (the windows') are empty and nobody asks for them;
- every ZX0 stream unpacks to its part of the raw file and fits the ROM's window; round 4's streams hold the cells that are asked of them;
- the layers: no name past the patterns, the patterns within the rows of the plan; the broken flight's list is the map's part; the cab's green
  picture has the silhouette of the coloured one and the three greens alone;
- the scenes: 80 bytes each, the key with its height, the top HUD group's two entries the same in all and each one's own two under them; a scene
  for every camera;
- the bands: what MID, LOW and the car's run write, the blank puts back; TIME's one pen stands in the blank's runs where the code turns it red; RoboCop's map for the top one leads to a bank that no band writes there;
  nobody's records wear on the floors' last lines the entries that POWER's bar takes there; nobody who can stand on the roof wears the greens of
  the hit flash, which STAGE CLEAR's letters borrow.
The last test gives the checks a file with one byte changed, and they must notice."""
import json
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import zx0  # noqa: E402
from test_jy3 import BANK, Head, asm, equates, swaps, words  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G3, G4 = BUILD / "game3", BUILD / "game4"
SHARED = ("ROBO3", "BLAST", "SPARK", "SOL", "HELP", "MARK", "HELD", "SLAB", "W3", "FB", "FBF")
BAR = (6, 10, 13, 14, 15)                       # POWER's bar's entries of bank 2 (n3low.inc's F), in force from the window's line 192
GREENS = (7, 8, 12)                             # bank 2's: the hit flash's
NAVY, NAVY_OF = 8, 5                            # bank 1's entry that is bank 2's navy here
ROOF = (0xB, 0xC, 0xE, 0xF)                     # the crane's screen's solids: crates, drums, the two of a punched one that flies
WINDOW = 16384                                  # a stream's most: the ROM's window


def keys_of(h, ent, a, n):
    """The (place, bank, ox, oy) of the pieces that n numbers from a on show."""
    for v in ent[a:a + n]:
        if v != 0xFFFF:
            for w, ox, oy in h.recs[v]:
                yield w & 0xFFF, {0: 2, 0x1000: 3, 0x4000: 1, 0x5000: 0}[w & 0x5000], ox, oy


@unittest.skipUnless((G3 / "v9game3.json").exists() and (G4 / "v9game4.json").exists(), "no build/v9k/game3 (make -f Makefile -f tools/v9k/map3pic.mk v9game3)")
class Game3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = json.loads((G3 / "v9game3.json").read_text())
        cls.e, cls.o = equates(G3 / "v9k.inc"), equates(G3 / "v9k3.inc")
        cls.raw = (G3 / "v9h.bin").read_bytes()
        cls.h = Head(cls.raw, cls.e)
        cls.inc = (G3 / "v9k3.inc").read_text()
        cls.holes = [tuple(q) for q in cls.js["holes"]]
        cls.ent = [0xFFFF if any(a <= i < b for a, b in cls.holes) else v for i, v in enumerate(cls.h.ent)]
        # the cells' pixels by id: rounds 1's and 2's, round 4's streams 0 to 4, round 5's own (two pens a byte, 8 bytes a line)
        cls.cells = {}
        for d, first, files in (("game", 0, range(1, 5)), ("game2", 2048, range(5, 8))):
            raw = b"".join((BUILD / d / f"v9c{i}.bin").read_bytes() for i in files if (BUILD / d / f"v9c{i}.bin").exists())
            cls.cells.update({first + k: raw[128 * k:128 * k + 128] for k in range(len(raw) // 128)})
        for p in range(5):
            raw = zx0.unpack((G4 / f"cells4_{p}.zx0").read_bytes())
            cls.cells.update({4096 + 127 * p + k: raw[128 * k:128 * k + 128] for k in range(len(raw) // 128)})
        for p in cls.js["cells"]["pages"]:
            raw = zx0.unpack((G3 / p["file"]).read_bytes())
            cls.cells.update({p["first"] + k: raw[128 * k:128 * k + 128] for k in range(p["cells"])})

    def faults(self, h, ent):
        """A record whose piece has no key, a number without its record."""
        bad = [(n, p) for n, r in enumerate(h.recs) for p in r if (p[0] & 0xFFF) >= len(h.stk) or h.stk[p[0] & 0xFFF] == 0xFFFF]
        return bad + [v for v in ent[:self.js["entab"]] if v != 0xFFFF and v >= len(h.recs)]

    def test_head(self):
        e = self.e
        self.assertIn(self.raw[0x1F80:0x1F82], (bytes(2), b"MT"))                  # (tools/v9k/m2d/v9mt.py writes its MT there)
        self.assertLessEqual(len(self.raw), 5 * BANK)
        self.assertLessEqual(self.js["head"] + 80 * self.js["scenes_n"], 5 * BANK)  # (the scenes' table behind it, v9mt.py's)
        self.assertEqual(self.h.cross, 0)
        self.assertLessEqual(e["V9_NREC"], 2730)
        self.assertEqual(self.faults(self.h, self.ent), [])
        for at, n in ((e["V9_ROBO"], 396), (e["V9_BODY"], 84)):
            self.assertLess(min(words(self.raw[at:at + 2 * n])), len(self.h.recs))
        # the records in ENTAB's bank: in one of its holes or behind it, none over another, none over a number that is asked for
        spans = []
        for n in range(e["V9_NREC"]):
            b, a = struct.unpack_from("<BH", self.raw, BANK * e["V9_INDEX_B"] + 3 * n)
            if b == e["V9_ENTAB_B"]:
                at = a - 0x8000
                spans.append((at, at + 1 + 4 * self.raw[BANK * b + at]))
        spans.sort()
        self.assertTrue(all(x >= 2 * self.js["entab"] or any(2 * a <= x and y <= 2 * b for a, b in self.holes) for x, y in spans))
        self.assertTrue(all(q[1] <= r[0] for q, r in zip(spans, spans[1:])))
        for a, n in self.sets().values():
            self.assertFalse(any(a < y and x < a + n for x, y in self.holes), (a, n))

    def test_shared_with_round_4(self):
        e4, o4 = equates(G4 / "v9k.inc"), equates(G4 / "v9k4.inc")
        h4 = (G4 / "v9h.bin").read_bytes()
        for k in SHARED:
            self.assertEqual(self.o["N3_" + k], o4["M4_" + k], k)
        for k in ("EB", "SH", "GR", "EBD", "EBF", "W1", "CAR"):
            self.assertEqual(self.e[f"V9_{k}_BASE"], e4[f"V9_{k}_BASE"], k)
            self.assertNotEqual(self.ent[self.e[f"V9_{k}_BASE"]], 0xFFFF, k)
        for k in ("V9_ROBOG", "V9_BODYG", "V9_PAL", "V9_SW_BLANK", "V9_SW_MID", "V9_SW_LOW", "V9_SW_CAR", "V9_ROBO", "V9_BODY", "V9_ETYPE", "V9_KA1", "V9_KB1"):
            self.assertEqual(self.e[k], e4[k], k)
        at = self.e["V9_PAL"]
        pal, pal4 = ([tuple(r[at + 3 * i:at + 3 * i + 3]) for i in range(16, 64)] for r in (self.raw, h4))                 # the banks 1 to 3
        self.assertEqual([i + 16 for i in range(48) if pal[i] != pal4[i]], [16 + NAVY])
        self.assertEqual(pal[NAVY], pal4[16 + NAVY_OF])
        ety, ety4 = (r[self.e["V9_ETYPE"]:self.e["V9_ETYPE"] + 256] for r in (self.raw, h4))
        on = [t for t in range(64) if ety[4 * t + 3] & 0x80]
        self.assertEqual(on, [1, 2, 3, 4, 9, 14, 15, 0x1D, 0x2B])
        for t in on:
            self.assertEqual(ety[4 * t:4 * t + 4], ety4[4 * t:4 * t + 4], t)

    def sets(self):
        """{name: (first number, how many)} of v9k3.inc's objects and of the enemies' types."""
        out = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^N3_(\w+):\s+equ (\d+)\s+; (\d+): ", self.inc, re.M)}
        out.update({t: (v["entab"], v["frames"] * 6 * v["sets"]) for t, v in self.js["types"].items()})
        return out

    def test_objects(self):
        sets = self.sets()
        self.assertEqual(len(sets), 17 + 9)
        spans = sorted(sets.values())
        self.assertTrue(all(a + n <= b for (a, n), (b, _) in zip(spans, spans[1:])))
        self.assertLessEqual(spans[-1][0] + spans[-1][1], self.js["entab"])
        for k in ("SOL", "HELP", "MARK", "HELD", "SLAB", "CLAMP", "BAR", "BALL", "LINK", "W2", "FBF2", "BLAST", "SPARK", "FBF", "0E"):
            a, n = sets[k]
            self.assertNotIn(0xFFFF, self.ent[a:a + n:6 if k == "0E" else 1], k)
        self.assertEqual([len(self.h.recs[self.ent[sets["BAR"][0] + f]]) for f in range(5)], [1, 2, 3, 4, 5])          # the bar's length is its frame

    def test_store(self):
        e = self.e
        ids = [v for v in self.h.stk if v != 0xFFFF]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual({i for i, v in enumerate(self.h.stk) if v != 0xFFFF and 1328 <= i < 1456}, set())
        self.assertEqual((e["V9_KA1"], e["V9_KB2"], e["V9_KB1"]), (0, 1328, 1456))
        self.assertTrue(all(v >> 2 < 3584 or v >> 2 in self.cells for v in ids))
        self.assertEqual(self.js["cells"]["first_id"], 4096 + 5 * 127)

    def test_streams(self):
        js = self.js
        cells = (G3 / "cells3.bin").read_bytes()
        self.assertEqual(len(cells), 128 * js["cells"]["own"])
        for p in js["cells"]["pages"]:
            z = (G3 / p["file"]).read_bytes()
            self.assertLessEqual((p["cells"], len(z)), (127, WINDOW))
            at = 128 * (p["first"] - js["cells"]["first_id"])
            self.assertEqual(zx0.unpack(z), cells[at:at + p["raw"]])
        for name, d in js["patterns"].items():
            raw = (G3 / f"{name}.bin").read_bytes()
            self.assertEqual(len(raw), d["raw"])
            self.assertEqual(b"".join(zx0.unpack((G3 / s["file"]).read_bytes()) for s in d["streams"]), raw)
            self.assertTrue(all((G3 / s["file"]).stat().st_size <= WINDOW for s in d["streams"]))
        for k, v in js["zx0"].items():
            z = (G3 / f"{k}.zx0").read_bytes()
            self.assertEqual((len(z), zx0.unpack(z)), (v["packed"], (G3 / f"{k}.bin").read_bytes()), k)

    def pixels(self, name, n):
        """Pattern n of a layer: 64 pens (the file: rows of 256 x 8 dots, 32 patterns a row of 1 KB)."""
        raw = (G3 / f"{name}.bin").read_bytes()
        at = n // 32 * 1024 + 4 * (n % 32)
        return [v for y in range(8) for b in raw[at + 128 * y:at + 128 * y + 4] for v in (b >> 4, b & 15)]

    def test_layers(self):
        for name, most in (("front3", 896), ("back3", 640)):
            m, t = (G3 / f"{name}map.bin").read_bytes(), words((G3 / f"{name}tile.bin").read_bytes())
            n = self.js["patterns"][name]["patterns"]
            self.assertEqual((len(m), max(m) < len(t) // 4, max(t) < n, n <= most), (96 * 32, True, True, True), name)
            self.assertEqual(t[:4], [0] * 4)
            self.assertEqual(set(self.pixels(name, 0)), {0})
        m, o = (G3 / "front3map.bin").read_bytes(), self.o
        c, nc, r, nr = (o["N3_LATE_" + k] for k in ("C", "CN", "R", "RN"))
        part = [m[32 * x + y] for x in range(c, c + nc) for y in range(r, r + nr)]
        self.assertEqual(asm(self.inc, "n3_late"), part)
        self.assertTrue(any(part))
        # no flight where the cab stands and on its way (world x 1583 on: columns 82 to 95), and the wall there has no gap on the window's lines
        self.assertEqual(set(m[32 * 82:]), {0})
        # the cab: the same silhouette twice, the second in the hit flash's greens
        cab = words((G3 / "cab3.bin").read_bytes())
        half = o["N3_CAB_W"] * o["N3_CAB_H"]
        self.assertEqual((len(cab), 2 * half), (2 * half, o["N3_CAB_GRN"]))
        own, green = ([self.pixels("front3", v) for v in q] for q in (cab[:half], cab[half:]))
        self.assertEqual([[v > 0 for v in p] for p in own], [[v > 0 for v in p] for p in green])
        self.assertEqual({v for p in green for v in p}, {0, *GREENS})

    def test_scenes(self):
        t = (G3 / "v9k_scenes.inc").read_text()
        n = equates(G3 / "v9k_scenes.inc")["V9_NSCN"]
        w = asm(t, "scn_tab")
        self.assertEqual((len(w), n), (79 * n, self.js["scenes_n"]))
        rows = [w[79 * i:79 * i + 79] for i in range(n)]
        self.assertEqual(rows[0][:2], [256, 255])                                   # the first one is every camera's
        self.assertEqual([r[0] for r in rows], sorted(r[0] for r in rows))
        self.assertTrue(all(0 < r[1] <= 255 for r in rows))
        self.assertEqual(len({tuple(r[34 + 39:]) for r in rows}), 1)                # entries 14 and 15: the top HUD group's,
        mid, _ = swaps(self.raw, self.e["V9_SW_MID"])                                # and the scene's own under it, for MID's first run
        self.assertEqual([k for k, c in mid[:2]], [(0, 14), (0, 15)])
        self.assertEqual(rows[0][2:8], [v for k, c in mid[:2] for v in c])
        self.assertEqual((self.o["N3_SC_MID"], self.o["N3_SC_MIDAT"]), (3, self.e["V9_SW_MID"] - self.e["V9_SW_BLANK"] + 3))
        self.assertEqual({v for r in rows for v in r[8:34]}, {0})
        self.assertEqual({v for r in rows for v in r[2:] if not 0 <= v < 32}, set())

    def worn(self, a, n, oy_from=-128):
        """The (bank, entry) that the pieces of n numbers from a on wear, those whose place is oy_from or lower."""
        out = set()
        for place, bank, ox, oy in keys_of(self.h, self.ent, a, n):
            if oy >= oy_from:
                out |= {(bank, v) for b in self.cells[self.h.stk[place] >> 2] for v in (b >> 4, b & 15) if v}
        return out

    def test_entries_lent(self):
        """The entries that the HUD and STAGE CLEAR borrow of bank 2: who may wear them."""
        e, o, sets = self.e, self.o, self.sets()
        flash = {(2, v) for v in GREENS}
        everybody = dict(sets, **{k: (e[f"V9_{k}_BASE"], n) for k, n in (("EB", 9), ("SH", 5), ("GR", 4), ("EBD", 32), ("EBF", 16), ("W1", 16), ("CAR", 4))}, ROBOG=(e["V9_ROBOG"], 396), BODYG=(e["V9_BODYG"], 84))
        self.assertEqual({k for k, (a, n) in everybody.items() if self.worn(a, n) & flash}, {"MARK", "SOL"})      # the ITEM sign and some pickups
        self.assertEqual(self.worn(*sets["MARK"]) & flash, {(2, 8)})                # (STAGE CLEAR's letters take 7 and 12,
        for k in ROOF:                                                              # on the roof's screen, where only these solids stand)
            self.assertEqual(self.worn(sets["SOL"][0] + k, 1) & flash, set(), k)
        bar = {(2, v) for v in BAR}
        for k in ("ROBOG", "BODYG", "ROBO3", "HELD"):
            self.assertEqual(self.worn(*everybody[k], -27) & bar, set(), k)         # his boots stand on POWER's lines on every floor
        for k in (0, 1, 2, 5):
            self.assertEqual(self.worn(sets["SOL"][0] + k, 1) & bar, set(), k)      # what lies on the floors
        self.assertTrue(self.worn(*everybody["ROBOG"]) & bar)                       # (and higher up he does wear them)
        # bank 1's navy: no record wears it but the car's, and the car's run writes the entry on the car's lines
        self.assertEqual({k for k, (a, n) in everybody.items() if (1, NAVY) in self.worn(a, n)}, {"CAR"})
        car, _ = swaps(self.raw, e["V9_SW_CAR"])
        self.assertIn((1, NAVY), [k for k, c in car])
        self.assertEqual(asm(self.inc, "N3_TMAP")[NAVY_OF], NAVY)

    def test_bands(self):
        e = self.e
        blank, size = swaps(self.raw, e["V9_SW_BLANK"])
        self.assertEqual(e["V9_SW_BLANK"] + size, e["V9_SW_MID"])
        back = dict(blank)
        self.assertTrue({(0, i) for i in range(1, 16)} <= set(back))
        own = lambda b, i: tuple(self.raw[e["V9_PAL"] + 48 * b + 3 * i:][:3])                                    # noqa: E731
        mid, size = swaps(self.raw, e["V9_SW_MID"])
        self.assertLessEqual(e["V9_SW_MID"] + size, e["V9_SW_LOW"])
        self.assertEqual((len(mid), {b for (b, i), c in mid}), (13, {0, 2}))
        self.assertTrue(all(c == own(*k) for k, c in mid), mid)                     # MID puts back the play's colours
        car, size = swaps(self.raw, e["V9_SW_CAR"])
        self.assertLessEqual(e["V9_SW_CAR"] + size, e["V9_SW_LT"])
        self.assertEqual({b for (b, i), c in car}, {1})
        low = (G3 / "n3low.inc").read_text()
        q = equates(G3 / "n3low.inc")
        at = asm(low, "n3low_from")
        self.assertEqual((len(at), at, len(asm(low, "n3low_pb"))), (q["N3LOW_N"], sorted(at), 2 * (q["N3LOW_N"] + 1)))
        runs = {s: swaps(bytes(asm(low, "n3low_l" + s)), 0) for s in ("F", "R", "Fred")}
        self.assertTrue(all(len(w) == 13 and size <= 66 for w, size in runs.values()))
        first, size = swaps(self.raw, e["V9_SW_LOW"])
        self.assertEqual(first, runs["F"][0])
        for w in [mid, car] + [r for r, _ in runs.values()]:
            for k, c in w:
                self.assertTrue(k in back or c == own(*k), k)                       # put back, or never changed
        self.assertEqual([k for k, c in runs["F"][0] if c != own(*k)], [k for k, c in runs["Fred"][0] if c != own(*k)])
        self.assertEqual({k for k, c in runs["F"][0] if c != own(*k)}, {(2, v) for v in BAR})

    def test_time_pen(self):
        """TIME's letters turn red under 0:30 by two bytes that hud_build writes into the blank's runs (V9_TCOL, one place on every map)."""
        at = self.e["V9_TCOL"]
        self.assertEqual(at, equates(G4 / "v9k.inc")["V9_TCOL"])
        blank = self.raw[self.e["V9_SW_BLANK"]:self.e["V9_SW_MID"]]
        self.assertEqual(tuple(blank[at - 1:at + 2]), (28, 28, 0), "not TIME's yellow")

    def test_top_map(self):
        """RoboCop's pieces of bank 2 on the top HUD band's lines go through N3_TMAP to bank 1: no band writes that bank up there."""
        e, o = self.e, self.o
        t = asm(self.inc, "N3_TMAP")
        self.assertEqual((len(t), t[0], min(t[1:]) > 0, max(t) < 16), (16, 0, True, True))
        mid, _ = swaps(self.raw, e["V9_SW_MID"])
        # MID's entries are in force from this line on, the last one from the next: hardly a piece of his wears that one on its first line
        self.assertEqual(o["N3_TMAP_Y"], o["N3_BL_MID"] + len(mid) - 1)
        bank, last = mid[-1][0]
        his = {v for a, n in ((e["V9_ROBOG"], 396), (e["V9_BODYG"], 84), self.sets()["ROBO3"], self.sets()["HELD"]) for v in self.ent[a:a + n] if v != 0xFFFF}
        wear = 0
        for v in his:
            for w, ox, oy in self.h.recs[v]:
                k = self.h.stk[w & 0xFFF]
                row = self.cells[k >> 2][120 if k & 1 else 0:][:8]
                wear += not w & 0x5000 and last in {x for q in row for x in (q >> 4, q & 15)}
        self.assertEqual((bank, wear), (2, self.js["mid_last_worn"]))
        self.assertLessEqual(wear, 4)
        own = lambda b, i: tuple(self.raw[e["V9_PAL"] + 48 * b + 3 * i:][:3])                                    # noqa: E731
        hud = {k for k, c in swaps(self.raw, e["V9_SW_BLANK"])[0] if k[0] and c != own(*k)}
        self.assertEqual(({b for b, i in hud}, hud <= {k for k, c in mid}), ({2}, True))

    def test_the_checks_notice(self):
        raw = bytearray(self.raw)
        struct.pack_into("<H", raw, BANK * self.e["V9_STK_B"], 0xFFFF)
        self.assertTrue(self.faults(Head(bytes(raw), self.e), self.ent))
        raw = bytearray(self.raw)
        struct.pack_into("<H", raw, BANK * self.e["V9_ENTAB_B"] + 2 * self.o["N3_CLAMP"], 2700)
        h = Head(bytes(raw), self.e)
        self.assertTrue(self.faults(h, h.ent[:self.o["N3_BAR"]]))


if __name__ == "__main__":
    unittest.main()
