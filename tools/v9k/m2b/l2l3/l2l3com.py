#!/usr/bin/env python3
"""Step m2b, part "l2l3" (2026-12-12): the shared pieces of the designs L2 and L3 on map 2's streets.

- L2: the scenery split over layers A and B cell by cell (an 8 x 8 cell wholly in A, bank 1, or in B, bank 0), the props
  ($0A, $0B) as sprites first in the table, every play sprite in front of both layers, two sprite banks (2, 3).
- L3: the scenery in layer A alone (bank 1, its pen 0 clear over the empty layer B and the black backdrop), the props as
  sprites or drawn into A behind the characters (the MSX2 edition's look), three sprite banks (0, 2, 3: MAP2_PLAN T12).

Run from the clone's root with V9K_MAP=2: tools/v9k/m2b/base/m2bapi.py (the base part's API) gives the world, the
windows, MAME's lists and the colour rule (tools/v9k/v9conv.py, K3b's guards). Outputs go to $M2B_RUNS/l2l3 (default
build/v9k/m2b_runs/l2l3), the previews to $M2B_PREV/l2l3 (default build/v9k/previews_map2/l2l3).
"""
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for p in (ROOT / "tools", ROOT / "tools" / "v9k", ROOT / "tools" / "v9k" / "m2b" / "base"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import m2bapi as A  # noqa: E402
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402

RUNS = Path(os.environ.get("M2B_RUNS", ROOT / "build" / "v9k" / "m2b_runs"))   # the step's run folders
OUT = RUNS / "l2l3"
PREVS = Path(os.environ.get("M2B_PREV", ROOT / "build" / "v9k" / "previews_map2"))  # the git-ignored previews
PREV = PREVS / "l2l3"
ST = "ABCDEF"
PROP_PALS = (13, 14)            # $0B the rubble (13), $0A the railings (14): arcade.md a.4
CAR_PAL, CAR_LIGHT_PAL = 5, 4   # the police car $19 and its light (arcade.md a.4)
TOP_BAND, BOT_BAND = (0, 35), (192, 211)   # window A's HUD bands (v9hud course2: HUD_TOP + 32 + SWAP_MARGIN; HUD_BOT - 4)
HUD_TOP_LAST, HUD_BOT_FIRST = 31, 196      # the HUD's groups: window lines 0-31 and 196-211 (K3b, layout A)


def stretch_masks(world, runs=("m2n", "m2q")):
    """Per stretch (A-F): the world pixels window A shows in some frame of the runs (both, as v9layers' figures)."""
    H, W = world["rgb"].shape[:2]
    x0, y0 = world["box"][:2]
    out = {}
    tabs = [A.frames(r)[0] for r in runs]
    for si, sn in enumerate(ST):
        m = np.zeros((H, W), bool)
        pos = np.unique(np.concatenate([t[t[:, 8] == si][:, 4:6] for t in tabs]), axis=0)
        for wx, wy in pos:
            m[max(0, wy - y0):max(0, wy - y0 + V.WIN_H), max(0, wx - x0):max(0, wx - x0 + 256)] = True
        out[sn] = m
    return out


def positions(runs=("m2n", "m2q")):
    """Unique window positions (wx, wy = window A's top left in the world) per stretch, both runs."""
    tabs = [A.frames(r)[0] for r in runs]
    return {sn: np.unique(np.concatenate([t[t[:, 8] == si][:, 4:6] for t in tabs]), axis=0) for si, sn in enumerate(ST)}


def measure_px(src8, dst5):
    """Per-pixel source colours (N, 3) uint8 and the 5-bit colours shown (N, 3): K3b's figures (pixels weighted)."""
    src8 = np.asarray(src8).reshape(-1, 3).astype(np.int64)
    dst5 = np.asarray(dst5).reshape(-1, 3).astype(np.int64)
    if not len(src8):
        return None
    key = np.concatenate([src8, dst5], 1)
    u, cnt = np.unique(key, axis=0, return_counts=True)
    f = V.figures(u[:, :3], cnt, u[:, 3:])
    b = A.breaks(u[:, :3], cnt, u[:, 3:])
    shown = len(np.unique(u[:, 3:], axis=0))
    return {"colours": int(len(np.unique(u[:, :3], axis=0))), "colours_shown": int(shown), "pixels": int(cnt.sum()),
            "mean_dE": f["mean_dE"], "p95_dE": f["p95_dE"], "past_guards_pct": b[0], "hue_pct": b[1],
            "light_pct": b[2], "over15_pct": f["over15_pct"], "max_dE": f["max_dE"]}


def cost_to_bank(u8, bank5):
    """(n, len(bank)) the rule's cost of each source colour to each bank entry (v9conv.cost, K3b's guards)."""
    return V.cost(lab(np.asarray(u8, np.float64)), lab(V.shown(np.asarray(bank5))))


def fit(u8, w, k, fixed5=((0, 0, 0),), restarts=6):
    """v9conv.fit_bank's k free colours beside fixed5 (5-bit), as one bank array."""
    fixed5 = np.asarray(fixed5, np.int64).reshape(-1, 3)
    m = np.asarray(w) > 0
    free, tot = V.fit_bank(np.asarray(u8)[m], np.asarray(w)[m], k, fixed5=fixed5, restarts=restarts)
    return np.concatenate([fixed5, free]), tot


def progress(msg):
    import time
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "progress.txt", "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S") + " l2l3: " + msg + "\n")
