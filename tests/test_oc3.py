"""Step oc3: round 8's data for the V9990 (build/v9k/r8, `make -f Makefile -f tools/v9k/r8pic.mk v9r8`) keeps the form the drawing steps read:
build/archive/oc3/format.md. With a build tree (BUILD, else build/) that has rounds 1 to 7's data too; skipped without it.

- head: five banks at most, 1F80h-1FFFh free for the MT, no record across a bank or a hole, every record's keys in the store, every number a record's;
- shared: what round 7 has too keeps its number (the bar round 5's), the enemies' types their records' places, the palette banks 1 to 3 their colours;
- objects: the round's own numbers stand clear of one another and of the holes, each with a record; the turret has its second set in bank 1;
- store: no cell twice, every one of them in a store; the robots' and the shutters' rows are nobody's; of the other rounds' pages only the four named;
- streams: they unpack to the raw files and fit the ROM's window, 45 KB in all; maps8.bin is one bank;
- layers: no name past its patterns, the ring of 64 rows, each layer's patterns on its own rows;
- grid: the beams and the spikes stand on the grid of names, none over another, frame 0 empty; apart: none of them is in the window while the robots'
  layer holds, nor a robot while the walk's does;
- robots: every picture drawn in both facings and in a hit; the one that is hit is green all over, the other keeps every dot;
- fight: bank 3's two runs, theirs and the walk's; the solids drawn beside them wear no entry of it;
- scenes: nothing on the screen changes at the two cuts, the three sets do differ, the top floor's stripes are yellow, and bank 1's four entries go where the blank and MID write them;
- bands: what MID and LOW write, the blank puts back; the icon's two blues in bank 1; RoboCop's map for the top lines.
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
for p in ("tools", "tests", "tools/v9k/oc3"):
    sys.path.insert(0, str(ROOT / p))
import zx0  # noqa: E402
from test_jy3 import BANK, Head, asm, equates, swaps  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G4, G5, G7, G8 = BUILD / "game4", BUILD / "game3", BUILD / "r7", BUILD / "r8"
SHARED7 = ("ROBO3", "BLAST", "SPARK", "SOL", "MARK", "W2", "FBF2", "W3", "FB", "FBF", "ROBOT", "RFIRE", "BOMB", "TURRET", "SHELL", "LOB", "LOBF")
OWN = {"CAGE": 1, "EDFL": 12, "TURTOP": 7, "SOLF": 16, "ROBTOP": 9}
TYPES = (1, 2, 0xE, 0xF, 0x1D, 0x2B)
WINDOW = 16384                                  # a stream's most: the ROM's window
# where the arcade has them (oc1's arcade.md): the beams' and the spikes' places; the robots' reach in the fight
BEAMS = [(x, 1135) for x in (535, 567, 599)] + [(x, 1007) for x in (311, 343, 375)]
SPIKES = [(x, 1247) for x in (535, 551, 567, 663, 679, 695)]
ROBOTS = ((0, 591, 735), (1, 287, 431))         # which, the least and the greatest x; both at y 480
CUT, TOP = 900, 329                             # the scenes' cuts, the camera's y


class Round8:
    """A folder of the round's data, read as the engine reads it (v9pic8.Data) and by the other rounds' tests' ways."""

    def __init__(self, g):
        import v9pic8
        self.g = Path(g)
        self.d = v9pic8.Data(g)
        self.js, self.e, self.o = self.d.js, self.d.e, equates(self.g / "v9k8.inc")
        self.inc, self.raw = self.d.inc, self.d.h
        self.h = Head(self.raw, self.e)
        self.holes = [tuple(q) for q in self.js["holes"]]
        self.ent = [0xFFFF if any(a <= i < b for a, b in self.holes) else v for i, v in enumerate(self.h.ent)]
        self.w = lambda label: asm(self.inc, label)

    def play(self, b, i):
        """An entry's colour in the walk's first scene: the head's palettes."""
        return tuple(self.raw[self.e["V9_PAL"] + 48 * b + 3 * i:][:3])

    def picture(self, cx, cy, **more):
        return self.d.draw(dict({"cam": [cx, cy], "objs": [], "owners": [], "behind": [], "grid": [], "robots": [], "fight": False, "blink": 1}, **more), hud=False)

    def sets(self):
        """{name: (first number, how many)} of v9k8.inc's objects and of the enemies' types."""
        out = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^N8_(\w+):\s+equ (\d+)\s+; (\d+): ", self.inc, re.M)}
        out.update({t: (v["entab"], v["frames"] * 6 * v["sets"]) for t, v in self.js["types"].items()})
        return out


