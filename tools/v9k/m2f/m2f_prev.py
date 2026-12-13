#!/usr/bin/env python3
"""Step m2f, item 10: the characters' colours under the final fit beside MAME, 3x, into M2F_PREV (git-ignored: MAME's
pictures go nowhere else), with index.png.

    M2B_RUNS=... D2S_RUNS=... M2F_RUNS=... M2F_PREV=... V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2f/m2f_prev.py SET

For each character, the snapshot (MAME runs m2n and m2q, every 20 ticks) where its cells (m2b's census attribution and
its palette) show the most pixels in a box of at most 112 x 112: MAME's crop | the same crop with every sprite pixel in
the final fit's colour (M2F_OUT/fit.npz; the police car and its light in item 3's bank 3, M2F_OUT/car.npz); RoboCop
also in map 1's colours (build/v9k/map1/sprites.npz). The scenery stays MAME's (this step is the sprites').
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m2fcommon as M  # noqa: E402

D = M.D
V, A = D.V, D.A
import m2bspr_census as CN  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

TARGETS = [("RoboCop: MAME | map 1 | map 2", 0x100, (0, 15), None), ("the hostage $04 (palette 9, teal)", 0x04, (9,), None),
           ("the hostage $04 (palette 10)", 0x04, (10,), None), ("$01 thug, palette 8", 0x01, (8,), None),
           ("$01 thug, palette 10", 0x01, (10,), None), ("$01 thug, palette 12", 0x01, (12,), None),
           ("the chainsaw thug $09", 0x09, (11, 10, 12), None), ("the thrower $1D", 0x1D, (8, 10, 12), None),
           ("the motorcycle $05", 0x05, (3, 8, 10), None), ("the police car $19 and its light", 0x19, (5, 4), None),
           ("the van's riders and passengers ($01 in the arena, F)", 0x01, (8, 10, 12), "F")]
Z = 3


def main(argv):
    cells = sprite_cells(Path(argv[1]))
    n = len(cells)
    M.PREV.mkdir(parents=True, exist_ok=True)
    fit = np.load(M.OUT / "fit.npz")
    banks, bank_of, penmap = fit["banks"], fit["bank_of"], fit["penmap"]
    car = np.load(M.OUT / "car.npz")
    import json
    carpens = json.load(open(M.RUNS / "car.json"))["pens"]
    S1 = np.load(D.ROOT / "build" / "v9k" / "map1" / "sprites.npz")
    sh = lambda c5: np.round(V.shown(np.asarray(c5, np.float64).reshape(1, 3))[0]).astype(np.uint8)  # noqa: E731
    stretch = {}
    U = D.np.load(D.RUNS / "ticks_use.npz")["rows"]
    for r in U:
        stretch[(("m2n", "m2q")[int(r[0])], int(r[1]))] = "ABCDEF"[int(r[2])]

    def colour(p, q, design, attr):
        if design == "m1":
            return sh(S1["banks"][int(S1["bank_of"][p])][S1["penmap"][p][q]])
        if attr == 0x19 or p == 5:
            e = carpens.get(f"{p}:{q}")
            if e is not None:
                return sh(car["bank3"][e])
        if bank_of[p] < 0:
            return None
        return sh(banks[bank_of[p]][penmap[p][q]])
    best = {}
    for run in ("m2n", "m2q"):
        tk = V.read_ticks(A.CAPS[run])
        trace = CN.read_trace(A.CAPS[run])
        C0 = CN.c0_of(tk, trace, cells)
        for t in sorted(tk):
            f = A.CAPS[run] / "snap" / f"t{t:05d}.png"
            if t % 20 or t == 0 or not f.exists():
                continue
            cx, cy, ents = tk[t]
            cl = [(code % n, p, fx, fy, x, y, CN.attribute(p, x, y, trace.get(t, []), cx, cy, C0))
                  for code, p, fx, fy, x, y in V.cells_of(ents)]
            for ti, (name, typ, pals, sn) in enumerate(TARGETS):
                if sn and stretch.get((run, t)) != sn:
                    continue
                mine = [c for c in cl if c[6] == typ and c[1] in pals and 0 <= c[4] and c[4] + 16 <= 256]
                if not mine:
                    continue
                x0, y0 = min(c[4] for c in mine), min(c[5] for c in mine)
                x1, y1 = max(c[4] for c in mine) + 16, max(c[5] for c in mine) + 16
                if x1 - x0 > 112 or y1 - y0 > 112:
                    continue
                px = sum(int((cells[c[0]] > 0).sum()) for c in mine)
                if ti not in best or px > best[ti][0]:
                    best[ti] = (px, run, t, (max(0, x0 - 8), max(V.VIS0, y0 - 8), min(256, x1 + 8), min(248, y1 + 8)), cl)
    rows = []
    for ti, (name, typ, pals, sn) in enumerate(TARGETS):
        if ti not in best:
            rows.append((name + ": not shown in a snapshot", None))
            continue
        px, run, t, (x0, y0, x1, y1), cl = best[ti]
        snap = np.asarray(Image.open(A.CAPS[run] / "snap" / f"t{t:05d}.png").convert("RGB")).copy()
        designs = ["m1", "m2"] if typ == 0x100 else ["m2"]
        pics = [snap]
        for dz in designs:
            img = snap.copy()
            for code, p, fx, fy, x, y, attr in cl:            # later cells over earlier ones (MXC06's order)
                if p in (1, 2, 13, 14) or (dz == "m1" and attr != 0x100):
                    continue
                pens = cells[code]
                pens = pens[:, ::-1] if fx else pens
                pens = pens[::-1] if fy else pens
                for yy, xx in zip(*np.nonzero(pens)):
                    X, Y = x + xx, y + yy - V.VIS0
                    if 0 <= X < 256 and 0 <= Y < 240:
                        c = colour(p, int(pens[yy, xx]), dz, attr)
                        if c is not None:
                            img[Y, X] = c
            pics.append(img)
        crops = [Image.fromarray(p_[y0 - V.VIS0:y1 - V.VIS0, x0:x1]).resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.NEAREST)
                 for p_ in pics]
        w = sum(c.width for c in crops) + 8 * (len(crops) - 1)
        row = Image.new("RGB", (w, crops[0].height), (40, 40, 40))
        xx = 0
        for c in crops:
            row.paste(c, (xx, 0))
            xx += c.width + 8
        fname = f"{ti:02d}_" + "".join(ch if ch.isalnum() else "_" for ch in name.split(":")[0])[:40] + ".png"
        row.save(M.PREV / fname)
        rows.append((f"{name}: {run} tick {t} (MAME | " + (" | ".join("map 1" if d == "m1" else "final fit" for d in designs)) + ")", row))
        M.progress(f"m2f item 10: {fname} {run} {t}")
    W = max(r.width for _, r in rows if r is not None) + 16
    H = sum((r.height if r is not None else 0) + 22 for _, r in rows) + 8
    idx = Image.new("RGB", (W, H), (24, 24, 24))
    dr = ImageDraw.Draw(idx)
    y = 4
    for cap, r in rows:
        dr.text((8, y), cap, fill=(230, 230, 230))
        y += 18
        if r is not None:
            idx.paste(r, (8, y))
            y += r.height + 4
    idx.save(M.PREV / "index.png")
    M.progress(f"m2f item 10: index.png {W} x {H}")


if __name__ == "__main__":
    main(sys.argv)
