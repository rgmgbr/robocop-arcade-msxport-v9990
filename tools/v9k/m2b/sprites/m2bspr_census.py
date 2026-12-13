#!/usr/bin/env python3
"""Step m2b, part "sprites" (2026-12-12): the census of the sprites' colours on window A, for step m2f's demand.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2b/sprites/m2bspr_census.py OUT      (from the clone's root)

For each logic tick of MAME runs m2n and m2q (build/v9k/mame2, tools/v9k/map2.mk), and of map 1's capture
(build/v9k/mame/m1, for a like-for-like comparison), the tick's shown sprite list is drawn as MAME's deco_mxc06 draws
it (v9conv.cells_of: later cells over earlier ones; every listed entry, the flash bit ignored) and window A's pixels
(the arcade's raster lines 36-247, x 0-255) are counted by (class, object type, palette, pen):
- the class: 0 the play's sprites, 1 the props (palettes 13 = $0B rubble, 14 = $0A railings), 2 the van's body,
  wheels and door (palettes 1, 2, and palette 15 on a cell the van draws in 1 or 2: its hit flash), 3 the police car
  (palette 5, and palette 4 cells given to the car $19: its light);
- the object type: the trace's nearest object (build/archive/m2p/runs/arcade/m2lines.py's rule: palettes 13, 14, 1,
  2, 11, 5 and 0 fixed to $0B, $0A, $0C, $09, $19 and RoboCop; the rest to the nearest object, projectile or
  "solid/shot/other"). Map 1's census has no attribution (type -1).
Writes OUT/census.npz: rows (run, tick, stretch, class, type, palette, pen, pixels) and ticks (run, tick, stretch,
cam_x, cam_y, colours24 / colours15 / palettes on window A, the same on MAME's whole 240-line picture, window pixels),
the sprite palettes (256 x 3 a run), the pens each (class, palette) draws anywhere, the van's cell codes; and
OUT/census.json (the tables by stretch).
"""
import collections
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("V9K_MAP", "2")
ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "tools" / "v9k"), str(ROOT / "tools")]
import v9conv as V  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402

RUNS = {"m2n": ROOT / "build/v9k/mame2/m2n", "m2q": ROOT / "build/v9k/mame2/m2q", "m1": ROOT / "build/v9k/mame/m1"}
RUN_ID = {"m2n": 0, "m2q": 1, "m1": 2}
STRETCHES = "ABCDEF"
WIN0, WIN1 = V.WIN_TOP - V.VIS0, V.WIN_TOP - V.VIS0 + V.WIN_H      # MAME picture rows 28-239 = window A
CLS = {0: "play", 1: "props", 2: "van", 3: "car"}
RC, PJ, SOLID = 0x100, 0x101, 0x102
NAMES = {0x01: "$01 thug", 0x02: "$02 gunman up high / falling", 0x03: "$03 taker", 0x04: "$04 hostage",
         0x05: "$05 motorcycle", 0x06: "$06 bike wheel", 0x09: "$09 chainsaw thug", 0x0A: "$0A railing",
         0x0B: "$0B rubble", 0x0C: "$0C van", 0x0E: "$0E explosion", 0x11: "$11 bar", 0x19: "$19 police car",
         0x1D: "$1D thrower", 0x1E: "$1E grenade", 0x2B: "$2B street thug", RC: "RoboCop", PJ: "projectile",
         SOLID: "solid/shot/other", -1: "(map 1)"}
FIXED = {13: 0x0B, 14: 0x0A, 1: 0x0C, 2: 0x0C, 11: 0x09, 5: 0x19, 0: RC}


def name(t):
    return NAMES.get(int(t), f"${int(t):02X}")


def stretch_of(cx, cy):
    if cy == 256 and cx < 448:
        return 0
    if cy == 256 and cx < 768:
        return 1
    if cx >= 768 and cy < 512:
        return 2
    if cy == 512 and cx < 1024:
        return 3
    if cy == 512 and cx < 1280:
        return 4
    return 5


