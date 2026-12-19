#!/usr/bin/env python3
"""nf3_car.py: the police car at round 5's start: round 4's cells, records and colour run as they are (tools/v9k/jy3/jy3_car.py): bank 1, four of
its entries written from window line 120 on. The arcade's cells and palettes are the same; here the car stands 17 lines lower (its last line is
203, not 187). Cells of round 5's own would lose a little less (2.0 for 2.6) and take 15 places of the one page of own cells.

    build(m4, start) -> jy3_car.py's dict; start: nf3_hud.py's Play.start, what the rest shows there while the car is on the screen"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import nf3_sprites as S  # noqa: E402
import jy3_car as CAR4  # noqa: E402
sys.path.insert(0, str(C.ROOT / "tools/v9k/m2d"))
import mkv9map2 as M2  # noqa: E402

BAND = (120, 204)


def build(m4, start):
    runs = M2.runs_of(m4.h, m4.E["V9_SW_CAR"], m4.E["V9_SW_LT"])
    swapped = sorted(e + i for b, e, c in runs for i in range(len(c)))
    assert {b for b, e, c in runs} == {1} and CAR4.BAND[0] == BAND[0]
    assert not start[BAND[0]:BAND[1] + 1, [16 + e for e in swapped]].any(), "somebody wears an entry that the car's band writes"
    b = S.banks_of(m4)[1]
    for _, e, c in runs:
        b[e:e + len(c)] = c
    z = np.load(C.G4 / "fit4.npz")
    cells = {tuple(int(v) for v in k): np.asarray(img) & 15 for k, img in zip(z["car_keys"], z["car_cells"])}
    at = m4.E[S.CAR[1]]
    recs = [m4.rec(m4.ent[at + i]) for i in range(S.CAR[2])]
    src, pal, want, got = C.J.cells(), C.pal().astype(np.int64), [], []
    for (code, p), img in cells.items():
        m = src[code] > 0
        want.append(pal[256 + 16 * p + src[code][m].astype(int)])
        got.append(b[img[m].astype(int)])
    want, got = np.concatenate(want), np.concatenate(got)
    return {"bank": 1, "swapped": swapped, "cells": cells, "recs": recs, "runs": runs, "loss": C.V.figures(want, np.ones(len(want)), got)}


if __name__ == "__main__":
    import nf3_bank0 as B0
    import nf3_hud as H
    f = B0.fit(start=B0.START)
    bk = S.build(f)
    r = build(bk.m4, H.Play(bk, f).start)
    print("swapped", r["swapped"], "loss", r["loss"])