def robot(which, x, face=0, hit=0, body=1):
    return [which, x, 480, face, body, 1 if which else -1, (0, 0, 3, 6, 6, 0, 3, 6, 6)[body] if which else 0, hit]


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
    e7, o7, o5 = equates(G7 / "v9k.inc"), equates(G7 / "v9k7.inc"), equates(G5 / "v9k3.inc")
    for k in SHARED7:
        t.assertEqual(r.o["N8_" + k], o7["N7_" + k], k)
    t.assertEqual((r.o["N8_BAR"], r.o["N8_EXPL"], r.e["V9_MAP"]), (o5["N3_BAR"], o7["N7_EXPL"], 6))
    for k in ("EB", "SH", "GR", "EBD", "EBF", "W1"):
        t.assertEqual(r.e[f"V9_{k}_BASE"], e7[f"V9_{k}_BASE"], k)
        t.assertNotEqual(r.ent[r.e[f"V9_{k}_BASE"]], 0xFFFF, k)
    for k in ("V9_ROBOG", "V9_BODYG", "V9_PAL", "V9_SW_BLANK", "V9_SW_MID", "V9_SW_LOW", "V9_SW_CAR", "V9_BL_LOW", "V9_LT_D1", "V9_ROBO", "V9_BODY", "V9_ETYPE", "V9_KA1", "V9_KB1"):
        t.assertEqual(r.e[k], e7[k], k)
    h7, at = (G7 / "v9h.bin").read_bytes(), r.e["V9_PAL"] + 48
    t.assertEqual(r.raw[at:at + 144], h7[at:at + 144])                              # banks 1 to 3 (bank 1's four by scene: the records')
    at = r.e["V9_ETYPE"]
    on = [k for k in range(64) if r.raw[at + 4 * k + 3] & 0x80]
    t.assertEqual(on, list(TYPES))
    for k in on:
        t.assertEqual(r.raw[at + 4 * k:at + 4 * k + 4], h7[at + 4 * k:at + 4 * k + 4], k)
    t.assertEqual(r.w("N8_GMAP1"), asm((G7 / "v9k7.inc").read_text(), "N7_GMAP1"))


def check_objects(t, r):
    sets = r.sets()
    for k, n in OWN.items():
        t.assertEqual(sets[k][1], n, k)
        t.assertNotIn(0xFFFF, r.ent[sets[k][0]:sets[k][0] + n], k)
    spans = sorted(v for k, v in sets.items() if k != "EXPL")
    t.assertTrue(all(a + n <= b for (a, n), (b, _) in zip(spans, spans[1:])))
    t.assertLessEqual(spans[-1][0] + spans[-1][1], r.js["entab"])
    t.assertFalse([k for k, (a, n) in sets.items() if any(a < y and x < a + n for x, y in r.holes)])
    for i in range(7):                                                              # a turret: one piece, at one place in both sets, bank 2 and bank 1
        (p, b, f, x, y), (p1, b1, f1, x1, y1) = (r.d.rec(r.d.number(r.o[k] + i))[0] for k in ("N8_TURRET", "N8_TURTOP"))
        t.assertEqual((b, b1, (f, x, y)), (2, 1, (f1, x1, y1)), i)
    for i in range(9):                                                              # a dome robot: the same dots in both sets, but for the entries of the
        for q, q1 in zip(*(r.d.rec(r.d.number(r.o[k] + i)) for k in ("N8_ROBOT", "N8_ROBTOP")), strict=True):          # weapon's icon (HUD, part 1)
            c, c1 = r.d.cell(q[0]), r.d.cell(q1[0])
            t.assertEqual((q[1:], q[1]), (q1[1:], 1), i)
            t.assertEqual(set(c1[c != c1].tolist()) | {2}, {2}, i)
            t.assertTrue(set(c[c != c1].tolist()) <= {r.o["N8_ICP14"], r.o["N8_ICP15"]} and not {r.o["N8_ICP14"], r.o["N8_ICP15"]} & set(c1[c1 > 0].tolist()), i)
    types = {5} | {int(q[1]) for q in (ln.split() for ln in (BUILD.parent / "conv/m27/stage6.solids").read_text().splitlines()) if q[0] == "obj" and q[6] in "01"}
    t.assertEqual(types, {0, 1, 2, 3, 5, 11})                                       # (5 the sniper's rifle, which msx/far10.asm x_rfly lays)
    for i in range(16):                                                             # the solids: one that round 8 has shows its own picture
        a = r.ent[r.o["N8_SOL"] + i]
        t.assertEqual(a == r.ent[r.o["N8_SOL"] + 11], i in (4, 11, 12, 14, 15), i)
        t.assertFalse(i in (4, 12, 14, 15) and i in types, i)


