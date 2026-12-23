"""Step om3: round 7's data for the V9990 (build/v9k/r7, `make -f Makefile -f tools/v9k/r7pic.mk v9r7`) keeps the form the drawing steps read:
build/archive/om3/format.md. With a build tree (BUILD, else build/) that has rounds 1 to 5's data too; skipped without it.

- head: five banks at most, 1F80h-1FFFh free for the MT, no record across a bank or a hole, every record's keys in the store, every number a record's;
- shared: what rounds 4 and 5 have too keeps its number, its swaps' places and the palette banks 1 to 3;
- objects: the round's own numbers stand clear of one another and of the holes, each with a record; the window's men have their guns in hand; the
  trooper's widest picture takes two sprites a line at the most;
- store: no cell twice, every one of them in a store; the streams unpack to the raw files and fit the ROM's window;
- layers: no name past its patterns, name rows 0-31 empty in the walk's halves, nobody's patterns over another's;
- switch: the first picture of the boss's place is the walk's last one, colour by colour; cuts: at a change of scene no dot changes;
- boss: his run starts with entries that stay as they are, the scenery wears none of his from the line on where they are his, all of him is green
  in a hit; covers: the flights' covering cells are the front's own dots;
- bands: what MID, LOW and the light's run write, the blank puts back; RoboCop's map for the top lines leads to a bank that no band writes there.
The last test gives every check a copy of the data with one value changed: each must notice."""
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in ("tools", "tests", "tools/v9k/om3"):
    sys.path.insert(0, str(ROOT / p))
import zx0  # noqa: E402
from test_jy3 import BANK, Head, asm, equates, swaps  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G4, G5, G7 = BUILD / "game4", BUILD / "game3", BUILD / "r7"
SHARED4 = ("ROBO3", "BLAST", "SPARK", "SOL", "MARK", "W3", "FB", "FBF")
OWN = {"ROBOT": 9, "RFIRE": 4, "BOMB": 2, "TANK1": 32, "TANK2": 14, "FLAME": 54, "TURRET": 7, "SHELL": 16, "SPIKE": 5, "BOX": 8, "LOB": 4, "LOBF": 8, "COVER": 42}
ARMED = ((0x02, 1, 1), (0x02, 2, 1), (0x02, 1, 2), (0x02, 2, 2), (0x08, 1, 2), (0x08, 2, 2), (0x08, 3, 2))     # (type, frame, gun)
WINDOW = 16384                                  # a stream's most: the ROM's window
CUTS = (500, 800)


class Round7:
    """A folder of the round's data, read as the engine reads it (v9pic7.Data) and by the other rounds' tests' ways."""

    def __init__(self, g):
        import v9pic7
        self.g = Path(g)
        self.d = v9pic7.Data(g)
        self.js, self.e, self.o = self.d.js, self.d.e, equates(self.g / "v9k7.inc")
        self.inc, self.raw = self.d.inc, self.d.h
        self.h = Head(self.raw, self.e)
        self.holes = [tuple(q) for q in self.js["holes"]]
        self.ent = [0xFFFF if any(a <= i < b for a, b in self.holes) else v for i, v in enumerate(self.h.ent)]
        self.w = lambda label: asm(self.inc, label)

    def play(self, b, i):
        """An entry's colour in the play: the head's palettes."""
        return tuple(self.raw[self.e["V9_PAL"] + 48 * b + 3 * i:][:3])

    def picture(self, cx, **more):
        return self.d.draw(dict({"cam": [cx, 256], "objs": [], "owners": [], "behind": [], "boss": None, "blink": 1}, **more), hud=False)

    def sets(self):
        """{name: (first number, how many)} of v9k7.inc's objects and of the enemies' types."""
        out = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^N7_(\w+):\s+equ (\d+)\s+; (\d+): ", self.inc, re.M)}
        out.update({t: (v["entab"], v["frames"] * 6 * v["sets"]) for t, v in self.js["types"].items()})
        return out

    def image(self, n):
        """What a number's record shows, from (-64, -64) on: 100 x bank + pen, the first piece in front."""
        import numpy as np
        out = np.zeros((128, 128), np.int64)
        for place, bank, fl, ox, oy in self.d.rec(self.d.number(n))[::-1]:
            c, at = self.d.cell(place), np.s_[oy + 64:oy + 80, ox + 64:ox + 80]
            out[at] = np.where(c > 0, 100 * bank + c.astype(np.int64), out[at])
        return out


