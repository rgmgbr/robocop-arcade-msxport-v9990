"""Step jy3: map 4's data for the V9990 (build/v9k/game4, `make -f Makefile -f tools/v9k/map4.mk v9game4`) keeps the form the
drawing steps read: build/archive/jy3/format.md. With a build tree (BUILD, else build/); skipped without it.

- the head: bank 0's 1F80h-1FFFh free for the MT, no record across a bank, every record's keys in the store, every ENTAB
  number a record's, the shared numbers (page 0's immediates) where maps 1 and 2 have them;
- the store: four groups of whole rows, the street's keys in the two groups whose rows the arena takes;
- every ZX0 stream unpacks to its part of the raw file and is at most 8 KB; a page of cells holds at most 127;
- the layers: the 16 x 16 tile maps and the raw columns give the same names, a press destroyed too; no name past the patterns;
- the scenes: 80 bytes each, their keys rising, the top HUD group's two entries the same in all;
- the objects drawn by code: every number has its record, the press's four by its y, the covering cells one piece of bank 0 each,
  and only the street's objects ask for the keys that the arena takes away;
- the bands: what MID, LOW and the car's run write, the blank puts back; RoboCop's map for the top one leads to a bank that no band writes there;
- the arena: no name past its patterns or on the two boxes, five rows of the box in each height's strip, no picture over another.
The last tests give the checks a file with one byte changed, and they must notice."""
import json
import os
import re
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import zx0  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G4 = BUILD / "game4"
BANK = 8192


def equates(path):
    out = {}
    for m in re.finditer(r"^(\w+):\s*equ\s+(-?[0-9A-Fa-f]+h?)\b", Path(path).read_text(), re.M):
        v = m.group(2)
        out[m.group(1)] = int(v[:-1], 16) if v.endswith("h") else int(v)
    return out


def words(b):
    return list(struct.unpack(f"<{len(b) // 2}H", b))


class Head:
    def __init__(self, h, e):
        self.e = e
        self.ent = words(h[BANK * e["V9_ENTAB_B"]:BANK * (e["V9_ENTAB_B"] + 1)])
        self.stk = words(h[BANK * e["V9_STK_B"]:BANK * e["V9_STK_B"] + 2 * e["V9_NKEY"]])
        self.recs, self.cross = [], 0
        for n in range(e["V9_NREC"]):
            b, a = struct.unpack_from("<BH", h, BANK * e["V9_INDEX_B"] + 3 * n)
            at = BANK * b + a - 0x8000
            k = h[at]
            self.cross += a - 0x8000 + 1 + 4 * k > BANK
            self.recs.append([struct.unpack_from("<Hbb", h, at + 1 + 4 * i) for i in range(k)])


