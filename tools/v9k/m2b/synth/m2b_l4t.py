#!/usr/bin/env python3
"""Step m2b, part synth: L4 with the HUD's bands kept in layer B (L2t's rule on L4), measured with l1l4's own tools.

    M2B_RUNS=<the run folders> V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/synth/m2b_l4t.py OUTDIR
(after l1l4_layers.py and l1l4_bands.py, with the same M2B_RUNS)

l1l4's L4 (k = 8: bank 1 = the props' 8 entries and 7 for the scenery cells moved into layer A) takes bank 1's
entries on every band, so the HUD's top group needs 5-7 merges on stretches A-D (bands.json). Here the moved cells
that window A shows on a HUD band at any frame of MAME runs m2n and m2q go back into layer B (L1's picture there):
- L4t:  the top band (window lines 0-35, l1l4_bands.TOP);
- L4tb: the top band and the bottom band (lines 192-211, l1l4_bands.BOT).
Bank 1 is l1l4's k8 bank as fitted (not refitted: I, a refit can only do better on the cells left). Each variant is
written as l1l4's layers_L4.npz into OUTDIR/<variant>/ beside links to l1l4's layers.npz and layers.json, and
tools/v9k/m2b/l1l4/l1l4_bands.py's main() is run there unchanged: its L4_k8 is then the variant, and its L1 designs
repeat l1l4's own figures (a check). OUTDIR/l4t.json: the cells moved and the scenery and the car by stretch
(l1l4_layers.figs, as layers.json's by_stretch).
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "l1l4"))

import l1l4common as L  # noqa: E402
import l1l4_bands as LB  # noqa: E402
import l1l4_layers as LY  # noqa: E402

A = L.A
X0, Y0, H, W = LB.X0, LB.Y0, LB.H, LB.W


def band_cells(cams, lines):
    """(H // 8, W // 8) bool: the 8 x 8 world cells window A shows on window lines `lines` at any camera."""
    m = np.zeros((H, W), bool)
    for wx, wy in cams:
        a0, a1 = max(0, wy + lines[0] - Y0), min(H, wy + lines[1] + 1 - Y0)
        b0, b1 = max(0, wx - X0), min(W, wx + 256 - X0)
        if a0 < a1 and b0 < b1:
            m[a0:a1, b0:b1] = True
    return m.reshape(H // 8, 8, W // 8, 8).any((1, 3))


def main(outdir):
    outdir = Path(outdir)
    src = L.OUT
    Ld = np.load(src / "layers.npz")
    L4 = dict(np.load(src / "layers_L4.npz"))
    cams = set()
    for run in ("m2n", "m2q"):
        tab, _ = A.frames(run)
        cams |= {(int(r[4]), int(r[5])) for r in tab}
    top = band_cells(cams, (0, LB.TOP - 1))
    bot = band_cells(cams, (LB.BOT, A.WIN_H - 1))
    world = A.load_world()
    sm = LY.stretch_masks(world)
    op, car_m, car_rgb = world["opaque"], Ld["car_mask"], Ld["car_rgb"]
    show1 = Ld["show1"].astype(np.int64)
    rep = {"cameras": len(cams), "moved_k8": int(L4["moved_k8"].sum()), "variants": {}}
    for name, keep_b in (("L4t", top), ("L4tb", top | bot)):
        d = outdir / name
        d.mkdir(parents=True, exist_ok=True)
        for f in ("layers.npz", "layers.json"):
            if not (d / f).exists():
                os.symlink(src / f, d / f)
        moved = L4["moved_k8"] & ~keep_b
        px = np.repeat(np.repeat(L4["moved_k8"] & keep_b, 8, 0), 8, 1)
        show4 = L4["show4_k8"].astype(np.int64).copy()
        show4[px] = show1[px]
        v = dict(L4)
        v["show4_k8"], v["moved_k8"] = show4.astype(np.uint8), moved
        np.savez_compressed(d / "layers_L4.npz", **v)
        by = {}
        for sn in "ABCDE":
            scen = sm[sn] & op & ~car_m
            cm = sm[sn] & car_m
            by[sn] = {"scenery": LY.figs(world["rgb"][scen], show4[scen]),
                      "car": LY.figs(car_rgb[cm], show4[cm]) if cm.any() else None,
                      "cells_in_A": int((moved & sm[sn].reshape(H // 8, 8, W // 8, 8).any((1, 3))).sum())}
        rep["variants"][name] = {"cells_moved": int(moved.sum()), "cells_kept_in_B": int((L4["moved_k8"] & keep_b).sum()),
                                 "by_stretch": by}
        L.OUT = d                                   # l1l4_bands reads and writes L.OUT
        LB.main()
        L.OUT = src
    json.dump(rep, open(outdir / "l4t.json", "w"), indent=1, default=int)
    for name, r in rep["variants"].items():
        print(name, r["cells_moved"], "moved,", r["cells_kept_in_B"], "kept in B")
        for sn, e in r["by_stretch"].items():
            s = e["scenery"]
            print("   ", sn, "scenery", s["colours_shown"], s["mean_dE"], s["p95_dE"], s["max_dE"], s["breaks_pct"],
                  "cells in A", e["cells_in_A"], "car", None if e["car"] is None else
                  (e["car"]["mean_dE"], e["car"]["p95_dE"], e["car"]["breaks_pct"]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
