#!/usr/bin/env python3
"""tools/v9k/m2v46/v46_sheet.py (m2v46, 2026-12-14): contact sheets of m2v46_lane.tcl's dumps on their true raster.

    v46_sheet.py PICSDIR OUT.png [--re REGEX] [--cols N] [--scale S] [--crop X0 Y0 X1 Y1] [--list]
    (~/.venvs/msxports python)

PICSDIR: a course's pics folder (NNNN_TAG.v9vram ... and events.txt). Each dump with its .v9pw is rendered by
tools/v9k/m2j4/m2j4_raster.py's load_true (each line's own palette from the frame's palette writes), its name and the
.v9 file's time written above it (" B": a frame with no line interrupt, shown with its one band; " b": no .v9pw, the bands as dumped). --re picks the dumps by name; --list prints the dumps with their events.txt "D" line."""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
sys.path.insert(0, str(ROOT / "tools"))
import m2j4_raster as R  # noqa: E402


def top_band(d):
    """rg_dump9's band 0 holds the palette before the blank's runs; the top band (lines 0 to the first interrupt's
    line) shows the band written at 212 or later (m2k_caps.py's rule), so it takes that one's palette."""
    if not d.bands:
        return d
    late = [b for b in d.bands if b[0] >= 212]
    if not late:
        return d
    bands = [(0, late[0][1])] + [b for b in d.bands if 0 < b[0] < 212]
    return R.V.Dump(d.vram, d.regs, d.pal, d.info, bands)


def opt(argv, name, n=1, default=None):
    if name not in argv:
        return default
    i = argv.index(name)
    return argv[i + 1:i + 1 + n] if n > 1 else argv[i + 1]


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    d, out = Path(argv[1]), argv[2]
    rx = re.compile(opt(argv, "--re", default="."))
    cols = int(opt(argv, "--cols", default="4"))
    scale = int(opt(argv, "--scale", default="1"))
    crop = [int(x) for x in opt(argv, "--crop", 4, ["0", "0", "256", "212"])]
    ev = {}
    if (d / "events.txt").exists():
        for ln in (d / "events.txt").read_text().splitlines():
            w = ln.split()
            if w and w[0] == "D":
                ev[w[1]] = " ".join(w[2:])
    names = sorted(p.name[:-7] for p in d.glob("*.v9vram") if rx.search(p.name[:-7]))
    names = [n for n in names if (d / (n + ".v9")).exists()]
    if "--list" in argv:
        for n in names:
            t = (d / (n + ".v9")).read_text().split()
            print(n, "frame_t", t[1], "|", ev.get(n, ""))
        return 0
    if not names:
        print("no dumps", file=sys.stderr)
        return 1
    x0, y0, x1, y1 = crop
    w, h = (x1 - x0) * scale, (y1 - y0) * scale
    lab = 12
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 4), rows * (h + lab + 4)), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        p = d / n
        tag = ""
        try:
            if not (d / (n + ".v9pw")).exists():
                # (m2v46 s2) a frame dumped without its palette writes, or an immediate dump (_i): the bands as dumped
                a = R.pic(top_band(R.V.load(str(p))))[y0:y1, x0:x1]
                tag = " b"
            else:
                a = R.pic(R.load_true(str(p)))[y0:y1, x0:x1]
        except IndexError:
            # a frame with no line interrupt (a text screen, the blank's frames): its one band, the palette at the
            # next VI (every write of it in the VI's work, before line 0)
            a = R.pic(R.V.load(str(p)))[y0:y1, x0:x1]
            tag = " B"
        im = Image.fromarray(a).resize((w, h), Image.NEAREST)
        t = (d / (n + ".v9")).read_text().split()
        x, y = (i % cols) * (w + 4), (i // cols) * (h + lab + 4)
        sheet.paste(im, (x, y + lab))
        e = ev.get(n, "")
        m = re.search(r"score (\S+) lives (\d+)", e)
        dr.text((x + 1, y), f"{n} {float(t[1]):.3f}{tag}" + (f" sc {m.group(1)} L{m.group(2)}" if m else ""), fill=(0, 0, 0))
    sheet.save(out)
    print(out, len(names))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