def read_trace(cap):
    """{tick: [(type, x, y)]}: RoboCop, the objects and the projectiles (world positions), m2lines.py's reader."""
    out = {}
    for ln in open(Path(cap) / "trace.txt"):
        if not ln.startswith("T "):
            continue
        segs = ln.rstrip("\n").split(" | ")
        tick = int(segs[0].split()[1])
        objs = []
        for s in segs[1:]:
            w = s.split()
            if not w:
                continue
            if w[0] == "R":
                objs.append((RC, int(w[1]), int(w[2])))
            elif w[0] == "O" and len(w) > 1:
                for o in s[2:].split(";"):
                    f = o.split()
                    if len(f) > 4:
                        objs.append((int(f[1], 16), int(f[3]), int(f[4])))
            elif w[0] == "P" and len(w) > 1:
                for o in s[2:].split(";"):
                    f = o.split()
                    if len(f) > 4:
                        objs.append((PJ, int(float(f[3])), int(float(f[4]))))
        out[tick] = objs
    return out


def c0_of(ticks, trace, gfx):
    """m2lines.py's C0: RoboCop's lowest opaque raster row (palette 0 cells) minus his feet's view y (the mode)."""
    d = collections.Counter()
    for t, (cx, cy, ents) in ticks.items():
        rc = [o for o in trace.get(t, []) if o[0] == RC]
        low = -1
        for code, col, fx, fy, x, y in V.cells_of(ents):
            if col != 0 or not (0 <= x + 8 < 256):
                continue
            m = gfx[code % len(gfx)]
            m = m[::-1] if fy else m
            rows = np.nonzero(m.any(1))[0]
            if len(rows):
                low = max(low, y + rows[-1])
        if rc and low >= 0:
            d[low - (rc[0][2] - cy)] += 1
    return d.most_common(1)[0][0]


def attribute(col, x, y, objs, cx, cy, C0):
    """m2lines.py's rule for one cell (top left x, y in raster coordinates)."""
    if col in FIXED:
        return FIXED[col]
    ccx, ccy = x + 8, y + 8
    best, bc = SOLID, 2.0
    for typ, ox, oy in objs:
        if typ in (0x0A, 0x0B) or (col == 3 and typ not in (0x05, 0x06)):
            continue
        ax, ay = ox - cx, oy - cy + C0
        if typ == PJ:
            cost = (max(0, abs(ccx - ax) - 8) + max(0, abs(ccy - ay) - 8)) / 16
        else:
            H = {0x0C: 112, 0x11: 128, 0x0E: 48, 0x1E: 16, 0x19: 48}.get(typ, 80)
            W = {0x0C: 100, 0x05: 56, 0x1E: 16, 0x11: 16, 0x19: 64}.get(typ, 40)
            v = (ccy - ay - 16) if ccy > ay + 16 else ((ay - H - ccy) if ccy < ay - H else 0)
            cost = max(0, abs(ccx - ax) - W) / 16 + max(0, v) / 16 + abs(ccx - ax) / 400
        if cost < bc:
            best, bc = typ, cost
    return best


