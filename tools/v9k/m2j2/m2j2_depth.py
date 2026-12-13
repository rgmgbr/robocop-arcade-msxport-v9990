#!/usr/bin/env python3
"""tools/v9k/m2j2/m2j2_depth.py (m2j2, 2026-12-13): the van's arena under Way A (the van alone in layer A, its X scroll
following the van), the rubble's depth forms counted against MAME's lists tick by tick (m2b's arena.py composite: the
arcade's depth is its list order, V there), with the lines over 16 sprites each form makes.

    V9K_MAP=2 ~/.venvs/msxports/bin/python -I tools/v9k/m2j2/m2j2_depth.py OUT.json     (from the clone's root)

Inputs (read only): build/v9k/mame2/m2n and m2q, build/v9k/map2/layers.npz, through tools/v9k/m2b/arena/arena.py.

The forms (docs/V9990_MAP2_PLAN.md T2; the m2j2 brief's (a)-(d)). In each, layer B holds the scenery and the door, the
back entries (lists 1-2 and list 3's slots before the van's body) are sprites behind A (P1's bit 5), list 4's explosions
are sprites in front, and RoboCop, the shots, list 5 and list 3's entries after the body ("front") are sprites whose bit 5
the form decides:
- a_lines: (a), the van and the rubble together in A (the composite strip); a front cell behind A when its 16 lines meet
  the rubble's lines (the brief's rule);
- a_box: (a) with m2b's WA2 rule: a front cell behind A when its box meets a rubble cell's box;
- a_boxvan: (a); a front cell behind A when its box meets a rubble cell's box and no van cell's box;
- a_cellvan: (a); a front cell behind A when its box meets a rubble cell's box and none of the van's occupied 8 x 8
  cells (the van's names in A: a bitmap the renderer can test);
- a_oracle: (a) with each front cell's bit 5 chosen for the fewest wrong pixels (a bound no runtime rule passes);
- c: the rubble as sprites in front (m2b's WA);
- d: the rubble drawn into B behind every character (m2b's WAb, fallback C's look);
- e: a_cellvan, plus each rubble cell that meets a front cell left in front duplicated as a sprite in front of it;
- f: the rubble in B (as d), each rubble cell that meets the van's occupied 8 x 8 cells or any sprite's box duplicated as
  a sprite in front (no strip to draw);
- g: e with the van's pixels on the rubble's lines (window 180-187) out of layer A, as sprites behind A (bit 5) cut in
  16 x 16 cells on the van's own grid at window line 172, listed where the van's body is (in front of the back entries):
  layer A's strip row then holds the rubble alone (pre-shifted patterns chosen by names: no command a picture).
(b), a raster change of A's X scroll at the rubble's line, composes as (a) on every line; it is not a form here because
the V9990's manual does not define when a mid-screen X-scroll write takes effect (the report, section 2)."""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2b" / "arena"))
os.environ.setdefault("V9K_MAP", "2")
import arena as AR  # noqa: E402

V = AR.V
FORMS = ("a_lines", "a_box", "a_boxvan", "a_cellvan", "a_oracle", "c", "d", "e", "f", "g")
STRIP = (180, 188)                                     # the rubble's window lines (its opaque rows)


def boxes_meet(c, others):
    x, y = c[4], c[5]
    return any(x < p[4] + 16 and p[4] < x + 16 and y < p[5] + 16 and p[5] < y + 16 for p in others)