def check_head(t, r):
    t.assertIn(r.raw[0x1F80:0x1F82], (bytes(2), b"MT"))                             # (tools/v9k/m2d/v9mt.py writes its MT there)
    t.assertLessEqual(r.js["head"] + 80 * 3, 5 * BANK)                               # (the scenes' table behind it)
    t.assertEqual(r.h.cross, 0)
    bad = [(n, p) for n, q in enumerate(r.h.recs) for p in q if (p[0] & 0xFFF) >= len(r.h.stk) or r.h.stk[p[0] & 0xFFF] == 0xFFFF]
    t.assertEqual(bad + [v for v in r.ent[:r.js["entab"]] if v != 0xFFFF and v >= len(r.h.recs)], [])
    spans = []                                                                      # the records in ENTAB's bank: in a hole or behind it
    for n in range(r.e["V9_NREC"]):
        b, a = struct.unpack_from("<BH", r.raw, BANK * r.e["V9_INDEX_B"] + 3 * n)
        if b == r.e["V9_ENTAB_B"]:
            spans.append((a - 0x8000, a - 0x8000 + 1 + 4 * r.raw[BANK * b + a - 0x8000]))
    spans.sort()
    t.assertTrue(all(x >= 2 * r.js["entab"] or any(2 * a <= x and y <= 2 * b for a, b in r.holes) for x, y in spans))
    t.assertTrue(all(q[1] <= s[0] for q, s in zip(spans, spans[1:])))


def check_shared(t, r):
    e4, o4, o5 = equates(G4 / "v9k.inc"), equates(G4 / "v9k4.inc"), equates(G5 / "v9k3.inc")
    for k in SHARED4:
        t.assertEqual(r.o["N7_" + k], o4["M4_" + k], k)
    for k in ("W2", "FBF2"):
        t.assertEqual(r.o["N7_" + k], o5["N3_" + k], k)
    t.assertEqual((r.o["N7_CAR"], r.o["N7_EXPL"]), (e4["V9_CAR_BASE"], 0))
    for k in ("EB", "SH", "GR", "EBD", "EBF", "W1"):
        t.assertEqual(r.e[f"V9_{k}_BASE"], e4[f"V9_{k}_BASE"], k)
        t.assertNotEqual(r.ent[r.e[f"V9_{k}_BASE"]], 0xFFFF, k)
    for k in ("V9_ROBOG", "V9_BODYG", "V9_PAL", "V9_SW_BLANK", "V9_SW_MID", "V9_SW_LOW", "V9_SW_CAR", "V9_BL_LT", "V9_LT_D1", "V9_ROBO", "V9_BODY", "V9_ETYPE", "V9_KA1", "V9_KB1"):
        t.assertEqual(r.e[k], e4[k], k)
    h4, at = (G4 / "v9h.bin").read_bytes(), r.e["V9_PAL"] + 48
    t.assertEqual(r.raw[at:at + 144], h4[at:at + 144])                              # banks 1 to 3 (the last scene's four of bank 1: its record's)
    at = r.e["V9_ETYPE"]
    on = [k for k in range(64) if r.raw[at + 4 * k + 3] & 0x80]
    t.assertEqual(on, [1, 2, 8, 0xE, 0xF, 0x1D, 0x2B])
    for k in on:
        t.assertEqual(r.raw[at + 4 * k:at + 4 * k + 4], h4[at + 4 * k:at + 4 * k + 4], k)


def check_objects(t, r):
    sets = r.sets()
    for k, n in OWN.items():
        t.assertEqual(sets[k][1], n, k)
        t.assertNotIn(0xFFFF, r.ent[sets[k][0]:sets[k][0] + n], k)
    spans = sorted(v for k, v in sets.items() if k != "EXPL")
    t.assertTrue(all(a + n <= b for (a, n), (b, _) in zip(spans, spans[1:])))
    t.assertLessEqual(spans[-1][0] + spans[-1][1], r.js["entab"])
    t.assertFalse([k for k, (a, n) in sets.items() if any(a < y and x < a + n for x, y in r.holes)])