def draw_tick(cells, ents, objs, cx, cy, C0, van_codes, map2=True, drawn_pens=None):
    """A tick's sprite list as MAME's picture (240 x 256, raster lines 8-247): per pixel the palette (-1 none), the pen,
    the class and the object type (m2lines.py's attribution), later cells over earlier ones."""
    bp = np.full((240, 256), -1, np.int16)
    bpen = np.zeros((240, 256), np.int16)
    bcls = np.zeros((240, 256), np.int16)
    btyp = np.full((240, 256), -1, np.int32)
    for code, p, fx, fy, x, y in V.cells_of(ents):
        pens = V.cell_pens(cells, code, fx, fy)
        r0 = y - V.VIS0
        ra, rb, ca, cb = max(0, r0), min(240, r0 + 16), max(0, x), min(256, x + 16)
        if ra >= rb or ca >= cb:
            continue
        sub = pens[ra - r0:rb - r0, ca - x:cb - x]
        m = sub > 0
        if not m.any():
            continue
        code %= len(cells)
        if p in (13, 14):
            cl = 1
        elif p in (1, 2) or (p == 15 and code in van_codes):
            cl = 2
        elif p == 5:
            cl = 3
        else:
            cl = 0
        typ = attribute(p, x, y, objs, cx, cy, C0) if map2 else -1
        if cl == 0 and p == 4 and typ == 0x19:
            cl = 3
        if drawn_pens is not None:
            drawn_pens[cl, p, np.unique(sub[m])] = True
        bp[ra:rb, ca:cb][m] = p
        bpen[ra:rb, ca:cb][m] = sub[m]
        bcls[ra:rb, ca:cb][m] = cl
        btyp[ra:rb, ca:cb][m] = typ
    return bp, bpen, bcls, btyp


