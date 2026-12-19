#!/usr/bin/env python3
"""nf3_layers.py: round 5's two layers as the V9990's patterns, names and 16 x 16 tile maps, and the crane's cab for layer A.

    build(fit) -> a dict with everything mkv9map3.py writes

- Layer B holds the arcade's tile layer with the rail $15 in it, layer A the six stair flights: both over the world x 256-1791, both at the
  camera's scroll, 1:1.
- The ring (docs/V9990_ROUND5_PLAN.md, 3.2): a column holds 64 names, name row = the world's y / 8 modulo 64: y 512-1023 for x under 1,024,
  y 256-767 from there on. The tile maps hold the columns in that very order: tile row r = name rows 2 r and 2 r + 1.
- Pattern 0 is empty in both layers. Layer A's first patterns are the flights', then the cab's: its picture in the roof's bank 0, then the
  same in palette 15's greens for the hit flash, shown through bank 2.
- The broken flight (C.LATE) is not there before the arcade spawns it: its lower end hangs from the window's top on the floor below for some
  four seconds where the arcade shows none. The map has it; its box and its tiles are a list of their own too (N3_LATE, v9k3.inc), so that the
  engine can leave it out until then."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402

J = C.J
CAB_W, CAB_H, CAB_X, CAB_Y = 96, 112, -47, -111                 # the cab's picture and its top left from the object's place
MAX_A, MAX_B = 896, 640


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


def late_box():
    """The broken flight's tiles: (first column, columns, first row of the ring, rows)."""
    x0, y0, x1, y1 = C.box_of(C.LATE)
    return (x0 - C.WX0) // 16, (x1 - x0 + 15) // 16, y0 % 512 // 16, (y1 - y0 + 15) // 16


def cab(pens, green):
    """The cab's picture (112 x 96 entries): in its own colours (bank 0's pens by arcade palette) and in the flash's greens (bank 2's)."""
    own, flash = np.zeros((CAB_H, CAB_W), np.uint8), np.zeros((CAB_H, CAB_W), np.uint8)
    pal = np.zeros((CAB_H, CAB_W), np.int64)                                                # the arcade's palette numbers, for the checks
    for c, p, fx, fy, dx, dy, b in C.frame_cells(0x16, 1):
        q = C.V.cell_pens(J.cells(), c, fx, fy).astype(np.int64)
        at = np.s_[dy - CAB_Y:dy - CAB_Y + 16, dx - CAB_X:dx - CAB_X + 16]
        m = q > 0
        own[at][m] = np.array(pens[("cab", p)])[q[m]]
        flash[at][m] = np.asarray(green)[q[m]]
        pal[at][m] = 256 + 16 * p + q[m]
    assert ((own > 0) == (pal > 0)).all() and ((flash > 0) == (pal > 0)).all(), "a pen of the cab at entry 0"
    return own, flash, pal


def build(fit, green):
    """green: palette 15's pens in bank 2."""
    B, A = C.ring(fit["B"]), C.ring(fit["A"])
    pB, nB = patterns(B)
    pA, nA = patterns(A)
    n_fl = len(pA)
    own, flash, pal = cab(fit["pens"], green)
    _, cab0 = patterns(own, pA)
    _, cab1 = patterns(flash, pA)
    out = {"nB": nB, "nA": nA, "idxB": B, "idxA": A, "n_flights": n_fl, "cab": cab0, "cabg": cab1, "cab_img": own, "cab_green": flash, "cab_pal": pal}
    for k, p, most in (("patA", pA, MAX_A), ("patB", pB, MAX_B)):
        out[k] = [np.frombuffer(b, np.uint8).reshape(8, 8) for b in p]
        assert len(out[k]) <= most, f"{k}: {len(out[k])} patterns pass {most}"
    out["tB"], out["mB"] = tile_map(nB)
    out["tA"], out["mA"] = tile_map(nA)
    assert len(out["tA"]) <= 256 and len(out["tB"]) <= 256, (len(out["tA"]), len(out["tB"]))
    check(out)
    c, nc, r, nr = out["late_at"] = late_box()
    out["late"] = out["mA"][c:c + nc, r:r + nr].copy()
    assert (C.flights()[:, C.LATE[2] - 8:C.LATE[2] + 8] >= 0).any() and out["late"].any()
    return out


def check(L):
    """The pictures again from the patterns, the names and the tile maps."""
    for pats, tiles, m, names, idx in ((L["patB"], L["tB"], L["mB"], L["nB"], L["idxB"]), (L["patA"], L["tA"], L["mA"], L["nA"], L["idxA"])):
        inv = np.array(sorted(tiles, key=tiles.get))
        q = inv[m]                                                   # column, row, (TL, BL, TR, BR)
        n = np.zeros_like(names)
        n[0::2, 0::2], n[1::2, 0::2], n[0::2, 1::2], n[1::2, 1::2] = (q[:, :, k].T for k in range(4))
        assert (n == names).all(), "the tile map does not rebuild the names"
        p = np.stack(pats)[names]
        assert (p.transpose(0, 2, 1, 3).reshape(idx.shape) == idx).all(), "the patterns do not rebuild the layer"
    for names, img in ((L["cab"], L["cab_img"]), (L["cabg"], L["cab_green"])):
        p = np.stack(L["patA"])[names]
        assert (p.transpose(0, 2, 1, 3).reshape(img.shape) == img).all(), "the cab's"


if __name__ == "__main__":
    import nf3_bank0 as B0
    f = B0.fit(range(1), kicks=20)
    print(f["joined"])
    z = np.load(C.G4 / "fit4.npz")
    L = build(f, z["penmap"][15])
    print("layer A", len(L["patA"]), "patterns, the flights'", L["n_flights"], "tiles", len(L["tA"]), "; layer B", len(L["patB"]), "tiles", len(L["tB"]))
    for n, p in (("A", L["patA"]), ("B", L["patB"])):
        raw = C.vram_rows(p)
        print(n, len(raw), [(len(z), r) for z, r in C.streams(raw, 16384)])
    for n, m in (("A", L["mA"]), ("B", L["mB"])):
        print(n, "map", len(C.zx(m.astype(np.uint8).tobytes())))
