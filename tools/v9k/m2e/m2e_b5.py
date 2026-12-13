#!/usr/bin/env python3
"""tools/v9k/m2e/m2e_b5.py (m2e, 2026-12-13): sprite bit 5 on map 2's dumps (tools/v9k/m2k/m2k_hooks.tcl's).

Usage: m2e_b5.py DUMPDIR OUT.json
For each dump: the picture as openMSX's P1 converter draws it (tools/v9990screen.py render_p1), and again with every
sprite's bit 5 cleared (all in front): the pixels that differ are the sprites' pixels layer A hides (the props in front
of the characters, design L5's T1). Writes the counts by dump and prints the five dumps with the most."""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def main(a):
    res = {}
    for p in sorted(glob.glob(os.path.join(a[1], "*.v9vram"))):
        n = os.path.basename(p)[:-7]
        if not n.startswith(("cam", "s", "p")):
            continue
        d = V.load(p[:-7])
        pals = V.line_palettes(d)
        pic = V.render_p1(d, pals)
        vram = bytearray(d.vram)
        for s in range(125):
            vram[0x3FE00 + 4 * s + 3] &= 0xDF
        d2 = V.Dump(bytes(vram), d.regs, d.pal, d.info, getattr(d, "bands", None))
        pic2 = V.render_p1(d2, pals)
        res[n] = sum(1 for y in range(V.H) for x in range(V.W) if pic[y][x] != pic2[y][x])
    json.dump(res, open(a[2], "w"), indent=1)
    top = sorted(res.items(), key=lambda kv: -kv[1])[:5]
    print(f"m2e_b5: {len(res)} dumps, sprite pixels hidden by layer A in {sum(1 for v in res.values() if v)}; most: {top}")


if __name__ == "__main__":
    main(sys.argv)