def van_cells8(van):
    """The van's occupied 8 x 8 cells (raster x, y of their top left), on the van's own grid (its left edge and top)."""
    if not van:
        return set()
    x0 = min(c[4] for c in van)
    y0 = min(c[5] for c in van)
    occ = set()
    for c in van:
        pens, x, y = c[3], c[4], c[5]
        for r in range(16):
            for q in range(16):
                if pens[r, q]:
                    occ.add((x0 + ((x + q - x0) // 8) * 8, y0 + ((y + r - y0) // 8) * 8))
    return occ


def meets8(c, occ):
    x, y = c[4], c[5]
    return any(x < ox + 8 and ox < x + 16 and y < oy + 8 and oy < y + 16 for ox, oy in occ)


def compose(cells, form, arc=None):
    """The port's picture under a form (each pixel's source entry, -1 the scenery or backdrop), the sprite cells as the
    V9990 counts them (the duplicated rubble included) and the front cells sent behind A."""
    props = [c for c in cells if c[1] == "prop"]
    van = [c for c in cells if c[1] == "van"]
    door = [c for c in cells if c[1] == "door"]
    if form == "c":
        la, lb = van, door
    elif form in ("d", "f"):
        la, lb = van, door + props
    else:
        la, lb = van + props, door
    wheels = []
    if form == "g" and van:
        lab = np.full((240, 256), -1, np.int32)
        AR.paint(lab, van, [0] * len(van))
        r0, r1 = STRIP[0] + V.WIN_TOP - V.VIS0, STRIP[1] + V.WIN_TOP - V.VIS0
        x0 = min(c[4] for c in van)
        vi = van[0][0]
        yc = STRIP[0] - 8 + V.WIN_TOP                     # the cells' raster y: window line 172
        for cx0 in range(x0, x0 + 192, 16):
            pens = np.zeros((16, 16), np.int64)
            for q in range(16):
                xx = cx0 + q
                if 0 <= xx < 256:
                    for r in range(r0, r1):
                        if lab[r, xx] >= 0:
                            pens[r - (yc - V.VIS0), q] = 1
            if pens.any():
                wheels.append((vi, "wheel", 1, pens, cx0, yc))
        cut = []
        for c in van:                                      # the van's cells in A without the strip's lines
            pens = c[3].copy()
            for r in range(16):
                wl = c[5] + r - V.WIN_TOP
                if STRIP[0] <= wl < STRIP[1]:
                    pens[r, :] = 0
            cut.append((c[0], c[1], c[2], pens, c[4], c[5]))
        la = cut + props
    in_layer = {id(c) for c in la + lb}
    spr = [c for c in cells if id(c) not in in_layer]
    occ = van_cells8(van) if form in ("a_cellvan", "e", "f", "g") else None
    lines_props = set()
    for p in props:
        for r in range(16):
            if (p[3][r] != 0).any():
                lines_props.add(p[5] + r)
    front = []
    for c in spr:
        if c[1] == "fx4":
            front.append(True)
        elif c[1] == "back":
            front.append(False)
        elif form in ("c", "d", "f"):
            front.append(True)
        elif form == "a_lines":
            front.append(not any((c[5] + r) in lines_props for r in range(16)))
        elif form == "a_box":
            front.append(not boxes_meet(c, props))
        elif form == "a_boxvan":
            front.append(not (boxes_meet(c, props) and not boxes_meet(c, van)))
        elif form in ("a_cellvan", "e", "g"):
            front.append(not (boxes_meet(c, props) and not meets8(c, occ)))
        elif form == "a_oracle":
            front.append(None if boxes_meet(c, props) else True)
        else:
            raise ValueError(form)
    extra = []
    if form in ("e", "g"):
        for c, f in zip(spr, front):
            if f and c[1] == "front":
                for p in props:
                    if boxes_meet(c, [p]) and not any(p is e for e in extra):
                        extra.append(p)
    if form == "f":
        for p in props:
            if meets8(p, occ) or any(boxes_meet(c, [p]) for c in spr):
                extra.append(p)
    LA = AR.paint(np.full((240, 256), -1, np.int32), la, [c[0] for c in la])
    LB = AR.paint(np.full((240, 256), -1, np.int32), lb, [c[0] for c in lb])

    if wheels:
        order = sorted(range(len(spr) + len(wheels)), key=lambda k: (spr + wheels)[k][0] if k < len(spr) else wheels[k - len(spr)][0] + 0.5)
        both = spr + wheels
        bf = front + [False] * len(wheels)
        spr = [both[k] for k in order]
        front = [bf[k] for k in order]

    def picture(front_):
        allspr = spr + extra
        ids = list(range(len(allspr)))
        S = np.full((240, 256), -1, np.int32)
        # the V9990: the first sprite in the table claims a pixel; arena.paint paints later over earlier, so the
        # duplicated rubble (frontmost, listed last in the arcade) is painted last
        AR.paint(S, allspr, ids)
        sent = np.array([c[0] for c in allspr] + [-1], np.int32)
        sfront = np.array(list(front_) + [True] * len(extra) + [False], bool)
        se, sf = sent[S], sfront[S]
        return np.where((S >= 0) & sf, se, np.where(LA >= 0, LA, np.where(S >= 0, se, LB)))

    if form == "a_oracle":
        fr = [f if f is not None else True for f in front]
        for k, c in enumerate(spr):
            if front[k] is not None:
                continue
            best = None
            for choice in (True, False):
                fr[k] = choice
                n = int((picture(fr) != arc)[AR.ROW0:AR.ROW1].sum())
                if best is None or n < best[0]:
                    best = (n, choice)
            fr[k] = best[1]
        front = fr
    out = picture(front)
    sent_behind = sum(1 for c, f in zip(spr, front) if c[1] == "front" and not f)
    return out, spr + extra, sent_behind, len(extra)


def main(outp):
    rep = {}
    forms = tuple(os.environ.get("M2J2_FORMS", ",".join(FORMS)).split(","))
    for run, (t0, t1) in AR.RUNS.items():
        tk = V.read_ticks(AR.A.CAPS[run])
        wrong = defaultdict(list)
        kinds = defaultdict(Counter)
        lines = defaultdict(list)
        behind = defaultdict(int)
        extras = defaultdict(list)
        pushed = defaultdict(list)
        over_add = defaultdict(list)
        for t in range(t0, t1 + 1):
            cx, cy, ents = tk[t]
            cells, v0 = AR.tick_cells(ents)
            arc = AR.arcade_label(cells)
            roles = {c[0]: c[1] for c in cells}
            vids = sorted({c[0] for c in cells if c[1] == "van"})
            if vids:                                       # the van's entries as one (form g's sprites carry its first)
                arc = np.where(np.isin(arc, vids), vids[0], arc)
            for form in forms:
                lab, spr, nb, nx = compose(cells, form, arc)
                if vids:
                    lab = np.where(np.isin(lab, vids), vids[0], lab)
                d = (lab != arc)[AR.ROW0:AR.ROW1]
                n = int(d.sum())
                wrong[form].append((t, n))
                behind[form] += nb
                extras[form].append(nx)
                if n:
                    for a_, p_ in zip(arc[AR.ROW0:AR.ROW1][d].tolist(), lab[AR.ROW0:AR.ROW1][d].tolist()):
                        kinds[form][(roles.get(a_, "scenery"), roles.get(p_, "scenery"))] += 1
                lines[form].append((t,) + AR.line_counts(spr))
                if form in ("e", "f") and nx:
                    base = AR.line_counts([c for c in spr if c[1] != "prop"])[0]
                    now = lines[form][-1][1]
                    pushed[form].append(int(((now > 16) & (base <= 16)).sum()))
                    over_add[form].append(int(np.maximum(0, now - np.maximum(16, base)).sum()))
        r = {"ticks": [t0, t1], "forms": {}}
        for form in forms:
            w = [n for _, n in wrong[form]]
            r["forms"][form] = {
                "wrong_px": int(sum(w)), "ticks_with_any": int(sum(1 for n in w if n)), "max_in_a_tick": int(max(w)),
                "worst_ticks": sorted(wrong[form], key=lambda x: -x[1])[:5],
                "by_kind": {f"{a}->{b}": n for (a, b), n in kinds[form].most_common()},
                "front_cells_sent_behind": behind[form],
                "rubble_sprites_max": int(max(extras[form])), "rubble_sprites_ticks": int(sum(1 for x in extras[form] if x)),
                "lines": AR.lines_summary(lines[form]),
                "rubble_pushed_lines": int(sum(pushed[form])), "rubble_pushed_ticks": int(sum(1 for x in pushed[form] if x)),
                "rubble_cells_over16": int(sum(over_add[form]))}
        rep[run] = r
        for form in forms:
            f = r["forms"][form]
            print(run, form, "wrong px", f["wrong_px"], "in", f["ticks_with_any"], "ticks; max", f["max_in_a_tick"],
                  "; kinds", f["by_kind"], "; over 16 (cells)", f["lines"]["cells"]["pct_over16"], "% most",
                  f["lines"]["cells"]["most"], "; rubble sprites max", f["rubble_sprites_max"], "in",
                  f["rubble_sprites_ticks"], "ticks; lines it pushes over 16", f["rubble_pushed_lines"], "in",
                  f["rubble_pushed_ticks"], "ticks", flush=True)
    json.dump(rep, open(outp, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
