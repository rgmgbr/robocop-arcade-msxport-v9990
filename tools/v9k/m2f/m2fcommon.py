#!/usr/bin/env python3
"""Step m2f (2026-12-12): map 2's sprites under design L5 (both tile layers on palette bank 0, the play's sprites in
banks 1, 2 and 3). The shared pieces.

Run from the clone's root with V9K_MAP=2 and:
    M2B_RUNS  m2b's run folders (read only)
    D2S_RUNS  d2s's run folder (read only: refit.json, sprites.json, bank0.npz/json, ticks_use.npz, arena.json)
    M2F_RUNS  this step's run folder (default build/v9k/m2f_runs)
    M2F_OUT   the data the next steps read (default build/v9k/map2_m2f; git-ignored: converted from the arcade's data)
    M2F_PREV  the previews (default build/v9k/previews_map2/m2f; git-ignored)
The scripts, in order: m2f_fit.py (item 1, the three sprite banks), m2f_hud.py (item 2, the HUD's swap lists),
m2f_car.py (item 3, the police car as sprites), m2f_gen.py (items 4-9: the records, cells, re-cut, lines, count),
m2f_prev.py (item 10). Each imports d2s's and m2b's parts (tools/v9k/m2b/*) for what they already do.
The banks: the fit's numbering 0-2 is d2s's; the V9990's numbers are RoboCop's bank = 2 (map 1's), the thugs' bank
(with the police car) = 3 (a piece's bit 12, as map 1's bank 3), the other = 1 (a piece's bit 14, map 2's only).
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("V9K_MAP", "2")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2b" / "d2s"))
import d2scommon as D  # noqa: E402  (sets the paths of m2b's parts)

RUNS = Path(os.environ.get("M2F_RUNS", ROOT / "build" / "v9k" / "m2f_runs"))
OUT = Path(os.environ.get("M2F_OUT", ROOT / "build" / "v9k" / "map2_m2f"))
PREV = Path(os.environ.get("M2F_PREV", ROOT / "build" / "v9k" / "previews_map2" / "m2f"))
for _p in (RUNS, OUT):
    _p.mkdir(parents=True, exist_ok=True)

# d2s.md section 2.2, "Every character m2b's sprites part lists", the L4t column (mean dE): the rule's ceilings
L4T = {"RoboCop": 4.81, "the hostage $04 (its dress, palette 9)": 8.04, "the chainsaw thug $09 (palette 11)": 9.25,
       "$01 thug, palette 8": 6.49, "$01 thug, palette 12": 8.26, "$02 gunman, palette 8": 5.80,
       "$02 gunman, palette 12": 8.31, "$1D thrower (palette 12)": 8.01, "$03 taker (palette 8)": 5.70,
       "the hit flash (palette 15) on RoboCop": 6.07}
SEEDS = (1, 2, 3)          # the fits' seeds (v9conv.fit_bank's default_rng): the best of these, so the fit is deterministic


def progress(msg):
    with open(RUNS / "progress.txt", "a") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    print(msg, flush=True)


def dump(obj, path):
    json.dump(obj, open(path, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


def mkv9game():
    """tools/v9k/mkv9game.py as a module, for map 1's emitters (mxc06_cells, enemy_ents, Pics, piece_word). Under
    V9K_MAP=2 v9conv has no map-1 camera (CAM_Y None), which mkv9view reads at import time for map 1's VRAM rows; the
    emitters used here never read those rows, so CAM_Y is 0 for the import only."""
    V = D.V
    keep = V.CAM_Y
    if keep is None:
        V.CAM_Y = 0
    try:
        import mkv9game as MK
    finally:
        V.CAM_Y = keep
    return MK
