#!/usr/bin/env python3
"""A run's V9990 dumps as pictures and a sheet, with their counters (K3d, 2026-11-30).

    v9sheet.py RUNDIR [--cols N] [--only d026.0,...]

Renders each dump RUNDIR/dNNN.N (tools/v9k/v9run.tcl: band dumps) with tools/v9990screen.py (each band its own
palette) into RUNDIR/dNNN.N.png and all of them into RUNDIR/sheet.png (N a row, 2 px of magenta between), and prints
a line a dump: the time, the logic ticks, the renderer's counters (.v9vars: VARS9 of msx/v9k/v9r.asm: pictures built,
V9990 frames, pictures shown, sprite-lines over 16, misses, the last picture's wait) and the bands' timing.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import v9990screen as V  # noqa: E402


def vars9(path):
    if not os.path.exists(path + ".v9vars"):
        return None
    v = [int(x) for x in open(path + ".v9vars").read().split()]
    w = lambda a: v[a] + 256 * v[a + 1]   # noqa: E731
    return {"npic": w(2), "frames": w(4), "shown": w(6), "ovf": w(8), "ovmax": v[10], "miss": w(11), "wait": w(37)}


def main(argv):
    run = argv[0]
    cols = int(argv[argv.index("--cols") + 1]) if "--cols" in argv else 5
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    names = sorted(f[:-7] for f in os.listdir(run) if f.endswith(".v9vram"))
    if only:
        names = [n for n in names if n in only]
    pics = []
    for n in names:
        p = os.path.join(run, n)
        d = V.load(p)
        pic, warn = V.render(d)
        V.write_png(p + ".png", pic)
        pics.append(pic)
        print(f"{n}: t {d.info.get('time', '-')} ticks {d.info.get('tick', '-')} vars {vars9(p)} "
              f"bands {[b[0] for b in d.bands]} timing {d.info.get('timing', '-')} {' '.join(warn)}")
    if not pics:
        return 1
    rows = [pics[i:i + cols] for i in range(0, len(pics), cols)]
    gap = (31, 0, 31)
    sheet = []
    for row in rows:
        for y in range(V.H):
            line = []
            for k, pic in enumerate(row):
                line += pic[y] + [gap, gap]
            line += [gap] * ((V.W + 2) * (cols - len(row)))
            sheet.append(line)
        sheet += [[gap] * len(sheet[-1])] * 2
    V.write_png(os.path.join(run, "sheet.png"), sheet)
    print(f"v9sheet: {os.path.join(run, 'sheet.png')} ({len(pics)} pictures)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
