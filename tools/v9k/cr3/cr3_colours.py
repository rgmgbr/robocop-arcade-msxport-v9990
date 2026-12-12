#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_colours.py (CR3, 2026-12-12): the street walkers' lying frames in map 1's layer-A banks.

    cr3_colours.py SET MAINCPU CAPTURE MAP1DIR GAMEDIR OUT.png

The lying frames (each death script's last pose, $4FB8: $2B 8, $01 12, $1D 12; the gunman $02 5) as obj_draw draws them
(tools/enemy_frames.py), in the arcade's colours (MAME's capture, v9conv.PAL_TICK), in the port's sprite colours today
(MAP1DIR/sprites.npz: the palette's bank, its pen's index) and in each scene's layer-A bank (GAMEDIR/scenes.json: bank 1,
entries 1-15) by tools/v9k/v9conv.py's rule (CIELAB, hue weighted, the lightness guard: the user's rules), and by K4c's
remap (the scene's map2/map3: each sprite colour's layer-A entry). Prints per frame and scene: the colours, how many the
bank holds exactly, the dE (CIE76) of the others against the sprite colour, hue breaks and lightness moves past 20.
OUT.png: x3, a row a frame: the arcade's, the sprites', then each scene's layer A (rule), on grey.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
import v9conv as V  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402
from enemy_frames import frame_set, pieces, entries, render  # noqa: E402

LYING = [(0x2B, 8), (0x01, 12), (0x1D, 12), (0x02, 5)]


def main(argv):
    zip_path, prog, cap, m1, game, out = argv[1], Path(argv[2]).read_bytes(), argv[3], Path(argv[4]), Path(argv[5]), argv[6]
    cells = sprite_cells(Path(zip_path))
    pal8 = np.asarray(V.load_palette(cap), np.float64)
    S = np.load(m1 / "sprites.npz")
    banks, bank_of, penmap = S["banks"], S["bank_of"], S["penmap"]
    sc = json.load(open(game / "scenes.json"))["scenes"]
    rows = []
    for typ, f in LYING:
        at = frame_set(prog, typ)[f - 1]
        for opal in (10, 12):
            pens, pals, left, top = render(entries(pieces(prog, at), False, opal), cells)
            m = pens > 0
            if not m.any():
                continue
            ys, xs = np.nonzero(m)
            pals = pals.astype(np.int64); pens = pens.astype(np.int64)
            pp = np.stack([pals[m], pens[m]], 1)
            uniq, cnt = np.unique(pp, axis=0, return_counts=True)
            arc8 = np.array([pal8[256 + 16 * p + n] for p, n in uniq])
            spr5 = np.array([banks[bank_of[p]][penmap[p][n]] for p, n in uniq])
            spr8 = V.shown(spr5)
            line = [f"${typ:02X} frame {f} palette {opal}: {int(m.sum())} pixels, {len(uniq)} colours, box {np.ptp(xs) + 1} x {np.ptp(ys) + 1}"
                    f" (from dx {left + xs.min()}, dy {top + ys.min()})"]
            imgs = [(arc8, None), (spr8, None)]
            for k, s in enumerate(sc):
                b5 = np.array(s["bank"], np.int64)
                idx = V.nearest(spr8, b5[1:]) + 1
                rem = np.array([(s["map2"] if bank_of[p] == 2 else s["map3"])[penmap[p][n]] for p, n in uniq])
                for name, ix in (("rule", idx), ("K4c remap", rem)):
                    dst8 = V.shown(b5[ix])
                    exact = np.all(b5[ix] == spr5, 1)
                    de = V.de76(spr8, dst8)
                    la, lb = V.lab(spr8), V.lab(dst8)
                    hb = V.hue_break(la, lb)[np.arange(len(la)), np.arange(len(la))]
                    lm = np.abs(la[:, 0] - lb[:, 0]) > 20
                    w = cnt / cnt.sum()
                    line.append(f"    scene {k} ({s['start']}-{s['end']}) {name}: exact {int(exact.sum())} of {len(uniq)} colours "
                                f"({100 * w[exact].sum():.0f} % of the pixels); the others' dE mean "
                                f"{(de[~exact] * cnt[~exact]).sum() / max(1, cnt[~exact].sum()):.1f}, most {de.max():.1f}; "
                                f"pixels dE > 15 {100 * w[de > 15].sum():.0f} %; hue breaks {int(hb.sum())}, lightness past 20 {int(lm.sum())}")
                    if name == "rule":
                        imgs.append((dst8, None))
            print("\n".join(line))
            h, wd = m.shape
            row = np.full((h + 4, (wd + 4) * len(imgs), 3), 96.0)
            lut = {tuple(u): i for i, u in enumerate(uniq.tolist())}
            for j, (cols, _) in enumerate(imgs):
                for y, x in zip(ys, xs):
                    row[2 + y, j * (wd + 4) + 2 + x] = cols[lut[(int(pals[y, x]), int(pens[y, x]))]]
            rows.append(row)
    wmax = max(r.shape[1] for r in rows)
    img = np.concatenate([np.pad(r, ((0, 0), (0, wmax - r.shape[1]), (0, 0)), constant_values=96) for r in rows], 0)
    img = np.repeat(np.repeat(img, 3, 0), 3, 1).clip(0, 255).astype(np.uint8)
    try:
        from PIL import Image
        Image.fromarray(img).save(out)
    except ImportError:
        import zlib, struct as st
        raw = b"".join(b"\x00" + img[y].tobytes() for y in range(img.shape[0]))
        def chunk(t, d):
            return st.pack(">I", len(d)) + t + d + st.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        Path(out).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", st.pack(">IIBBBBB", img.shape[1], img.shape[0], 8, 2, 0, 0, 0))
                              + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    print(f"{out}: {img.shape[1]} x {img.shape[0]}")


if __name__ == "__main__":
    main(sys.argv)
