#!/usr/bin/env python3
"""A game run's V9990 dumps beside MAME's map 1 at the same camera (K3e, 2026-11-30).

    v9vsmame.py RUNDIR CAPDIR OUT.png DUMP [DUMP ...]

For each DUMP (RUNDIR/DUMP.png, rendered by tools/v9k/v9sheet.py; RUNDIR/DUMP.v9vars: VARS9's bytes as text, camxw at +17, the world
x of the screen's left) the MAME snapshot of CAPDIR (make v9cap: snap/tNNNNN.png every 20 ticks, v9k_sprites.txt
"T tick cam_x cam_y ...") whose cam_x is nearest to camxw, its window (the arcade's lines 28-239, layout A) beside
the dump: a row each, MAME left, the V9990 right. The scenery must match at the same camera; the objects differ
where the two runs' play differs (the walk's keys are not MAME's). Prints each pair's cameras.
"""
import os
import sys

from PIL import Image, ImageDraw


def main(argv):
    run, cap, out, dumps = argv[1], argv[2], argv[3], argv[4:]
    cams = {}
    for line in open(os.path.join(cap, "v9k_sprites.txt")):
        f = line.split()
        if len(f) >= 4 and f[0] == "T" and int(f[1]) % 20 == 0 and \
                os.path.exists(os.path.join(cap, "snap", f"t{int(f[1]):05d}.png")):
            cams[int(f[1])] = int(f[2])
    rows = []
    for d in dumps:
        v = [int(x) for x in open(os.path.join(run, d + ".v9vars")).read().split()]   # (text: the bytes in decimal)
        camxw = v[17] | v[18] << 8
        tick = min(cams, key=lambda t: (abs(cams[t] - camxw), t))
        m = Image.open(os.path.join(cap, "snap", f"t{tick:05d}.png")).convert("RGB")
        if m.height >= 240:
            m = m.crop((0, 28, 256, 240))
        g = Image.open(os.path.join(run, d + ".png")).convert("RGB")
        g = g.resize((256, 212)) if g.size != (256, 212) else g
        print(f"{d}: camxw {camxw}; MAME tick {tick} cam_x {cams[tick]} (difference {cams[tick] - camxw} px)")
        rows.append((d, tick, m, g))
    sheet = Image.new("RGB", (2 * 256 + 4, len(rows) * (212 + 12)), (255, 0, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (d, tick, m, g) in enumerate(rows):
        y = i * (212 + 12)
        dr.rectangle((0, y, 2 * 256 + 4, y + 11), fill=(0, 0, 0))
        dr.text((2, y), f"MAME tick {tick}", fill=(255, 255, 255))
        dr.text((260, y), f"V9990 {d}", fill=(255, 255, 255))
        sheet.paste(m, (0, y + 12))
        sheet.paste(g, (260, y + 12))
    sheet.save(out)
    print(f"v9vsmame: {out} ({len(rows)} pairs)")


if __name__ == "__main__":
    main(sys.argv)
