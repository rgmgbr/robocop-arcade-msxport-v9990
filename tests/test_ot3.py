"""Step ot3: round 9's data for the V9990 (build/v9k/r9, `make -f Makefile -f tools/v9k/r9pic.mk v9r9`) keeps the form the drawing steps read:
build/archive/ot3/format.md. With a build tree (BUILD, else build/) that has rounds 1 to 8's data too; skipped without it.

- head: two banks behind round 8's five, each part of them clear of the others, 1F80h-1FFFh of the first free for the MT; by the reader's sums every
  number a record's, no record across a bank, every record's keys in the store;
- shared: what round 8 has too keeps its number and its dots, the palette banks 1 to 3 and the bands' runs their places; the types' rows;
- objects: the round's own numbers stand clear of one another, each with a record; nobody's flash wears a bank that has no map;
- men: a thug's pictures, by his suit, his gun and his frame, and the flame's by its direction cover the arcade's own dots (with the arcade's set in build/arcade): what no
  recording shows but the rules can ask for too (ot2b: thrown by RoboCop's fist, in the air over a crate, the flame down across); thrown he keeps his suit;
- store: the places of round 8's, nobody's rows empty, of the other rounds' pages only the three named;
- streams: they unpack to the raw files and fit the ROM's window, 40 KB in all; the walk's patterns are round 8's to the byte;
- layers: no name past its patterns, the top row's front whole in the copy that layer A has, the panes its only holes, each pattern on its own rows;
- grid: the beams and the spike stand on the grid of names;
- cages: a lift's cage in layer A and as a sprite are one picture, dot for dot, in each of its four places on the grid, in entries that no band and no scene
  changes there; apart: no two things of the shaft's ever want the same names while both are in the window, none of them stands on the fight's rows;
- robot: every picture drawn in both facings and in a hit, on the lines and columns of its box, the pod with it;
- fight: bank 3's four owners, 45 bytes each; what stands beside the robot wears no entry of it;
- hands: layers A and B change places with the same picture before and after, whatever row of names is reached;
- scenes: nothing on the screen changes at the three cuts, the sets do differ, their records go where the blank and MID write them;
- pens: the black ones that a window in motion shows; bands: what MID and LOW write, the blank puts back;
- talk: the box in the window, every letter of its lines there, black and two whites.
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
for p in ("tools", "tests", "tools/v9k/ot3"):
    sys.path.insert(0, str(ROOT / p))
import zx0  # noqa: E402
from test_jy3 import BANK, asm, equates, swaps  # noqa: E402

BUILD = Path(os.environ.get("BUILD") or ROOT / "build") / "v9k"
G3, G4, G7, G8, G9 = BUILD / "game3", BUILD / "game4", BUILD / "r7", BUILD / "r8", BUILD / "r9"
SHARED8 = ("ROBO3", "BLAST", "SPARK", "MARK", "BAR", "W2", "W3", "ROBOT", "RFIRE", "BOMB", "TURRET", "SHELL", "LOB", "LOBF", "EDFL", "TURTOP", "ROBTOP")
OWN = {"T01": 192, "T02": 96, "SOL": 16, "MISSILE": 32, "KID": 42, "PRES": 36, "TANK1": 24, "TANK8": 24, "FLAME": 54, "CAGE": 1}
TYPES = {0x01: 0xD1, 0x02: 0xD1, 0x0E: 0x80, 0x1D: 0xA1, 0x27: 0xA0, 0x28: 0x80}         # on, and how their flash is made
WINDOW = 16384                                  # a stream's most: the ROM's window
# where the arcade has them (ot1's arcade.md): the beams' and the spike's places; the robot's in the fight, its y
BEAMS = [(x, y) for y in (1647, 1391, 623) for x in (391, 423, 455)]
SPIKES = [(343, 1263)]
LIFTS = ((480, 1656, 1768), (288, 1528, 1656), (480, 1400, 1528), (288, 1272, 1400), (384, 760, 1272), (480, 632, 760), (288, 488, 632))      # a lift's x, its highest and its lowest y
ROBOT_X, ROBOT_Y = (624, 832), 479
PANES = range(579, 820, 48)                     # the six windows' left edges: 45 dots wide, y 320-479
CUTS = (388, 320, 640)                          # the scenes' cuts: the camera's y in the shaft, then its x on the top row
ROW = 256                                       # the camera's y there
LINES = ((10, 5, "(Nice shooting son !"), (11, 6, "What's your name?)"), (10, 5, "(Murphy, Alex Murphy!!)"), (7, 11, "STAGE BONUS"), (9, 3, "RESCUE PRESIDENT - 100000"),
         (11, 8, "STAGE CLEAR - 70000"), (13, 10, "ALL CLEAR - 100000"))               # the talk's: the arcade's row and column


def code(c):
    """A character's number in the arcade's text layer: the small letters from 90h on, the quotation marks 5Bh and 5Dh."""
    return ord(c) - 0x61 + 0x90 if c.islower() else {"(": 0x5B, ")": 0x5D}.get(c, ord(c))


class Round9:
    """A folder of the round's data, read as the engine reads it (v9pic9.Data) and by the other rounds' tests' ways."""

    def __init__(self, g):
        import v9pic9
        self.g = Path(g)
        self.d = v9pic9.Data(g)
        self.js, self.e, self.o = self.d.js, self.d.e, equates(self.g / "v9k9.inc")
        self.inc, self.raw = self.d.inc, (self.g / "v9h.bin").read_bytes()
        self.w = lambda label: asm(self.inc, label)
        self.news = range(self.o["N9_REC0"], self.o["N9_REC0"] + self.js["records"] - self.js["of_round_8"])

    def play(self, b, i):
        """An entry's colour in the walk's first scene: the head's palettes."""
        return tuple(self.raw[self.e["V9_PAL"] + 48 * b + 3 * i:][:3])

    def picture(self, place, cx, cy, **more):
        base = {"cam": [cx, cy], "objs": [], "owners": [], "behind": [], "grid": [], "robots": [], "place": place, "men": False, "box": False, "talk": None, "blink": 1}
        return self.d.draw(dict(base, **more), hud=False)

    def sets(self):
        """{name: (first number, how many)} of v9k9.inc's objects."""
        return {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^N9_(\w+):\s+equ (\d+)\s+; (\d+): ", self.inc, re.M)}

    def places(self, n):
        """The bytes of a new record in V9H9: (its bank, from, to)."""
        b, a = struct.unpack_from("<BH", self.raw, 3 * (n - 8192))
        a -= 0x8000
        return b - 5, a, a + 1 + 4 * self.raw[BANK * (b - 5) + a] if 5 <= b < 7 and 0 <= a < BANK else -1


def robot(x, face=0, hit=0, body=1, gun=1, bob=None):
    return [1, x, ROBOT_Y, face, body, gun, (0, 0, 3, 6, 6, 0, 3, 6, 6)[body] if bob is None else bob, hit]


def check_head(t, r):
    e, o, at = r.e, r.o, r.js["head_at"]
    t.assertEqual(len(r.raw), 2 * BANK)
    t.assertEqual([e["V9_ENTAB_B"], e["V9_INDEX_B"], e["V9_STK_B"], o["N9_RECB"], o["N9_SCN"], e["V9_ETYPE"]], [252, 253, 1, 251, 5920, 2060])
    t.assertEqual((o["N9_REC0"], o["N9_ENT0"]), (8192 + 193, 16384 + 513))
    t.assertIn(r.raw[0x1F80:0x1F82], (bytes(2), b"MT"))                             # (tools/v9k/m2d/v9mt.py writes its MT there)
    spans = [(0, 0, at["index"], "palette and swaps"), (0, at["index"], at["index"] + 3 * len(r.news), "index"),
             (0, at["entries"], at["entries"] + 2 * r.js["new_entries"], "entries"), (0, e["V9_ETYPE"], e["V9_ETYPE"] + 256, "types"),
             (0, o["N9M_SMAP"], o["N9M_TILE"] + 8 * o["N9_TILES"], "maps"), (0, 0x1F80, BANK, "MT"), (1, 0, 2 * e["V9_NKEY"], "keys"), (1, o["N9_SCN"], o["N9_SCN"] + 80 * 4, "scenes")]
    t.assertEqual((at["index"], at["entries"]), (3 * (o["N9_REC0"] - 8192), 2 * (o["N9_ENT0"] - 16384)))
    spans += [(*r.places(n), n) for n in r.news]
    t.assertTrue(all(b in (0, 1) and 0 <= x < y <= BANK for b, x, y, _ in spans), [q for q in spans if q[2] < 0])
    spans.sort(key=lambda q: q[:3])
    t.assertEqual([(p, q) for p, q in zip(spans, spans[1:]) if p[0] == q[0] and p[2] > q[1]], [])
    size, recs = r.js["of_round_8"], {*range(r.js["of_round_8"]), *r.news}
    ent = [r.d.word(r.d.site(e["V9_ENTAB_B"], 2 * n)) for n in (*range(o["N9_ENT0"], o["N9_ENT0"] + r.js["new_entries"]),)]
    t.assertEqual([v for v in ent if v != 0xFFFF and v not in recs], [])
    t.assertTrue(set(r.news) <= set(ent))                                           # no new record that no entry has
    t.assertTrue(any(v < size for v in ent))
    bad = [(n, p) for n in set(ent) - {0xFFFF} for p in r.d.rec(n) if p[0] >= len(r.d.stk) or r.d.stk[p[0]] == 0xFFFF]
    t.assertEqual(bad, [])


def check_shared(t, r):
    import v9pic8
    e8, o8, h8 = equates(G8 / "v9k.inc"), equates(G8 / "v9k8.inc"), (G8 / "v9h.bin").read_bytes()
    for k in SHARED8:
        t.assertEqual(r.o["N9_" + k], o8["N8_" + k], k)
    for k in ("EB", "SH", "GR", "EBD", "EBF", "W1"):
        t.assertEqual(r.e[f"V9_{k}_BASE"], e8[f"V9_{k}_BASE"], k)
        t.assertTrue(r.d.known(r.e[f"V9_{k}_BASE"]), k)
    for k in ("V9_ROBOG", "V9_BODYG", "V9_PAL", "V9_SW_BLANK", "V9_SW_MID", "V9_SW_LOW", "V9_SW_CAR", "V9_BL_LOW", "V9_LT_D1", "V9_ROBO", "V9_BODY", "V9_KA1", "V9_KB1", "V9_NKEY"):
        t.assertEqual(r.e[k], e8[k], k)
    for k in ("ICP14", "ICP15", "BL_MID", "TMAP_Y", "TUR_Y0", "TUR_Y1", "ROB_Y0", "B3N0", "B3AT0", "B3AT1", "SC_MIDAT", "RB0", "RBLK", "RSKIP", "RSPLIT", "SROW0"):
        t.assertEqual(r.o["N9_" + k], o8["N8_" + k], k)
    t.assertEqual(r.e["V9_MAP"], 7)
    at = r.e["V9_PAL"] + 48
    a, b = bytearray(r.raw[at:at + 144]), bytearray(h8[at:at + 144])
    for i in (4, 8, 13, 14):                                                        # (bank 1's four by scene: the records')
        a[3 * i:3 * i + 3] = b[3 * i:3 * i + 3] = bytes(3)
    t.assertEqual(a, b)
    on = {k: r.raw[r.e["V9_ETYPE"] + 4 * k:][:4] for k in range(64) if r.raw[r.e["V9_ETYPE"] + 4 * k + 3] & 0x80}
    t.assertEqual({k: v[3] for k, v in on.items()}, TYPES)
    for k in (0x0E, 0x1D):
        t.assertEqual(on[k], h8[e8["V9_ETYPE"] + 4 * k:][:4], k)
    for k, n, f in ((1, "T01", 16), (2, "T02", 4), (0x27, "KID", 7), (0x28, "PRES", 6)):
        t.assertEqual((struct.unpack_from("<H", on[k])[0], on[k][2]), (r.o["N9_" + n], f), k)
    old = v9pic8.Data(G8)                                                           # a picture of round 8's: the same dots at the same places
    for n in [*range(r.o["N9_ROBO3"], r.o["N9_ROBO3"] + 110), *range(r.o["N9_BAR"], r.o["N9_BAR"] + 6), *range(r.o["N9_ROBOT"], r.o["N9_ROBOT"] + 9),
              *range(r.o["N9_TURRET"], r.o["N9_TURRET"] + 7), *range(r.o["N9_SHELL"], r.o["N9_SHELL"] + 16), *range(r.o["N9_EDFL"], r.o["N9_EDFL"] + 12),
              *(f"ROBO+{i}" for i in range(0, 396, 3)), *(f"BODY+{i}" for i in range(0, 84, 5))]:
        try:
            a, b = old.number(n), r.d.number(n)
        except AssertionError:
            continue
        t.assertEqual(a, b, n)
        for p, q in zip(old.rec(a), r.d.rec(b), strict=True):
            x, y = old.cell(p[0]), r.d.cell(q[0])
            t.assertEqual((p, (x == y).all()), (q, True), n)


def check_objects(t, r):
    sets = r.sets()
    for k, n in OWN.items():
        t.assertEqual(sets[k][1], n, k)
        a = sets[k][0]
        never = {"FLAME": [i for i in range(54) if i // 6 % 2], "SOL": (5, 6, *range(10, 16))}.get(k, ())         # (the flame flies level, straight down or between the two)
        t.assertEqual([i for i in range(n) if not r.d.known(a + i)], [*never], k)
    spans = sorted(v for k, v in sets.items())
    t.assertTrue(all(a + n <= b for (a, n), (b, _) in zip(spans, spans[1:])))
    t.assertEqual(spans[-1][0] + spans[-1][1], r.o["N9_ENT0"] + r.js["new_entries"])
    banks = {k: {p[1] for i in range(sets[k][1]) if r.d.known(sets[k][0] + i) for p in r.d.rec(r.d.number(sets[k][0] + i))} for k in ("KID", "PRES", "MISSILE", "FLAME", "TANK1", "TANK8")}
    t.assertTrue(banks["KID"] <= {1, 3} and banks["PRES"] <= {1, 3} and 3 in banks["KID"] & banks["PRES"], banks)       # the men: bank 3's clothes, bank 1's skin
    t.assertFalse(3 in banks["MISSILE"], banks)                                     # (it flies beside the robot, whose bank that is)
    a = sets["KID"][0]                                                              # looking left is another picture than looking right
    t.assertTrue(all(r.d.rec(r.d.number(a + i)) != r.d.rec(r.d.number(a + i + 1)) for i in range(0, 42, 2)))
    for i in range(8):                                                              # the missile's launch flash: the lob's own four pictures
        t.assertTrue(r.d.known(r.o["N9_LOBF"] + i), i)
    f = BUILD.parent / "conv/m27/stage7.solids"                                     # the round's own list: the pickups, the crates and what is in them
    if f.exists():
        types = {int(q[1]) for q in (ln.split() for ln in f.read_text().splitlines()) if q[0] == "obj" and q[6] in "01"}
        t.assertEqual(types, {0, 1, 2, 3, 4, 7, 8, 9})
        t.assertEqual([i for i in types if not r.d.known(r.o["N9_SOL"] + i)], [])


def check_store(t, r):
    old = struct.unpack_from(f"<{r.e['V9_NKEY']}H", (G8 / "v9h.bin").read_bytes(), BANK * equates(G8 / "v9k.inc")["V9_STK_B"])
    ids = {i: v for i, v in enumerate(r.d.stk) if v != 0xFFFF}
    empty = [*range(176, 1088), *range(1328, 1456)]                                 # A's rows 39-95 (the robots' patterns), B's 18-25 (the shutters')
    t.assertEqual([i for i in empty if i in ids or old[i] != 0xFFFF], [])
    t.assertTrue(all(v >> 2 in r.d.store for v in ids.values()))
    t.assertEqual(len(ids), r.js["keys"]["kept places"] + r.js["keys"]["new keys"])
    t.assertEqual(r.js["cells"]["first_id"], 4096 + 127 * 11)
    pages = {((v >> 2) - 4096) // 127 for v in ids.values() if v >> 2 >= 4096}
    t.assertEqual(pages, {7, 8, 9, 11, 12})
    own = {v >> 2 for v in ids.values() if v >> 2 >= r.js["cells"]["first_id"]}
    t.assertEqual(own, set(range(r.js["cells"]["first_id"], r.js["cells"]["first_id"] + r.js["cells"]["own"])))         # every cell of the streams is used


def check_streams(t, r):
    cells = (r.g / "cells9.bin").read_bytes()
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
        t.assertTrue(all((r.g / s["file"]).stat().st_size <= WINDOW and s["raw"] <= WINDOW - 2048 for s in d["streams"]))
        total += sum((r.g / s["file"]).stat().st_size for s in d["streams"]) if name != "walk9" else 0
    t.assertEqual((r.g / "walk9_0.zx0").read_bytes(), (G8 / "walk8_0.zx0").read_bytes())
    z = (r.g / "rob9n.zx0").read_bytes()
    t.assertEqual(zx0.unpack(z), (r.g / "rob9n.bin").read_bytes())
    t.assertEqual(total + len(z), r.js["packed"]["streams"])
    t.assertLessEqual(total + len(z), 40 * 1024)


def check_layers(t, r):
    import numpy as np
    o, d = r.o, r.d
    t.assertTrue(o["N9_SPATS"] == r.js["patterns"]["scen9"]["patterns"] <= 640)      # layer B's rows 0-9
    t.assertEqual([p.shape for p in (d.shaft, *d.row, d.city, d.pic, d.city33)], [(192, 32), (28, 32), (28, 32), (28, 32), (20, 32), (28, 32), (20,)])
    t.assertTrue(all(0 <= int(p.min()) and int(p.max()) < o["N9_SPATS"] for p in (d.shaft, *d.row, d.city, d.pic, d.city33)))
    t.assertEqual((r.e["V9_SCROLL_Y"], r.e["V9_SCROLL_YB"]), ((1520 + 36) & 511,) * 2)                   # the round begins with the camera at y 1520
    a, b = d.vram["A"], d.vram["B"]
    t.assertFalse(a[0].any() or b[0].any() or a[o["N9_AROW"]].any())                 # pattern 0: nothing in A, the backdrop's black in B, a pane in the front
    front = np.concatenate([p[:27].ravel() for p in d.row])
    t.assertLess(int(front.max()), o["N9_AROWN"])                                    # the front is whole in layer A's copy
    hole = np.concatenate([(a[o["N9_AROW"] + p[:27]] == 0).transpose(0, 2, 1, 3).reshape(216, 256) for p in d.row], 1)         # and its only holes are the six panes
    panes = np.zeros_like(hole)
    for x in PANES:
        panes[320 - 288:480 - 288, x - 256:x - 256 + 45] = True
    t.assertFalse((hole & ~panes).any())
    t.assertTrue(all(hole[:, x - 256:x - 256 + 45].sum() > 6000 for x in PANES))
    t.assertFalse((d.pic[:27] == 0).any() or (d.city == 0).any() or (d.city33 == 0).any())
    used = {k: set((np.flatnonzero(v.any((1, 2))) >> 6).tolist()) for k, v in d.vram.items()}
    t.assertTrue(used["A"] <= {0, *range(1, 14), *range(39, 64), *range(64, 71), *range(78, 82)}, used["A"])      # none on the shutters', the store's, the slots'
    t.assertTrue(used["B"] <= set(range(10)), used["B"])
    names = [d.robot_name(f, k) for f in (0, 1) for k in (*range(1, o["N9_RBLK"] + 1), *range(o["N9_PODN"] + 1, o["N9_PODN"] + 1 + o["N9_PODS"]))]
    t.assertEqual(len(set(names)), len(names))
    t.assertGreaterEqual(min(names), 64)
    t.assertTrue(all(0 <= int(p.min()) and int(p.max()) <= o["N9_PODN"] + o["N9_PODS"] and (p > o["N9_PODN"]).any() for p in d.pics))
    gap = [int(v) for p in d.pics for v in np.unique(p) if o["N9_RBLK"] < v <= o["N9_PODN"]]
    t.assertEqual((d.pics.shape, gap), ((30, 15, 15), []))


def check_grid(t, r):
    t.assertFalse(any(v[0][0].any() for v in r.d.grid.values()))                     # frame 0 wipes
    rows = {("laser", 1647): (0, 13), ("laser", 1391): (32, 45), ("laser", 623): (0, 13), ("spike", 1263): (20, 29)}
    for kind, places in (("laser", BEAMS), ("spike", SPIKES)):
        for x, y in places:
            for f in range(1, 6):
                q = r.d.table_a({"cam": [256, y - 200], "grid": [[kind, x, y, f]]})      # (asserts the grid)
                ys, xs = q.nonzero()
                t.assertTrue(rows[kind, y][0] <= ys.min() and ys.max() <= rows[kind, y][1], (kind, x, y, f))
                t.assertTrue(set(xs.tolist()) <= {(x - 263) // 8, (x - 263) // 8 + 1}, (kind, x))
            names = r.d.grid[kind][0][5]
            t.assertTrue(all(r.d.vram["A"][int(v)].any() for v in names[names > 0]))
    t.assertGreater(int((r.picture("shaft", 256, 1520, grid=[["laser", x, 1647, 5] for x in (391, 423, 455)]).who == -1).sum()), 1000)


def check_cages(t, r):
    import numpy as np
    o, d = r.o, r.d
    t.assertEqual((d.cage.shape, o["N9_CAGEB"], o["N9_CAGEP"] % 32), ((4, 11, 5), 110, 0))
    names = set(d.cage[d.cage > 0].tolist())
    t.assertEqual(names, set(range(o["N9_CAGEP"], o["N9_CAGEP"] + o["N9_CAGEPN"])))    # every pattern is asked for
    t.assertTrue(all(d.vram["A"][n].any() for n in names))
    ink = set(np.unique(d.vram["A"][sorted(names)]).tolist()) - {0}
    pieces = r.d.rec(d.number(o["N9_CAGE"]))
    t.assertEqual(({p[1] for p in pieces}, any(p[2] for p in pieces), len(pieces)), ({1}, False, 10))
    runs = [*swaps(r.raw, r.e["V9_SW_BLANK"])[0], *swaps(r.raw, r.e["V9_SW_MID"])[0], *(((b, i + k), tuple(c)) for q in d.low_runs for b, i, cols in q for k, c in enumerate(cols))]
    lent = {e for (b, e), c in runs if b == 1 and tuple(c) != r.play(1, e)}            # the entries of its bank that a band shows in another colour: the icon's
    t.assertTrue(lent >= {4, 8} and not ink & lent, (ink, lent))
    t.assertEqual((ink & {4, 8, 13, 14}, d.four[0].tolist()), ({14}, d.four[1].tolist()))              # of the four by scene one, which keeps its colour until the camera is at x 320
    for x, top, foot in LIFTS:
        for y in (foot, foot - 2, foot - 4, foot - 6, (top + foot) // 4 * 2, top):
            cy = max(ROW + 10, y - 240)                                               # (the lift 7's last lines are the top row's: there it is a sprite)
            a = r.picture("shaft", 256, cy, grid=[["cage", x, y, 1]])
            b = r.picture("shaft", 256, cy, objs=[[o["N9_CAGE"], x, y, 0]], owners=["lift"], behind=[False])
            t.assertTrue((a.ent == b.ent).all() and ((a.who == -1) == (b.who == 1)).all(), (x, y))
            t.assertEqual((int((a.rgb != b.rgb).sum()), int(a.count.max())), (0, 0), (x, y))
            ys, xs = (a.who == -1).nonzero()
            t.assertEqual((int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())), (x - 271, x - 240, y - 79 - cy - 36, y - cy - 36), (x, y))
            q = r.picture("shaft", 256, cy, grid=[["cage", x, y, 1]], objs=[[o["N9_SOL"], x, y - 30, 0]], owners=["c0"], behind=[True])       # who stands behind it
            t.assertTrue((q.ent == a.ent)[a.who == -1].all() and (q.who == 1).any(), (x, y))
    t.assertFalse(d.power({"place": "shaft", "cam": [256, 700], "robots": []}))        # POWER is sprites everywhere


def check_apart(t, r):
    o, boxes = r.o, []
    for name, places, dx, dy, w, h in (("beam", BEAMS, o["N9_BEAMDX"], o["N9_BEAMDY"], 2, o["N9_BEAMH"]), ("spike", SPIKES, o["N9_SPIKEDX"], o["N9_SPIKEDY"], 2, o["N9_SPIKEH"])):
        boxes += [(name, (x + dx - 256) // 8, w, (y + dy) // 8, h) for x, y in places]
    boxes += [(f"lift {i}", (x - 272) // 8, o["N9_CAGEW"], (y >> 3) - 10, o["N9_CAGEH"]) for i, (x, top, foot) in enumerate(LIFTS) for y in range(top, foot + 1, 2)]
    boxes = sorted(set(boxes))
    seen = lambda q: (8 * (q[3] - 31) + 1, 8 * (q[3] + q[4]) - 37)                     # the camera's y, from and to, with a line of it on the window                 # noqa: E731
    fight = {(o["N9_AYFIGHT"] + ln >> 3) & 63 for ln in range(212)}
    for i, a in enumerate(boxes):
        t.assertTrue(0 <= a[1] and a[1] + a[2] <= 32, a)
        for b in boxes[:i]:
            if a[0] == b[0] and a[0][:4] == "lift" or a[1] >= b[1] + b[2] or b[1] >= a[1] + a[2] or not {(a[3] + k) & 63 for k in range(a[4])} & {(b[3] + k) & 63 for k in range(b[4])}:
                continue
            (p, q), (u, v) = seen(a), seen(b)
            t.assertLess(min(q, v), max(p, u, ROW), (a, b))                            # the same names: never both on the window
    t.assertFalse(fight & set(range(36, 63)))                                        # the front's rows are out of the fight's sight, and so is lift 7's cage up there
    t.assertFalse(fight & {((488 >> 3) - 10 + k) & 63 for k in range(o["N9_CAGEH"])})
    t.assertTrue(fight >= set(range(4, 14)))                                         # F7's beams' are not: wiped before


def check_robot(t, r):
    import numpy as np
    for face in (0, 1):
        for body in range(1, 9):
            for gun in (0, 1, 2):
                p = r.picture("fight", 515, ROW, robots=[robot(720, face, 0, body, gun)])
                him = p.who == -1
                t.assertGreater(int(him.sum()), 3000, (face, body, gun))
                q = r.picture("fight", 515, ROW, robots=[robot(720, face, 1, body, gun)])
                t.assertTrue(((q.who == -1) == him).all() and (q.ent == p.ent).all())                     # the hit is colours alone
                c = q.rgb.astype(int)[him]
                t.assertTrue((c[:, 1] > 2 * np.maximum(c[:, 0], c[:, 2]) + 40).all(), (face, body, gun))   # green all over
        for bob in (3, 6):
            for gun in (0, 1, 2):
                p = r.picture("fight", 515, ROW, robots=[robot(720, face, 0, 1, gun, bob)])
                t.assertGreater(int((p.who == -1).sum()), 3000)
    a, b = (r.picture("fight", 515, ROW, robots=[robot(640, f)]) for f in (0, 1))
    x, y = np.nonzero(a.who == -1)[1], np.nonzero(b.who == -1)[1]
    t.assertEqual((int(x.min()) + int(y.max()), int(x.max()) + int(y.min())), (2 * (640 - 515) + 1,) * 2)       # looking left is the mirror of looking right about its place
    for x in range(ROBOT_X[0], ROBOT_X[1] + 1, 16):                                  # (asserts the grid)
        t.assertTrue((r.picture("fight", 515, ROW, robots=[robot(x)]).who == -1).any() or x > 515 + 256, x)


def check_fight(t, r):
    o, blank = r.o, r.e["V9_SW_BLANK"]
    four = {k: r.w(f"n9_b3{k}") for k in ("walk", "men", "robot", "hit")}
    t.assertEqual({k: len(v) for k, v in four.items()}, {k: 45 for k in four})
    n = 3 * o["N9_B3N0"]
    t.assertEqual(bytes(four["walk"]), r.raw[blank + o["N9_B3AT0"]:][:n] + r.raw[blank + o["N9_B3AT1"]:][:45 - n])
    t.assertEqual(four["walk"], asm((G8 / "v9k8.inc").read_text(), "n8_b3walk"))
    first = None
    for k, v in four.items():
        r.d._b3 = k
        writes = dict(swaps(bytes(r.d.swram(1)), 0)[0])
        t.assertEqual([writes[3, e] for e in range(1, 16)], [tuple(v[3 * i:3 * i + 3]) for i in range(15)], k)
        rest = {q: c for q, c in writes.items() if q[0] != 3}
        first = first or rest
        t.assertEqual(rest, first, k)
    st = lambda **q: dict({"place": "fight", "men": False, "robots": []}, **q)                    # noqa: E731
    t.assertEqual([r.d.owner3(q) for q in (st(place="shaft"), st(place="row"), st(men=True), st(), st(robots=[robot(720)]), st(robots=[robot(720, 0, 1)]), st(place="end", men=True))],
                  ["walk", "walk", "men", "robot", "robot", "hit", "men"])
    for k, m in (("SHELL", 16), ("EDFL", 12), ("LOB", 4), ("LOBF", 8), ("MISSILE", 32), ("BLAST", 5), ("SPARK", 4), ("W2", 16), ("W3", 96), ("CAGE", 1), ("MARK", 5)):
        for i in range(m):
            if r.d.known(o["N9_" + k] + i):
                t.assertNotIn(3, {p[1] for p in r.d.rec(r.d.number(o["N9_" + k] + i))}, (k, i))             # what the fight shows wears no bank 3


def check_hands(t, r):
    import numpy as np
    o = r.o
    t.assertEqual((o["N9_LOCKCX"], o["N9_AXFIGHT"], o["N9_AYFIGHT"], o["N9_BOSSCX"]), (515, 515 - 257, 36, 512))
    t.assertTrue(257 <= o["N9_CITYCX"] <= 323)
    same = lambda a, b, w=256: int((a.rgb[:, :w] != b.rgb[:, :w]).any(-1).sum())                 # noqa: E731
    for cy in (264, 260, 256):                                                       # the shaft's bank 1 gives way to the front's bank 0 on an empty layer A
        t.assertEqual(same(r.picture("shaft", 256, cy), r.picture("row", 256, cy, hands=0, city=False)), 0, cy)
    for cx in (256, 257, 300, 323):                                                  # the front row by row into layer A, B still the shaft's
        whole = r.picture("row", cx, ROW, city=False)
        for k in range(28):
            t.assertEqual(same(whole, r.picture("row", cx, ROW, hands=k, city=False)), 0, (cx, k))
    for cx in (257, 319, 320, 323):                                                  # B's scroll turns to the city behind it
        t.assertEqual(same(r.picture("row", cx, ROW, city=False), r.picture("row", cx, ROW, city=True)), 0, cx)
    t.assertGreater(same(r.picture("row", 340, ROW, city=False), r.picture("row", 340, ROW, city=True)), 100)
    fight, row, end = r.picture("fight", 515, ROW), r.picture("row", 515, ROW), r.picture("end", 515, ROW)
    t.assertEqual((same(fight, row, 253), same(fight, end)), (0, 0))                  # the lock (the row's last three columns still hold x 256) and the robot's end
    t.assertTrue((fight.who == -2).all() and (row.who == -1).any())
    city = r.picture("end", 768, ROW)                                                # the city's 33rd column comes in at the right: no pixel of the window without a colour of it
    t.assertTrue(np.isin(city.who, (-1, -2)).all())


def check_scenes(t, r):
    o, d = r.o, r.d
    t.assertEqual((o["N9_SCNCY"], o["N9_SCNCX"], o["N9_SCNCX2"], len(d.scenes)), (*CUTS, 4))
    t.assertEqual([d.scene(c) for c in ([256, 1520], [256, 388], [256, 387], [256, 256], [319, 256], [320, 256], [639, 256], [640, 256], [768, 256])], [0, 0, 1, 1, 1, 2, 2, 3, 3])
    sets = [q[2] for q in d.scenes]
    t.assertEqual([[e for e in range(16) if tuple(p[e]) != tuple(q[e])] for p, q in zip(sets, sets[1:])], [[4], [2, 10], [9]])
    for q, u in zip(sets, d.under):
        t.assertEqual([tuple(q[14]), tuple(q[15])], [tuple(v) for v in u])
    real = d.scene
    try:
        for place, cams, two in (("shaft", [(256, y) for y in range(CUTS[0] - 4, CUTS[0] + 5)], (0, 1)), ("row", [(x, ROW) for x in range(CUTS[1] - 4, CUTS[1] + 4)], (1, 2)),
                                 ("end", [(x, ROW) for x in range(CUTS[2] - 5, CUTS[2] + 6)], (2, 3))):       # (515 + 6 n: 635, then 641)
            for cx, cy in cams:
                pics = []
                for k in two:
                    d.scene = lambda cam, k=k: k
                    pics.append(r.picture(place, cx, cy).rgb)
                t.assertEqual(int((pics[0] != pics[1]).any(-1).sum()), 0, (cx, cy))
    finally:
        d.scene = real
    n, w = 79, asm((r.g / "v9k_scenes.inc").read_text(), "scn_tab")
    rows = [w[n * i:n * i + n] for i in range(len(w) // n)]
    t.assertEqual({v for q in rows for v in q[2:] if not 0 <= v < 32}, set())
    at, four = r.w("n9_sc_b1at"), (4, 8, 13, 14)                                     # bank 1's four entries: a scene's bytes go where the blank's and MID's runs hold them
    t.assertEqual((o["N9_SC_B1N"], len(at)), (4, 4))
    d._b3 = "walk"
    for s in range(4):
        ram = bytes(d.swram(s))
        now = dict(swaps(ram, 0)[0])
        now.update(swaps(ram, r.e["V9_SW_MID"] - r.e["V9_SW_BLANK"])[0])               # (4 and 8: the icon's blues in the blank, their own with MID)
        t.assertEqual([now[1, e] for e in four], [tuple(int(v) for v in q) for q in d.four[s]], s)
        t.assertEqual([now[0, e] for e in range(1, 16)], [tuple(int(v) for v in sets[s][e]) for e in range(1, 16)], s)
    t.assertEqual([[tuple(int(v) for v in q) for q in d.four[s]] for s in (1, 3)], [[tuple(int(v) for v in q) for q in d.four[s]] for s in (0, 2)])
    t.assertNotEqual(d.four[1].tolist(), d.four[2].tolist())                          # the dome robots' in the shaft, the men's skin on the row


def check_pens(t, r):
    """The black that a window in motion shows, by the bank that layer A stands in there."""
    dark = lambda c: max(int(v) for v in c) <= 2                                       # noqa: E731
    t.assertTrue(all(dark(q[2][6]) for q in r.d.scenes), "bank 0, entry 6")
    t.assertTrue(dark(r.play(1, 2)) and dark(r.play(2, 4)) and dark(r.play(3, 3)))
    t.assertTrue(all(dark(r.w(f"n9_b3{k}")[:3]) for k in ("men", "robot")) and not dark(r.w("n9_b3hit")[:3]))
    t.assertEqual(int(r.d.vram["A"][r.o["N9_TALK"]].min()), int(r.d.vram["A"][r.o["N9_TALK"]].max()))
    t.assertEqual(int(r.d.vram["A"][r.o["N9_TALK"]].max()), 6)                         # the box is that same entry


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
    t.assertEqual((r.o["N9_BL_MID"], len(mid)), (32, 13))
    old = dict(swaps((G8 / "v9h.bin").read_bytes(), equates(G8 / "v9k.inc")["V9_SW_BLANK"])[0])
    t.assertEqual([back[1, i] for i in (4, 8)], [old[1, i] for i in (4, 8)])             # the icon's two blues, in bank 1 as on round 8
    low, low8 = (r.g / "r9low.inc").read_text(), (G8 / "r8low.inc").read_text()
    t.assertEqual((asm(low, "r9low_pb"), len(r.d.low_runs)), ([2, 1, 3, 3, 2, 1], 3))
    for k in ("lF", "lFred"):
        if asm(low8, f"r8low_{k}"):
            t.assertEqual(asm(low, f"r9low_{k}"), asm(low8, f"r8low_{k}"), k)            # the walk's two are round 8's
    for run in r.d.low_runs:
        for b, i, cols in run:
            for k, c in enumerate(cols):
                t.assertTrue((b, i + k) in back or tuple(c) == r.play(b, i + k), (b, i + k))           # put back, or never changed
    t.assertEqual(r.raw[e["V9_SW_LOW"]:][:66], bytes((asm(low, "r9low_lF") + [0] * 66)[:66]))        # the head holds the walk's
    for name in ("V9_SW_CAR", "V9_SW_LT"):                                                             # no car, no light: runs that change nothing
        t.assertTrue(all(c == r.play(*k) for k, c in swaps(r.raw, e[name])[0]), name)
    at = e["V9_TCOL"]                                                                                 # TIME's pen, which the code turns red
    t.assertEqual(tuple(r.raw[e["V9_SW_BLANK"] + at - 1:e["V9_SW_BLANK"] + at + 2]), (28, 28, 0))
    m = r.w("N9_TMAP")
    t.assertEqual((len(m), m[0], min(m[1:]) > 0, max(m) < 16), (16, 0, True, True))
    maps = [r.w(k) for k in ("N9_GMAP0", "N9_GMAP1", "N9_GMAP2", "N9_GMAP3", "N9_GMAP1L", "N9_GMAP3L")]
    t.assertTrue(all(len(q) == 16 and q[0] == 0 and set(q[1:]) <= {7, 8, 12} for q in maps))           # a flash's pens: palette 15's three greens in bank 2


def check_talk(t, r):
    o, d = r.o, r.d
    box = [o[f"N9_BOX{k}"] for k in ("COL", "ROW", "W", "H")]
    t.assertEqual(box, [2, 36, 28, 14])
    codes = r.w("n9_tcode")
    t.assertTrue(len(codes) == o["N9_TALKN"] == len(set(codes)) and 0x8B in codes)
    t.assertEqual({c for _, _, s in LINES for c in s if c != " " and code(c) not in codes}, set())
    letters = d.vram["A"][o["N9_TALK"] + 1:o["N9_TALK"] + 1 + o["N9_TALKN"]]
    t.assertTrue((letters != 6).any((1, 2)).all())                                     # none empty
    whites = {int(v) for v in set(letters.ravel().tolist()) - {6}}
    t.assertTrue(0 not in whites and all(min(int(v) for v in d.scenes[3][2][w]) >= 15 for w in whites), whites)
    bare = r.picture("end", 768, ROW, box=True, men=True)
    ys, xs = (bare.who == -1).nonzero()
    inside = bare.ent[0:108, 16:240]
    t.assertTrue((inside == 6).all())
    t.assertFalse((r.picture("end", 768, ROW, men=True).rgb != bare.rgb)[108:].any())      # the box covers those 224 x 108 dots and nothing else
    for row, col, s in LINES:
        p = r.picture("end", 768, ROW, box=True, men=True, talk=[[row, col + i, code(c)] for i, c in enumerate(s)])
        ys, xs = (p.rgb != bare.rgb).any(-1).nonzero()
        y = 8 * (row + 32 + o["N9_TROW"]) - ROW - 36
        t.assertTrue(y <= ys.min() and ys.max() < y + 8 and 8 * col <= xs.min() and xs.max() < 8 * (col + len(s)), (s, y, int(ys.min()), int(ys.max())))
        t.assertGreaterEqual(int(ys.min()), 32, s)                                     # under TIME and the weapon


def check_men(t, r):
    if not (BUILD.parent / "arcade/maincpu.bin").exists():
        raise unittest.SkipTest("no build/arcade (make images)")
    import numpy as np
    import ot3_sprites as S
    from enemy_frames import frame_set, gun
    cells, prog = S.J.cells(), S.J.prog()

    def shape(pieces):                                                                  # ((the pixels, x, y) ...): the dots that are covered
        m = np.zeros((160, 160), bool)
        for px, x, y in pieces:
            m[y + 96:y + 112, x + 64:x + 80] |= px > 0
        return m

    def alike(cs, n, what):
        his = shape((cells[c[0] % len(cells)][::-1 if c[3] else 1, ::-1 if c[2] else 1], c[4], c[5]) for c in cs)
        t.assertTrue(his.any() and (his == shape((r.d.cell(place), ox, oy) for place, _, _, ox, oy in r.d.rec(r.d.number(n)))).all(), what)
    walk, thrown = (1, 2, 3, 4, 6, 7, 8), (10, 11, 12)
    for name, pal, g, at, frames in (("TANK1", 10, S.S7.TANK, lambda f: 2 * (f - 1), (*walk, 9, *thrown)), ("TANK8", 8, S.S7.TANK, lambda f: 2 * (f - 1), (*walk, *thrown)),
                                     ("T01", 10, 1, lambda f: 6 * (f - 1) + 2, (*walk, 9, *thrown, 13, 14, 15, 16)), ("T01", 12, 1, lambda f: 6 * (f + 15) + 2, (*walk, *thrown)),
                                     ("T01", 12, 2, lambda f: 6 * (f + 15) + 4, (*walk, *thrown, 13, 14, 15, 16))):
        worn = {True: set(), False: set()}                                              # (the colours that he walks in, and those of his other frames)
        for f in frames:
            for e in (0, 1):
                n = r.o["N9_" + name] + at(f) + e
                alike(S.C.MK.mxc06_cells(S.C.MK.enemy_ents(prog, frame_set(prog, 1)[f - 1], bool(e), pal, gun(prog, 1, f, g)), 0, 0), n, (name, pal, g, f, e))
                worn[f in walk] |= {(q[1], v) for q in r.d.rec(r.d.number(n)) for v in np.unique(r.d.cell(q[0])).tolist() if v}
        t.assertLessEqual(worn[False], worn[True], (name, pal, g, "another man's suit"))
    for way in (0, 2, 4, 6, 8):
        for age in range(6):
            alike(S.S7.flame_cells(way, age), r.o["N9_FLAME"] + 6 * way + age, ("the flame", way, age))


CHECKS = {k[6:]: v for k, v in list(globals().items()) if k.startswith("check_")}


@unittest.skipUnless(all((g / f).exists() for g, f in ((G9, "v9r9.json"), (G8, "v9r8.json"), (G7, "v9r7.json"), (G3, "v9game3.json"), (G4, "v9game4.json"))),
                     "no build/v9k/r9 (make -f Makefile -f tools/v9k/r9pic.mk v9r9)")
class Data9(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Round9(G9)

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

        def equ(k, v):
            old = re.search(rf"^N9_{k}:\s+equ (-?\d+)\b", r.inc, re.M)[0]
            return text("v9k9.inc", old, old[:old.rindex(" ")] + f" {v}")

        ent = lambda n: 2 * (n - 16384)                                                # noqa: E731
        wrong = {"head": word("v9h.bin", ent(o["N9_MISSILE"]), 9000),
                 "shared": equ("W2", o["N9_W2"] + 1),
                 "objects": word("v9h.bin", ent(o["N9_PRES"]) + 20, 0xFFFF),
                 "men": word("v9h.bin", ent(o["N9_TANK8"]) + 2 * 18, r.d.number(o["N9_TANK1"] + 18)),        # (thrown, he wears the olive man's suit)
                 "store": word("v9h.bin", BANK + 2 * 200, r.d.stk[0]),
                 "streams": word("rob9n.bin", 400, 7),
                 "layers": word("v9h.bin", o["N9M_TILE"] + 8 * int(r.raw[o["N9M_RMAP"] + 40]), 300),
                 "grid": equ("SPIKEDX", -6),
                 "cages": text("v9k9.inc", "n9_cage:\n        dw 4416,", "n9_cage:\n        dw 4417,"),
                 "apart": equ("BEAMDX", 17),
                 "robot": equ("RDXL", -55),
                 "fight": word("v9h.bin", ent(o["N9_MISSILE"]) + 6, r.d.number(o["N9_KID"])),
                 "hands": word("v9h.bin", o["N9M_PMAP"] + 16 * 6 + 2, 0x0101),
                 "scenes": equ("SCNCY", 400),
                 "pens": text("v9k9.inc", "n9_b3robot:     db 1,1,1,", "n9_b3robot:     db 9,9,9,"),
                 "bands": word("v9h.bin", e["V9_SW_MID"] + 3, 0x0101),
                 "talk": equ("TROW", 0)}
        self.assertEqual(set(wrong), set(CHECKS))
        for i, (k, do) in enumerate(wrong.items()):
            with self.subTest(k, i=i), tempfile.TemporaryDirectory() as tmp:
                g = Path(tmp) / "r9"
                shutil.copytree(G9, g)
                do(g)
                with self.assertRaises(AssertionError):
                    CHECKS[k](self, Round9(g))


for _k, _f in CHECKS.items():
    setattr(Data9, "test_" + _k, lambda self, f=_f: f(self, self.r))


if __name__ == "__main__":
    unittest.main()
