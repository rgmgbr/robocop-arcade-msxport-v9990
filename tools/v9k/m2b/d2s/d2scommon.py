#!/usr/bin/env python3
"""Step d2s (2026-12-12): map 2's design L5 measured beside L4t. The shared pieces.

L5 is L1 (the scenery in layer B, the rubble and the railings in layer A, the police car into B) with both layers on
palette bank 0 (R#13 = 00h: [AM] p. 83 and p. 20, layer A's offset PLTO3-2 and layer B's PLTO5-4 are independent), so
banks 1, 2 and 3 are all the sprites': three sprite banks for the characters. The sprites' depth rule is L4t's (a play
sprite behind layer A, PR1, when its 16 x 16 box meets a prop cell's box; list 4's order for the explosions and HELP).

Run from the clone's root with V9K_MAP=2 and:
    M2B_RUNS  m2b's run folders (read only: base, l1l4, l2l3, arena, sprites, synth)
    D2S_RUNS  this step's run folder (default build/v9k/d2s_runs)
    D2S_PREV  this step's previews (default build/v9k/previews_map2/l5; git-ignored, MAME's pictures go nowhere else)
The scripts, in order: d2s_bank0.py (item 1), d2s_sprites.py (items 2-4), d2s_arena.py (item 5), d2s_carry.py (item 6),
d2s_prev.py (item 8). Each imports m2b's parts (tools/v9k/m2b/*) for what they already do.

A layer-A pixel cannot be index 0 (P1's clear code: layer B shows through), so under L5 the props take bank 0's
entries 1-15 only, while the scenery in layer B also has index 0, the black backdrop (R#15). The joint fit here keeps
that apart: a scenery colour may go to black or to an entry, a prop colour to an entry only.
"""
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
M2B_TOOLS = HERE.parent
for p in (M2B_TOOLS / "l1l4", M2B_TOOLS / "l2l3", M2B_TOOLS / "arena", M2B_TOOLS / "sprites", M2B_TOOLS / "synth",
          M2B_TOOLS / "base", ROOT / "tools" / "v9k", ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
sys.path.insert(0, str(HERE))
import m2bapi as A  # noqa: E402
import v9conv as V  # noqa: E402
from msxlevel import lab  # noqa: E402

M2B = Path(os.environ.get("M2B_RUNS", ROOT / "build" / "v9k" / "m2b_runs"))
RUNS = Path(os.environ.get("D2S_RUNS", ROOT / "build" / "v9k" / "d2s_runs"))
PREV = Path(os.environ.get("D2S_PREV", ROOT / "build" / "v9k" / "previews_map2" / "l5"))
X0, Y0, H, W = 256, 256, 512, 1280
SN = "ABCDE"
BLACK5 = np.zeros((1, 3), np.int64)
TOP, BOT = 36, 192                       # window A's HUD bands: top lines 0-35, bottom 192-211 (l1l4_bands)
CUTS = (512, 768, 1144)                  # base's scene cuts on the course (v9scenes.py, map 2)


def progress(msg):
    RUNS.mkdir(parents=True, exist_ok=True)
    with open(RUNS / "progress.txt", "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "d2s: " + msg + "\n")


def de(src8, dst5):
    """CIE76 dE of 8-bit colours against 5-bit colours as the V9990 shows them (per row)."""
    la, lb = lab(np.asarray(src8, np.float64).reshape(-1, 3)), lab(V.shown(np.asarray(dst5, np.float64).reshape(-1, 3)))
    return np.sqrt(((la - lb) ** 2).sum(-1))


def figs(src8, dst5):
    """l1l4_layers.figs (each pixel once: colours, colours shown, mean, p95, max, over 15, past K3b's guards)."""
    import l1l4_layers as LY
    return LY.figs(np.asarray(src8).reshape(-1, 3), np.asarray(dst5).reshape(-1, 3))


def nearest_px(src8, bank5):
    """Each pixel's nearest entry of bank5 (by unique colours)."""
    src8 = np.asarray(src8).reshape(-1, 3)
    if not len(src8):
        return np.zeros(0, np.int64)
    u, inv = np.unique(src8, axis=0, return_inverse=True)
    return V.nearest(u, bank5)[inv.reshape(-1)]


# --- the joint fit of bank 0 (the scenery with the black backdrop; the props with entries 1-15 only)
def _cost_rows(l8, bank5):
    return V.cost(l8, lab(V.shown(np.asarray(bank5, np.int64).reshape(-1, 3))))


def joint_total(ls, ws, lp, wp, bank5):
    """The rule's total cost (v9conv.cost, K3b's guards as costs) of bank5 (16 x 3, entry 0 black): the scenery to any
    entry, the props to entries 1-15."""
    t = 0.0
    if len(ls):
        t += float((_cost_rows(ls, bank5).min(1) * ws).sum())
    if len(lp):
        t += float((_cost_rows(lp, bank5[1:]).min(1) * wp).sum())
    return t


def fit_joint(scen8, sw, prop8, pw, kept=None, restarts=6, seed=1, starts=(), size=16):
    """Bank 0 (16 x 3, 5-bit, entry 0 black) for the scenery (layer B: index 0 is the black backdrop) and the props
    (layer A: entries 1-15 only). kept: {entry: 5-bit colour} held fixed (a scene's entries shown at its cuts). A weighted
    k-means under the rule with the props' allowed set, its centres snapped to 5 bits and refined by +-1 steps (as
    v9conv.fit_bank, which has one allowed set for every colour). starts: 5-bit banks (size x 3) to start from too.
    size: the bank's entries counted from 0 (16; the van's arena under Way B fits black + 8). Returns (bank5, total)."""
    kept = dict(kept or {})
    scen8 = np.asarray(scen8, np.float64).reshape(-1, 3)
    prop8 = np.asarray(prop8, np.float64).reshape(-1, 3)
    sw, pw = np.asarray(sw, np.float64), np.asarray(pw, np.float64)
    ls, lp = lab(scen8), lab(prop8)
    free = [e for e in range(1, size) if e not in kept]
    k = len(free)

    def assemble(c5):
        b = np.zeros((size, 3), np.int64)
        for e, c in kept.items():
            b[e] = c
        b[free] = c5
        return b

    def total(c5):
        return joint_total(ls, sw, lp, pw, assemble(c5))

    cands = []
    union = np.concatenate([scen8, prop8])
    uw = np.concatenate([sw, pw])
    fixed = np.concatenate([BLACK5] + ([np.array([kept[e] for e in sorted(kept)])] if kept else []))
    for r in range(restarts):
        c5, _ = V.fit_bank(union, uw, k, fixed5=fixed, restarts=2, seed=seed + r)
        cands.append(np.asarray(c5, np.int64))
    for s in starts:
        s = np.asarray(s, np.int64)
        cands.append(s[free])
    best = None
    lblack = lab(V.shown(BLACK5))
    for c5 in cands:
        C = V.shown(c5).astype(np.float64)
        for _ in range(30):                                # Lloyd steps with the allowed sets
            lk = lab(V.shown(np.array([kept[e] for e in sorted(kept)]))) if kept else np.zeros((0, 3))
            lc = lab(C)
            cs = V.cost(ls, np.concatenate([lblack, lk, lc]))
            a_s = cs.argmin(1) - 1 - len(kept)
            cp = V.cost(lp, np.concatenate([lk, lc])) if len(lp) else np.zeros((0, len(kept) + k))
            a_p = cp.argmin(1) - len(kept) if len(lp) else np.zeros(0, np.int64)
            nc = C.copy()
            for j in range(k):
                ms, mp = a_s == j, a_p == j
                wsum = sw[ms].sum() + pw[mp].sum()
                if wsum > 0:
                    nc[j] = ((scen8[ms] * sw[ms, None]).sum(0) + (prop8[mp] * pw[mp, None]).sum(0)) / wsum
            if np.allclose(nc, C):
                break
            C = nc
        c5 = V.to5(C)
        tot = total(c5)
        steps = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c])
        for _ in range(12):
            better = False
            for j in range(k):
                for s in steps:
                    t = c5.copy()
                    t[j] = np.clip(t[j] + s, 0, 31)
                    v = total(t)
                    if v < tot - 1e-9:
                        tot, c5, better = v, t, True
            if not better:
                break
        if best is None or tot < best[1]:
            best = (assemble(c5), tot)
    return best


