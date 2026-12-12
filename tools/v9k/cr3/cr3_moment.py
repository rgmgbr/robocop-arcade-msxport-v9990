#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_moment.py (CR3, 2026-12-12): the opening's three dead thugs at MAME's tick, recoloured (a preview).

    cr3_moment.py SET MAINCPU CAPTURE MAP1DIR GAMEDIR TRACE SNAP.png TICK OUT.png

From tools/mamewalk.lua's TRACE at TICK, every street walker in its lying frame ($2B 8, $01 12, $1D 12) is rendered
(tools/enemy_frames.py) and found in MAME's snapshot (the offset where most of its pixels show its arcade colours);
those pixels are then shown three ways, x3, the window's lines (MAME's 28-239): MAME's; the bodies in the port's sprite
colours (MAP1DIR/sprites.npz, as the port draws them now); the bodies in the scene's layer-A bank (GAMEDIR/scenes.json,
tools/v9k/v9conv.py's rule). The street and the rest stay MAME's in all three: only the bodies change.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import v9conv as V  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402
from enemy_frames import frame_set, pieces, entries, render  # noqa: E402

LIE = {0x2B: 8, 0x01: 12, 0x1D: 12}


def main(a):
    zip_path, prog, cap, m1, game, trace, snap, tick, out = a[1], Path(a[2]).read_bytes(), a[3], Path(a[4]), Path(a[5]), a[6], a[7], int(a[8]), a[9]
    cells = sprite_cells(Path(zip_path))
    pal8 = np.asarray(V.load_palette(cap), np.float64)
    S = np.load(m1 / "sprites.npz")
    sc = json.load(open(game / "scenes.json"))["scenes"]
    img = np.asarray(Image.open(snap).convert("RGB")).astype(np.float64)
    ln = next(l for l in open(trace) if l.startswith(f"T {tick} "))
    cam = [int(v) for v in ln.split("| cam ")[1].split()[:2]]
    objs = [e.split() for e in ln.split(" | O ")[1].split(" | ")[0].split(";") if len(e.split()) > 10]
    spr, lay, mask = img.copy(), img.copy(), np.zeros(img.shape[:2], bool)
    for o in objs:
        typ, x, y, frame, face = int(o[1], 16), int(o[3]), int(o[4]), int(o[7]), int(o[10])
        if LIE.get(typ) != frame:
            continue
        best = None
        for fc in (False, True):
            pens, pals, left, top = render(entries(pieces(prog, frame_set(prog, typ)[frame - 1]), fc, 10), cells)
            pens, pals = pens.astype(np.int64), pals.astype(np.int64)
            ys, xs = np.nonzero(pens > 0)
            col = pal8[256 + 16 * pals[ys, xs] + pens[ys, xs]]
            for dy in range(-24, 25):
                for dx in range(-24, 25):
                    sy, sx = y - cam[1] + top + ys + dy, x - cam[0] + left + xs + dx
                    ok = (sy >= 0) & (sy < img.shape[0]) & (sx >= 0) & (sx < img.shape[1])
                    hit = np.zeros(len(ys), bool)
                    hit[ok] = np.abs(img[sy[ok], sx[ok]] - col[ok]).sum(1) < 24
                    if best is None or hit.sum() > best[0]:
                        best = (hit.sum(), fc, dx, dy, ys, xs, pens, pals, top, left, hit, sy, sx)
        n, fc, dx, dy, ys, xs, pens, pals, top, left, hit, sy, sx = best
        print(f"${typ:02X} at x {x} y {y}: facing {fc}, offset ({dx}, {dy}), {n} of {len(ys)} pixels found in MAME's picture")
        k = int(np.searchsorted([s["start"] for s in sc], x - 256, side="right") - 1)
        b5 = np.array(sc[max(0, k)]["bank"], np.int64)
        for i in np.nonzero(hit)[0]:
            p, pen = pals[ys[i], xs[i]], pens[ys[i], xs[i]]
            s8 = V.shown(S["banks"][S["bank_of"][p]][S["penmap"][p][pen]])
            spr[sy[i], sx[i]] = s8
            lay[sy[i], sx[i]] = V.shown(b5[V.nearest(s8[None, :], b5[1:])[0] + 1])
            mask[sy[i], sx[i]] = True
    rows = slice(28, 240)
    gap = np.full((212, 6, 3), 255.0)
    pic = np.concatenate([img[rows], gap, spr[rows], gap, lay[rows]], 1)
    pic = np.repeat(np.repeat(pic, 3, 0), 3, 1).clip(0, 255).astype(np.uint8)
    Image.fromarray(pic).save(out)
    print(f"{out}: {pic.shape[1]} x {pic.shape[0]}; body pixels recoloured {int(mask.sum())}")


if __name__ == "__main__":
    main(sys.argv)