def tile_columns(m, tiles, cols, rows, two, nop=()):
    """The raw columns (64 names each) the tile map gives; front: entry j = name row j (tile rows 32-... mod 64)."""
    t = words(m) if two else list(m)
    for off, v in nop:
        t[off] = v
    q = [struct.unpack_from("<4H", tiles, 8 * i) for i in range(len(tiles) // 8)]
    out = []
    for c in range(cols):
        for half in (0, 1):                     # a tile's names: top left, bottom left, top right, bottom right
            col = []
            for r in range(rows):
                col += [q[t[rows * c + r]][2 * half], q[t[rows * c + r]][2 * half + 1]]
            out.append(col)
    return out


def asm(text, label):
    """The numbers of a label's db and dw lines."""
    out, on = [], False
    for ln in text.splitlines():
        ln = ln.split(";")[0].rstrip()
        if re.match(r"\w+:", ln):
            if on and out:
                break
            on = ln.startswith(label + ":")
            ln = ln.split(":", 1)[1]
        m = re.match(r"\s*d[bw]\s+(-?\d.*)", ln)
        if on and m:
            out += [int(v) for v in m.group(1).split(",")]
    return out


def swaps(h, at):
    """A swap's writes [((bank, entry), (r, g, b))] in their order, and its length."""
    n, p, out = h[at], at + 1, []
    for _ in range(n):
        r14, k = h[p], h[p + 1]
        out += [((r14 >> 6, (r14 >> 2 & 15) + i // 3), tuple(h[p + 2 + i:p + 5 + i])) for i in range(0, k, 3)]
        p += 2 + k
    return out, p - at


def nops(inc, k):
    m = re.search(rf"^m4_nop{k}:\s*db (\d+)\n((?:\s+dw \d+,\d+\n)+)", inc, re.M)
    rows = [tuple(int(v) for v in ln.split("dw")[1].split(",")) for ln in m.group(2).splitlines()]
    assert len(rows) == int(m.group(1))
    return rows


@unittest.skipUnless((G4 / "v9game4.json").exists(), "no build/v9k/game4 (make -f Makefile -f tools/v9k/map4.mk v9game4)")
class Game4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = json.loads((G4 / "v9game4.json").read_text())
        cls.e, cls.o = equates(G4 / "v9k.inc"), equates(G4 / "v9k4.inc")
        cls.raw = (G4 / "v9h.bin").read_bytes()
        cls.h = Head(cls.raw, cls.e)
        cls.inc = (G4 / "v9k4.inc").read_text()

    def test_head(self):
        self.assertIn(self.raw[0x1F80:0x1F82], (bytes(2), b"MT"))        # (jy4: tools/v9k/m2d/v9mt.py writes its MT there)
        self.assertEqual(self.h.cross, 0)
        self.assertLessEqual(self.e["V9_NREC"], 2730)
        self.assertLessEqual(self.e["V9_NKEY"], 0xBE0)
        bad = [(n, p) for n, r in enumerate(self.h.recs) for p in r if (p[0] & 0xFFF) >= len(self.h.stk) or self.h.stk[p[0] & 0xFFF] == 0xFFFF]
        self.assertEqual(bad, [])
        self.assertEqual([v for v in self.h.ent[:self.js["entab"]] if v != 0xFFFF and v >= len(self.h.recs)], [])
        for at in (self.e["V9_ROBO"], self.e["V9_BODY"]):
            self.assertLess(min(words(self.raw[at:at + 168])), len(self.h.recs))

    def test_shared_numbers(self):
        for d in ("game", "game2"):
            e = equates(BUILD / d / "v9k.inc")
            for k in ("EB", "SH", "GR", "EBD", "EBF", "W1", "CAR", "EXPL"):
                self.assertEqual(self.e[f"V9_{k}_BASE"], e[f"V9_{k}_BASE"], k)
            self.assertEqual((self.e["V9_ROBOG"], self.e["V9_BODYG"]), (e["V9_ROBOG"], e["V9_BODYG"]))
        x = self.e["V9_EXPL_BASE"]
        self.assertEqual(set(self.h.ent[x:x + 36]), {0xFFFF})
        for k in ("EB", "SH", "GR", "EBD", "W1", "CAR"):
            self.assertNotEqual(self.h.ent[self.e[f"V9_{k}_BASE"]], 0xFFFF, k)

    def test_store(self):
        e = self.e
        groups = [(e["V9_KA1"], e["V9_KA1_N"]), (e["V9_KA2"], e["V9_KA2_N"]), (e["V9_KB2"], e["V9_KB2_N"]), (e["V9_KB1"], e["V9_KB1_N"])]
        self.assertTrue(all(b % 16 == 0 for b, _ in groups))
        self.assertEqual([b for b, _ in groups], sorted(b for b, _ in groups))
        held = set()
        for b, n in groups:
            held |= set(range(b, b + n))
        self.assertEqual(held, {i for i, v in enumerate(self.h.stk) if v != 0xFFFF})
        ids = [v for v in self.h.stk if v != 0xFFFF]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(v >> 2 < 3584 or 4096 <= v >> 2 < e["V9_NCELL"] for v in ids))

    def test_streams(self):
        js = self.js
        cells = (G4 / "cells4.bin").read_bytes()
        self.assertEqual(len(cells), 128 * js["cells"]["own"])
        for p in js["cells"]["pages"]:
            z = (G4 / p["file"]).read_bytes()
            self.assertLessEqual(p["cells"], 127)
            self.assertLessEqual(len(z), BANK)
            at = 128 * (p["first"] - 4096)
            self.assertEqual(zx0.unpack(z), cells[at:at + p["raw"]])
        for where in (js["patterns"], {k: v for k, v in js["arena"].items() if isinstance(v, dict) and "streams" in v}):
            for name, d in where.items():
                raw = (G4 / f"{name}.bin").read_bytes()
                self.assertEqual(len(raw), d["raw"])
                self.assertEqual(b"".join(zx0.unpack((G4 / s["file"]).read_bytes()) for s in d["streams"]), raw)
                self.assertTrue(all((G4 / s["file"]).stat().st_size <= BANK for s in d["streams"]))

    def layers(self, fm, nop=()):
        return tile_columns(fm, (G4 / "front4tile.bin").read_bytes(), 112, 32, True, nop)

    def test_layers(self):
        col = words((G4 / "front4col.bin").read_bytes())
        fm = (G4 / "front4map.bin").read_bytes()
        c = self.layers(fm)
        self.assertEqual(len(col), 224 * 64)
        self.assertEqual([c[i // 64][(i % 64 - self.o["M4_FROW0"]) % 64] for i in range(len(col))], col)
        self.assertLess(max(col), self.js["patterns"]["front4"]["patterns"])
        bcol = words((G4 / "back4col.bin").read_bytes())
        bm, bt = (G4 / "back4map.bin").read_bytes(), (G4 / "back4tile.bin").read_bytes()
        rows = len(bm) // 40
        b = tile_columns(bm, bt, 40, rows, False)
        for i, v in enumerate(bcol):
            j = (i % 64 - self.o["M4_BROW0"]) % 64
            self.assertEqual(v, b[i // 64][j] if j < 2 * rows else 0)
        self.assertLess(max(bcol), self.js["patterns"]["back4"]["patterns"])
        nop = words((G4 / "front4nop.bin").read_bytes())
        n = self.o["M4_NOPCN"]
        for k in (0, 1):
            d = self.layers(fm, nops(self.inc, k))
            c0 = self.o[f"M4_NOPC{k}"]
            part = nop[64 * n * k:64 * n * (k + 1)]
            self.assertEqual([d[c0 + i // 64][(i % 64 - self.o["M4_FROW0"]) % 64] for i in range(len(part))], part)
            self.assertEqual([x for x in range(224) if not c0 <= x < c0 + n and d[x] != c[x]], [])

    def test_scenes(self):
        t = (G4 / "v9k_scenes.inc").read_text()
        rows = re.findall(r"^\s+(d[bw]) ([\d,]+)\s*$", t, re.M)
        size = sum((1 if k == "db" else 2) * len(v.split(",")) for k, v in rows)
        n = equates(G4 / "v9k_scenes.inc")["V9_NSCN"]
        self.assertEqual(size, 80 * n)
        keys = [int(v) for k, v in rows if k == "dw"]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual((len(keys), keys[0], keys[-1]), (n, 256, 1792))

        rows = [asm(t, "scn_tab")[79 * i:79 * i + 79] for i in range(n)]
        self.assertEqual(len({tuple(r[34 + 39:]) for r in rows}), 1)                # entries 14 and 15: the top HUD group's

    def sets(self):
        """{name: (first number, how many)} of v9k4.inc's objects and of the enemies' types."""
        out = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^M4_(\w+):\s+equ (\d+)\s+; (\d+): ", self.inc, re.M)}
        out.update({t: (v["entab"], v["frames"] * 6 * v["sets"]) for t, v in self.js["types"].items()})
        return out

    def test_objects(self):
        sets = self.sets()
        self.assertGreaterEqual(len(sets), 39)
        spans = sorted(v for v in sets.values())
        self.assertTrue(all(a + n <= b for (a, n), (b, _) in zip(spans, spans[1:])))
        self.assertLessEqual(spans[-1][0] + spans[-1][1], self.js["entab"])
        for k in ("SOL", "HELP", "MARK", "HELD", "SLAB", "PMID", "PCAP", "PROD", "PCOL", "ROLL", "MAG", "LIFT", "VEH", "RIDER", "ARM", "CLAW", "CLAWF", "TIP",
                  "BLAST", "SPARK", "FBF", "GCOV", "VCOV", "0E"):
            a, n = sets[k]
            step = 6 if k == "0E" else 1
            self.assertNotIn(0xFFFF, self.h.ent[a:a + n:step], k)
        self.assertEqual(len(asm(self.inc, "m4_lift")), 11)

    def test_street_keys(self):
        """The arena's patterns take the places 1104-1455: only the street's machines and the sniper ask for them, no enemy who could come late."""
        e = self.e
        self.assertEqual((e["V9_KA2"], e["V9_KB1"]), (1104, 1456))
        ask = lambda a, n: any(1104 <= q[0] & 0xFFF < 1456 for v in self.h.ent[a:a + n] if v != 0xFFFF for q in self.h.recs[v])     # noqa: E731
        sets = dict(self.sets(), **{k: (e[f"V9_{k}_BASE"], n) for k, n in (("EB", 9), ("SH", 5), ("GR", 4), ("EBD", 32), ("EBF", 16), ("W1", 16), ("CAR", 4))},
                    ROBOG=(e["V9_ROBOG"], 396), BODYG=(e["V9_BODYG"], 84))
        self.assertLessEqual({k for k, v in sets.items() if ask(*v)},
                             {"SLAB", "PMID", "PCAP", "PROD", "PCOL", "ROLL", "MAG", "LIFT", "FB", "FBF", "GCOV", "CAR", "SOL", "0F"})
        arena = [2 ** 16 if v == 0xFFFF else v for k in (0, 1, 3, 7, 8, 9, 0xB, 0xC, 0xD, 0xE, 0xF) for v in [self.h.ent[self.o["M4_SOL"] + k]]]
        self.assertFalse(any(1104 <= q[0] & 0xFFF < 1456 for v in arena for q in self.h.recs[v]))        # the solids that can stand in the arena
        for t in ("V9_ROBO", "V9_BODY"):
            n = {"V9_ROBO": 396, "V9_BODY": 84}[t]
            self.assertFalse(any(1104 <= q[0] & 0xFFF < 1456 for v in words(self.raw[e[t]:e[t] + 2 * n]) if v != 0xFFFF for q in self.h.recs[v]))

    def test_press(self):
        o, sets = self.o, self.sets()
        for y in range(670, 756):
            parts = (("PMID", int(y == 670), y), ("PCAP", max(0, y - 735), y), ("PROD", max(0, (751 - y) >> 4), 670), ("PCOL", y - 670, 670))
            line = {}
            for k, i, at in parts:
                self.assertTrue(0 <= i < sets[k][1], (k, y))
                for w, ox, oy in self.h.recs[self.h.ent[o["M4_" + k] + i]]:
                    for q in range(at + oy, at + oy + 16):
                        line[q] = line.get(q, 0) + 1
            self.assertLessEqual(max(line.values()), 5, y)

    def test_covers(self):
        for label in ("m4_gcov0", "m4_gcov1", "m4_vcov00", "m4_vcov01", "m4_vcov10", "m4_vcov11"):
            t = re.sub(r"M4_([GV]COV)\+(\d+)", lambda m: str(self.o["M4_" + m[1]] + int(m[2])), self.inc)
            w = asm(t, label)
            self.assertEqual(len(w), 1 + 3 * w[0], label)
            for n in w[3::3]:
                r = self.h.recs[self.h.ent[n]]
                self.assertEqual((len(r), r[0][0] & 0x5000, r[0][1:]), (1, 0x5000, (0, 0)), (label, n))

    def test_bands(self):
        e = self.e
        blank, size = swaps(self.raw, e["V9_SW_BLANK"])
        self.assertEqual(e["V9_SW_BLANK"] + size, e["V9_SW_MID"])
        back = {k: c for k, c in blank}
        self.assertTrue({(0, i) for i in range(1, 16)} <= set(back))
        own = lambda b, i: tuple(self.raw[e["V9_PAL"] + 48 * b + 3 * i:][:3])                                    # noqa: E731
        mid, size = swaps(self.raw, e["V9_SW_MID"])
        self.assertEqual(e["V9_SW_MID"] + size, e["V9_SW_LOW"])
        self.assertEqual((len(mid), {b for (b, i), c in mid}), (13, {0, 2}))
        car, size = swaps(self.raw, e["V9_SW_CAR"])
        self.assertLessEqual(e["V9_SW_CAR"] + size, e["V9_SW_LT"])
        self.assertEqual({b for (b, i), c in car}, {1})
        low = (G4 / "jy3low.inc").read_text()
        n = equates(G4 / "jy3low.inc")["JY3LOW_N"]
        at = asm(low, "jy3low_from")
        self.assertEqual((len(at), at, len(asm(low, "jy3low_pb"))), (n, sorted(at), 2 * n))
        runs = [swaps(bytes(asm(low, "jy3low_l" + s)), 0) for s in "ABCDEFG"[:n]]
        self.assertTrue(all(len(w) == 13 and size <= 66 for w, size in runs))
        first, size = swaps(self.raw, e["V9_SW_LOW"])
        self.assertEqual(first, runs[0][0])
        for w in [mid, car] + [r for r, _ in runs]:
            for k, c in w:
                self.assertTrue(k in back or c == own(*k), k)                     # put back, or never changed
        hud = (G4 / "jy3hud.inc").read_text()
        o = equates(G4 / "jy3hud.inc")
        self.assertEqual(len(asm(hud, "m4_wpi3")), 256)
        at = e["V9_SW_BLANK"] + o["M4_WPSWP"]
        self.assertEqual(list(self.raw[at:at + 3]), asm(hud, "m4_wp0c"))

    def test_top_map(self):
        """RoboCop's pieces of bank 2 on the top HUD band's lines go through M4_TMAP to bank 1: no band writes that bank up there."""
        e, o = self.e, self.o
        t = asm(self.inc, "M4_TMAP")
        self.assertEqual((len(t), t[0], min(t[1:]) > 0, max(t) < 16), (16, 0, True, True))
        mid, _ = swaps(self.raw, e["V9_SW_MID"])
        self.assertEqual(o["M4_TMAP_Y"], o["M4_BL_MID"] + len(mid))                # MID's last entry is in force from this line on
        own = lambda b, i: tuple(self.raw[e["V9_PAL"] + 48 * b + 3 * i:][:3])                                    # noqa: E731
        hud = {k for k, c in swaps(self.raw, e["V9_SW_BLANK"])[0] if k[0] and c != own(*k)}
        self.assertEqual(({b for b, i in hud}, hud <= {k for k, c in mid}), ({2}, True))
        # none becomes another hue: at most 6 of 31 away in any channel (7, 8 and 12, the hit flash's greens, are never his own)
        far = [max(abs(x - y) for x, y in zip(own(2, i), own(1, v))) for i, v in enumerate(t) if i not in (0, 7, 8, 12)]
        self.assertLessEqual(max(far), 6)

    def test_arena(self):
        o, js = self.o, self.js["arena"]
        an, bn = (G4 / "arena4an.bin").read_bytes(), words((G4 / "arena4bn.bin").read_bytes())
        self.assertTrue(all(o["M4B_FIRST"] <= v < o["M4B_FIRST"] + js["arena4b"]["patterns"] for v in bn))
        self.assertEqual((o["M4B_FIRST"], o["M4B_FIRST"] + js["arena4b"]["patterns"] <= 1152 + 512), (18 * 64, True))
        self.assertEqual((o["M4A_FIRST"], js["arena4a"]["patterns"] <= 14 * 64), (113 * 64, True))
        names = [v - o["M4A_FIRST"] for v in words(an[:o["M4A_STRIP"]])]
        self.assertTrue(all(0 <= v < 896 for v in names))
        rows = [(o["M4A_ROWS1"] - o["M4A_ROWS0"]) // 16, (o["M4A_STRIP"] - o["M4A_ROWS1"]) // 16]
        strips = an[o["M4A_STRIP"]:]
        self.assertEqual(len(strips), 4 * 29 * 23)
        for i in range(4 * 29):
            s = list(strips[23 * i:23 * i + 23])
            self.assertTrue(all(v == 255 or v < rows[i // 58] for v in s), i)
            at = [r for r, v in enumerate(s) if v == 255]
            self.assertEqual(at, list(range(at[0], at[0] + 5)) if i % 29 < 27 else [], i)
        # the pictures: within the 14 rows, none over another; no name shows a box but through the strips' 255
        size = {"BOX": (64, 40), "CLAW": (64, 32), "BAR": (32, 24), "PART": (32, 88)}
        taken = {}
        for k, v in o.items():
            m = re.match(r"M4A_((BOX|CLAW|BAR|PART)\d+)X$", k)
            if m:
                x, y = v, o[f"M4A_{m[1]}Y"]
                w, h = (32, 16) if re.match(r"PART\d1", m[1]) else size[m[2]]
                self.assertTrue(x % 8 == y % 8 == 0 and x + w <= 256 and y + h <= 224, k)
                for r in range(y // 8, (y + h) // 8):
                    for c in range(x // 8, (x + w) // 8):
                        self.assertNotIn(32 * r + c, taken, k)
                        taken[32 * r + c] = m[1]
        self.assertEqual(sum(k.startswith("BOX") for k in taken.values()), 80)
        self.assertEqual({v for v in names if taken.get(v, "").startswith("BOX")}, set())
        self.assertEqual((len(asm(self.inc, "m4_clawf")), len(asm(self.inc, "m4_vfront"))), (8, 18))

    def test_packed_twins(self):
        self.assertEqual(set(self.js["zx0"]), {"front4map", "front4tile", "back4map", "back4tile", "arena4an", "arena4bn"})
        for k, v in self.js["zx0"].items():
            z = (G4 / f"{k}.zx0").read_bytes()
            self.assertEqual((len(z), zx0.unpack(z)), (v["packed"], (G4 / f"{k}.bin").read_bytes()), k)

    def test_the_checks_notice(self):
        col = words((G4 / "front4col.bin").read_bytes())
        fm = bytearray((G4 / "front4map.bin").read_bytes())
        fm[2 * 1500] ^= 1
        c = self.layers(bytes(fm))
        self.assertNotEqual([c[i // 64][(i % 64 - self.o["M4_FROW0"]) % 64] for i in range(len(col))], col)
        raw = bytearray(self.raw)
        struct.pack_into("<H", raw, BANK * self.e["V9_STK_B"], 0xFFFF)
        h = Head(bytes(raw), self.e)
        self.assertTrue(any(h.stk[p[0] & 0xFFF] == 0xFFFF for r in h.recs for p in r))


if __name__ == "__main__":
    unittest.main()