def assign_layers(scen8, prop8, bank5):
    """Indices under bank 0: the scenery's (0-15) and the props' (1-15)."""
    si = nearest_px(scen8, bank5)
    pi = nearest_px(prop8, bank5[1:]) + 1 if len(np.asarray(prop8).reshape(-1, 3)) else np.zeros(0, np.int64)
    return si, pi


# --- shared readers of m2b's outputs
def l1l4_layers():
    """l1l4's layers.npz (the props' and the car's world images, the stretch masks, L1's banks) and layers.json."""
    import json
    Ld = np.load(M2B / "l1l4" / "layers.npz")
    lj = json.load(open(M2B / "l1l4" / "layers.json"))
    return Ld, lj


def l4t_arrays():
    """synth's L4t: layer A's world image (5-bit) and its mask over the world, from its layers_L4.npz (as
    l1l4_render.Scene builds L4's)."""
    Ld, _ = l1l4_layers()
    L4 = np.load(M2B / "synth" / "l4t" / "L4t" / "layers_L4.npz")
    B5 = Ld["show1"].astype(np.int64)
    pm = Ld["prop_mask"]
    b1 = np.array(L4["bank1_k8"], np.int64)
    a = np.zeros_like(B5)
    u, inv = np.unique(Ld["prop_rgb"][pm], axis=0, return_inverse=True)
    a[pm] = b1[1:9][V.nearest(u, b1[1:9])[inv.reshape(-1)]]
    mv = np.repeat(np.repeat(L4["moved_k8"], 8, 0), 8, 1)
    ap = mv & (L4["show4_k8"].astype(np.int64) != B5).any(-1)
    a[ap] = L4["show4_k8"].astype(np.int64)[ap]
    return B5, a, pm | ap, b1


def window_positions(runs=("m2n", "m2q")):
    """Every frame's window A top left (wx, wy) with its stretch number, both runs: {(wx, wy): set(stretches)}."""
    cams = {}
    for run in runs:
        tab, _ = A.frames(run)
        for row in tab:
            cams.setdefault((int(row[4]), int(row[5])), set()).add(int(row[8]))
    return cams


def course_s(wx, wy):
    """The course position s of a window (wx, wy): s = (cam_x - 256) + (cam_y - 256), cam_y = wy - 36."""
    return (wx - 256) + (wy - A.WIN_TOP - 256)


def scene_of(s, cuts=CUTS):
    return int(sum(1 for c in cuts if s >= c))