def check_guns(t, r):
    for typ, f, gun in ARMED:
        a, nf = r.js["types"][f"{typ:02X}"]["entab"], r.js["types"][f"{typ:02X}"]["frames"]
        for face in (0, 1):
            for st in (0, 2):                                                       # plain and in a hit
                n = a + ((st * nf + f - 1) * 3 + gun) * 2 + face
                bare = a + ((st * nf + f - 1) * 3) * 2 + face
                t.assertGreater(int((r.image(n) != r.image(bare)).sum()), 25, (hex(typ), f, gun, face, st))


def check_narrow(t, r):
    """(om4b) The trooper's widest picture, frame 3 with his gun in hand, takes two sprites a line at the most; whole, it took three on 16 lines."""
    v = r.js["types"]["08"]
    for face in (0, 1):
        for st in range(v["sets"]):
            rec = r.d.rec(r.d.number(v["entab"] + ((st * v["frames"] + 2) * 3 + 2) * 2 + face))
            t.assertLessEqual(max(sum(oy <= y < oy + 16 for *_, oy in rec) for y in range(-64, 16)), 2, (face, st))
            t.assertLessEqual(len(rec), 8, (face, st))


def check_store(t, r):
    ids = [v for v in r.h.stk if v != 0xFFFF]
    t.assertEqual(len(ids), len(set(ids)))
    t.assertEqual([i for i, v in enumerate(r.h.stk) if v != 0xFFFF and 1088 <= i < 1456], [])
    t.assertTrue(all(v >> 2 in r.d.store for v in ids))
    t.assertEqual({(v >> 2) - 4096 >> 7 for v in ids if 4096 <= v >> 2 < 4985 and ((v >> 2) - 4096) // 127 > 3}, set())       # round 4's pages 0 to 3 alone


def check_streams(t, r):
    cells = (r.g / "cells7.bin").read_bytes()
    t.assertEqual(len(cells), 128 * r.js["cells"]["own"])
    total = 0
    for p in r.js["cells"]["pages"]:
        z = (r.g / p["file"]).read_bytes()
        t.assertTrue(p["cells"] <= 127 and len(z) <= WINDOW)
        at = 128 * (p["first"] - r.js["cells"]["first_id"])
        t.assertEqual(zx0.unpack(z), cells[at:at + p["raw"]])
        total += len(z)
    for name, d in r.js["patterns"].items():
        t.assertEqual(b"".join(zx0.unpack((r.g / s["file"]).read_bytes()) for s in d["streams"]), (r.g / f"{name}.bin").read_bytes(), name)
        t.assertTrue(all((r.g / s["file"]).stat().st_size <= WINDOW for s in d["streams"]))
        total += sum((r.g / s["file"]).stat().st_size for s in d["streams"])
    z = (r.g / "boss7n.zx0").read_bytes()
    t.assertEqual(zx0.unpack(z), (r.g / "boss7n.bin").read_bytes())
    t.assertLessEqual(total + len(z), 60 * 1024)
    maps = (r.g / "maps7.bin").read_bytes()                                         # one bank, 64 bytes 0, then its parts where the names say
    t.assertTrue(len(maps) <= BANK and not any(maps[:64]))
    for k, f in (("FMAP", "front7map"), ("FTILE", "front7tile"), ("BMAP", "back7map"), ("BTILE", "back7tile"), ("PLACE", "place7n")):
        part, at = (r.g / f"{f}.bin").read_bytes(), r.o["N7M_" + k]
        t.assertEqual(maps[at:at + len(part)], part, f)


def check_layers(t, r):
    o, n = r.o, {k: v["patterns"] for k, v in r.js["patterns"].items()}
    a, b = r.d.names["A"], r.d.names["B"]
    t.assertTrue(a.max() < n["front7"] <= 512 and b.max() < n["back7"] <= 64)
    t.assertFalse(a[:o["N7_FROW0"]].any() or b[:o["N7_BROW0"]].any())
    t.assertFalse(r.d.vram["A"][0].any() or r.d.vram["B"][0].any())                  # pattern 0: nothing in A, the backdrop's black in B
    p = r.d.place
    t.assertTrue(((p >= o["N7B_FIRST"]) & (p < o["N7B_FIRST"] + n["place7"])).all())
    q = r.d.boss
    first = r.js["patterns"]["boss7"]["streams"][0]["patterns"]
    rest = n["boss7"] - first
    t.assertTrue(((q == 0) | ((q >= o["N7_BPAT0"]) & (q < o["N7_BPAT0"] + first)) | ((q >= o["N7_BPAT1"]) & (q < o["N7_BPAT1"] + rest))).all())
    t.assertTrue(o["N7_BPAT0"] + first <= 1024 and o["N7_BPAT1"] + rest <= 8192)
    t.assertTrue(all((k > 0).any() for k in q))


def check_switch(t, r):
    a, b = (r.picture(1536, place=k).rgb for k in (False, True))
    t.assertEqual(int((a != b).any(-1).sum()), 0)
    t.assertGreater(len({tuple(c) for c in a.reshape(-1, 3)}), 10)


def check_cuts(t, r):
    t.assertEqual([k for k, _ in r.d.scenes], [256, *CUTS])
    real = r.d.scene
    try:
        for s, x in enumerate(CUTS):
            for cx in range(x - 8, x + 9, 4):
                pics = []
                for k in (s, s + 1):
                    r.d.scene = lambda cam, k=k: k
                    pics.append(r.picture(cx).rgb)
                t.assertEqual(int((pics[0] != pics[1]).any(-1).sum()), 0, (x, cx))
    finally:
        r.d.scene = real
    own = [[*map(tuple, b[1:14].tolist()), *map(tuple, u.tolist())] for (_, b), u in zip(r.d.scenes, r.d.under)]
    changed = [sum(x != y for x, y in zip(p, q)) for p, q in zip(own, own[1:])]
    t.assertEqual(changed, [1, 2])                                                  # (the scenes do differ: the pictures above say something)
    n, w = 79, asm((r.g / "v9k_scenes.inc").read_text(), "scn_tab")
    rows = [w[n * i:n * i + n] for i in range(len(w) // n)]
    t.assertEqual(len({tuple(q[34 + 39:]) for q in rows}), 1)                       # entries 14 and 15 of the blank: the top HUD group's
    t.assertEqual({v for q in rows for v in q[20:34]}, {0})
    t.assertEqual({v for q in rows for v in q[2:] if not 0 <= v < 32}, set())


def check_boss(t, r):
    import numpy as np
    plain, green = (swaps(bytes(r.w(k)), 0) for k in ("n7_bplain", "n7_bgreen"))
    e0, ne, line = r.o["N7_BENT"], r.o["N7_BENTN"], r.e["V9_BL_LT"] + 1
    t.assertEqual((plain[1], green[1]), (r.o["N7_BRUNN"], r.o["N7_BRUNN"]))
    _, car = swaps(r.raw, r.e["V9_SW_CAR"])
    t.assertGreaterEqual(r.e["V9_SW_LT"], r.e["V9_SW_CAR"] + car)
    # a scene's change (msx/v9k/v9ovf.asm scn_apply) copies 3 bytes to SWRAM + V9_LT_D1 and 6 more two bytes on, on every round: never into his run
    at = r.e["V9_SW_LT"] - r.e["V9_SW_BLANK"]
    t.assertEqual(set(range(at, at + plain[1])) & {r.e["V9_LT_D1"] + i for i in (0, 1, 2, 5, 6, 7, 8, 9, 10)}, set())
    t.assertLessEqual(r.e["V9_SW_LT"] + plain[1], r.e["V9_ROBO"])
    for n in range(len(r.d.scenes)):                                                # and as the engine's RAM holds it once each scene has come
        t.assertEqual(r.d.parse(r.d.swram(n), at)[0], r.d.parse(bytes(r.w("n7_bplain")), 0)[0], n)
    t.assertEqual(r.raw[r.e["V9_SW_LT"]:][:plain[1]], bytes(r.w("n7_bplain")))       # the head holds the plain one
    keys = [k for k, _ in plain[0]]
    t.assertEqual(keys, [(0, i) for i in range(keys[0][1], e0 + ne)])
    last = r.d.scenes[-1][1]
    for i, ((b, e), c) in enumerate(plain[0]):
        if e < e0:
            t.assertEqual((tuple(last[e]), green[0][i][1]), (c, c), e)               # as it is before, in a hit too
        else:
            g = green[0][i][1]
            t.assertTrue(g[1] >= 16 and g[0] <= 3 and g[2] <= 3, (e, g))
    t.assertLess(line + len(keys) - 1, 71 - 2)                                      # his first line, with more than two to spare
    ent = r.picture(1536, place=True).ent
    since = np.array([line + keys.index((0, e)) if (0, e) in keys and e >= e0 else 999 for e in range(64)])
    t.assertFalse((np.arange(212)[:, None] >= since[ent]).any())
    p = r.picture(1536, place=True, boss=[1700, 479, 0, 3, 1])                      # a hit: all of him green, and nothing else
    him = p.who == -1
    t.assertGreater(int(him.sum()), 5000)
    c = p.rgb.astype(int)
    t.assertTrue((c[him][:, 1] > 2 * c[him][:, 0] + 60).all())
    q = r.picture(1536, place=True, boss=[1700, 479, 0, 3, 0]).rgb
    t.assertFalse((p.rgb != q).any(-1)[~him].any())


def check_covers(t, r):
    import numpy as np
    a = r.d.vram["A"][r.d.names["A"][r.o["N7_FROW0"]:]].transpose(0, 2, 1, 3).reshape(256, 1536)       # the front: world x and y less 256
    seen = 0
    for cov in r.d.cov:
        t.assertEqual(len(cov), 21)
        rows = [y for _, y, _ in cov]
        t.assertLessEqual(max(sum(y <= v < y + 16 for y in rows) for v in range(384, 480)), 4)         # so many sprites on a line at most
        for x, y, i in cov:
            (place, bank, fl, ox, oy), = r.d.rec(r.d.number(r.o["N7_COVER"] + i))
            c = r.d.cell(place)
            t.assertEqual((bank, ox, oy), (0, 0, 0))
            part = np.zeros((16, 16), np.uint8)
            q = a[y - 256:y - 240, x - 256:x - 240]
            part[:q.shape[0], :q.shape[1]] = q
            t.assertTrue((part[c > 0] == c[c > 0]).all(), (x, y))
            seen += int((c > 0).sum())
    t.assertGreater(seen, 5000)


def check_bands(t, r):
    e = r.e
    blank, size = swaps(r.raw, e["V9_SW_BLANK"])
    t.assertEqual(e["V9_SW_BLANK"] + size, e["V9_SW_MID"])
    back = dict(blank)
    t.assertTrue({(0, i) for i in range(1, 16)} <= set(back))
    mid, size = swaps(r.raw, e["V9_SW_MID"])
    t.assertLessEqual(e["V9_SW_MID"] + size, e["V9_SW_LOW"])
    t.assertEqual([k for k, c in mid[:2]], [(0, 14), (0, 15)])
    t.assertEqual([c for k, c in mid[:2]], [tuple(int(v) for v in q) for q in r.d.under[0]])            # scene 0's, then each scene's own copy
    t.assertEqual((r.o["N7_SC_MID"], r.o["N7_SC_MIDAT"]), (3, e["V9_SW_MID"] - e["V9_SW_BLANK"] + 3))
    t.assertTrue(all(c == r.play(*k) for k, c in mid[2:]), mid)                       # MID puts back the play's colours
    car, _ = swaps(r.raw, e["V9_SW_CAR"])
    t.assertTrue(all(c == r.play(*k) for k, c in car))                              # the car needs none: a write that changes nothing
    low = (r.g / "r7low.inc").read_text()
    t.assertEqual(asm(low, "r7low_from"), sorted(asm(low, "r7low_from")))
    for run in r.d.low_runs:
        for b, i, cols in run:
            for k, c in enumerate(cols):
                t.assertTrue((b, i + k) in back or tuple(c) == r.play(b, i + k), (b, i + k))           # put back, or never changed
    t.assertTrue({(0, i) for i in range(r.o["N7_BENT"], r.o["N7_BENT"] + r.o["N7_BENTN"])} <= set(back))
    at = e["V9_TCOL"]                                                               # TIME's pen, which the code turns red
    t.assertEqual(at, equates(G4 / "v9k.inc")["V9_TCOL"])
    t.assertEqual(tuple(r.raw[e["V9_SW_BLANK"] + at - 1:e["V9_SW_BLANK"] + at + 2]), (28, 28, 0))


def check_top_map(t, r):
    m = r.w("N7_TMAP")
    t.assertEqual((len(m), m[0], min(m[1:]) > 0, max(m) < 16), (16, 0, True, True))
    hud = {k for k, c in swaps(r.raw, r.e["V9_SW_BLANK"])[0] if k[0] and c != r.play(*k)}
    mid, _ = swaps(r.raw, r.e["V9_SW_MID"])
    t.assertEqual(({b for b, _ in hud}, hud <= {k for k, c in mid}), ({2}, True))      # the top group borrows of bank 2 alone, and MID gives it back
    t.assertLessEqual(r.o["N7_BL_MID"] + len(mid) - 1, r.o["N7_TMAP_Y"] + 2)


CHECKS = {k[6:]: v for k, v in list(globals().items()) if k.startswith("check_")}


@unittest.skipUnless(all((g / f).exists() for g, f in ((G7, "v9r7.json"), (G5, "v9game3.json"), (G4, "v9game4.json"))), "no build/v9k/r7 (make -f Makefile -f tools/v9k/r7pic.mk v9r7)")
class Data7(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Round7(G7)

    def test_the_checks_notice(self):
        """A copy of the data with one value changed for each check, which must fail on it."""
        e, o, js = self.r.e, self.r.o, self.r.js
        a2 = js["types"]["02"]["entab"]

        def word(f, at, v):
            def do(g):
                b = bytearray((g / f).read_bytes())
                struct.pack_into("<H", b, at, v)
                (g / f).write_bytes(b)
            return do

        def text(f, old, new):
            def do(g):
                s = (g / f).read_text()
                self.assertIn(old, s)
                (g / f).write_text(s.replace(old, new, 1))
            return do
        row = re.search(r"dw 500\n(?:.*\n){3}\s+db \d+,", (G7 / "v9k_scenes.inc").read_text())[0]           # the second scene, to entry 1's red
        cut = row[:row.rindex(" ")] + " 9,"
        cov, green = (re.search(p, self.r.inc, re.M)[0] for p in (r"^n7_cov0:.*\n\s+dw \d+,", r"^n7_bgreen:.*$"))
        wrong = {"head": word("v9h.bin", BANK * e["V9_STK_B"], 0xFFFF),
                 "shared": text("v9k7.inc", f"N7_W2:          equ {o['N7_W2']}", f"N7_W2:          equ {o['N7_W2'] + 1}"),
                 "objects": text("v9k7.inc", f"N7_SPIKE:       equ {o['N7_SPIKE']}", f"N7_SPIKE:       equ {o['N7_SPIKE'] + 1}"),
                 "guns": word("v9h.bin", BANK * e["V9_ENTAB_B"] + 2 * (a2 + 4), self.r.h.ent[a2]),
                 "narrow": word("v9h.bin", BANK * e["V9_ENTAB_B"] + 2 * (js["types"]["08"]["entab"] + (2 * 3 + 2) * 2), self.r.h.ent[js["types"]["0F"]["entab"]]),
                 "store": word("v9h.bin", BANK * e["V9_STK_B"] + 2, self.r.h.stk[0]),
                 "streams": word("maps7.bin", o["N7M_PLACE"], int(self.r.d.place[0, 0]) + 1),
                 "layers": word("maps7.bin", o["N7M_FTILE"] + 8, js["patterns"]["front7"]["patterns"]),
                 "switch": word("maps7.bin", o["N7M_PLACE"] + 64 * 12 + 40, o["N7B_FIRST"] + 60),
                 "cuts": text("v9k_scenes.inc", row, cut),
                 "boss": text("v9k7.inc", green, green[:green.rindex(",")] + ",20"),
                 "covers": text("v9k7.inc", cov, cov[:-1] + "0,"),
                 "bands": word("v9h.bin", e["V9_SW_MID"] + 3, 0x0101),
                 "top_map": text("v9k7.inc", f"N7_TMAP:   db 0, {self.r.w('N7_TMAP')[1]}", "N7_TMAP:   db 0, 0")}
        self.assertEqual(set(wrong), set(CHECKS))
        for k, do in wrong.items():
            with self.subTest(k), tempfile.TemporaryDirectory() as tmp:
                g = Path(tmp) / "r7"
                shutil.copytree(G7, g)
                do(g)
                with self.assertRaises(AssertionError):
                    CHECKS[k](self, Round7(g))


for _k, _f in CHECKS.items():
    setattr(Data7, "test_" + _k, lambda self, f=_f: f(self, self.r))


if __name__ == "__main__":
    unittest.main()