def census(run, cells, van_codes):
    cap = RUNS[run]
    ticks = V.read_ticks(cap)
    pal = V.load_palette(cap)
    spal = pal[256:512].astype(np.int64)
    map2 = run != "m1"
    trace = read_trace(cap) if map2 else {}
    gfx = cells != 0
    C0 = c0_of(ticks, trace, gfx) if map2 else 0
    rows, trows = [], []
    drawn_pens = np.zeros((4, 16, 16), bool)            # (class, palette, pen) drawn anywhere on MAME's picture
    for t in sorted(ticks):
        cx, cy, ents = ticks[t]
        st = stretch_of(cx, cy) if map2 else 6
        bp, bpen, bcls, btyp = draw_tick(cells, ents, trace.get(t, []), cx, cy, C0, van_codes, map2, drawn_pens)
        vis = bp >= 0
        cnt = [0] * 6
        for k, (r0, r1) in enumerate(((WIN0, WIN1), (0, 240))):
            v = vis[r0:r1]
            if v.any():
                cols = spal[bp[r0:r1][v] * 16 + bpen[r0:r1][v]]
                cnt[3 * k] = len(np.unique(cols @ np.array([65536, 256, 1])))
                cnt[3 * k + 1] = len(np.unique(V.to5(cols) @ np.array([1024, 32, 1])))
                cnt[3 * k + 2] = len(np.unique(bp[r0:r1][v]))
        w = vis[WIN0:WIN1]
        trows.append((RUN_ID[run], t, st, cx, cy, *cnt, int(w.sum())))
        if w.any():
            key = np.stack([bcls[WIN0:WIN1][w], btyp[WIN0:WIN1][w], bp[WIN0:WIN1][w], bpen[WIN0:WIN1][w]], 1)
            u, n = np.unique(key, axis=0, return_counts=True)
            for (cl, ty, p, pen), c in zip(u, n):
                rows.append((RUN_ID[run], t, st, int(cl), int(ty), int(p), int(pen), int(c)))
    return np.array(rows, np.int64), np.array(trows, np.int64), spal, drawn_pens, C0


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    cells = sprite_cells(ROOT / "arcade" / "robocop.zip")
    van = set()
    for run in ("m2n", "m2q"):
        for t, (cx, cy, ents) in V.read_ticks(RUNS[run]).items():
            for code, p, fx, fy, x, y in V.cells_of(ents):
                if p in (1, 2):
                    van.add(code % len(cells))
    res = {}
    for run in ("m2n", "m2q", "m1"):
        res[run] = census(run, cells, van)
        print(f"census {run}: {len(res[run][1])} ticks, {len(res[run][0])} rows, C0 {res[run][4]}", flush=True)
    rows = np.concatenate([res[r][0] for r in res])
    trows = np.concatenate([res[r][1] for r in res])
    assert (res["m2n"][2] == res["m2q"][2]).all(), "m2n and m2q's sprite palettes differ"
    np.savez_compressed(out / "census.npz", rows=rows, ticks=trows, spal_m2=res["m2n"][2], spal_m1=res["m1"][2],
                        drawn_m2=res["m2n"][3] | res["m2q"][3], drawn_m1=res["m1"][3], van_codes=np.array(sorted(van)))
    # the tables by stretch
    info = {"c0": {r: int(res[r][4]) for r in res}, "van_codes": len(van), "by_stretch": {}}
    for run in ("m2n", "m2q", "m1"):
        rid = RUN_ID[run]
        T = trows[trows[:, 0] == rid]
        R = rows[rows[:, 0] == rid]
        spal = res[run][2]
        groups = [(s, STRETCHES[s]) for s in range(6)] + [(None, "all")] if run != "m1" else [(None, "all"), (1400, "0-1400")]
        for s, label in groups:
            if run == "m1" and s == 1400:
                tm, rm = T[:, 1] <= 1400, R[:, 1] <= 1400
            elif s is None:
                tm, rm = np.ones(len(T), bool), np.ones(len(R), bool)
            else:
                tm, rm = T[:, 2] == s, R[:, 2] == s
            Tt, Rr = T[tm], R[rm]
            if not len(Tt):
                continue
            px = collections.Counter()
            for cl, ty, p, pen, c in Rr[:, 3:8]:
                px[(int(p), int(pen))] += int(c)
            cols24 = {tuple(spal[p * 16 + pen]) for p, pen in px}
            cols15 = {tuple(V.to5(spal[p * 16 + pen])) for p, pen in px}
            bypal = collections.Counter()
            for (p, pen), c in px.items():
                bypal[p] += c
            tot = sum(bypal.values())
            e = {"ticks": int(len(Tt)), "cam_x": [int(Tt[:, 3].min()), int(Tt[:, 3].max())],
                 "cam_y": [int(Tt[:, 4].min()), int(Tt[:, 4].max())],
                 "win_colours24_mean": round(float(Tt[:, 5].mean()), 1), "win_colours24_max": int(Tt[:, 5].max()),
                 "win_colours24_max_tick": int(Tt[int(np.argmax(Tt[:, 5])), 1]),
                 "win_colours15_mean": round(float(Tt[:, 6].mean()), 1), "win_colours15_max": int(Tt[:, 6].max()),
                 "win_palettes_mean": round(float(Tt[:, 7].mean()), 2), "win_palettes_max": int(Tt[:, 7].max()),
                 "scr_colours24_mean": round(float(Tt[:, 8].mean()), 1), "scr_colours24_max": int(Tt[:, 8].max()),
                 "scr_palettes_max": int(Tt[:, 10].max()),
                 "win_pixels_mean": round(float(Tt[:, 11].mean()), 1),
                 "union_colours24": len(cols24), "union_colours15": len(cols15),
                 "palettes": {int(p): round(100 * c / tot, 2) for p, c in sorted(bypal.items())} if tot else {},
                 "pens_shown": {int(p): sorted(int(pen) for (q, pen) in px if q == p) for p in sorted(bypal)}}
            info["by_stretch"][f"{run} {label}"] = e
            print(f"{run} {label}: {e['ticks']} ticks; window A colours a tick mean {e['win_colours24_mean']} max "
                  f"{e['win_colours24_max']} (t {e['win_colours24_max_tick']}); 15-bit {e['win_colours15_mean']}/"
                  f"{e['win_colours15_max']}; palettes {e['win_palettes_mean']}/{e['win_palettes_max']}; whole picture "
                  f"{e['scr_colours24_mean']}/{e['scr_colours24_max']}; union {e['union_colours24']} colours; palettes % "
                  f"{e['palettes']}", flush=True)
    with open(out / "census.json", "w") as fh:
        json.dump(info, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
