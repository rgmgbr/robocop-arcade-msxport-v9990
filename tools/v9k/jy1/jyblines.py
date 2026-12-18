#!/usr/bin/env python3
"""jyblines.py: the boss's arena of map 4, the sprites a line when parts of the vehicles leave them (section e of step
jy1's survey, 2026-12-18).

    jyblines.py RUN [RUN ...]

Layout A's lines, the cells with a pixel there (jylines.py's "pix"), over the ticks of the arena with a vehicle: the share
of the ticks with a line over 16 and the most on a line, for: all; without the two bodies $22 (cab, boom and tracks);
without the bodies and the arms $23; without those and the claws $24; without the body, arm and claws of one vehicle, the
left or the right; without the still one's (the one that does not move in that tick: both when none moves, then the one
that moved last stays in sprites). Then the same with the two throwers riding each vehicle counted or not, and a body's own
cells a line."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    c = J.cells()
    for name in argv[1:]:
        run = J.Run(name)
        sets = ["all", "no bodies", "no bodies, arms", "no bodies, arms, claws", "no left one", "no right one", "no still one"]
        most = {s: [] for s in sets}
        body = np.zeros(J.WINH, np.int64)
        moved, prev = 1, {}
        for t in sorted(run.ticks):
            tr = run.trace.get(t)
            if tr is None or t not in run.own or tr["cx"] < 1792:
                continue
            veh = {s: o for s, o in tr["objs"].items() if o["type"] == 0x22}
            if not veh:
                continue
            for s, o in veh.items():
                if s in prev and prev[s] != o["x"]:
                    moved = o["v"]
            prev = {s: o["x"] for s, o in veh.items()}
            cx, cy, ent = run.ticks[t]
            n = {s: np.zeros(J.WINH, np.int64) for s in sets}
            b = {1: np.zeros(J.WINH, np.int64), 2: np.zeros(J.WINH, np.int64)}
            for code, pal, fx, fy, x, y, i, ow in J.spr_cells(ent, run.own[t][1]):
                r = y - J.WIN0
                if x <= -16 or x >= 256 or r <= -16 or r >= J.WINH:
                    continue
                p = J.V.cell_pens(c, code, fx, fy)[:, max(0, -x):min(16, 256 - x)].any(1)
                r0, r1 = max(0, r), min(J.WINH, r + 16)
                p = p[r0 - r:r1 - r].astype(np.int64)
                o = tr["objs"].get(int(ow[1:])) if ow and ow[0] == "o" else None
                ty = o["type"] if o else 0
                side = 0
                if ty in (0x22, 0x23):
                    side = o["v"]
                elif ty == 0x24:                        # the claws: variants 1 and 2 are a vehicle's two; by the nearest arm
                    arms = [(abs(q["x"] - o["x"]), q["v"]) for q in tr["objs"].values() if q["type"] == 0x23]
                    side = min(arms)[1] if arms else 0
                for s in sets:
                    if (s == "no bodies" and ty == 0x22 or s == "no bodies, arms" and ty in (0x22, 0x23)
                            or s == "no bodies, arms, claws" and ty in (0x22, 0x23, 0x24) or s == "no left one" and side == 2
                            or s == "no right one" and side == 1 or s == "no still one" and side and side != moved):
                        continue
                    n[s][r0:r1] += p
                if ty == 0x22:
                    b[o["v"]][r0:r1] += p
            for s in sets:
                most[s].append(int(n[s].max()))
            body = np.maximum(body, np.maximum(b[1], b[2]))
        m = {s: np.array(v) for s, v in most.items()}
        k = len(m["all"])
        print(f"{name}: {k} ticks with a vehicle | " + " | ".join(f"{s}: {100 * float((v > 16).mean()):.1f} %, most {v.max()}" for s, v in m.items()))
        runs, i = [], 0
        while i < J.WINH:
            j = i
            while j < J.WINH and body[j] == body[i]:
                j += 1
            if body[i]:
                runs.append(f"{i}-{j - 1}: {body[i]}")
            i = j
        print("   one body's cells a line (window lines): " + ", ".join(runs))


if __name__ == "__main__":
    main(sys.argv)
