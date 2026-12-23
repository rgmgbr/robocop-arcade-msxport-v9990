#!/usr/bin/env python3
"""oc3_robots.py: the two big robots of round 8's fight, $2A (olive) and $2C (ED-209), as patterns and names of layer A.

Both wear the arcade's palette 1 and stand on the same legs, so ONE set of patterns serves them both, in N12 shared colours (bank 3 while the
fight is on: nobody else in the window wears it then) and three greens for the picture of a hit. Each robot turns green alone: by the names of
the green patterns, not by a palette.

    colours() -> the bank's entries: the arcade's pen -> 1 to 12, the colours, and each entry's green (13 to 15)
    build()   -> the patterns that face right, plain; the names of the pictures that face right, by block

The pictures (PICS): 0-7 the olive robot's frames 1 to 8; 8-31 ED-209's, 3 x (frame - 1) + gun; 32-37 ED-209's while it dies: its body is
frame 1 and the gun stays where it was, 3 or 6 px up: 32 + 3 x (that / 3 - 1) + gun.
Facing left is the mirror of facing right, dot for dot (a dot at d stands at 1 - d; proven here for all of them): so the ROM holds the pictures
that face right only, and the loader makes the other three blocks from the first:
    block 0 right, plain; block 1 left, plain; block 2 right, green; block 3 left, green
in the same order, so that a name is the block's first number + the same small number, and a row that faces left is the same row read backwards.
The grid: a robot's cells stand on it when layer A's y scroll is one dot less than layer B's (GY 7), the least patterns with the two layers'
x scrolls equal."""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import oc3_sprites as S  # noqa: E402
import jy3_bank0 as B4  # noqa: E402

J, V = C.J, C.V
N12, NGREEN = 12, 3
GX, GY = 7, 7                                   # a robot's place modulo 8 in layer A's own dots
OX, OY, W, H = 104, 144, 208, 160               # the pictures here: his place at (OX, OY)
# the arcade's pens 1 to 15 by shared entry (0 to 11): the best of a long search over both robots' pixels
GROUPS = (3, 3, 5, 8, 1, 1, 6, 10, 11, 9, 4, 2, 0, 7, 7)
COLS, ROWS2A, ROWS2C = 15, 15, 14               # the boxes in names
DX, DY2A, DY2C = -55, -119, -111                # their top left from the robot's place, facing right
DXL = 1 - (DX + 8 * COLS - 1)                   # facing left


def pics():
    """[(name, which robot, cells facing right, cells facing left)] in the pictures' order."""
    out = [(f"2A/{f}", 0, *[C.frame_cells(C.OLIVE, f, face, 1) for face in (0, 1)]) for f in range(1, 9)]
    ed = lambda f, g, bob: [C.frame_cells(C.ED, f, face, 1) + S.gun_cells(g, bob, face) for face in (0, 1)]                # noqa: E731
    out += [(f"2C/{f}/{g}", 1, *ed(f, g, S.BOB[f])) for f in range(1, 9) for g in range(3)]
    return out + [(f"2C/dying/{g}/{bob}", 1, *ed(1, g, bob)) for bob in (3, 6) for g in range(3)]


