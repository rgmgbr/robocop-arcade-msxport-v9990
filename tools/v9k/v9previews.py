#!/usr/bin/env python3
"""The previews of map 1 on the V9990 for the user (K3a, 2026-11-30): `make v9previews`.

    v9previews.py VIEWDIR DUMPS CAPTURE MAP1DIR OUTDIR

- For each camera position of VIEWDIR/v9view.json (tools/v9k/mkv9view.py): the viewer's dumps around it (the gate's
  v9 job: DUMPS/v_k3a_fNNNN) rendered by tools/v9990screen.py, the one nearest MAME's snapshot of that tick
  (CAPTURE/snap/tNNNNN.png) taken, and the pair at 3x with square pixels: the arcade's 240 lines left (the bar in
  the gap marks the window's lines 28-239), the V9990's 212 lines right, row for row. The picture's dE (CIE76 over
  the window's pixels, the arcade's against the V9990's) is in previews.json.
- map1_parallax.gif: the dumps of every GIF_STEP-th frame from the camera's first move (2x, a frame every 70 ms: the
  arcade's pace, 4 frames of 60 Hz each).
- The converters' sheets and crops (MAP1DIR): the sprites' sheet, the worst tiles and cells.
"""
import json
import shutil
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import v9conv as V  # noqa: E402
import v9990screen  # noqa: E402

TAG = "v_k3a"
TOP = V.WIN_TOP - V.VIS0            # the window's first line in MAME's picture (28)


def render(prefix):
    rows, warn = v9990screen.render(v9990screen.load(str(prefix)))
    return np.round(np.array(rows, np.float64) * 255 / 31).astype(np.uint8)


def side_by_side(arc, v9, title, path, s=3):
    gap, head = 12 * s, 14 * s
    im = Image.new("RGB", (2 * 256 * s + gap, 240 * s + head), (24, 24, 24))
    im.paste(Image.fromarray(arc).resize((256 * s, 240 * s), Image.NEAREST), (0, head))
    im.paste(Image.fromarray(v9).resize((256 * s, 212 * s), Image.NEAREST), (256 * s + gap, head + TOP * s))
    d = ImageDraw.Draw(im)
    d.rectangle((256 * s + 4, head + TOP * s, 256 * s + gap - 5, head + 240 * s - 1), fill=(230, 200, 0))
    d.text((4, 4), title, fill=(255, 255, 255))
    im.save(path)


def main(argv):
    if len(argv) != 6:
        sys.exit(__doc__)
    view, dumps, cap, m1, out = (Path(a) for a in argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    info = json.loads((view / "v9view.json").read_text())
    pre = lambda d: dumps / f"{TAG}_f{d:04d}"  # noqa: E731
    want = sorted({d for p in info["previews"] for d in p["dumps"]} | set(info["gif_dumps"]))
    have = [d for d in want if Path(str(pre(d)) + ".v9vram").exists()]
    with Pool(8) as pool:
        pics = dict(zip(have, pool.map(render, [pre(d) for d in have])))
    res = []
    for k, p in enumerate(info["previews"]):
        arc = np.asarray(Image.open(cap / "snap" / f"t{p['tick']:05d}.png").convert("RGB"))
        assert arc.shape == (240, 256, 3), arc.shape
        scores = {d: float(V.de76(arc[TOP:TOP + V.WIN_H], pics[d]).mean()) for d in p["dumps"] if d in pics}
        if not scores:
            res.append({**p, "missing": True})
            continue
        d = min(scores, key=scores.get)
        de = V.de76(arc[TOP:TOP + V.WIN_H], pics[d])
        name = f"map1_{k + 1}_cam{p['cam_x']:04d}_t{p['tick']:05d}.png"
        side_by_side(arc, pics[d], f"ROBOCOP map 1, camera x {p['cam_x']}, tick {p['tick']}: the arcade (MAME 0.289) left, "
                     f"the V9990 (openMSX 22, FS-A1GT + GFX9000, dump {d}) right; yellow: the V9990's 212 lines",
                     out / name)
        res.append({**p, "file": name, "dump": d, "scores": scores, "mean_dE": round(float(de.mean()), 2),
                    "over15_pct": round(100 * float((de > 15).mean()), 2), "over25_pct": round(100 * float((de > 25).mean()), 2)})
    gif = [Image.fromarray(pics[d]).resize((512, 424), Image.NEAREST) for d in info["gif_dumps"] if d in pics]
    if gif:
        gif[0].save(out / "map1_parallax.gif", save_all=True, append_images=gif[1:], duration=70, loop=0)
    for src, dst in (("sprites_sheet.png", "map1_sprites_sheet.png"), ("sprites_worst.png", "map1_worst_sprite_cells.png"),
                     ("front_worst.png", "map1_worst_front_tiles.png"), ("back_worst.png", "map1_worst_back_tiles.png")):
        shutil.copyfile(m1 / src, out / dst)
    (out / "previews.json").write_text(json.dumps({"previews": res, "gif_frames": len(gif), "dumps_rendered": len(pics),
                                                   "dumps_missing": sorted(set(want) - set(have))}, indent=1))
    for r in res:
        print("v9previews:", r.get("file"), "dE", r.get("mean_dE"), ">15", r.get("over15_pct"), ">25", r.get("over25_pct"),
              "scores", {k: round(v, 2) for k, v in r.get("scores", {}).items()})
    print(f"v9previews: {len(gif)} GIF frames, {len(pics)} dumps rendered, missing {sorted(set(want) - set(have))[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
