#!/usr/bin/env python3
"""om3_layers.py: round 7's two layers as the V9990's patterns, names and 16 x 16 tile maps; the cells that cover whoever stands behind a
stair flight; the boss's place in layer B; the boss for layer A.

    build(fit) -> a dict with everything mkv9r7.py writes

- Layer A holds the arcade's front with the two flights drawn into it, layer B the back, as round 4's: columns of 64 names in the name table's
  ring order (name row = the world's y / 8 modulo 64). Round 7's world is y 256-511: rows 32-63; the rows 0-31 are empty in both layers. So the
  boss's place is made ready in those rows while the walk is on the screen, and one blank's scroll registers show it.
- `covers`: the flights' own pixels cut into 16 x 16 cells, bank 0, the layer's pens: drawn as sprites over whoever is behind a flight they
  show what the layer shows.
- `arena`: the scenery of the boss's place, front over back, 32 names by 27 rows; the window's line 0 is the fifth line of its first row.
- `boss`: his eight frames both ways, each at the place in the 8 x 8 grid where it adds the fewest patterns (the scroll makes the place free),
  in boxes of one size."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402

J, V = C.J, C.V
FCOLS, BCOLS = C.COLS, 72                       # the front's columns of 8 px from x 256; the back's (x 256-831)
AX, AY, AC, AR = C.CX1, C.WY0 + 32, 32, 27      # the boss's place: its first column and row in the front's world, its names
A_FRONT = 512                                   # the front's most: rows 0-7 of layer A's half
A_BLOCKS = ((512, 384), (7168, 960))            # the boss's patterns there: (the first, how many): rows 8-13 and 112-126
B_FIRST, B_MOST = 1152, 512                     # the scenery's in B's half: rows 18-25 (round 4's M4B_FIRST)


def patterns(idx, pats=None):
    """(the unique 8 x 8 patterns, 0 the empty one: {bytes: number}; the name grid): column by column, as the camera meets them."""
    h, w = idx.shape
    cells = idx.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).astype(np.uint8)
    pats = {bytes(64): 0} if pats is None else pats
    names = np.zeros((h // 8, w // 8), np.int64)
    for c in range(w // 8):
        for r in range(h // 8):
            names[r, c] = pats.setdefault(cells[r, c].tobytes(), len(pats))
    return pats, names


def tile_map(names):
    """(the 16 x 16 tiles' four names: top left, bottom left, top right, bottom right; the map by columns of tiles)."""
    tiles = {(0, 0, 0, 0): 0}
    h, w = names.shape
    m = np.zeros((w // 2, h // 2), np.int64)
    for c in range(w // 2):
        for r in range(h // 2):
            q = tuple(int(v) for v in (names[2 * r, 2 * c], names[2 * r + 1, 2 * c], names[2 * r, 2 * c + 1], names[2 * r + 1, 2 * c + 1]))
            m[c, r] = tiles.setdefault(q, len(tiles))
    return tiles, m


def array(pats):
    return [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pats]


def rebuild(pats, names):
    p = np.stack(array(pats))[names]
    return p.transpose(0, 2, 1, 3).reshape(names.shape[0] * 8, names.shape[1] * 8)


def cover_cells(fit):
    """Each flight's own pixels in cells of 16 x 16, the fewest (v9recut.py): [[(world x, world y, pixels)]]."""
    out = []
    for rec in C.FLIGHTS:
        cs = C.flight_cells(rec)
        x0, y0, x1, y1 = min(c[4] for c in cs), min(c[5] for c in cs), max(c[4] for c in cs) + 16, max(c[5] for c in cs) + 16
        own = C.flights_alone()[y0:y1, x0:x1] >= 0
        img = np.where(own, fit["A"][y0:y1, x0:x1], 0).astype(np.uint8)
        assert (img > 0).sum() == own.sum(), "a pixel of a flight at entry 0"
        best = None
        for dy in range(16):                                        # rows of cells from any line; in each row the fewest cells from the left
            for dx in (0,):
                cells = []
                for y in range(-dy, y1 - y0, 16):
                    band = np.zeros((16, x1 - x0 + 16), np.uint8)
                    a, b = max(0, y), min(y1 - y0, y + 16)
                    band[a - y:b - y, :x1 - x0] = img[a:b]
                    left = np.flatnonzero(band.any(0))
                    while len(left):
                        x = int(left[0])
                        cells.append((x0 + x, y0 + y, band[:, x:x + 16].copy()))
                        left = left[left >= x + 16]
                if best is None or len(cells) < len(best):
                    best = cells
        out.append(best)
    return out


def boss_pictures(fit):
    """{(facing, frame): (the picture in bank 0's entries, the arcade's pens)}, 160 x 160 with his place at (80, 144)."""
    lut = np.zeros(16, np.uint8)
    for p, e in fit["pens"]["boss"].items():
        lut[p] = e
    out = {}
    for face in (0, 1):
        for f in range(1, 9):
            pen = np.zeros((160, 160), np.int64)
            for c, p, fx, fy, dx, dy, b in C.frame_cells(C.BOSS, f, face, 1):
                q = V.cell_pens(J.cells(), c, fx, fy)
                t = pen[dy + 144:dy + 160, dx + 80:dx + 96]
                t[q > 0] = q[q > 0]
            img = lut[pen]
            assert ((img > 0) == (pen > 0)).all(), "a pen of the boss's at entry 0"
            out[(face, f)] = (img, pen)
    return out


def boss(fit, turns=3):
    """The boss for layer A: his patterns (0 the empty one, not stored), each picture's place in the grid and names in a box of one size."""
    pics = {k: v[0] for k, v in boss_pictures(fit).items()}

    def cut(img, gx, gy):
        """The picture's tiles when its place stands gx, gy off the grid: (tiles of the box that holds it, its first column and row)."""
        q = np.zeros((176, 176), np.uint8)
        q[gy:gy + 160, gx:gx + 160] = img
        t = q.reshape(22, 8, 22, 8).transpose(0, 2, 1, 3)
        on = t.any((2, 3))
        r, c = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
        return t[r[0]:r[-1] + 1, c[0]:c[-1] + 1], int(c[0]), int(r[0])
    sets = {(k, gx, gy): {t.tobytes() for t in cut(img, gx, gy)[0].reshape(-1, 8, 8)} - {bytes(64)} for k, img in pics.items() for gx in range(8) for gy in range(8)}
    at = {k: min(((len(sets[(k, gx, gy)]), gx, gy) for gx in range(8) for gy in range(8)))[1:] for k in pics}
    for _ in range(turns):                                          # each one's best place beside what the others need
        for k in pics:
            rest = set().union(*(sets[(j,) + at[j]] for j in pics if j != k))
            at[k] = min((len(sets[(k, gx, gy)] - rest), gx, gy) for gx in range(8) for gy in range(8))[1:]
    boxes = {k: cut(pics[k], *at[k]) for k in pics}
    w, h = max(t.shape[1] for t, _, _ in boxes.values()), max(t.shape[0] for t, _, _ in boxes.values())
    pats, names, place = {bytes(64): 0}, {}, {}
    for k in pics:
        t, c, r = boxes[k]
        n = np.zeros((h, w), np.int64)
        for i in range(t.shape[0]):
            for j in range(t.shape[1]):
                n[i, j] = pats.setdefault(t[i, j].tobytes(), len(pats))
        names[k] = n
        place[k] = (8 * c - at[k][0] - 80, 8 * r - at[k][1] - 144)            # the box's top left from his place
    assert sum(n for _, n in A_BLOCKS) >= len(pats) - 1, len(pats)
    # the V9990's numbers: 0 is the front's empty pattern
    num = [0] + [a + i for a, n in A_BLOCKS for i in range(n)][:len(pats) - 1]
    out = {"pats": array(pats), "names": {k: np.array(num)[n] for k, n in names.items()}, "at": place, "w": w, "h": h, "num": num, "pics": pics}
    for k, img in pics.items():                                     # the picture again from the names
        q = np.zeros((192, 192), np.uint8)
        x, y = place[k][0] + 96, place[k][1] + 160
        inv = {v: i for i, v in enumerate(num)}
        q[y:y + 8 * h, x:x + 8 * w] = rebuild(pats, np.vectorize(inv.get)(out["names"][k]))
        assert (q[16:176, 16:176] == img).all() and q.sum() == img.astype(np.int64).sum(), k
    return out


def build(fit):
    y0, x0 = C.WY0, C.WX0
    F = np.zeros((512, 8 * FCOLS), np.uint8)
    F[:256] = fit["A"][y0:y0 + 256, x0:x0 + 8 * FCOLS]
    Bk = np.zeros((512, 8 * BCOLS), np.uint8)
    Bk[:256] = fit["B"][C.BWY:C.BWY + 256, 256:256 + 8 * BCOLS]
    pF, nF = patterns(F)
    pB, nB = patterns(Bk)
    assert len(pF) <= A_FRONT and len(pB) <= 256, (len(pF), len(pB))
    tF, mF = tile_map(nF)
    tB, mB = tile_map(nB)
    assert len(tB) <= 256
    # the boss's place: black is the backdrop's pen 0 there
    f, bx = C.front()[AY:AY + 8 * AR, AX:AX + 8 * AC], C.back_x(AX)
    black = V.to5(C.pal())[np.maximum(f, 0)].sum(-1) == 0
    scen = np.where(f >= 0, np.where(black, 0, fit["A"][AY:AY + 8 * AR, AX:AX + 8 * AC]), fit["B"][C.BWY + 32:C.BWY + 32 + 8 * AR, bx:bx + 8 * AC]).astype(np.uint8)
    pS, nS = patterns(scen)
    assert len(pS) <= B_MOST, len(pS)
    L = {"patF": array(pF), "patB": array(pB), "nF": nF, "nB": nB, "tF": tF, "mF": mF, "tB": tB, "mB": mB, "idxF": F, "idxB": Bk, "covers": cover_cells(fit),
         "patS": array(pS), "nS": nS + B_FIRST, "scen": scen, "boss": boss(fit)}
    check(L)
    return L


def check(L):
    """The pictures again from the patterns, the names and the tile maps."""
    for pats, tiles, m, names, idx in ((L["patB"], L["tB"], L["mB"], L["nB"], L["idxB"]), (L["patF"], L["tF"], L["mF"], L["nF"], L["idxF"])):
        inv = np.array(sorted(tiles, key=tiles.get))
        q = inv[m]                                                  # column, row, (TL, BL, TR, BR)
        n = np.zeros_like(names)
        n[0::2, 0::2], n[1::2, 0::2], n[0::2, 1::2], n[1::2, 1::2] = (q[:, :, k].T for k in range(4))
        assert (n == names).all(), "the tile map does not rebuild the names"
        p = np.stack(pats)[names]
        assert (p.transpose(0, 2, 1, 3).reshape(idx.shape) == idx).all(), "the patterns do not rebuild the layer"
    p = np.stack(L["patS"])[L["nS"] - B_FIRST]
    assert (p.transpose(0, 2, 1, 3).reshape(L["scen"].shape) == L["scen"]).all(), "the boss's place"
    img = np.zeros((1024, 2304), np.uint8)
    for cs in L["covers"]:
        for x, y, px in cs:
            t = img[y:y + 16, x:x + 16]
            assert not (t[px > 0] > 0).any(), "two covering cells hold one pixel"
            t[px > 0] = px[px > 0]
    own = C.flights_alone() >= 0
    assert ((img > 0) == own).all(), "the covering cells are not the flights"


if __name__ == "__main__":
    import om3_bank0 as B0
    f = B0.fit(range(1), kicks=10, tune=10)
    L = build(f)
    b = L["boss"]
    print("front", len(L["patF"]), "patterns", len(L["tF"]), "tiles; back", len(L["patB"]), len(L["tB"]), "; the boss's place", len(L["patS"]))
    print("boss", len(b["pats"]), "patterns, boxes of", b["w"], "x", b["h"], b["at"])
    print("covers", [len(c) for c in L["covers"]], "most on a line", [max(sum(y <= j < y + 16 for x, y, p in c) for j in range(256, 512)) for c in L["covers"]])
    for n, p in (("front", L["patF"]), ("back", L["patB"]), ("boss", b["pats"][1:]), ("place", L["patS"])):
        raw = C.vram_rows(p)
        print(n, len(raw), [(len(z), r) for z, r in C.streams(raw, 16384)])
