#!/usr/bin/env python3
"""tools/v9k/m2brn/brnsheet.py (m2brn, 2026-12-17): the port's shutter frames beside MAME's, frame for frame.

    brnsheet.py PICS.npz PROBE.txt SITE T0 SNAPDIR F0 OUT.png [--k 0,6,12,...] [--title TEXT]
    (~/.venvs/msxports python)

PICS.npz: tools/v9k/m2dth/dthdiff.py --npz's pictures (the port's true raster, 256 x 212). PROBE.txt: the lane's probe
file (V lines: the V9990's VIs; S lines: the probed sites). The port's shutter frame k is the dump taken nearest the
middle of the (k+1)-th VI's frame after SITE's first hit at or after T0 (the closing's m2ro5 or the opening's vop1: the
hit before the first frame's wait); a frame with no dump shows its neighbour, its offset in frames after k. MAME's
frame k is SNAPDIR/f{F0+k:06d}.png (tools/mamewalk.lua's MAMEWALK_CHANGES snapshots: the last one at or before it),
its rows 28-239 (the window). Each pair is labelled with the brown share:
pixels of the streets' darkest brown, (25, 16, 0) in the port's render and (34, 17, 1) in MAME's, over the open
(not all-black) rows' pixels."""
import bisect
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

P_BROWN = (25, 16, 0)
M_BROWN = (34, 17, 1)


def opt(argv, name, default):
    return argv[argv.index(name) + 1] if name in argv else default


def share(pic, brown):
    rows = np.any(pic.reshape(pic.shape[0], -1) != 0, axis=1)
    n = int(rows.sum()) * pic.shape[1]
    b = int(np.all(pic[rows] == brown, axis=-1).sum()) if n else 0
    return int(rows.sum()), (100.0 * b / n if n else 0.0)


def mame_frame(snapdir, f):
    have = sorted(int(p.stem[1:]) for p in Path(snapdir).glob("f*.png"))
    i = bisect.bisect_right(have, f) - 1
    g = have[max(i, 0)]
    return g, np.asarray(Image.open(Path(snapdir) / f"f{g:06d}.png").convert("RGB"))[28:240]


def main(argv):
    if len(argv) < 8:
        print(__doc__)
        return 2
    z = np.load(argv[1])
    pics, t = z["pics"], z["t"]
    V, hits = [], []
    for line in open(argv[2]):
        p = line.split()
        if p and p[0] == "V":
            V.append(float(p[1]))
        elif p and p[0] == "S" and p[1] == argv[3]:
            hits.append(float(p[2]))
    t0 = float(argv[4])
    h0 = min(h for h in hits if h >= t0)
    i0 = bisect.bisect_right(V, h0)
    snapdir, f0, out = argv[5], int(argv[6]), argv[7]
    ks = [int(k) for k in opt(argv, "--k", "0,6,12,18,24,30,36,42,48,54,59").split(",")]
    title = opt(argv, "--title", "")
    w, h, lab = 256, 212, 12
    cols = 4
    pair = 2 * w + 8
    top = 14 if title else 0
    rows = (len(ks) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (pair + 6), top + rows * (h + lab + 6)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    if title:
        dr.text((2, 1), title, fill=(0, 0, 0))
    for n, k in enumerate(ks):
        a, b = V[i0 + k], V[i0 + k + 1]
        j = int(np.argmin(np.abs(t - (a + b) / 2)))
        df = int(np.floor((t[j] - a) / (b - a)))
        x, y = (n % cols) * (pair + 6), top + (n // cols) * (h + lab + 6)
        pp = pics[j]
        pr, ps = share(pp, P_BROWN)
        sheet.paste(Image.fromarray(pp), (x, y + lab))
        ptxt = f"port k{k}{'' if df == 0 else f'{df:+d}'} {t[j]:.3f} brown {ps:.2f}%"
        g, mp = mame_frame(snapdir, f0 + k)
        mr, ms = share(mp, M_BROWN)
        sheet.paste(Image.fromarray(np.ascontiguousarray(mp)), (x + w + 8, y + lab))
        dr.text((x + 1, y), ptxt, fill=(0, 0, 0))
        dr.text((x + w + 9, y), f"MAME f{f0 + k} brown {ms:.2f}%", fill=(0, 0, 0))
        print(f"k {k:2d} port {ptxt.split(' ', 2)[2]} | MAME f{f0 + k} (snap f{g}) open rows {mr} brown {ms:.2f} %")
    sheet.save(out)
    print(out, len(ks))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
