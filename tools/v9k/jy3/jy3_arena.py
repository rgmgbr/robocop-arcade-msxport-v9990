#!/usr/bin/env python3
"""jy3_arena.py: the arena's pictures (plan 3.5; the camera stands at 1792, 384): the scenery as one layer, the vehicles' bodies
as tiles of layer A, the still vehicle over the scenery, the cells that cover whoever stands behind it, the arm and the claws.

    build(fit, book) -> a dict with everything mkv9map4.py writes

- The scenery: the front's entry where it has one, else the back's, on the arcade's own 8 x 8 grid (both layers' tiles agree in
  it: world 1792 and 640, 416 and 512 are multiples of 8). 32 columns by 27 rows; the window's line 0 is the fifth line of the
  first row (world y 420 = 416 + 4).
- A body is the vehicle's own cells (palettes 1 and 2) without its riders, 112 x 144, at (x - 47, y - 143) for the right vehicle and
  (x - 63, y - 143) for the left one: 14 x 18 tiles. The riders' visible pixels (palette 11) are a record of their own.
- The green flash is the same picture in palette 15's greens, bank 2's entries 7, 8 and 12: names for other patterns, shown with
  layer A's bank at 2 (R#13). MAME's captures: one vehicle flashes at a time, its arm and claws not with it."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402
import jy3_sprites as S  # noqa: E402

J, V = C.J, C.V
AX, AY, AC, AR = 1792, 416, 32, 27                       # the arena's box of tiles in the front's world
BODY_X = {0: -47, 1: -63}                                # the body's left edge from its x, by facing (0 the right vehicle)
BODY_Y, BW, BH = -143, 112, 144
REST = {0: 2046, 1: 1791}                                # where a vehicle stands while the other has its turn (the captures)
VY = 607


def picture(cells_, rows, x0, y0, w, h):
    """The arcade's picture of the cells (back first) as (palette row, pen) arrays, w x h from (x0, y0)."""
    cells = J.cells()
    pal, pen = np.zeros((h, w), np.int64), np.zeros((h, w), np.int64)
    for code, p, fx, fy, x, y, fl in cells_:
        q = V.cell_pens(cells, code, fx, fy)
        a0, a1, b0, b1 = max(0, y - y0), min(h, y - y0 + 16), max(0, x - x0), min(w, x - x0 + 16)
        if a0 >= a1 or b0 >= b1:
            continue
        s = q[a0 - y + y0:a1 - y + y0, b0 - x + x0:b1 - x + x0]
        m = s > 0
        pal[a0:a1, b0:b1][m] = rows(code, p)
        pen[a0:a1, b0:b1][m] = s[m]
    return pal, pen


def tile(img):
    h, w = img.shape
    return img.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3)


def names_of(img, pats):
    t = tile(img)
    return np.array([[pats.setdefault(t[r, c].astype(np.uint8).tobytes(), len(pats)) for c in range(t.shape[1])] for r in range(t.shape[0])])


def cut16(img, bank, ox, oy):
    """The picture as pieces of 16 x 16 (the re-cut's placement), offsets from (ox, oy)."""
    h, w = img.shape
    H, W = -(-h // 16) * 16, -(-w // 16) * 16
    q = np.zeros((H, W), np.uint8)
    q[:h, :w] = img
    pcs = [(q[y:y + 16, x:x + 16], bank, False, x, y) for y in range(0, H, 16) for x in range(0, W, 16) if q[y:y + 16, x:x + 16].any()]
    NC = C.RC.Cells()
    out = []
    for cid, fx, fy, fl, x, y in C.RC.recut_group(pcs, NC, []):
        px = NC.imgs[cid]
        px = px[:, ::-1] if fx else px
        out.append((px[::-1] if fy else px, bank, fl, x + ox, y + oy))
    return out


def build(fit, bk, log=print):
    pm = bk.penmap
    seen = S.observed()
    fx0, fy0 = AX, AY
    F = fit["front"][fy0:fy0 + 8 * AR, fx0:fx0 + 8 * AC]
    bx, by = 192 + (AX >> 2), 384 + (384 >> 2) + AY - 384
    Bk = fit["back"][by:by + 8 * AR, bx:bx + 8 * AC]
    scen = np.where(F > 0, F, Bk).astype(np.uint8)
    patB = {}
    nS = names_of(scen, patB)
    n_scen = len(patB)
    out = {"scen": scen, "names": nS, "n_scen": n_scen}
    bodies, greens, riders = {}, {}, {}
    g15 = pm[15]
    for face in (0, 1):
        for f in (1, 2):
            pal, pen = picture(seen[(0x22, f, 1, face, 0, False)], lambda c, p: p, BODY_X[face], BODY_Y, BW, BH)
            m = (pal == 1) | (pal == 2)
            bodies[(face, f)] = np.where(m, pm[pal, pen], 0).astype(np.uint8)
            greens[(face, f)] = np.where(m, g15[pen], 0).astype(np.uint8)
            riders[(face, f)] = np.where(pal == 11, pm[11][pen], 0).astype(np.uint8)
        assert (riders[(face, 1)] == riders[(face, 2)]).all()
    out.update(bodies=bodies, greens=greens, riders=riders)
    patA = {bytes(64): 0}
    nA = {k: names_of(v, patA) for k, v in bodies.items()}
    n_body = len(patA)
    patG = {bytes(64): 0}
    nG = {k: names_of(v, patG) for k, v in greens.items()}
    out.update(patA=patA, namesA=nA, patG=patG, namesG=nG)
    for face in (0, 1):
        bk.named.setdefault("RIDER", [None, None])[face] = bk.add(cut16(riders[(face, 1)], int(bk.bank_of[11]), BODY_X[face], BODY_Y - S.VEH_DY))
    # the still vehicle over the scenery (its rest place), both track frames, and green
    still, cover = {}, {}
    for face in (0, 1):
        x0 = REST[face] + BODY_X[face] - AX
        y0 = VY + BODY_Y - AY
        a, b = max(0, x0), min(256, x0 + BW)
        for f in (1, 2):
            img = scen.copy()
            q = bodies[(face, f)][:, a - x0:b - x0]
            t = img[y0:y0 + BH, a:b]
            t[:] = np.where(q > 0, q, t)
            c0, c1 = a // 8, (b + 7) // 8
            still[(face, f)] = (c0, y0 // 8, names_of(img[y0 // 8 * 8:y0 // 8 * 8 + BH, c0 * 8:c1 * 8], patB))
            vis = np.zeros((BH, BW), np.uint8)
            vis[:, a - x0:b - x0] = q
            cover[(face, f)] = vis
    out.update(still=still, cover=cover, patB=patB, n_still=len(patB) - n_scen)
    return out


if __name__ == "__main__":
    import jy3_bank0 as B0
    f = B0.fit(seeds=range(1))
    b = S.build(f["pens"])
    a = build(f, b)
    print("scenery patterns", a["n_scen"], "still vehicles add", a["n_still"], {k: (v[0], v[1], v[2].shape) for k, v in a["still"].items()})
    for face in (0, 1):
        print("body", face, "patterns in its two frames", len(set(a["namesA"][(face, 1)].ravel()) | set(a["namesA"][(face, 2)].ravel())), "green",
              len(set(a["namesG"][(face, 1)].ravel()) | set(a["namesG"][(face, 2)].ravel())), "tiles that differ between the frames",
              int((a["namesA"][(face, 1)] != a["namesA"][(face, 2)]).sum()))
    print("all bodies", len(a["patA"]), "green", len(a["patG"]))
