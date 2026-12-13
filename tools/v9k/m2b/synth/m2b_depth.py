#!/usr/bin/env python3
"""Step m2b, part synth: the props' depth on the streets (stretches A-E) under T1 (L1, L4), with list 4's order.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/synth/m2b_depth.py OUT.json

Every tick of MAME runs m2n and m2q before the boss point T (m2n 0-1193, m2q 0-966), from the capture's sprite lists
(tools/v9k/m2b/arena/arena.py's tick_cells and arcade_label: the arcade's picture is its list order, a later entry over
an earlier one; V for the arena on 65 of 65 snapshots). The port's picture under T1, as each pixel's source entry:
- layer A: the props ($0A, $0B: palettes 13 and 14);
- the sprites: every other cell, in the arcade's front-to-back order. A cell behind layer A (PR1, [AM] p. 32, PDF 38)
  shows only where the props are clear; a cell in front shows over them;
- rule "front": list 4's explosions ($0E, palette 4, codes 100h-12Fh: arena.role_of's fx4) and the HELP bubble (codes
  81Eh-823h) in front, every other cell behind A (l1l4's rule, the brief's L1);
- rule "order": as "front", but an explosion or HELP cell goes behind A when a prop cell listed after it meets its
  16 x 16 box (arena_more.compose_wb_fx's rule, here on the streets).
L4 shows the same picture as L1 wherever a play cell meets no far scenery cell in A (l1l4: identical depth results).
Counted: window A's pixels (MAME rows 28-239) whose source differs from the arcade's.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "arena"), str(HERE.parent / "base"), str(HERE.parents[1]), str(HERE.parents[2])]

import arena as R  # noqa: E402

A, V = R.A, R.V
T_BOSS = {"m2n": 1194, "m2q": 967}            # the first tick of stretch F (API.md's stretch table)
HELP = range(0x81E, 0x824)                    # l1l4common.HELP_CODES


def list4(cells, ents):
    """Per cell: True for list 4's explosions and the HELP bubble."""
    out = []
    for c in cells:
        w0, w2, codes = ents[c[0]]
        out.append(c[1] == "fx4" or (w2 >> 12 == 4 and (codes[0] & 0x1FFF) in HELP))
    return out


def street(cells, l4, rule):
    props = [c for c in cells if c[1] == "prop"]
    si = [i for i, c in enumerate(cells) if c[1] != "prop"]
    spr = [cells[i] for i in si]
    front = []
    for i in si:
        c = cells[i]
        if not l4[i]:
            front.append(False)
        elif rule == "front":
            front.append(True)
        else:
            front.append(not R.boxes_meet(c, [p for p in props if p[0] > c[0]]))
    la = R.paint(np.full((240, 256), -1, np.int32), props, [c[0] for c in props])
    s = R.paint(np.full((240, 256), -1, np.int32), spr, list(range(len(spr))))
    sent = np.array([c[0] for c in spr] + [-1], np.int32)
    sfront = np.array(front + [False], bool)
    se, sf = sent[s], sfront[s]
    return np.where((s >= 0) & sf, se, np.where(la >= 0, la, np.where(s >= 0, se, -1)))


def main(out):
    rep = {}
    for run, t1 in T_BOSS.items():
        tk = V.read_ticks(A.CAPS[run])
        r = {}
        for rule in ("front", "order"):
            r[rule] = {"ticks": [], "pixels": 0, "by_stretch": Counter(), "kinds": Counter()}
        for t in range(0, t1):
            if t not in tk:
                continue
            cx, cy, ents = tk[t]
            cells, _ = R.tick_cells(ents)
            if not cells:
                continue
            l4 = list4(cells, ents)
            arc = R.arcade_label(cells)
            roles = {c[0]: ("list4" if l4[k] else c[1]) for k, c in enumerate(cells)}
            st = "ABCDEF"[A.stretch_of(cx, cy)] if isinstance(A.stretch_of(cx, cy), int) else str(A.stretch_of(cx, cy))
            for rule in ("front", "order"):
                lab = street(cells, l4, rule)
                d = (lab != arc)[R.ROW0:R.ROW1]
                n = int(d.sum())
                if n:
                    e = r[rule]
                    e["ticks"].append([t, n, st])
                    e["pixels"] += n
                    e["by_stretch"][st] += n
                    for a_, p_ in zip(arc[R.ROW0:R.ROW1][d].tolist(), lab[R.ROW0:R.ROW1][d].tolist()):
                        e["kinds"][f"{roles.get(a_, 'scenery')}->{roles.get(p_, 'scenery')}"] += 1
        for rule in ("front", "order"):
            e = r[rule]
            e["by_stretch"] = dict(e["by_stretch"])
            e["kinds"] = dict(e["kinds"].most_common())
            e["n_ticks"] = len(e["ticks"])
        r["ticks_checked"] = [0, t1 - 1]
        rep[run] = r
        print(run, json.dumps({k: (v if k == "ticks_checked" else {q: w for q, w in v.items() if q != "ticks"})
                               for k, v in r.items()}))
        for rule in ("front", "order"):
            print("   ", rule, r[rule]["ticks"][:20])
    json.dump(rep, open(out, "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
