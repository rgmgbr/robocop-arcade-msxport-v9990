#!/usr/bin/env python3
"""tools/v9k/m2e/m2e_b5pic.py (m2e, 2026-12-13): a character passing a prop of layer A, beside MAME.

Usage: m2e_b5pic.py V9K DDIR OUT NAME...
V9K: build/v9k (map2/window.npz, mame2/m2n/snap); DDIR: tools/v9k/m2k/m2k_hooks.tcl's dumps (m2k_dumps.txt).
For each dump NAME: MAME's snap at the nearest window (x, y), the V9990's picture as openMSX's P1 converter draws it
(sprites with bit 5 set behind layer A), and the same picture with the sprites' pixels that layer A hides marked in
red (what the picture would show with every sprite in front). Writes OUT/m2e_b5_NAME.png and prints the count."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def rgb(pic):
    return np.round(np.array(pic, np.float64) * 255 / 31).astype(np.uint8)


def main(argv):
    v9k, ddir, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    tab = np.load(v9k / "map2" / "window.npz")["tab_m2n"]
    snaps = sorted(int(p.stem[1:]) for p in (v9k / "mame2" / "m2n" / "snap").glob("t*.png"))
    meta = {w[1]: w for w in (ln.split() for ln in (ddir / "m2k_dumps.txt").read_text().splitlines()) if w and w[0] == "dump"}
    for name in argv[4:]:
        w = meta[name]
        f = {w[i]: w[i + 1] for i in range(2, 18, 2)}
        camxw, camyw = int(f["camxw"]), int(f["camyw"])
        d = V.load(str(ddir / name))
        pic = np.array(V.render(d)[0], np.int64)
        vram = bytearray(d.vram)
        for s in range(125):
            vram[0x3FE00 + 4 * s + 3] &= 0xDF
        pic2 = np.array(V.render(V.Dump(bytes(vram), d.regs, d.pal, d.info, d.bands))[0], np.int64)
        hid = (pic != pic2).any(2)
        dd = np.abs(tab[:, 4].astype(int) - camxw) + np.abs(tab[:, 5].astype(int) - camyw)
        mt = int(tab[int(np.argmin(dd)), 1])
        snap = min(snaps, key=lambda t: abs(t - mt))
        mrow = tab[np.argmin(np.abs(tab[:, 1].astype(int) - snap))]
        arc = np.asarray(Image.open(v9k / "mame2" / "m2n" / "snap" / f"t{snap:05d}.png").convert("RGB"))
        S, gap, head = 2, 24, 40
        im = Image.new("RGB", (3 * 256 * S + 2 * gap, 240 * S + head), (24, 24, 24))
        im.paste(Image.fromarray(arc).resize((256 * S, arc.shape[0] * S), Image.NEAREST), (0, head))
        v9 = rgb(pic)
        mk = rgb(pic2) // 2
        mk[hid] = (255, 40, 40)
        for k, p in ((1, v9), (2, mk)):
            im.paste(Image.fromarray(p.astype(np.uint8)).resize((256 * S, 212 * S), Image.NEAREST),
                     (k * (256 * S + gap), head + 28 * S))
        dr = ImageDraw.Draw(im)
        for k, t in enumerate((f"MAME m2n tick {snap}, window x {int(mrow[4])} y {int(mrow[5])}",
                               f"V9990 openMSX FS-A1GT, round 2 tick {f['n']}, camxw {camxw} camyw {camyw}",
                               f"red: {int(hid.sum())} sprite pixels layer A hides (bit 5)")):
            dr.text((k * (256 * S + gap) + 4, 4), t, fill=(255, 255, 255))
        im.save(out / f"m2e_b5_{name}.png")
        print(f"m2e_b5pic {name}: tick {f['n']} camxw {camxw} camyw {camyw} hidden {int(hid.sum())} px, MAME tick {snap}")


if __name__ == "__main__":
    main(sys.argv)
