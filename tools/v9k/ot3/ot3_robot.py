#!/usr/bin/env python3
"""ot3_robot.py: the big robot of round 9's fight, $25 (round 1's ED-209 in its colours, on round 8's legs), as patterns and names of layer A.

It is round 8's $2C cell for cell but for a pod at its head (cells $8F5 and $982-$988, in front of the body, under the gun). So its pictures are made of round 8's own
patterns (rob8_0 to rob8_2, tools/v9k/oc3/oc3_robots.py: the same twelve groups of pens, the same grid) and of a few new ones, the pod's.

    colours() -> bank 3 while it is there: round 8's pens, the twelve colours for its palette 1, and the twelve for its hit (palette 15's greens):
                 it is alone in that bank, so a hit exchanges the bank's twelve entries; the names stay
    build()   -> the new patterns, the names of the thirty pictures by small numbers (1 to 1,120 round 8's, from POD_N on the pod's), and the
                 same as a patch over round 8's names

A picture's number is ED-209's: 3 x (body - 1) + gun, dying 24 + 3 x (bob / 3 - 1) + gun. Facing left is the mirror of facing right, as on round 8.
Small numbers and blocks: round 8's rule, pattern = RB0 + RBLK x facing + small number, and RSKIP more from RSPLIT on: the pod's stand where round 8
has its first green block, facing left where it has the second one."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import oc3_layers as LY8  # noqa: E402
import oc3_robots as RB8  # noqa: E402
import oc3_sprites as S8  # noqa: E402
import jy3_bank0 as B4  # noqa: E402

J, V = C.J, C.V
COLS, ROWS, DX, DY, DXL = RB8.COLS, RB8.ROWS2A, RB8.DX, RB8.DY2A, RB8.DXL       # the box: $2A's (the pod's top stands a row of names over $2C's box)
RB0, RBLK, RSPLIT, RSKIP = LY8.robot_first(0), LY8.BLOCK, LY8.A1_N, LY8.A2_ADD
POD_N = 2 * RBLK                                # the pod's small numbers begin behind this one
POD_MOST = 192                                  # six half rows
N12 = RB8.N12


def cells_of(body, gun, bob, face):
    return C.frame_cells(C.BIG, body, face, 1) + S8.gun_cells(gun, bob, face)


def pics():
    """[(name, cells facing right, facing left)] by number: 24 alive, 6 dying (the body's frame 1, the gun where it was)."""
    out = [(f"{f}/{g}", *[cells_of(f, g, S8.BOB[f], face) for face in (0, 1)]) for f in range(1, 9) for g in range(3)]
    return out + [(f"dying/{g}/{bob}", *[cells_of(1, g, bob, face) for face in (0, 1)]) for bob in (3, 6) for g in range(3)]


def half_rows(raw):
    """The patterns of a stream's bytes: 1 KB a half row, 32 patterns by lines."""
    b = np.frombuffer(raw, np.uint8).reshape(-1, 8, 32, 4)
    return np.stack([b >> 4, b & 15], -1).reshape(-1, 8, 32, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)


def colours():
    z = np.load(C.G8 / "fit8.npz")
    pens = z["duo_pens"].astype(np.int64)
    w = np.zeros(16)
    for _, right, _ in pics()[:24]:
        w += np.bincount(RB8.draw(right).ravel(), minlength=16)
    w[0] = 0
    w /= w.sum()
    pal, out, rep = C.pal(), {}, {}
    for key, p in (("plain", 1), ("hit", 15)):
        src = pal[256 + 16 * p:272 + 16 * p].astype(np.float64)
        D = B4.cost_all(src).astype(np.float64)
        bank = np.zeros((16, 3), np.int64)
        for e in range(1, N12 + 1):
            m = pens == e
            bank[e] = B4.ALL5[int((w[m][:, None] * D[m]).sum(0).argmin())]
        d = np.sqrt(((V.lab(src) - V.lab(V.shown(bank).astype(np.float64))[pens]) ** 2).sum(1))
        out[key], rep[key] = bank, (round(float((w * d).sum()), 2), round(float(d[1:].max()), 1))
    return {"pens": pens, "bank": out["plain"], "hit": out["hit"], "loss": rep}


def build():
    col = colours()
    old = half_rows((C.G8 / "rob8.bin").read_bytes())
    small = {}
    for i, p in enumerate(old):
        small.setdefault(p.tobytes(), i + 1)
    small[bytes(64)] = 0
    pod, names = {}, []
    names8 = np.frombuffer((C.G8 / "rob8n.bin").read_bytes(), "<u2").astype(np.int64)
    at8 = 8 * COLS * RB8.ROWS2A
    names8 = np.pad(names8[at8:].reshape(-1, RB8.ROWS2C, COLS), ((0, 0), (ROWS - RB8.ROWS2C, 0), (0, 0)))       # ($2C's, an empty row over them)
    for name, right, left in pics():
        a, b = RB8.draw(right), RB8.draw(left)
        x = np.arange(RB8.W)
        ok = (2 * RB8.OX + 1 - x >= 0) & (2 * RB8.OX + 1 - x < RB8.W)
        m = np.zeros_like(a)
        m[:, x[ok]] = a[:, 2 * RB8.OX + 1 - x[ok]]
        assert (m == b).all(), (name, "is no mirror")
        img = col["pens"][a]
        box = img[RB8.OY + DY:RB8.OY + DY + 8 * ROWS, RB8.OX + DX:RB8.OX + DX + 8 * COLS]
        assert box.sum() == img.sum(), (name, "the picture passes its box")
        t = np.ascontiguousarray(box.astype(np.uint8)).reshape(ROWS, 8, COLS, 8).transpose(0, 2, 1, 3)
        n = np.zeros((ROWS, COLS), np.int64)
        for r in range(ROWS):
            for c in range(COLS):
                k = t[r, c].tobytes()
                n[r, c] = small[k] if k in small else pod.setdefault(k, POD_N + 1 + len(pod))
        names.append(n)
    names = np.stack(names)
    assert len(pod) <= POD_MOST, len(pod)
    # the patch: the box in which the names differ from round 8's, over all the pictures
    d = names != names8
    rows, cols = np.flatnonzero(d.any((0, 2))), np.flatnonzero(d.any((0, 1)))
    box = (int(rows[0]), int(cols[0]), int(rows[-1] - rows[0] + 1), int(cols[-1] - cols[0] + 1))
    R = {"pats": [np.frombuffer(b, np.uint8).reshape(8, 8) for b in pod], "names": names, "names8": names8, "patch_box": box,
         "patch": names[:, box[0]:box[0] + box[2], box[1]:box[1] + box[3]], "changed": int(d.sum()), "col": col, "old": old}
    check(R)
    return R


def pattern(n, face):
    """The pattern's number in layer A of a small number."""
    if n == 0:
        return 0
    v = RB0 + RBLK * face + n
    return v + RSKIP if v >= RSPLIT else v


def vram(R):
    """{number: pattern} of layer A's half: round 8's block and the pod's, facing right, and both in the mirror."""
    out = {}
    for face in (0, 1):
        for first, ps in ((1, R["old"]), (POD_N + 1, R["pats"])):
            for i, p in enumerate(ps):
                if p.any() or first == 1:
                    out[pattern(first + i, face)] = p[:, ::-1] if face else p
    return out


def check(R):
    """Every picture again, both ways, from the names and the patterns' places, against the arcade's cells."""
    v, pens = vram(R), R["col"]["pens"]
    rows = {n // 64 for n in v}
    assert not rows & (set(range(14, 39)) | {0} | set(range(96, 128))), sorted(rows)
    v[0] = np.zeros((8, 8), np.uint8)
    for k, (name, right, left) in enumerate(pics()):
        for face, cs in enumerate((right, left)):
            n = R["names"][k][:, ::-1] if face else R["names"][k]
            p = np.stack([v[pattern(int(q), face)] for q in n.ravel()]).reshape(ROWS, COLS, 8, 8).transpose(0, 2, 1, 3).reshape(8 * ROWS, 8 * COLS)
            img = np.zeros((RB8.H, RB8.W), np.int64)
            x = RB8.OX + (DXL if face else DX)
            img[RB8.OY + DY:RB8.OY + DY + 8 * ROWS, x:x + 8 * COLS] = p
            assert (img == pens[RB8.draw(cs)]).all(), (name, face)


if __name__ == "__main__":
    R = build()
    c = R["col"]
    print("bank 3", " ".join("%d,%d,%d" % tuple(q) for q in c["bank"][1:N12 + 1].tolist()), "; hit", " ".join("%d,%d,%d" % tuple(q) for q in c["hit"][1:N12 + 1].tolist()), "mean dE, worst", c["loss"])
    raw = C.vram_rows(R["pats"] + [np.zeros((8, 8), np.uint8)] * (POD_MOST - len(R["pats"])))
    nm, pt = R["names"].astype("<u2").tobytes(), R["patch"].astype("<u2").tobytes()
    print(len(R["pats"]), "new patterns", len(raw), "B, packed", len(C.zx(raw)), "; the names whole", len(nm), len(C.zx(nm)), "; as a patch", R["patch_box"], len(pt), len(C.zx(pt)), "names changed", R["changed"])
    lo = (R["patch"] - POD_N)
    print("patch as bytes", len(C.zx(np.where(R["patch"] > POD_N, lo, 0).astype(np.uint8).tobytes())), "numbers under POD_N in the patch", int((R["patch"] <= POD_N).sum()), "that differ from round 8's",
          int(((R["patch"] <= POD_N) & (R["names8"][:, R["patch_box"][0]:R["patch_box"][0] + R["patch_box"][2], R["patch_box"][1]:R["patch_box"][1] + R["patch_box"][3]] != R["patch"])).sum()))
    rows = {}
    for n in vram(R):
        rows.setdefault(n // 64, 0)
        rows[n // 64] += 1
    print("rows of layer A", {r: k for r, k in sorted(rows.items())})
