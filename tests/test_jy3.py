"""Step jy3: map 4's data for the V9990 (build/v9k/game4, `make -f Makefile -f tools/v9k/map4.mk v9game4`) keeps the form the
drawing steps read: build/archive/jy3/format.md. With a build tree (BUILD, else build/); skipped without it.

- the head: bank 0's 1F80h-1FFFh free for the MT, no record across a bank, every record's keys in the store, every ENTAB
  number a record's, the shared numbers (page 0's immediates) where maps 1 and 2 have them;
- the store: four groups of whole rows, the street's keys in the two groups whose rows the arena takes;
- every ZX0 stream unpacks to its part of the raw file and is at most 8 KB; a page of cells holds at most 127;
- the layers: the 16 x 16 tile maps and the raw columns give the same names, a press destroyed too; no name past the patterns;
- the scenes: 80 bytes each, their keys rising.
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
        self.assertEqual(self.raw[0x1F80:0x2000], bytes(128))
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
