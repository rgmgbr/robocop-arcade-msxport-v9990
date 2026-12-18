#!/usr/bin/env python3
"""tools/v9k/m2gar/garsheet.py (m2gar, 2026-12-17): full-size sheets of the shutters' frames, main beside the fix.

    garsheet.py OUT.png TITLE BASE_PICS AFTER_PICS NAME [NAME ...] [--arcade PNG ...] [--scale N]
    (~/.venvs/msxports python)

One row a dump NAME (the same name in both runs: m2dth's and m2fix's series are paired by name only when both runs took
them at the same times, as tools/v9k/m2gar/garsat.py --cmp checks): main's picture left with a red box around each
sprite its VRAM table shows past the picture's entries (garsat.py's rule), the fix's right, both on the true raster
(tools/v9k/m2dth2/dthcmp.py's render) at N times (default 2). --arcade adds MAME's frames (tools/mamewalk.lua
snapshots) in a last row."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2dth2"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2gar"))
import dthcmp as C  # noqa: E402
import garsat as G  # noqa: E402


def pic(d, n):
    names = C.series(d)
    for tag, ns in names.items():
        if n in ns:
            return C.render(d, ns, ns.index(n), C.switches(d))[0]
    raise SystemExit(f"garsheet.py: no dump {n} in {d}")


def main(argv):
    args = [a for a in argv[1:]]
    sc = 2
    if "--scale" in args:
        i = args.index("--scale")
        sc = int(args[i + 1])
        del args[i:i + 2]
    arc = []
    if "--arcade" in args:
        i = args.index("--arcade")
        arc = args[i + 1:]
        args = args[:i]
    out, title, db, da = args[0], args[1], Path(args[2]), Path(args[3])
    names = args[4:]
    W, H, gap, top = 256 * sc, 212 * sc, 8, 18
    width = max(2 * W + 3 * gap, len(arc) * (256 * sc + gap) + gap)
    height = 18 + len(names) * (H + top + gap) + ((240 * sc + top + gap) if arc else 0)
    sheet = Image.new("RGB", (width, height), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    dr.text((gap, 3), title, fill=(255, 255, 255))
    y = 18
    for n in names:
        pb, pa = pic(db, n), pic(da, n)
        t, bound, ents, past = G.dump_info(db, n)
        _, bound_a, _, past_a = G.dump_info(da, n)
        ib = Image.fromarray(pb.astype(np.uint8)).resize((W, H), Image.NEAREST)
        ia = Image.fromarray(pa.astype(np.uint8)).resize((W, H), Image.NEAREST)
        db_ = ImageDraw.Draw(ib)
        for j in past:
            e = ents[j]
            x = G.ex(e)
            x = x - 1024 if x >= 512 else x
            yy = (e[0] + 1) & 255
            db_.rectangle([x * sc, yy * sc, (x + 16) * sc - 1, (yy + 16) * sc - 1], outline=(255, 0, 0))
        diff = int((pb != pa).any(axis=2).sum())
        dr.text((gap, y), f"{n} {t:.3f} s: main (left), {len(past)} sprites past its table's {bound} entries (red);"
                f" the fix (right), {len(past_a)} past its {bound_a}; {diff} pixels differ", fill=(255, 255, 160))
        sheet.paste(ib, (gap, y + top))
        sheet.paste(ia, (2 * gap + W, y + top))
        y += H + top + gap
    if arc:
        dr.text((gap, y), "MAME (the arcade): " + " ".join(Path(a).name for a in arc), fill=(160, 255, 160))
        x = gap
        for a in arc:
            im = Image.open(a).convert("RGB")
            im = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
            sheet.paste(im, (x, y + top))
            x += im.width + gap
    sheet.save(out)
    print(out, sheet.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