def number(which, body, gun, bob):
    """A picture's number from the state's fields (oc3_state.py's robots)."""
    if which == 0:
        return body - 1
    return 8 + 3 * (body - 1) + gun if bob == S.BOB[body] else 32 + 3 * (bob // 3 - 1) + gun


def draw(cs):
    """The arcade's pens of cells around a place."""
    img = np.zeros((H, W), np.uint8)
    for c, p, fx, fy, dx, dy, *_ in cs:
        q = V.cell_pens(J.cells(), c, fx, fy)
        t = img[dy + OY:dy + OY + 16, dx + OX:dx + OX + 16]
        t[q > 0] = q[q > 0]
    return img


_pens = None


def pictures():
    """{number: the arcade's pens of the picture facing right}, and the proof that facing left is its mirror."""
    global _pens
    if _pens is None:
        _pens = {}
        for k, (name, _, right, left) in enumerate(pics()):
            a, b = draw(right), draw(left)
            m = np.zeros_like(a)
            x = np.arange(W)
            ok = (2 * OX + 1 - x >= 0) & (2 * OX + 1 - x < W)
            m[:, x[ok]] = a[:, 2 * OX + 1 - x[ok]]
            assert (m == b).all(), (name, "is no mirror")
            _pens[k] = a
    return _pens


def weights():
    """Each pen's share of the pixels: a robot's pictures count alike, the two robots too."""
    n = np.zeros((2, 16))
    for k, img in pictures().items():
        which = pics()[k][1]
        n[which] += np.bincount(img.ravel(), minlength=16) / (8 if which == 0 else 30)
    n[:, 0] = 0
    n /= n.sum(1, keepdims=True)
    return n


def colours():
    """{"pens": the arcade's pen -> entry 1-12, "bank": 16 x 3 (5 bits), "green": entry 1-12 -> 13-15, "loss": ...}."""
    w = weights()
    both, pal = w.mean(0)[1:], C.pal()
    src = [pal[256 + 16 * p + 1:256 + 16 * p + 16].astype(np.float64) for p in (1, 15)]
    D = [B4.cost_all(s).astype(np.float64) for s in src]
    g = np.array(GROUPS)
    plain = [int((both[g == e][:, None] * D[0][g == e]).sum(0).argmin()) for e in range(N12)]
    order = sorted(range(N12), key=lambda e: float(V.lab(V.shown(B4.ALL5[plain[e]][None]))[0, 0]))       # by lightness, the darkest first
    new = {e: i for i, e in enumerate(order)}
    g = np.array([new[e] for e in g])
    plain = [plain[e] for e in order]
    # the greens: the twelve in the order of their own greens' lightness, cut in three
    lg = V.lab(src[1])[:, 0]
    mean = np.array([np.average(lg[g == e], weights=both[g == e] + 1e-9) for e in range(N12)])
    rank, best = np.argsort(mean, kind="stable"), None
    for cut in itertools.combinations(range(1, N12), NGREEN - 1):
        part = np.zeros(N12, np.int64)
        for k, (a, b) in enumerate(zip((0,) + cut, cut + (N12,))):
            part[rank[a:b]] = k
        cost = [(both[part[g] == k][:, None] * D[1][part[g] == k]).sum(0) for k in range(NGREEN)]
        v = sum(float(c.min()) for c in cost)
        if best is None or v < best[0]:
            best = (v, part, [int(c.argmin()) for c in cost])
    _, part, green = best
    bank = np.zeros((16, 3), np.int64)
    bank[1:] = B4.ALL5[plain + green]
    lab = [V.lab(s) for s in src]
    shown = V.lab(V.shown(bank))
    d = [np.sqrt(((lab[0] - shown[1 + g]) ** 2).sum(1)), np.sqrt(((lab[1] - shown[1 + N12 + part[g]]) ** 2).sum(1))]
    loss = {who: [round(float((w[i][1:] * q).sum()), 2) for q in d] for i, who in enumerate(("2A", "2C"))}
    return {"pens": np.concatenate([[0], g + 1]).astype(np.uint8), "bank": bank, "green": np.concatenate([[0], 1 + N12 + part]).astype(np.uint8), "loss": loss,
            "worst": [round(float(q.max()), 2) for q in d]}


def flipped(p):
    """A pattern in the mirror."""
    return p[:, ::-1]


def build(col=None):
    """{"pats": the 8 x 8 patterns facing right (1 on; 0 is the empty one, not in the list), "names": {picture: rows x COLS small numbers},
    "col": colours()}"""
    col = col or colours()
    pats, names = {bytes(64): 0}, {}
    for k, pen in pictures().items():
        img = col["pens"][pen]
        assert ((img > 0) == (pen > 0)).all()
        rows, dy = (ROWS2A, DY2A) if k < 8 else (ROWS2C, DY2C)
        box = img[OY + dy:OY + dy + 8 * rows, OX + DX:OX + DX + 8 * COLS]
        assert box.astype(np.int64).sum() == img.astype(np.int64).sum(), (k, "the picture passes its box")
        t = box.reshape(rows, 8, COLS, 8).transpose(0, 2, 1, 3)
        n = np.zeros((rows, COLS), np.int64)
        for c in range(COLS):
            for r in range(rows):
                n[r, c] = pats.setdefault(t[r, c].tobytes(), len(pats))
        names[k] = n
    return {"pats": [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pats][1:], "names": names, "col": col}


def blocks(R):
    """The four blocks as the loader makes them from the first."""
    right = R["pats"]
    left = [flipped(p) for p in right]
    g = R["col"]["green"]
    return [right, left, [g[p] for p in right], [g[p] for p in left]]


def check(R):
    """Every picture again from the names and the four blocks, both ways, plain and green, against the arcade's cells."""
    bl = [np.concatenate([np.zeros((1, 8, 8), np.uint8), np.stack(b)]) for b in blocks(R)]
    pens, green = R["col"]["pens"], R["col"]["green"]
    for k, (name, which, right, left) in enumerate(pics()):
        n = R["names"][k]
        for face, cs in enumerate((right, left)):
            dy = DY2C if which else DY2A
            pen = draw(cs)
            for hit in (0, 1):
                p = bl[face + 2 * hit][n[:, ::-1] if face else n].transpose(0, 2, 1, 3).reshape(8 * n.shape[0], 8 * COLS)
                img = np.zeros((H, W), np.uint8)
                x = OX + (DXL if face else DX)
                img[OY + dy:OY + dy + p.shape[0], x:x + p.shape[1]] = p
                want = pens[pen]
                assert (img == (green[want] if hit else want)).all(), (name, face, hit)


if __name__ == "__main__":
    c = colours()
    print("pens", c["pens"].tolist(), "green", c["green"].tolist())
    print("bank 3", " ".join("%d,%d,%d" % tuple(q) for q in c["bank"].tolist()[1:]))
    print("mean dE plain, hit:", c["loss"], "worst", c["worst"])
    R = build(c)
    check(R)
    print(len(R["pats"]), "patterns facing right,", len(R["names"]), "pictures; boxes", COLS, "x", ROWS2A, "and", ROWS2C, "from", (DX, DY2A), (DX, DY2C), "facing left from", DXL)
    raw = C.vram_rows(R["pats"])
    nm = b"".join(n.astype("<u2").tobytes() for n in R["names"].values())
    print("patterns", len(raw), [(len(z), r) for z, r in C.streams(raw, 16256)], "names", len(nm), len(C.zx(nm)))
