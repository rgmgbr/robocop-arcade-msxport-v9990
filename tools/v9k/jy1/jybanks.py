#!/usr/bin/env python3
"""jybanks.py: what the V9990's four banks of 16 could hold of map 4 (section d of step jy1's survey, 2026-12-18).

    jybanks.py COLOURS.npz [MAP1.npz] [MAP2FIT.npz]

Figures for the step that designs the palette, not a design. CIE76 dE between the arcade's colour and the V9990's,
weighted by the pixels seen (jycolours.py's OUT.npz); "nearest" is v9conv's rule (hue and lightness guarded).
1. Each sprite palette of map 4 with map 1's three sprite banks (build/v9k/map1_A/sprites.npz) and with map 2's
   (build/v9k/map2_m2f/fit.npz), both as they are: the best bank and what is lost. A palette already in a map's set has
   that map's own bank there, so its cells need no new bytes.
2. By stretch: the front and the back in one bank of 15; the same bank with palette 1, 2 or 14 (map 4's own) in it too."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402

V = J.V
NEW = {1: "lift, vehicles, arms, claws", 2: "rollers, vehicle's wheels", 14: "presses"}


def fit(pal, w, k, bank=None):
    """(figures, bank) of the palette numbers' pixels w in a bank of k, or in the given one."""
    i = np.nonzero(w)[0]
    c5 = V.to5(pal[i])
    u, inv = np.unique(c5, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    src = np.array([pal[i][inv == j][0] for j in range(len(u))])
    ww = np.array([w[i][inv == j].sum() for j in range(len(u))], np.float64)
    if bank is None:
        bank = u if len(u) <= k else V.fit_bank(src, ww, k)[0]
    return V.figures(src, ww, bank[V.nearest(src, bank)]), bank


def show(f):
    return f"{f['mean_dE']} / {f['p95_dE']} / {f['max_dE']} / {f['over15_pct']} / {f['hue_swapped_pct']}"


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    d = np.load(argv[1])
    v9 = J.REPO / "build/v9k"
    m1 = np.load(argv[2] if len(argv) > 2 else v9 / "map1_A/sprites.npz", allow_pickle=True)["banks"]
    m2 = np.load(argv[3] if len(argv) > 3 else v9 / "map2_m2f/fit.npz", allow_pickle=True)["banks"]
    pal = d["pal"]
    st = sorted({k.split("_")[0] for k in d.files if k != "pal"}, key="ABCDEHFG".index)
    spr = sum(d[f"{s}_sprites"] for s in st)
    print("== 1. Each sprite palette in a bank of maps 1 and 2 as they are: mean dE / 95th centile / worst / % over dE 15 / % hue swapped")
    for p in range(16):
        w = np.zeros(1024, np.int64)
        w[256 + 16 * p + 1:272 + 16 * p] = spr[256 + 16 * p + 1:272 + 16 * p]
        if not w.any():
            continue
        out = []
        for nm, b in (("map 1", m1), ("map 2", m2)):
            r = [(fit(pal, w, 15, b[q][1:])[0], q) for q in (1, 2, 3)]
            f, q = min(r, key=lambda x: x[0]["mean_dE"] + x[0]["hue_swapped_pct"])
            out.append(f"{nm} bank {q}: {show(f)}")
        print(f"palette {p} ({int((w > 0).sum())} pens) | " + " | ".join(out))
    print("\n== 2. By stretch, in one bank of 15: the two layers; with a sprite palette of map 4's own beside them (the scenery's loss; the sprite's loss)")
    for s in st:
        a = d[f"{s}_front"] + d[f"{s}_back"]
        f0, _ = fit(pal, a, 15)
        line = [f"{s} | the layers {show(f0)}"]
        for ps in ((1,), (2,), (14,), (2, 14), (1, 2)):
            ws = []
            for p in ps:
                w = np.zeros(1024, np.int64)
                w[256 + 16 * p + 1:272 + 16 * p] = d[f"{s}_sprites"][256 + 16 * p + 1:272 + 16 * p]
                ws.append(w)
            if min(w.sum() for w in ws) < 2000:
                continue
            big = sum(w * max(1.0, 0.25 * a.sum() / w.sum()) for w in ws)
            _, bank = fit(pal, a + big, 15)
            line.append(f"with {' and '.join(f'{p} ({NEW[p]})' for p in ps)}: {show(fit(pal, a, 15, bank)[0])} ; "
                        + " ; ".join(show(fit(pal, w, 15, bank)[0]) for w in ws))
        print(" | ".join(line))


if __name__ == "__main__":
    main(sys.argv)
