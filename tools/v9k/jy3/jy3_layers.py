#!/usr/bin/env python3
"""jy3_layers.py: map 4's two tile layers as the V9990's patterns, names, columns and 16 x 16 tile maps, the presses' gantries
in the front layer, and the cells that cover whoever stands behind a gantry.

    build(fit) -> a dict with everything mkv9map4.py writes

- The front is layer A (world x 256-2047, y 256-767), the back layer B (x 256-895, y 512-767). Pattern 0 is empty: it stands
  where the arcade's map has no block, where a tile's 64 pixels are all pen 0, and where no camera ever looks.
- A column is 64 names in the name table's ring order: entry j = name row j = the world's y 8 j modulo 512.
- The tile maps hold the same names by 16 x 16 tiles of the arcade's grid; check() builds every column again from them.
- The gantry of a press (the sprite cells $4DD-$4E2, palette 14: arcade.md, section 4) lies over the front at its fixed place.
  Its tiles are composed into the layer; `press` gives for each press the places of the map it changes and what stands there
  once weapon 3 has destroyed it. `cover` gives the gantry's own pixels in 16 x 16 cells (bank 0, the layer's pens): drawn as
  sprites over a character behind it they show what the layer shows."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

J = C.J
FX0, FY0, FCOLS = 256, 256, 224                  # the front's box: 224 columns of 64 rows
BX0, BY0, BCOLS = 256, 512, 80                   # the back's: 80 columns, rows 64-95 of the world (name rows 0-31)


def press_cells():
    """The press's picture ($1A frame 1) as the runs show it: [(code, fx, fy, dx, dy)] from its anchor, the arcade's order."""
    z = np.load(Path.home() / "msxports-work/v9k/jy1_runs/out/objs.npz")
    for k, p in zip(z["keys"], z["pics"]):
        k = json.loads(str(k))
        if k[:2] == ["o", 0x1A]:
            return [(c, fx, fy, dx, dy) for c, pal, fx, fy, dx, dy, fl in json.loads(str(p))]
    raise SystemExit("no press in objs.npz")


def gantry_world(press):
    """{(world x, world y): pen} of palette 14 for a press's gantry, and its cells' places. A press's y moves; the gantry's
    cells stand where the runs show them."""
    cells = J.cells()
    places = {}
    run = J.Run("j4n")
    for t in sorted(run.ticks):
        cx, cy, ent = run.ticks[t]
        own = run.own.get(t)
        if own is None or not (press - 255 < cx < press):
            continue
        tr = run.trace.get(t)
        for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, own[1]):
            if (code & 0x1FFF) in C.GANTRY and pal == 14 and ow and ow[0] == "o":
                o = tr["objs"].get(int(ow[1:]))
                if o and o["x"] == press:
                    places.setdefault((x + cx, y + cy), []).append((code & 0x1FFF, fx, fy))
        if len(places) >= 30 or (places and t > sorted(run.ticks)[0] + 1200):
            break
    img = np.zeros((1024, 2304), np.uint8)
    grid = {}
    for (x, y), cs in places.items():
        assert len(set(cs)) == 1, (press, x, y, set(cs))
        code, fx, fy = cs[0]
        p = C.V.cell_pens(cells, code, fx, fy)
        tgt = img[y:y + 16, x:x + 16]
        tgt[:] = np.where(p > 0, p, tgt)
        grid[(x, y)] = cs[0]
    return img, grid


def patterns(idx, keep):
    """(the unique 8 x 8 patterns over the kept tiles, 0 the empty one; the name grid)."""
    h, w = idx.shape
    cells = idx.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3)
    pats = {bytes(64): 0}
    names = np.zeros((h // 8, w // 8), np.int64)
    for c in range(w // 8):                        # column by column: the patterns in the order the camera meets them
        for r in range(h // 8):
            if keep[r, c]:
                names[r, c] = pats.setdefault(cells[r, c].astype(np.uint8).tobytes(), len(pats))
    return pats, names


def add_patterns(pats, idx):
    """Names for an image whose new patterns go at the end of pats."""
    h, w = idx.shape
    cells = idx.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3)
    return np.array([[pats.setdefault(cells[r, c].astype(np.uint8).tobytes(), len(pats)) for c in range(w // 8)] for r in range(h // 8)])


def column_bytes(names, row0, cols):
    """The columns as 64 names each, in ring order (names: rows from world row row0)."""
    out = bytearray()
    for c in range(cols):
        col = np.zeros(64, "<u2")
        for r in range(names.shape[0]):
            col[(row0 + r) % 64] = names[r, c]
        out += col.tobytes()
    return bytes(out)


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


def build(fit):
    press14 = fit["pens"][("press", 14)]
    fy1, by1 = FY0 + 512, BY0 + 256
    F = fit["front"][FY0:fy1, FX0:FX0 + 8 * FCOLS].copy()
    Bk = fit["back"][BY0:by1, BX0:BX0 + 8 * BCOLS].copy()
    G = np.zeros_like(F)
    grids, rects = [], []
    for x in C.PRESS_X:
        img, grid = gantry_world(x)
        g = img[FY0:fy1, FX0:FX0 + 8 * FCOLS]
        G = np.where(g > 0, np.array(press14, np.uint8)[g], G)
        assert (np.array(press14)[np.unique(g[g > 0])] > 0).all(), "a gantry's pen at entry 0"
        grids.append(grid)
        ys, xs = np.nonzero(g)
        rects.append((int(xs.min()) + FX0, int(ys.min()) + FY0, int(xs.max()) + FX0, int(ys.max()) + FY0))
    with_g = np.where(G > 0, G, F).astype(np.uint8)
    pF, nF0 = patterns(F, np.ones((64, FCOLS), bool))
    n_plain = len(pF)
    nF = add_patterns(pF, with_g)
    pB, nB = patterns(Bk, np.ones((32, BCOLS), bool))
    patF = [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pF]
    patB = [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pB]
    assert len(patF) <= 896, f"the front's {len(patF)} patterns pass 14 rows"
    assert len(patB) <= 256, f"the back's {len(patB)} patterns pass 4 rows"
    # the 16 x 16 tiles: with the gantries, then the tiles that stand there without them
    tF, mF = tile_map(nF)
    tF0, mF0 = tile_map(nF0)
    inv = {v: k for k, v in tF0.items()}
    presses = []
    for k, (x0, y0, x1, y1) in enumerate(rects):
        pl = []
        for c in range((x0 - FX0) // 16, (x1 - FX0) // 16 + 1):
            for r in range((y0 - FY0) // 16, (y1 - FY0) // 16 + 1):
                q = inv[int(mF0[c, r])]
                t = tF.setdefault(q, len(tF))
                if t != mF[c, r]:
                    pl.append((c, r, t))
        presses.append(pl)
    tB, mB = tile_map(nB)
    covers = []                                                  # (press, world x, world y, cell) of each gantry place
    for k, grid in enumerate(grids):
        for (x, y) in sorted(grid, key=lambda p: (p[1], p[0])):
            covers.append((k, x, y, G[y - FY0:y - FY0 + 16, x - FX0:x - FX0 + 16].copy()))
    out = {"patF": patF, "patB": patB, "nF": nF, "nF0": nF0, "nB": nB, "n_plain": n_plain, "tF": tF, "mF": mF, "tB": tB, "mB": mB,
           "presses": presses, "rects": rects, "covers": covers, "idxF": with_g, "idxF0": F, "idxB": Bk, "gantry": G}
    check(out)
    return out


def check(L):
    """The columns built again from the tile maps, and the pictures from the patterns and the names."""
    for tiles, m, names in ((L["tF"], L["mF"], L["nF"]), (L["tB"], L["mB"], L["nB"])):
        inv = {v: k for k, v in tiles.items()}
        for c in range(m.shape[0]):
            for r in range(m.shape[1]):
                a, b, d, e = inv[int(m[c, r])]
                assert (names[2 * r, 2 * c], names[2 * r + 1, 2 * c], names[2 * r, 2 * c + 1], names[2 * r + 1, 2 * c + 1]) == (a, b, d, e)
    m = L["mF"].copy()
    inv = {v: k for k, v in L["tF"].items()}
    for pl in L["presses"]:
        for c, r, t in pl:
            m[c, r] = t
    for c in range(m.shape[0]):
        for r in range(m.shape[1]):
            a, b, d, e = inv[int(m[c, r])]
            n = L["nF0"]
            assert (n[2 * r, 2 * c], n[2 * r + 1, 2 * c], n[2 * r, 2 * c + 1], n[2 * r + 1, 2 * c + 1]) == (a, b, d, e), (c, r)
    for pats, names, idx in ((L["patF"], L["nF"], L["idxF"]), (L["patF"], L["nF0"], L["idxF0"]), (L["patB"], L["nB"], L["idxB"])):
        p = np.stack(pats)[names]
        assert (p.transpose(0, 2, 1, 3).reshape(idx.shape) == idx).all(), "the patterns do not rebuild the layer"


if __name__ == "__main__":
    import jy3_bank0 as B0
    f = B0.fit(seeds=range(2))
    L = build(f)
    print("front patterns", len(L["patF"]), "without gantries", L["n_plain"], "back", len(L["patB"]), "tiles", len(L["tF"]), len(L["tB"]),
          "press places", [len(p) for p in L["presses"]], "rects", L["rects"], "covers", len(L["covers"]))
    for n, p in (("front", L["patF"]), ("back", L["patB"])):
        raw = C.vram_rows(p)
        print(n, len(raw), [(len(z), r) for z, r in C.streams(raw)])
    print(f["joined"])
