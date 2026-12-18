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
  layer A's bank at 2 (R#13). MAME's captures: one vehicle flashes at a time, its arm and claws not with it.
- The moving vehicle's arm and claws stand in layer A with it (plane_a): the arm has 27 heights, 2 lines apart, so its rod and its cap
  are names (rows of 8 names by height, the boom's tip over them); the claws move at nearly every tick, a pixel at a time, so the
  crossbar and the claws are put together in one of two boxes of patterns, 64 x 40, the body's part of the box over them."""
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
STRIP_COL, STRIP_Y, STRIP_ROWS = {0: -4, 1: 10}, 424, 23      # the arm's columns from the body's left edge, 8 wide; their first line (world)
ARM_X, ARM_Y0, ARM_N = {0: -48, 1: 48}, 519, 27          # the arm from the vehicle's x; its heights: 519 + 2 k
BOX_ROW, BOX_H, PART_F1 = 10, 5, 19                      # the box's first row at k = 0 (+ k // 4), its rows; from this row on the track's frames differ
A_FIRST, A_PATS, B_FIRST = 7232, 896, 1152               # the arena's first pattern in layer A's half (row 113), in B's (row 18)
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


def plane_a(ar, bk):
    """Layer A's patterns and names for the moving vehicle: {"pats": 896 x 8 x 8, "free": slots left, "rest": {(green, face, frame):
    18 x 10 names}, "rows": {face: [8 names, ...]}, "strips": {(face, frame): 29 x 23 row numbers}, "at": {name: (x, y) in the
    arena's picture of patterns, 256 wide}}. A strip: 27 heights, then the body alone, then the body alone in green; row number 255:
    a row of the box. Names count from the arena's first pattern."""
    seen, pm = S.observed(), bk.penmap
    rows = lambda c, p: p                                                              # noqa: E731
    pats, used = np.zeros((A_PATS, 8, 8), np.uint8), np.zeros((A_PATS // 32, 32), bool)
    used[0, 0] = True
    index, at = {bytes(64): 0}, {}

    def fixed(name, col, row, w, h, img=None):
        assert not used[row:row + h, col:col + w].any(), name
        used[row:row + h, col:col + w] = True
        at[name] = (8 * col, 8 * row)
        if img is not None:
            assert img.shape == (8 * h, 8 * w), (name, img.shape)
            t = tile(img)
            for r in range(h):
                for c in range(w):
                    n = 32 * (row + r) + col + c
                    pats[n] = t[r, c]
                    index.setdefault(t[r, c].astype(np.uint8).tobytes(), n)

    def entries(cells_, x0, y0, w, h):
        pal, pen = picture(cells_, rows, x0, y0, w, h)
        assert set(np.unique(pal)) <= {0, 1, 2}, np.unique(pal)
        return np.where(pal > 0, pm[pal, pen], 0).astype(np.uint8)
    arm = {face: seen[(0x23, 1, 1, face, 0, False)] for face in (0, 1)}
    claw = {(face, f): seen[(0x24, f, 1, face, 0, False)] for face in (0, 1) for f in (1, 2)}
    fixed("BOX0", 24, 0, 8, BOX_H)
    fixed("BOX1", 24, 5, 8, BOX_H)
    strip = {}
    for face in (0, 1):
        fixed(f"CLAW{face}", 24, 10 + 4 * face, 8, 4, np.hstack([entries(claw[(face, f)], -15, -31, 32, 32) for f in (1, 2)]))
        fixed(f"BAR{face}", 24 + 4 * face, 18, 4, 3, entries(arm[face], -15, -23, 32, 24))
        for f in (1, 2):                                             # the body in the strip's columns: 64 x 184
            q = np.zeros((8 * STRIP_ROWS, 8 * 40), np.uint8)
            q[VY + BODY_Y - STRIP_Y:, 80:80 + BW] = ar["bodies"][(face, f)]
            strip[(face, f)] = q[:, 80 + 8 * STRIP_COL[face]:80 + 8 * STRIP_COL[face] + 64]
            g = np.zeros_like(q)
            g[VY + BODY_Y - STRIP_Y:, 80:80 + BW] = ar["greens"][(face, f)]
            strip[(face, f, "green")] = g[:, 80 + 8 * STRIP_COL[face]:80 + 8 * STRIP_COL[face] + 64]
        c0 = 32 if face == 0 else 0                                  # the body's half of the box
        assert not strip[(face, 1)][:, 32 - c0:64 - c0].any() and not strip[(face, 2)][:, 32 - c0:64 - c0].any()
        a, b = strip[(face, 1)], strip[(face, 2)]
        last = BOX_ROW + (ARM_N - 1) // 4 + BOX_H
        assert (a[:8 * PART_F1] == b[:8 * PART_F1]).all(), "the frames differ above frame 1's part"
        fixed(f"PART{face}0", 16 + 4 * face, 0, 4, last - BOX_ROW, a[8 * BOX_ROW:8 * last, c0:c0 + 32])
        fixed(f"PART{face}1", 16 + 4 * face, 11, 4, last - PART_F1, b[8 * PART_F1:8 * last, c0:c0 + 32])
    slots = [int(n) for n in np.flatnonzero(~used.ravel())]

    def name(t):
        k = np.ascontiguousarray(t).astype(np.uint8).tobytes()
        if k not in index:
            index[k] = slots.pop(0) if slots else 10000 + len(index)
            if index[k] < A_PATS:
                pats[index[k]] = t
        return index[k]

    def names(img):
        t = tile(img)
        return np.array([[name(t[r, c]) for c in range(t.shape[1])] for r in range(t.shape[0])])
    rest = {}
    for green, src in enumerate((ar["bodies"], ar["greens"])):
        for face in (0, 1):
            for f in (1, 2):
                q = src[(face, f)]
                rest[(green, face, f)] = names(q[:, 32:] if face == 0 else q[:, :80])
    table, strips = {}, {}
    for face in (0, 1):
        nums = {}

        def row(v):
            return nums.setdefault(tuple(int(q) for q in v), len(nums))
        for f in (1, 2):
            body = strip[(face, f)]
            out = []
            for k in range(ARM_N):
                pic = entries(arm[face], -31, STRIP_Y - ARM_Y0 - 2 * k, 64, 8 * STRIP_ROWS)
                pic = np.where(body > 0, body, pic)
                b0 = BOX_ROW + k // 4
                assert not (pic != body)[8 * (b0 + BOX_H):].any()
                top, low = names(pic[:8 * b0]), names(body[8 * (b0 + BOX_H):])
                out.append([row(v) for v in top] + [255] * BOX_H + [row(v) for v in low])
            out.append([row(v) for v in names(body)])
            out.append([row(v) for v in names(strip[(face, f, "green")])])
            strips[(face, f)] = np.array(out)
        assert len(nums) < 255
        table[face] = np.array(sorted(nums, key=nums.get))
    short = sum(v >= A_PATS for v in index.values())
    assert not short, f"layer A's patterns: {short} too many"
    return {"pats": pats, "free": len(slots), "rest": rest, "rows": table, "strips": strips, "at": at}


def one_column(bk):
    """The claws cut to one column of 16, for where the crossbar hides the rest: {(face, frame): (the column's first x, the least and
    the most place from the arm's x where the picture is whole)}; each as a record's pieces."""
    seen, pm = S.observed(), bk.penmap
    out = {}
    for face in (0, 1):
        def entries(cells_, dx=0, dy=0):
            pal, pen = picture([(c[0], c[1], c[2], c[3], c[4] + dx, c[5] + dy, c[6]) for c in cells_], lambda c, p: p, -64, -64, 128, 96)
            return np.where(pal > 0, pm[pal, pen], 0).astype(np.uint8)
        bar = entries(seen[(0x23, 1, 1, face, 0, False)])
        for f in (1, 2):
            cs = seen[(0x24, f, 1, face, 0, False)]
            q = entries(cs)
            best = None
            for x0 in range(-16, 2):                                 # the column that keeps the claw whole over the longest run of places
                cut = np.zeros_like(q)
                cut[:, 64 + x0:80 + x0] = q[:, 64 + x0:80 + x0]
                ok = []
                for dx in range(-30, 31):
                    a, b = (np.where(bar > 0, bar, np.roll(np.roll(v, dx, 1), 16, 0)) for v in (q, cut))
                    ok.append((a == b).all())
                runs, at = [], None
                for i, v in enumerate(ok + [False]):
                    if v and at is None:
                        at = i
                    if not v and at is not None:
                        runs.append((i - at, at - 30, i - 31))
                        at = None
                r = max(runs, default=(0, 0, 0))
                if best is None or r[0] > best[0][0]:
                    best = (r, x0, cut)
            (n, lo, hi), x0, cut = best
            ys = np.flatnonzero(cut.any(1))
            pcs = []
            for y in range(int(ys[0]), int(ys[-1]) + 1, 16):
                pcs.append((np.ascontiguousarray(cut[y:y + 16, 64 + x0:80 + x0]), 0, False, x0, y - 64))
            out[(face, f)] = (pcs, x0, lo, hi)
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
    p = plane_a(a, b)
    print("layer A:", A_PATS - p["free"], "of", A_PATS, "patterns; rows", {k: len(v) for k, v in p["rows"].items()}, p["at"])
    for k, (pcs, x0, lo, hi) in one_column(b).items():
        print("claw", k, "one column from", x0, "whole at", lo, "to", hi, "pieces", [(q[3], q[4]) for q in pcs])
