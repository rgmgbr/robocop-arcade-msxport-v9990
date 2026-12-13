#!/usr/bin/env python3
"""tools/v9k/m2j/v9vana.py (m2j, 2026-12-13): Way A's van for the V9990 (docs/V9990_MAP2_PLAN.md T2), measured: the body
and its two wheel frames as layer A's 8 x 8 patterns in bank 0 at T (step d2s's B0_L5: the van's 7 exclusive entries
9-15; its hit flash rewrites them with B0_flash_L5's), their count, ROM bytes (raw and ZX0) and colours against the
arcade's, and a preview (the arcade's | Way A's, 3x).

    v9vana.py SET MAINCPU FRAME_PAL FRAME_PALX D2S_ARENA OUT    (~/.venvs/msxports python; from the clone's root)

SET the arcade's set (arcade/robocop.zip; nothing extracted is written but the preview), MAINCPU build/arcade/maincpu.bin,
FRAME_PAL and FRAME_PALX build/mame/stagepal2's dumps, D2S_ARENA d2s's arena.npz (B0_L5, B0_flash_L5), OUT a folder:
vana.json (the figures) and vana.png.

The parts as tools/vanframes.py draws them (draw_0c $9E42 through obj_draw): the body, then a wheel frame over it (list
3's order). Each pixel's arcade colour takes the nearest of entries 9-15 in CIELAB with the converters' hue weights and
lightness guard (tools/msxvan.py's distance, tools/msxenemies.py LIGHT_W, LIGHT_TOL); the flash takes palette 15's
colours (vanframes picture(flash=True)) into the same entries rewritten. Under Way A the layer's X scroll follows the
van, so its picture keeps one place on the cell grid: the body's left edge at a cell's."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import msxenemies as me  # noqa: E402
import vanframes as vf  # noqa: E402
import zx0  # noqa: E402
from enemy_frames import entries, pieces, render  # noqa: E402
from levelmap import palette  # noqa: E402
from msxlevel import LAB_W, lab  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402


def to8(c5):
    return (np.asarray(c5, dtype=np.float64) * 255.0 / 31.0)


def nearest(rgb, bank, ents):
    la = lab(rgb.reshape(-1, 3))
    lb = lab(to8(bank)[ents])
    d = (((la[:, None, :] - lb[None]) ** 2) * LAB_W).sum(-1)
    d += me.LIGHT_W * np.maximum(0.0, np.abs(la[:, None, 0] - lb[None, :, 0]) - me.LIGHT_TOL) ** 2
    k = d.argmin(1)
    de = np.sqrt(((la - lb[k]) ** 2).sum(-1))
    return np.asarray(ents)[k], de


def main(argv):
    if len(argv) != 7:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    cells = sprite_cells(Path(argv[1]))
    prog = Path(argv[2]).read_bytes()
    arc = palette(Path(argv[3]).read_bytes(), Path(argv[4]).read_bytes()).astype(np.int32)
    z = np.load(argv[5])
    b0, bf = z["B0_L5"], z["B0_flash_L5"]
    out = Path(argv[6])
    out.mkdir(parents=True, exist_ok=True)
    P = vf.parts(prog)
    ents = list(range(9, 16))

    def layer(at, flash):
        pens, pals, left, top = render(entries(pieces(prog, at), False, vf.OBJ_PAL), cells)
        p = np.full_like(pals, 15) if flash else pals
        rgb = arc[256 + p.astype(np.int32) * 16 + pens.astype(np.int32)]
        return pens > 0, rgb, int(left), int(top)

    frames = {}
    for k in (1, 2):
        for flash in (False, True):
            parts = [layer(P["body"][0], flash), layer(P["wheels"][k - 1], flash)]
            x0 = min(p[2] for p in parts)
            y0 = min(p[3] for p in parts)
            x1 = max(p[2] + p[0].shape[1] for p in parts)
            y1 = max(p[3] + p[0].shape[0] for p in parts)
            w, h = (x1 - x0 + 7) // 8 * 8, (y1 - y0 + 7) // 8 * 8
            on = np.zeros((h, w), bool)
            rgb = np.zeros((h, w, 3), np.int32)
            for m, c, lx, ty in parts:                      # list 3's order: the wheel over the body
                ys, xs = ty - y0, lx - x0
                sub = on[ys:ys + m.shape[0], xs:xs + m.shape[1]]
                sub |= m
                rgb[ys:ys + m.shape[0], xs:xs + m.shape[1]][m] = c[m]
            frames[(k, flash)] = (on, rgb, x0, y0)
    figs = {"box": {}}
    pats = {}
    pics = {}
    dE = {False: [], True: []}
    for (k, flash), (on, rgb, x0, y0) in frames.items():
        idx = np.zeros(on.shape, np.uint8)
        e, de = nearest(rgb[on].astype(np.float64), bf if flash else b0, ents)
        idx[on] = e
        dE[flash].extend(de.tolist())
        pics[(k, flash)] = idx
        figs["box"][f"wheels {k}{' flash' if flash else ''}"] = [x0, y0, int(on.shape[1]), int(on.shape[0])]
        if not flash:
            for cy in range(0, on.shape[0], 8):
                for cx in range(0, on.shape[1], 8):
                    c = idx[cy:cy + 8, cx:cx + 8]
                    if c.any():
                        pats.setdefault(c.tobytes(), []).append((k, cx // 8, cy // 8))
    # the patterns as layer A stores them (4 bits a pixel, the left one high: 32 bytes a pattern)
    raw = bytearray()
    for key in pats:
        c = np.frombuffer(key, np.uint8).reshape(8, 8)
        raw += bytes((c[:, 0::2] << 4 | c[:, 1::2]).astype(np.uint8).ravel())
    packed = zx0.pack(bytes(raw))
    names1 = sum(1 for v in pats.values() for f in v if f[0] == 1)
    names2 = sum(1 for v in pats.values() for f in v if f[0] == 2)
    differ = sorted({(cx, cy) for v in pats.values() for (k, cx, cy) in v if k == 2} -
                    {(cx, cy) for v in pats.values() for (k, cx, cy) in v if k == 1 and
                     any(f == (2, cx, cy) for f in v)})
    figs.update({
        "patterns": len(pats), "pattern_bytes": len(raw), "zx0_bytes": len(packed) if packed is not None else None,
        "names_frame1": names1, "names_frame2": names2, "cells_the_wheels_rewrite": len(differ),
        "colours_normal_mean_p95_dE": [round(float(np.mean(dE[False])), 2), round(float(np.percentile(dE[False], 95)), 1)],
        "colours_flash_mean_p95_dE": [round(float(np.mean(dE[True])), 2), round(float(np.percentile(dE[True], 95)), 1)],
        "entries": ents})
    (out / "vana.json").write_text(json.dumps(figs, indent=1))
    # the preview: per row the arcade's and Way A's (frame 1, frame 2, the flash), 3x
    rows = []
    for k, flash in ((1, False), (2, False), (1, True)):
        on, rgb, _, _ = frames[(k, flash)]
        a = np.where(on[..., None], rgb, 40).astype(np.uint8)
        bank = to8(bf if flash else b0).round().astype(np.uint8)
        b = np.where(on[..., None], bank[pics[(k, flash)]], 40).astype(np.uint8)
        gap = np.full((on.shape[0], 8, 3), 255, np.uint8)
        rows.append(np.concatenate([a, gap, b], 1))
    W = max(r.shape[1] for r in rows)
    img = np.concatenate([np.pad(r, ((0, 8), (0, W - r.shape[1]), (0, 0)), constant_values=255) for r in rows], 0)
    Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(out / "vana.png")
    print(json.dumps(figs))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
