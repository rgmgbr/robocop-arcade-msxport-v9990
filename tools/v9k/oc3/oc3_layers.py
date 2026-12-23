#!/usr/bin/env python3
"""oc3_layers.py: round 8's two layers as the V9990's patterns and names.

    build(fit, bk) -> a dict with everything mkv9r8.py writes

- Layer B is the scenery, whole: 64 names a row (the world's x 256-767: the name table's width) by 128 rows (y 256-1279), scrolled dot for dot
  with the camera. The name table has 64 rows: the world's row r stands in name row r mod 64 (r = y / 8), so while the camera climbs a row
  of 64 names comes in every 8 px. The map is given by rows of 16 x 16 tiles, two name rows each, 32 bytes.
- Layer A has in the walk the beams ($18) and the spikes ($17), on the same grid and the same scroll, in bank 1's colours that no scene
  changes: a picture by frame, names; everything else in it is empty (0). In the fight it holds both big robots (oc3_robots.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_robots as RB  # noqa: E402
import oc3_sprites as S  # noqa: E402
import om3_layers as LY7  # noqa: E402

J, V = C.J, C.V
patterns, array, rebuild = LY7.patterns, LY7.array, LY7.rebuild
B_MOST = 640                                    # layer B's patterns at the most: rows 0-9 of its half (round 5's arrangement)
# layer A's half: rows of 16 lines, 64 patterns each. The store of cells takes ST_ROWS of its first area (rows 28 on, round 4's place rule:
# place / 16 + 28); the shutters' D has 14-27, the sprites' slots 96-111, the store's second area 112-126. The rest is layer A's own: rows
# 0-13, and from row A2_ROW to 95. In it, one after the other: W_PATS patterns of the walk (0 the empty one), then the robots' four blocks of
# BLOCK (35 half rows of 32)
ST_ROWS = 11
A2_ROW = 28 + ST_ROWS
A1_N = 14 * 64                                  # numbers under this one are as they are, from it on they stand A2_ADD further
A2_ADD = A2_ROW * 64 - A1_N
W_PATS = 64
BLOCK = 1120
ROB_CUT = 480                                   # the robots' streams: 15 half rows each (15,360 B unpacked), the last 5
GRID = {0x18: ("laser", 2, 14, -7, -111), 0x17: ("spike", 2, 10, -7, -79)}       # type: name, its box in names, its top left from the object's place
FRAMES = 6                                      # frames 0-5 of each (0 shows nothing)


def a_number(n):
    """A pattern's number in layer A from its place in layer A's own list."""
    return n if n < A1_N else n + A2_ADD


def robot_first(block):
    """The first number (in the list) of a block of the robots', less one: + a name's small number."""
    return W_PATS + BLOCK * block - 1


def row_tiles(names):
    """(the 16 x 16 tiles' four names: top left, top right, bottom left, bottom right; the map by rows of tiles)."""
    tiles = {}
    h, w = names.shape
    m = np.zeros((h // 2, w // 2), np.int64)
    for r in range(h // 2):
        for c in range(w // 2):
            q = tuple(int(v) for v in names[2 * r:2 * r + 2, 2 * c:2 * c + 2].ravel())
            m[r, c] = tiles.setdefault(q, len(tiles))
    return tiles, m


def grid(bk):
    """The beams' and the spikes' pictures by frame: {type: {frame: names}}, their patterns put into `pats` (0 the empty one)."""
    pats, out = {bytes(64): 0}, {}
    for typ, (name, w, h, dx, dy) in GRID.items():
        row = S.ROW_FIRE if typ == 0x18 else S.ROW_SPIKE
        out[typ] = {}
        for f in range(FRAMES):
            img = np.zeros((8 * h, 8 * w), np.uint8)
            for c, p, fx, fy, x, y, b in C.frame_cells(typ, f, False, 0) if f else ():
                q = V.cell_pens(J.cells(), c, fx, fy)
                t = img[y - dy:y - dy + 16, x - dx:x - dx + 16]
                assert t.shape == (16, 16) and (x - dx) % 8 == (y - dy) % 8 == 0, (name, f, x, y)
                e = bk.rows[row][q]
                assert (e[q > 0] > 0).all()
                t[q > 0] = e[q > 0]
            t = img.reshape(h, 8, w, 8).transpose(0, 2, 1, 3)
            n = np.zeros((h, w), np.int64)
            for r in range(h):
                for c in range(w):
                    n[r, c] = pats.setdefault(t[r, c].tobytes(), len(pats))
            out[typ][f] = n
    assert len(pats) <= W_PATS, len(pats)
    return pats, out


def build(fit, bk):
    idx = fit["B"][C.WY0:C.WY0 + 8 * C.ROWS, C.WX0:C.WX0 + 8 * C.COLS]
    pB, nB = {bytes(64): 0}, np.zeros((C.ROWS, C.COLS), np.int64)
    cells = idx.reshape(C.ROWS, 8, C.COLS, 8).transpose(0, 2, 1, 3).astype(np.uint8)
    for r in range(C.ROWS):                                         # (by rows, as the camera meets them)
        for c in range(C.COLS):
            nB[r, c] = pB.setdefault(cells[r, c].tobytes(), len(pB))
    assert len(pB) <= B_MOST, len(pB)
    tB, mB = row_tiles(nB)
    assert len(tB) <= 256
    pA, gr = grid(bk)
    R = RB.build(fit.get("duo"))
    assert len(R["pats"]) <= BLOCK, len(R["pats"])
    last = a_number(W_PATS + 4 * BLOCK - 1)
    assert last < 96 * 64, last
    L = {"patB": array(pB), "nB": nB, "tB": tB, "mB": mB, "idxB": idx, "patW": array(pA), "grid": gr, "gridbox": GRID, "robots": R}
    check(L)
    return L


def vram_a(L):
    """Layer A's half as its patterns stand in it: {number: pattern}."""
    out = {i: p for i, p in enumerate(L["patW"])}
    for b, ps in enumerate(RB.blocks(L["robots"])):
        for i, p in enumerate(ps):
            out[a_number(robot_first(b) + 1 + i)] = p
    return out


def check(L):
    """The pictures again from the patterns, the names and the tile map; no number of layer A twice, none in another's rows."""
    inv = np.array(sorted(L["tB"], key=L["tB"].get))
    q = inv[L["mB"]]                                                # row, column, (TL, TR, BL, BR)
    n = np.zeros_like(L["nB"])
    n[0::2, 0::2], n[0::2, 1::2], n[1::2, 0::2], n[1::2, 1::2] = (q[:, :, k] for k in range(4))
    assert (n == L["nB"]).all(), "the tile map does not rebuild the names"
    p = np.stack(L["patB"])[L["nB"]]
    assert (p.transpose(0, 2, 1, 3).reshape(L["idxB"].shape) == L["idxB"]).all(), "the patterns do not rebuild the layer"
    RB.check(L["robots"])
    a = vram_a(L)
    assert len(a) == len(L["patW"]) + 4 * len(L["robots"]["pats"])
    rows = {k // 64 for k in a}
    assert rows <= set(range(14)) | set(range(A2_ROW, 96)), sorted(rows)


if __name__ == "__main__":
    import oc3_bank0 as B0
    f = B0.fit()
    b = S.build(f)
    L = build(f, b)
    print("scenery", len(L["patB"]), "patterns", len(L["tB"]), "tiles; the walk's layer A", len(L["patW"]), "patterns")
    for n, p in (("scenery", L["patB"]), ("walk", L["patW"]), ("robots", L["robots"]["pats"])):
        raw = C.vram_rows(p)
        print(n, len(raw), [(len(z), r) for z, r in C.streams(raw, 16384)])
    m = L["mB"].astype(np.uint8).tobytes()
    print("map", len(m), len(C.zx(m)), "rows of A:", 14, "and", A2_ROW, "to 95; last number", a_number(W_PATS + 4 * BLOCK - 1), "of", 96 * 64)
