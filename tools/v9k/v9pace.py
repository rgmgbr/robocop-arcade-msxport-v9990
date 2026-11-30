#!/usr/bin/env python3
"""The pace of the V9990 edition's game ROM, a part at a time (K3e): v9pace.py EVENTS [MORE ...].

EVENTS: tools/v9k/v9pace.tcl's v9p_ev.txt. For each run: the pictures and logic ticks a second; each picture's parts in
ms (median / p90 / max), from the main loop's top (main) to the next: the wait (main to cad_set), the ticks (the first
tk_go to picture), the old renderer (picture to v9_pic), v9_pic's wait for the last picture's blank (v9_pic to vp1),
the camera and columns (vp1 to hud_build), then hud_build, hud_sprites, obj_shots, obj_robo, obj_bullets, obj_slots,
obj_ed, and the table's close to the loop's next top (sat_close on); the cells uploaded into the cache a picture
(cell_up) and in which part; the lines over 16 sprites (from sat_close's counts), and v9_miss's growth.
The times are emulated time and include the interrupts that came in each part.
"""
import statistics
import sys

PARTS = ["wait", "ticks", "old", "v9wait", "cols", "hud_build", "hud_sprites", "obj_shots", "obj_robo", "obj_bullets",
         "obj_slots", "obj_ed", "close"]   # (close: sat_close to the next top: with v9_pic as the top, the rest of the loop)
MARK = {"cad_set": "ticks?", "v9_pic": "v9wait", "vp1": "cols", "hud_build": "hud_build",
        "hud_sprites": "hud_sprites", "obj_shots": "obj_shots", "obj_robo": "obj_robo", "obj_bullets": "obj_bullets",
        "obj_slots": "obj_slots", "obj_ed": "obj_ed", "sat_close": "close", "picture": "old", "show_set": "close"}
FRAME = 1 / 59.94


def stats(v):
    if not v:
        return "-"
    v = sorted(v)
    p90 = v[min(len(v) - 1, int(len(v) * 0.9))]
    return f"{statistics.median(v):.2f} / {p90:.2f} / {v[-1]:.2f}"


def run(path):
    ev = []
    for line in open(path):
        f = line.split()
        if len(f) >= 2:
            ev.append((float(f[0]), f[1], f[2:]))
    pics, cur, part, t_part = [], None, None, 0.0
    top = "main" if any(n == "main" for _, n, _ in ev) else "v9_pic"     # (no main-loop events: from v9_pic to v9_pic)
    for t, n, rest in ev:
        if n == top:
            if cur is not None:
                cur["dur"][part] = cur["dur"].get(part, 0) + t - t_part
                cur["period"] = t - cur["t0"]
                pics.append(cur)
            cur = {"t0": t, "dur": {}, "cells": {}, "ticks": 0, "over": [], "vars": None}
            part, t_part = ("wait" if top == "main" else "v9wait"), t
            continue
        if cur is None:
            continue
        if n == "cell_up":
            cur["cells"][part] = cur["cells"].get(part, 0) + 1
            continue
        if n == "tk_go":
            cur["ticks"] += 1
            if part == "wait":
                cur["dur"]["wait"] = cur["dur"].get("wait", 0) + t - t_part
                part, t_part = "ticks", t
            continue
        new = MARK.get(n)
        if new is None or new == "ticks?":
            continue
        if n == "sat_close":
            cur["over"] = [tuple(int(x) for x in o.split(":")) for o in rest]
        if n == "vp1" and len(rest) == 3:
            cur["vars"] = tuple(int(x) for x in rest)
        cur["dur"][part] = cur["dur"].get(part, 0) + t - t_part
        part, t_part = new, t
    if len(pics) < 2:
        print(f"{path}: {len(pics)} pictures")
        return
    span = pics[-1]["t0"] + pics[-1]["period"] - pics[0]["t0"]
    ticks = sum(p["ticks"] for p in pics)
    print(f"{path}: {span:.1f} s, {len(pics)} pictures, {ticks} ticks: {len(pics) / span:.1f} pictures and "
          f"{ticks / span:.1f} ticks a second; a picture every {statistics.median(p['period'] for p in pics) / FRAME:.2f} "
          f"V9990 frames (median), {sum(1 for p in pics if p['period'] > 2.05 * FRAME)} pictures over 2 frames")
    print("part: ms median / p90 / max (a picture)")
    for k in PARTS:
        v = [p["dur"].get(k, 0) * 1000 for p in pics]
        if any(v):
            c = [p["cells"].get(k, 0) for p in pics]
            print(f"  {k:12s} {stats(v)}" + (f"   cells {stats(c)}" if any(c) else ""))
    work = [(p["period"] - p["dur"].get("wait", 0)) * 1000 for p in pics]
    print(f"  {'busy':12s} {stats(work)}   (the period less the wait)")
    cells = [sum(p["cells"].values()) for p in pics]
    print(f"cells uploaded a picture: {stats(cells)}; total {sum(cells)}")
    ov = [p for p in pics if p["over"]]
    lines = [o for p in pics for o in p["over"]]
    if lines:
        ys = [y for y, _ in lines]
        bands = {"0-31": 0, "32-191": 0, "192-211": 0}
        for y in ys:
            bands["0-31" if y < 32 else "32-191" if y < 192 else "192-211"] += 1
        print(f"lines over 16: {len(lines)} in {len(ov)} of {len(pics)} pictures, at most {max(c for _, c in lines)} "
              f"on a line; lines {min(ys)}-{max(ys)}; by band {bands}")
    else:
        print(f"lines over 16: none in {len(pics)} pictures")
    vs = [p["vars"] for p in pics if p["vars"]]
    if len(vs) >= 2:
        print(f"v9_ovf +{vs[-1][0] - vs[0][0]}, v9_ovmax {vs[-1][1]}, v9_miss +{vs[-1][2] - vs[0][2]} (VARS9)")


for a in sys.argv[1:]:
    run(a)
