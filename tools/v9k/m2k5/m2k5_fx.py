#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_fx.py (m2k5, 2026-12-13): the hit flash under the top HUD group on the true raster.
    m2k5_fx.py DUMPDIR [OUT.json] [--all] [--pics OUTDIR]   (~/.venvs/msxports python; the clone's root)
DUMPDIR: a course's m2k_hooks folder (m2k_dumps.txt, the dumps with their PREFIX.v9pw from tools/v9k/m2j4/m2j4_lab.tcl,
m2i_pics.txt from tools/v9k/m2i/m2i_obj.tcl). The dumps: m2k5_top.tcl's fxK_J (a picture that draws a flashing
character with a sprite entry at Y 42 or less), or with --all every dump of the folder.
Each dump is drawn on its true raster (each palette write in force where the beam is: tools/v9k/m2j4/m2j4_raster.py) and
every character sprite pixel (the table's entries past the HUD's) shown on window lines 0-42 in bank 2's flash greens
(pens 7, 8, 12: d3_green's copies and the +$13 15 records) is counted by the colour it shows: the greens (map 2's
fit, 5 bits (0,18,0), (0,28,0), (0,24,0)) or any other (a fault: the top group's colours, m2j4's p01540).
From m2i_pics.txt: the pictures of the course whose objects flash (en_flash or G_ON) with an entry at Y 42 or less.
Prints a line a dump and the totals; with OUT.json the figures; --pics OUTDIR: each dump's true raster, 3x, the
flash's faults in red beside it."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2k"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2k_caps as C  # noqa: E402
import m2j4_raster as TR  # noqa: E402
import v9990screen as V  # noqa: E402

GREENS = {(0, 18, 0), (0, 28, 0), (0, 24, 0)}
TOPL = 43


def check(prefix):
    d = V.load(str(prefix))
    bands = TR.true_bands(prefix)
    pic = C.render(d, bands)
    tags = C.sprite_tags(d)
    hud = 0
    while hud < 125 and d.v(0x3FE00 + 4 * hud + 1) >= 176:
        hud += 1
    good, bad, faults = 0, {}, []
    for (y, x), (s, idx) in tags.items():
        if y >= TOPL or s < hud or idx not in (39, 40, 44):
            continue
        c = tuple(int(v) for v in pic[y][x])
        if c in GREENS:
            good += 1
        else:
            bad[str(c)] = bad.get(str(c), 0) + 1
            faults.append((y, x))
    return d, pic, good, bad, faults


def main(argv):
    ddir = Path(argv[1])
    out = Path(argv[2]) if len(argv) > 2 and not argv[2].startswith("--") else None
    pics = Path(argv[argv.index("--pics") + 1]) if "--pics" in argv else None
    lines = [ln.split() for ln in (ddir / "m2k_dumps.txt").read_text().splitlines() if ln.strip()]
    names = [w[1] for w in lines if w[0] == "dump" and ("--all" in argv or w[1].startswith("fx"))]
    fx = [" ".join(w) for w in lines if w[0] == "fx"]
    res = {"fx_events": fx, "dumps": {}}
    tot_g, tot_b = 0, {}
    for name in names:
        p = ddir / name
        if not Path(str(p) + ".v9pw").exists():
            res["dumps"][name] = "no v9pw"
            continue
        d, pic, good, bad, faults = check(p)
        res["dumps"][name] = {"flash_green_px_top": good, "flash_other_px_top": bad}
        tot_g += good
        for k, v in bad.items():
            tot_b[k] = tot_b.get(k, 0) + v
        print(name, good, bad)
        if pics is not None and (good or bad):
            from PIL import Image
            pics.mkdir(parents=True, exist_ok=True)
            a = C.rgb(pic)[:120]
            m = a.copy()
            for y, x in faults:
                m[y, x] = (255, 0, 0)
            img = np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), m], 1)
            Image.fromarray(img).resize((img.shape[1] * 3, img.shape[0] * 3), Image.NEAREST).save(pics / f"fx_{name}.png")
    # the course's pictures with a flashing object on lines 0-42 (m2i_pics.txt)
    npic, ticks = 0, []
    mp = ddir / "m2i_pics.txt"
    if mp.exists():
        for ln in mp.read_text().splitlines():
            w = ln.split()
            if not w or w[0] != "pic" or "objs" not in w:
                continue
            for o in w[w.index("objs") + 1:]:
                f = o.split(":")
                if len(f) < 11 or (f[1] == "0" and f[5] == "0"):
                    continue
                hx = f[10]
                ys = [int(hx[i:i + 2], 16) for i in range(0, len(hx) - 7, 8)]
                if any(y <= 42 or y >= 240 for y in ys):
                    npic += 1
                    ticks.append(int(w[3]))
                    break
    res["pictures_flash_top"] = npic
    res["ticks_flash_top"] = ticks
    res["totals"] = {"flash_green_px_top": tot_g, "flash_other_px_top": tot_b}
    print(f"m2k5_fx: {len(names)} dumps; flash pixels on lines 0-{TOPL - 1}: green {tot_g}, other {tot_b}; "
          f"pictures with a flashing character there (m2i_pics): {npic} (ticks {sorted(set(ticks))[:40]})")
    if out is not None:
        out.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