def check_store(t, r):
    ids = [v for v in r.h.stk if v != 0xFFFF]
    t.assertEqual(len(ids), len(set(ids)))
    empty = [*range(176, 1088), *range(1328, 1456)]                                 # A's rows 39-95 (the robots' patterns), B's 18-25 (the shutters')
    t.assertEqual([i for i in empty if r.h.stk[i] != 0xFFFF], [])
    t.assertTrue(all(v >> 2 in r.d.store for v in ids))
    pages = {((v >> 2) - 4096) // 127 for v in ids if v >> 2 >= 4096}
    t.assertEqual(pages, {1, 2, 3, 7, 9, 10})
    t.assertEqual(r.js["cells"]["first_id"], 4096 + 127 * 9)


def check_streams(t, r):
    cells = (r.g / "cells8.bin").read_bytes()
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
        t.assertTrue(all((r.g / s["file"]).stat().st_size <= WINDOW and s["raw"] <= WINDOW - 128 for s in d["streams"]))
        total += sum((r.g / s["file"]).stat().st_size for s in d["streams"])
    t.assertTrue(all(s["raw"] <= WINDOW - 1024 for s in r.js["patterns"]["rob8"]["streams"]))         # (1 KB of the segment is left to make the other blocks in)
    z = (r.g / "rob8n.zx0").read_bytes()
    t.assertEqual(zx0.unpack(z), (r.g / "rob8n.bin").read_bytes())
    t.assertLessEqual(total + len(z), 45 * 1024)
    maps = (r.g / "maps8.bin").read_bytes()                                         # one bank, 64 bytes 0, then its parts where the names say
    t.assertTrue(len(maps) <= BANK and not any(maps[:64]))
    for k, f in (("SMAP", "scen8map"), ("STILE", "scen8tile")):
        part, at = (r.g / f"{f}.bin").read_bytes(), r.o["N8M_" + k]
        t.assertEqual(maps[at:at + len(part)], part, f)


def check_layers(t, r):
    import numpy as np
    o, n = r.o, {k: v["patterns"] for k, v in r.js["patterns"].items()}
    t.assertEqual(r.d.names.shape, (128, 64))
    t.assertTrue(r.d.names.max() < n["scen8"] == o["N8_SPATS"] <= 640)               # layer B's rows 0-9
    t.assertEqual((r.e["V9_SCROLL_Y"], o["N8_SROW0"]), ((1008 + 36) & 511, 32))       # the walk begins at the ground floor
    t.assertFalse(r.d.vram["A"][0].any() or r.d.vram["B"][0].any())                  # pattern 0: nothing in A, the backdrop's black in B
    grid = max(int(v[0].max()) for v in r.d.grid.values())
    t.assertTrue(0 < grid < n["walk8"] <= 64)
    names = np.array([r.d.robot_name(b, k) for b in range(4) for k in range(1, n["rob8"] + 1)])
    t.assertEqual(len(set(names.tolist())), 4 * n["rob8"])                           # four blocks, no number twice, none of the walk's
    t.assertGreaterEqual(int(names.min()), 64)
    t.assertTrue({int(v) for v in names >> 6} <= set(range(14)) | set(range(39, 96)))
    used = np.flatnonzero(r.d.vram["A"].any((1, 2))) >> 6
    t.assertTrue(set(used.tolist()) <= set(range(14)) | set(range(39, 96)))
    t.assertTrue(all(0 <= int(p.min()) and int(p.max()) <= n["rob8"] and (p > 0).any((1, 2)).all() for p in r.d.pics))
    t.assertEqual([p.shape for p in r.d.pics], [(8, 15, 15), (30, 14, 15)])


def check_grid(t, r):
    t.assertFalse(any(v[0][0].any() for v in r.d.grid.values()))                     # frame 0 wipes
    for kind, places in (("laser", BEAMS), ("spike", SPIKES)):
        for f in range(1, 6):
            for cy in (1008, 896, 768):
                near = [[kind, x, y, f] for x, y in places if cy + 36 <= y < cy + 300]
                q = r.d.table_a({"cam": [256, cy], "grid": near})                       # (asserts the grid, and no two in one place)
                t.assertEqual((q > 0).any(), bool(near), (kind, f, cy))
            names = r.d.grid[kind][0][f]
            t.assertTrue(all(r.d.vram["A"][int(v)].any() for v in names[names > 0]))
    t.assertGreater(int((r.picture(400, 1008, grid=[["spike", 551, 1247, 5]]).who == -1).sum()), 300)


def check_apart(t, r):
    """The walk's things and the robots never share the window: the camera's y tells whose layer A is (N8_FIGHT_CY)."""
    cy, o = r.o["N8_FIGHT_CY"], r.o
    low = cy - 1 + 36 + 212                                                         # the world's first line under every window of the fight
    for places, dy in ((BEAMS, o["N8_BEAMDY"]), (SPIKES, o["N8_SPIKEDY"])):
        t.assertGreaterEqual(min(y + dy for _, y in places), low + 100)
    for dy, rows in ((o["N8_R0DY"], o["N8_R0ROWS"]), (o["N8_R1DY"], o["N8_R1ROWS"])):
        t.assertLessEqual(480 + dy + 8 * rows, cy + 36 - 60)                        # a robot's last line is over the walk's highest window
    for c, on in ((cy - 1, True), (cy, False)):
        p = r.picture(300, c, fight=True, robots=[robot(1, 431)])
        t.assertEqual(r.d.fight(p.state), on)
    t.assertGreater(int((r.picture(300, 384, fight=True, robots=[robot(1, 431)]).who == -1).sum()), 500)       # (seen from 6F)


def check_robots(t, r):
    import numpy as np
    g = r.w("n8_rgreen")
    t.assertTrue(set(g[1:13]) <= {13, 14, 15} and len(set(g[1:13])) == 3 and g[0] == 0)
    for which, x0, x1 in ROBOTS:
        cx = max(256, min(512, (x0 + x1) // 2 - 128))
        for face in (0, 1):
            for body in range(1, 9):
                p = r.picture(cx, 256, fight=True, robots=[robot(which, (x0 + x1) // 2, face, 0, body)])
                him = p.who == -1
                t.assertGreater(int(him.sum()), 3000, (which, face, body))
                t.assertTrue(((p.ent[him] > 48) & (p.ent[him] <= 60)).all())
                q = r.picture(cx, 256, fight=True, robots=[robot(which, (x0 + x1) // 2, face, 1, body)])
                t.assertTrue(((q.who == -1) == him).all() and ((q.ent[him] > 60) & (q.ent[him] < 64)).all(), (which, face, body))
                c = q.rgb.astype(int)[him]
                t.assertTrue((c[:, 1] > 2 * np.maximum(c[:, 0], c[:, 2]) + 60).all())                          # green all over
    both = [robot(0, 607, 1), robot(1, 431)]                                        # one of them in its hit: the other keeps every dot
    a = r.picture(400, 256, fight=True, robots=both).rgb
    for k in (0, 1):
        q = [list(v) for v in both]
        q[k][7] = 1
        diff = (a != r.picture(400, 256, fight=True, robots=q).rgb).any(-1)
        alone = r.picture(400, 256, fight=True, robots=[both[k]]).who == -1
        t.assertGreater(int(diff.sum()), 2000)
        t.assertFalse((diff & ~alone).any(), k)
        t.assertTrue(diff[alone].all(), k)


def check_fight(t, r):
    o, blank = r.o, r.e["V9_SW_BLANK"]
    walk, his = r.w("n8_b3walk"), r.w("n8_b3robots")
    t.assertEqual((len(walk), len(his)), (45, 45))
    n = 3 * o["N8_B3N0"]
    t.assertEqual(bytes(walk), r.raw[blank + o["N8_B3AT0"]:][:n] + r.raw[blank + o["N8_B3AT1"]:][:45 - n])
    writes = dict(swaps(bytes(r.d.swram(1, True)), 0)[0])
    t.assertEqual([writes[3, e] for e in range(1, 16)], [tuple(his[3 * i:3 * i + 3]) for i in range(15)])
    t.assertEqual({k: v for k, v in writes.items() if k[0] != 3}, {k: v for k, v in swaps(bytes(r.d.swram(1, False)), 0)[0] if k[0] != 3})
    for i in range(16):                                                             # the solids: another record where bank 3 is in the walk's, else the same
        a, b = r.ent[o["N8_SOL"] + i], r.ent[o["N8_SOLF"] + i]
        if i in (2, 11):
            t.assertIn(3, {p[1] for p in r.d.rec(a)}, i)
            t.assertEqual({p[3:] for p in r.d.rec(a)}, {p[3:] for p in r.d.rec(b)}, i)
        else:
            t.assertEqual(a, b, i)
    for k, m in (("N8_SHELL", 16), ("N8_EDFL", 12), ("N8_LOB", 4), ("N8_LOBF", 8), ("N8_FB", 6), ("N8_FB", 54), ("N8_ROBOT", 9), ("N8_RFIRE", 4), ("N8_BOMB", 2), ("N8_TURRET", 7)):
        for i in range(m):
            t.assertNotIn(3, {p[1] for p in r.d.rec(r.d.number(o[k] + i))}, (k, i))     # what the fight shows wears no bank 3
    t.assertNotIn(3, {p[1] for i in (2, 11) for p in r.d.rec(r.ent[o["N8_SOLF"] + i])})


def check_scenes(t, r):
    t.assertEqual((r.o["N8_SCNCY"], r.o["N8_SCNCY2"], len(r.d.scenes)), (CUT, TOP, 3))
    t.assertEqual([r.d.scene([256, cy]) for cy in (1008, CUT, CUT - 1, TOP, TOP - 1, 256)], [0, 0, 1, 1, 2, 2])
    a, b, c = (q[2] for q in r.d.scenes)
    t.assertEqual([[e for e in range(16) if tuple(p[e]) != tuple(q[e])] for p, q in ((a, b), (b, c))], [[12], [9]])
    for q, u in zip((a, b, c), r.d.under):
        t.assertEqual([tuple(q[14]), tuple(q[15])], [tuple(v) for v in u])
    # the yellow of the stripes at the top floor's shaft: every pixel that the arcade has there, on that floor alone; under it the entry is the keypads'
    p, q = r.picture(256, TOP - 1), r.picture(256, TOP + 1)
    t.assertEqual([int((k.ent == 9).sum()) for k in (r.picture(256, 256), p, q)], [645, 6, 1])
    t.assertEqual([k.rgb[k.ent == 9][0].tolist() for k in (p, q)], [[90, 106, 0], [0, 156, 0]])
    t.assertTrue(c[9][2] == 0 and min(c[9][:2]) >= 11, c[9])
    real = r.d.scene
    try:
        for cy, two in [(y, (0, 1)) for y in range(CUT - 4, CUT + 5)] + [(TOP, (1, 2))]:
            for cx in (256, 384, 512):
                pics = []
                for k in two:
                    r.d.scene = lambda cam, k=k: k
                    pics.append(r.picture(cx, cy).rgb)
                t.assertEqual(int((pics[0] != pics[1]).any(-1).sum()), 0, (cx, cy))
    finally:
        r.d.scene = real
    n, w = 79, asm((r.g / "v9k_scenes.inc").read_text(), "scn_tab")
    rows = [w[n * i:n * i + n] for i in range(len(w) // n)]
    t.assertEqual({v for q in rows for v in q[20:34]}, {0})
    t.assertEqual({v for q in rows for v in q[2:] if not 0 <= v < 32}, set())
    # bank 1's four entries: a scene's bytes go where the blank's and MID's runs hold them
    at, four = r.w("n8_sc_b1at"), (4, 8, 13, 14)
    t.assertEqual((r.o["N8_SC_B1N"], len(at)), (4, 4))
    for s in (0, 1, 2):
        ram = bytes(r.d.swram(s))
        now = dict(swaps(ram, 0)[0])
        now.update(swaps(ram, r.e["V9_SW_MID"] - r.e["V9_SW_BLANK"])[0])               # (4 and 8: the icon's blues in the blank, their own with MID)
        t.assertEqual([now[1, e] for e in four], [tuple(int(v) for v in q) for q in r.d.four[s]], s)
        t.assertEqual([now[0, e] for e in range(1, 16)], [tuple(int(v) for v in r.d.scenes[s][2][e]) for e in range(1, 16)], s)


def check_bands(t, r):
    e = r.e
    blank, size = swaps(r.raw, e["V9_SW_BLANK"])
    t.assertEqual(e["V9_SW_BLANK"] + size, e["V9_SW_MID"])
    back = dict(blank)
    t.assertTrue({(0, i) for i in range(1, 16)} | {(3, i) for i in range(1, 16)} <= set(back))
    mid, size = swaps(r.raw, e["V9_SW_MID"])
    t.assertLessEqual(e["V9_SW_MID"] + size, e["V9_SW_LOW"])
    t.assertEqual({b for (b, _), _ in mid}, {1, 2})                                    # bank 0 is the scenery's whole on this round
    borrowed = {k for k, c in blank if k[0] in (1, 2) and c != r.play(*k)}
    t.assertTrue(borrowed <= {k for k, _ in mid}, borrowed)
    t.assertTrue(all(c == r.play(*k) for k, c in mid), mid)                             # MID puts back the play's colours (scene 0's)
    t.assertEqual((r.o["N8_BL_MID"], len(mid)), (32, 13))
    old = dict(swaps((G7 / "v9h.bin").read_bytes(), equates(G7 / "v9k.inc")["V9_SW_BLANK"])[0])
    t.assertEqual([back[1, r.o["N8_ICP14"]], back[1, r.o["N8_ICP15"]]], [old[0, 14], old[0, 15]])           # the icon's two blues, in bank 1 here
    t.assertEqual([k[1] for k, _ in mid if k[0] == 1], [r.o["N8_ICP14"], r.o["N8_ICP15"]])
    low = (r.g / "r8low.inc").read_text()
    t.assertEqual((asm(low, "r8low_pb"), len(r.d.low_runs)), ([2, 1, 3, 3, 2, 1], 3))
    t.assertEqual([r.e["V9_HPB2"], r.e["V9_HPB3"]], asm(low, "r8low_pb")[:2])
    for run in r.d.low_runs:
        for b, i, cols in run:
            for k, c in enumerate(cols):
                t.assertTrue((b, i + k) in back or tuple(c) == r.play(b, i + k), (b, i + k))           # put back, or never changed
    t.assertEqual(r.raw[e["V9_SW_LOW"]:][:66], bytes((asm(low, "r8low_lF") + [0] * 66)[:66]))        # the head holds the walk's
    for name in ("V9_SW_CAR", "V9_SW_LT"):                                                             # no car, no light: runs that change nothing
        t.assertTrue(all(c == r.play(*k) for k, c in swaps(r.raw, e[name])[0]), name)
    at = e["V9_TCOL"]                                                                                 # TIME's pen, which the code turns red
    t.assertEqual(tuple(r.raw[e["V9_SW_BLANK"] + at - 1:e["V9_SW_BLANK"] + at + 2]), (28, 28, 0))
    m = r.w("N8_TMAP")
    t.assertEqual((len(m), m[0], min(m[1:]) > 0, max(m) < 16, r.o["N8_TMAP_Y"]), (16, 0, True, True, 44))


CHECKS = {k[6:]: v for k, v in list(globals().items()) if k.startswith("check_")}


@unittest.skipUnless(all((g / f).exists() for g, f in ((G8, "v9r8.json"), (G7, "v9r7.json"), (G5, "v9game3.json"), (G4, "v9game4.json"))),
                     "no build/v9k/r8 (make -f Makefile -f tools/v9k/r8pic.mk v9r8)")
class Data8(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Round8(G8)

    def test_the_checks_notice(self):
        """A copy of the data with one value changed for each check, which must fail on it."""
        r, e, o = self.r, self.r.e, self.r.o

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

        ent = BANK * e["V9_ENTAB_B"]
        row = re.search(r"scn_tab:\n(?:.*\n){6}(?:.*\n){4}\s+db \d+,", (G8 / "v9k_scenes.inc").read_text())[0]      # to scene 1's entry 1's red
        green = re.search(r"^n8_rgreen:.*$", r.inc, re.M)[0]
        wrong = {"head": word("v9h.bin", BANK * e["V9_STK_B"], 0xFFFF),
                 "shared": text("v9k8.inc", f"N8_W2:          equ {o['N8_W2']}", f"N8_W2:          equ {o['N8_W2'] + 1}"),
                 "objects": text("v9k8.inc", f"N8_EDFL:        equ {o['N8_EDFL']}", f"N8_EDFL:        equ {o['N8_EDFL'] + 1}"),
                 "store": word("v9h.bin", BANK * e["V9_STK_B"] + 2, r.h.stk[0]),
                 "streams": word("maps8.bin", o["N8M_STILE"] + 8, struct.unpack_from("<H", r.d.maps, o["N8M_STILE"] + 8)[0] + 1),
                 "layers": word("maps8.bin", o["N8M_STILE"] + 8, o["N8_SPATS"]),
                 "grid": text("v9k8.inc", "N8_SPIKEDX:     equ -7", "N8_SPIKEDX:     equ -6"),
                 "apart": text("v9k8.inc", f"N8_FIGHT_CY:    equ {o['N8_FIGHT_CY']}", "N8_FIGHT_CY:    equ 700"),
                 "robots": text("v9k8.inc", green, green.replace("db 0,15,", "db 0,12,")),
                 "fight": word("v9h.bin", ent + 2 * (o["N8_SOLF"] + 11), r.h.ent[o["N8_SOL"] + 11]),
                 "scenes": text("v9k_scenes.inc", row, row[:row.rindex(" ")] + " 9,"),
                 "bands": word("v9h.bin", e["V9_SW_MID"] + 3, 0x0101)}
        self.assertEqual(set(wrong), set(CHECKS))
        more = [("objects", word("v9h.bin", ent + 2 * (o["N8_ROBTOP"] + 8), r.h.ent[o["N8_ROBOT"] + 8])),           # (a robot that keeps the icon's entry;
                ("objects", word("v9h.bin", ent + 2 * (o["N8_SOL"] + 2), r.h.ent[o["N8_SOL"] + 11]))]                # a can shown as a crate)
        for i, (k, do) in enumerate([*wrong.items(), *more]):
            with self.subTest(k, i=i), tempfile.TemporaryDirectory() as tmp:
                g = Path(tmp) / "r8"
                shutil.copytree(G8, g)
                do(g)
                with self.assertRaises(AssertionError):
                    CHECKS[k](self, Round8(g))


for _k, _f in CHECKS.items():
    setattr(Data8, "test_" + _k, lambda self, f=_f: f(self, self.r))


if __name__ == "__main__":
    unittest.main()
