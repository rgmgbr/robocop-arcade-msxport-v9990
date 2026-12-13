#!/usr/bin/env python3
"""Step m2b, part "arena" (2026-12-12): the remaining figures of the van's ways.

    V9K_MAP=2 python3 -I tools/v9k/m2b/arena/arena_more.py OUT.json

- the van's full pictures (the wheels' phases, the door's states) and what they take in VRAM: Way A's patterns in
  layer A (8 x 8, 32 bytes each, the van's left piece on an 8-dot column), Way B's stored pictures and canvases;
- L4 in the arena under Way B: the scenery cells L4's rule would put in layer A (opaque 8 x 8 cells farther than 16 px
  from every prop cell's box) that the van passes over: there they would stand in front of the van;
- the HUD's top group (7 sprites on window lines 0-7, CR1 on map 1) added to each way's count on those lines;
- Way B with list 4's order kept for the explosions: an explosion cell behind layer A (bit 5, still in front of every
  other sprite by the table's order) when a rubble cell listed after it meets its box, else in front.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "base"), str(HERE.parents[1]), str(HERE.parents[2])]
os.environ.setdefault("V9K_MAP", "2")
import arena as R  # noqa: E402

A, V = R.A, R.V
BAND0, BAND1 = 141, 229


def van_states():
    """The van's states (V, MAME runs m2n and m2q) and their pictures. Each tick's van and door cells are put at dx from
    the left piece's x into an atlas; a state is the set of wheel cells (y 197 on, dx 9, 25, 95 and 111) and door cells
    of a tick whose two wheels are listed whole (8 cells). Its picture: the door (list 1, behind), the body (the atlas's
    every body cell: one per place), the wheels, as 88 x 176 values 16 x palette + pen (the body and the door palette 1,
    the wheels 2: the flash's palette 15 shows the same pens)."""
    rom = R.cells_rom()
    body, states = {}, Counter()
    for run in ("m2n", "m2q"):
        tkr = V.read_ticks(A.CAPS[run])
        t0, t1 = R.RUNS[run]
        for t in range(t0, t1 + 1):
            cl = []
            for e in tkr[t][2]:
                r = R.role_of(*e)
                if r in ("van", "door"):
                    for code, pal, fx, fy, x, y in V.cells_of([e]):
                        cl.append((r, code & 0x1FFF, fx, fy, x, y))
            if not any(c[0] == "van" for c in cl):
                continue
            x0 = min(c[4] for c in cl if c[0] == "van")
            wheel, door = [], []
            for r, code, fx, fy, x, y in cl:
                k = (x - x0, y, code, fx, fy)
                if r == "door":
                    door.append(k)
                elif y >= 197 and x - x0 in (9, 25, 95, 111):
                    wheel.append(k)
                else:
                    assert body.setdefault((x - x0, y), k) == k, (run, t, k, body[(x - x0, y)])
            if len(wheel) == 8:
                states[(tuple(sorted(wheel)), tuple(sorted(door)))] += 1
    pics = {}
    for (wheel, door), n in states.items():
        pics[(wheel, door)] = (n, picture(rom, body, wheel, door))
    return body, pics


def picture(rom, body, wheel, door):
    pic = np.zeros((BAND1 - BAND0, 176), np.int32)
    for part, pal in ((door, 1), (sorted(body.values()), 1), (wheel, 2)):
        for dx, y, code, fx, fy in part:
            pens = V.cell_pens(rom, code, fx, fy)
            sub = pic[y - BAND0:y - BAND0 + 16, dx:dx + 16]
            m = pens[:sub.shape[0], :sub.shape[1]] != 0
            sub[m] = 16 * pal + pens[:sub.shape[0], :sub.shape[1]][m]
    return pic


def door_patterns(world, pics):
    """Way A's door in layer B over the scenery (the van stops with its left piece at x 80: V, m2n; the door at x 224,
    raster lines 141-204): the 8 x 8 blocks of the window's grid (window line = raster line - 36) that differ from the
    scenery's own, over the door's states (the scenery as the base conversion's indices, the door as 100 + pen)."""
    rom = R.cells_rom()
    idx = A.window(world, *R.CAM, "idx").astype(np.int64)
    new = set()
    per = {}
    for (wheel, door), _ in pics.items():
        if not door:
            continue
        img = idx.copy()
        for dx, y, code, fx, fy in door:
            pens = V.cell_pens(rom, code, fx, fy).astype(np.int64)
            r0, c0 = y - V.WIN_TOP, 80 + dx
            sub = img[r0:r0 + 16, c0:c0 + 16]
            m = pens[:sub.shape[0], :sub.shape[1]] != 0
            sub[m] = 100 + pens[:sub.shape[0], :sub.shape[1]][m]
        n = 0
        for r in range(0, 208, 8):
            for c in range(0, 256, 8):
                b = img[r:r + 8, c:c + 8]
                if (b != idx[r:r + 8, c:c + 8]).any():
                    new.add(b.tobytes())
                    n += 1
        per["closed" if len(door) == 4 else "open"] = n
    return len(new), per


def patterns_of(pics):
    """The distinct non-empty 8 x 8 patterns of a set of pictures (88 x 176 each, the band's top on a row of 8)."""
    seen = set()
    for p in pics:
        q = np.zeros((96, 176), np.int32)
        q[:p.shape[0]] = p
        for r in range(0, 96, 8):
            for c in range(0, 176, 8):
                b = q[r:r + 8, c:c + 8]
                if b.any():
                    seen.add(b.tobytes())
    return len(seen)


def main(outp):
    rep = {}
    tk = V.read_ticks(A.CAPS["m2n"])
    # --- the van's states and pictures
    body, pics = van_states()
    rep["van_body_cells"] = len(body)
    rep["van_states"] = [{"ticks": n, "wheels": sorted({f"{k[2]:03X}h@{k[0]}" for k in w}),
                          "door": sorted({f"{k[2]:03X}h@{k[0]}" for k in d})} for (w, d), (n, _) in pics.items()]
    rep["van_full_pictures"] = len(pics)
    # Way A: layer A holds the van alone (the door goes into B): the wheels' phases' pictures without the door
    rom = R.cells_rom()
    phases = {w for (w, d) in pics}
    pats = patterns_of([picture(rom, body, w, ()) for w in phases])
    rep["wayA_phases"] = len(phases)
    rep["wayA_patterns"] = pats
    rep["wayA_pattern_bytes"] = 32 * pats
    rep["wayA_names"] = 22 * 11
    rep["wayA_names_a_wheel_phase_change"] = 2 * 5 * 4
    world = A.load_world()
    dp, per = door_patterns(world, pics)
    rep["wayA_door_patterns_in_B"] = dp
    rep["wayA_door_blocks_changed_by_state"] = per
    # Way B: the stored pictures (176 x 88 at 4 bits = 7,744 bytes each), two canvases and the scenery's clean band
    # (256 x 96: 12 name rows), in layer B's area (40000h-7BFFFh: 7,680 patterns, [AM] p. 31)
    nb = len(pics)
    rep["wayB_stored_bytes"] = nb * 176 * 88 // 2
    rep["wayB_canvas_bytes"] = 2 * 256 * 96 // 2
    rep["wayB_clean_band_bytes"] = 256 * 96 // 2
    rep["wayB_total_bytes"] = rep["wayB_stored_bytes"] + rep["wayB_canvas_bytes"] + rep["wayB_clean_band_bytes"]
    rep["wayB_total_patterns"] = rep["wayB_total_bytes"] // 32
    # --- L4 in the arena under Way B: the scenery cells L4 would put in A, under the van
    opq = A.crop(world, "opaque", R.CAM[0], R.CAM[1] + V.VIS0, 240, 256).astype(bool)
    props = []
    vanmask = np.zeros((240, 256), bool)
    for run in ("m2n", "m2q"):
        tkr = V.read_ticks(A.CAPS[run])
        t0, t1 = R.RUNS[run]
        for t in range(t0, t1 + 1):
            cells, _ = R.tick_cells(tkr[t][2])
            for c in cells:
                if c[1] == "prop":
                    props.append((c[4], c[5]))
                elif c[1] == "van":
                    vanmask |= R.cell_mask(c)
    props = sorted(set(props))
    far_cells, far_px = 0, 0
    for r in range(0, 240, 8):          # MAME's rows 0-239 = raster 8-247; the 8 x 8 grid of the front (cam y 512)
        for c in range(0, 256, 8):
            ry = r + V.VIS0
            near = any(c < px + 16 + 16 and px - 16 < c + 8 and ry < py + 16 + 16 and py - 16 < ry + 8 for px, py in props)
            cell_o = opq[r:r + 8, c:c + 8]
            if near or not cell_o.any():
                continue
            hit = vanmask[r:r + 8, c:c + 8] & cell_o
            if hit.any() and r >= R.ROW0:
                far_cells += 1
                far_px += int(hit.sum())
    rep["L4_far_scenery_cells_under_the_van"] = far_cells
    rep["L4_far_scenery_pixels_under_the_van"] = far_px
    rep["prop_cells_in_the_arena"] = props
    # --- the HUD's 7 on window lines 0-7, and Way B with the explosions' bit from list 4's order
    hud = {}
    wb_fx = {}
    for run in ("m2n", "m2q"):
        tkr = V.read_ticks(A.CAPS[run])
        t0, t1 = R.RUNS[run]
        top = Counter()
        wrong = wrong_ticks = 0
        for t in range(t0, t1 + 1):
            cells, _ = R.tick_cells(tkr[t][2])
            arc = R.arcade_label(cells)
            for way in ("WB", "WA"):
                lab, spr, keep, _ = R.compose(cells, way)
                n_cell, n_pix = R.line_counts(spr)
                top[way] = max(top[way], int(n_cell[:8].max()) + 7)
            # Way B refined: explosion cells behind A where a later-listed rubble cell meets them
            lab = compose_wb_fx(cells)
            d = int((lab != arc)[R.ROW0:R.ROW1].sum())
            wrong += d
            wrong_ticks += bool(d)
        hud[run] = dict(top)
        wb_fx[run] = {"pixels_total": wrong, "ticks_with_any": wrong_ticks}
    rep["hud_top_lines_most_with_7"] = hud
    rep["WB_explosions_bit_by_list4_order"] = wb_fx
    print(json.dumps({k: v for k, v in rep.items() if k != "prop_cells_in_the_arena"}, indent=1))
    json.dump(rep, open(outp, "w"), indent=1)


def compose_wb_fx(cells):
    """Way B (L1) with each explosion cell behind layer A when a rubble cell listed after it meets its box."""
    props = [c for c in cells if c[1] == "prop"]
    la = props
    lb = [c for c in cells if c[1] in ("door", "van")]
    spr = [c for c in cells if c[1] not in ("prop", "door", "van")]
    front = []
    for c in spr:
        if c[1] != "fx4":
            front.append(False)
        else:
            later = [p for p in props if p[0] > c[0]]
            front.append(not R.boxes_meet(c, later))
    # the back cells' masks, as arena.compose does
    _, spr0, keep, _ = R.compose(cells, "WB")
    assert [id(c) for c in spr0] == [id(c) for c in spr]
    LA = R.paint(np.full((240, 256), -1, np.int32), la, [c[0] for c in la])
    LB = R.paint(np.full((240, 256), -1, np.int32), lb, [c[0] for c in lb])
    S = R.paint(np.full((240, 256), -1, np.int32), spr, list(range(len(spr))), keep)
    sent = np.array([c[0] for c in spr] + [-1], np.int32)
    sfront = np.array(front + [False], bool)
    se, sf = sent[S], sfront[S]
    return np.where((S >= 0) & sf, se, np.where(LA >= 0, LA, np.where(S >= 0, se, LB)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
