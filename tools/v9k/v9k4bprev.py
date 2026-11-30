#!/usr/bin/env python3
"""K4b: the previews of K4a's options for the lines still over 16 sprites (docs/V9990_PLAN.md, the crowds).

    v9k4bprev.py RUNDIR DUMP CAPDIR OUTDIR NAME

DUMP: a worst-moment band dump of tools/v9k/v9lines.tcl (RUNDIR/wS_N: the picture after a scene's new worst), its
picture found in RUNDIR/v9l_pic.txt (the same sprite table; else the logged worst before it) for the objects' groups.
The picture is rebuilt from the dump: its layers (tools/v9990screen.py) and every sprite of its table, then:
- now: the V9990's rule (the first 16 sprites a line; the others dropped): what the edition shows today;
- whole: every sprite (no limit): the picture the logic asks for;
- a: the objects with a sprite past 16 on a line drawn into layer A instead, in layer A's colours (its one bank of
  15, R#13: the scenery's greys on map 1), under the other sprites;
- b: layer A's bank shared: 15 colours fitted (tools/v9k/v9conv.py's rule) to this picture's layer A pixels and those
  objects' pixels together, both shown with it (the scenery loses colours too);
- c: a cap on a line's load: those objects left out whole (no piece of them shown).
Beside each, MAME's snapshot at the nearest camera (CAPDIR: make v9cap's snap/, its window, layout A). Writes
OUTDIR/NAME_{now,whole,a,b,c}.png (MAME left, the V9990 right), OUTDIR/NAME_index.png (all five beside MAME, with the
colour figures) and OUTDIR/NAME.json (the figures).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import v9990screen as S  # noqa: E402
import v9conv as V  # noqa: E402
from v9lines import groups_of  # noqa: E402

SAT = 0x3FE00


class NoSprites:
    """A dump with every sprite of its table moved below the display (the layers alone)."""

    def __init__(self, d):
        self.d = d

    def __getattr__(self, k):
        return getattr(self.d, k)

    def v(self, a):
        if SAT <= a < SAT + 500 and (a - SAT) % 4 == 0:
            return 0xE0
        return self.d.v(a)


def rgb8(c5):
    """A 5-bit colour as tools/v9990screen.py shows it (v * 255 / 31, unrounded)."""
    return np.asarray(c5, np.float64) * 255 / 31


def main(argv):
    run, dump, cap, out, name = argv[1:6]
    os.makedirs(out, exist_ok=True)
    d = S.load(os.path.join(run, dump))
    pals = S.line_palettes(d)
    sat = bytes(d.v(SAT + i) for i in range(500))
    # the picture's groups: the logged picture with this table, else the logged worst before the dump
    t_dump = float(open(os.path.join(run, dump + ".v9")).read().split()[1])
    best, how = None, "the same table"
    for line in open(os.path.join(run, "v9l_pic.txt")):
        h, marks, s, lc = line.split(" | ")
        b = bytes.fromhex(s)
        if sat[:len(b)] == b and (len(b) == 500 or sat[len(b)] == 0xE0):
            best = (h, marks, b)
            break
    if best is None:
        how = "the logged worst before it (the table differs)"
        cands = []
        for line in open(os.path.join(run, "v9l_pic.txt")):
            h, marks, s, lc = line.split(" | ")
            if float(h.split()[2]) <= t_dump:
                cands.append((max(bytes.fromhex(lc.strip())), float(h.split()[2]), h, marks, bytes.fromhex(s)))
        cands.sort()
        _, _, h, marks, b = cands[-1]
        best = (h, marks, b)
    h, marks, b = best
    m = marks.split()
    mk = [(m[i], int(m[i + 1])) for i in range(0, len(m), 2)]
    ns = len(b) // 4
    grp = groups_of(mk, ns)
    obj = [0] * ns                                   # each entry's object: the mark that starts its range
    for k, (nm, at) in enumerate(mk):
        for i in range(at, ns):
            obj[i] = k + 1
    names = ["hud"] + [nm for nm, at in mk]
    # the layers alone, layer A's own pixels (front, R#27 0: A over B everywhere on map 1)
    base = np.array(S.render(NoSprites(d))[0], np.float64) * 255 / 31
    r = d.regs
    ax, ay, bx, by = S.scroll(r)
    rmask = S.roll_mask(r, 0x1FF)
    pa = np.zeros((S.H, S.W), int)
    for y in range(S.H):
        day = (ay & ~rmask & 0x1FF) + ((y + ay) & rmask)
        for x in range(S.W):
            pa[y, x] = S.layer_index(d, 0x7C000, 0x00000, (x + ax) & 511, day)
    pal_a = (r[13] & 0x03) << 4
    window = (r[25] & 0x0E) << 14
    # every sprite of the dump's table: (index, x, y, 16 x 16 palette indices, bank)
    spr = []
    for i in range(ns):
        y0 = (sat[4 * i] + 1) & 0xFF
        if sat[4 * i] == 0xE0 or sat[4 * i + 3] & 0x10:
            continue
        n, attr = sat[4 * i + 1], sat[4 * i + 3]
        x0 = sat[4 * i + 2] + 256 * (attr & 3)
        x0 = x0 - 1024 if x0 > 1008 else x0
        img = np.zeros((16, 16), int)
        for row in range(16):
            pat = window + 128 * ((n & 0xF0) + row) + 8 * (n & 0x0F)
            for k in range(8):
                v = d.v(pat + k)
                img[row, 2 * k], img[row, 2 * k + 1] = v >> 4, v & 15
        spr.append((i, x0, y0, img, (attr >> 2) & 0x30))

    def lines_of(s):
        return [(s[2] + rr) & 0xFF for rr in range(16) if (s[2] + rr) & 0xFF < S.H]

    def compose(sprites, limit=None, under=None):
        """base, then under [(x, y, rgb)] (drawn into layer A), then the sprites (lower index in front), at most
        limit a line (the V9990's rule: the first in the table)."""
        pic = base.copy()
        if under is not None:
            for x, y, c in under:
                pic[y, x] = c
        shown = {}
        for y in range(S.H):
            on = [s for s in sprites if y in lines_of(s)]
            shown[y] = on[:limit] if limit else on
        for y in range(S.H):
            for s in reversed(shown[y]):
                rr = (y - s[2]) & 0xFF
                for xx in range(16):
                    p = s[3][rr, xx]
                    if p and 0 <= s[1] + xx < S.W:
                        pic[y, s[1] + xx] = rgb8(pals[y][s[4] + p])
        return pic
    now = compose(spr, 16)
    real = np.array(S.render(d)[0], np.float64) * 255 / 31
    check = int((np.abs(now - real).sum(-1) > 0).sum())
    whole = compose(spr)
    cnt = np.zeros(S.H, int)
    dropped = set()
    for y in range(S.H):
        on = [s for s in spr if y in lines_of(s)]
        cnt[y] = len(on)
        dropped |= {s[0] for s in on[16:]}
    over_objs = sorted({obj[i] for i in dropped})
    moved = [s for s in spr if obj[s[0]] in over_objs]
    kept = [s for s in spr if obj[s[0]] not in over_objs]
    # the moved objects' pixels (what the whole picture shows of them, under the kept sprites)
    px = []
    for s in reversed(moved):
        for rr in range(16):
            y = (s[2] + rr) & 0xFF
            if y >= S.H:
                continue
            for xx in range(16):
                p = s[3][rr, xx]
                if p and 0 <= s[1] + xx < S.W:
                    px.append((s[1] + xx, y, rgb8(pals[y][s[4] + p])))
    src = np.array([c for _, _, c in px], np.float64)
    bank_a = np.array([[int(round(v)) for v in pals[100][pal_a + e]] for e in range(1, 16)], np.int64)   # 5-bit
    near = V.nearest(src, bank_a)
    under_a = [(x, y, V.shown(bank_a[k])) for (x, y, _), k in zip(px, near)]
    pic_a = compose(kept, 16, under_a)
    fig_a = V.figures(src, np.ones(len(src)), bank_a[near])
    # b: one bank of 15 for layer A's pixels and the moved objects'
    la_px = [(x, y) for y in range(S.H) for x in range(S.W) if pa[y, x]]
    la_src = np.array([base[y, x] for x, y in la_px], np.float64)
    allc = np.concatenate([la_src, src])
    u, inv = np.unique(np.round(allc).astype(np.int64), axis=0, return_inverse=True)
    w = np.bincount(inv.ravel(), minlength=len(u)).astype(np.float64)
    bank_b, _ = V.fit_bank(u, w, 15, restarts=6)
    base_b = base.copy()
    nb = V.nearest(la_src, bank_b)
    for (x, y), k in zip(la_px, nb):
        base_b[y, x] = V.shown(bank_b[k])
    nob = V.nearest(src, bank_b)
    saved = base
    base = base_b
    pic_b = compose(kept, 16, [(x, y, V.shown(bank_b[k])) for (x, y, _), k in zip(px, nob)])
    base = saved
    fig_b_obj = V.figures(src, np.ones(len(src)), bank_b[nob])
    fig_b_scn = V.figures(la_src, np.ones(len(la_src)), bank_b[nb])
    fig_scn_now = V.figures(la_src, np.ones(len(la_src)), V.to5(la_src))
    pic_c = compose(kept, 16)
    cnt_k = np.zeros(S.H, int)
    for s in kept:
        for y in lines_of(s):
            cnt_k[y] += 1
    # MAME at the nearest camera
    v9v = [int(x) for x in open(os.path.join(run, dump + ".v9vars")).read().split()]
    camxw = v9v[17] | v9v[18] << 8
    cams = {}
    for line in open(os.path.join(cap, "v9k_sprites.txt")):
        f = line.split()
        if int(f[1]) % 20 == 0 and os.path.exists(os.path.join(cap, "snap", f"t{int(f[1]):05d}.png")):
            cams[int(f[1])] = int(f[2])
    tick = min(cams, key=lambda t: (abs(cams[t] - camxw), t))
    mame = Image.open(os.path.join(cap, "snap", f"t{tick:05d}.png")).convert("RGB").crop((0, 28, 256, 240))
    pics = {"now": now, "whole": whole, "a": pic_a, "b": pic_b, "c": pic_c}
    title = {"now": "today: the V9990 drops the 17th sprite on", "whole": "every sprite (the picture the logic asks for)",
             "a": "(a) the overflow drawn into layer A, its colours", "b": "(b) layer A's bank shared (15 colours)",
             "c": "(c) a cap: the overflow objects left out whole"}
    ims = {k: Image.fromarray(np.clip(np.round(v), 0, 255).astype(np.uint8)) for k, v in pics.items()}
    for k, im in ims.items():
        sh = Image.new("RGB", (2 * 512 + 8, 424 + 14), (0, 0, 0))
        dr = ImageDraw.Draw(sh)
        dr.text((2, 1), f"MAME tick {tick} (camera {cams[tick]})", fill=(255, 255, 255))
        dr.text((520, 1), f"V9990 {name}: {title[k]}", fill=(255, 255, 255))
        sh.paste(mame.resize((512, 424), Image.NEAREST), (0, 14))
        sh.paste(im.resize((512, 424), Image.NEAREST), (520, 14))
        sh.save(os.path.join(out, f"{name}_{k}.png"))
    fig = {"dump": dump, "time": t_dump, "picture": h.split()[1], "groups_from": how, "mame_tick": tick, "camxw": camxw,
           "check_now_vs_renderer_px": check, "most_on_a_line": int(cnt.max()), "lines_over_16": int((cnt > 16).sum()),
           "sprites_dropped": len(dropped), "objects_moved": [names[k] for k in over_objs],
           "moved_pixels": len(px), "most_on_a_line_after_moving": int(cnt_k.max()),
           "a_objects_in_layer_A_colours": fig_a, "b_objects_shared_bank": fig_b_obj, "b_scenery_shared_bank": fig_b_scn,
           "scenery_today": fig_scn_now, "layer_A_pixels": len(la_px)}
    # the index: MAME and the five, two rows of three, the figures below
    ix = Image.new("RGB", (3 * 260, 2 * 226 + 130), (24, 24, 24))
    dr = ImageDraw.Draw(ix)
    cells = [("MAME (arcade)", mame)] + [(title[k], ims[k]) for k in ("now", "whole", "a", "b", "c")]
    for j, (t, im) in enumerate(cells):
        x, y = (j % 3) * 260, (j // 3) * 226
        dr.text((x + 2, y + 1), t[:42], fill=(255, 255, 255))
        ix.paste(im, (x + 2, y + 13))

    def f(v):
        return f"mean dE {v.get('mean_dE', v.get('mean', 0)):.1f}, " + ", ".join(f"{k} {v[k]}" for k in v if k not in ('mean_dE', 'mean'))[:150]
    lines = [f"{name}: {dump} at {t_dump:.2f} s, picture {fig['picture']}: most {fig['most_on_a_line']} sprites a line, "
             f"{fig['lines_over_16']} lines over 16, {len(dropped)} sprites dropped; objects past 16: {', '.join(fig['objects_moved'])} "
             f"({len(px)} pixels); without them at most {fig['most_on_a_line_after_moving']} a line",
             "(a) the objects in layer A's bank: " + f(fig_a),
             "(b) shared bank, the objects: " + f(fig_b_obj),
             "(b) shared bank, the scenery's layer A: " + f(fig_b_scn),
             "(c) the objects left out whole: no colour lost, those objects not shown"]
    for k, t in enumerate(lines):
        dr.text((4, 2 * 226 + 6 + 22 * k), t[:190], fill=(255, 255, 160))
    ix.save(os.path.join(out, f"{name}_index.png"))
    json.dump(fig, open(os.path.join(out, f"{name}.json"), "w"), indent=1, default=str)
    print(json.dumps({k: fig[k] for k in ("dump", "picture", "groups_from", "mame_tick", "check_now_vs_renderer_px",
                                          "most_on_a_line", "lines_over_16", "objects_moved", "moved_pixels",
                                          "most_on_a_line_after_moving")}, default=str))
    for t in lines[1:]:
        print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
