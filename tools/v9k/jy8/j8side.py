#!/usr/bin/env python3
"""j8side.py (jy8, 2026-12-18): round 4 as the V9990 shows it beside the arcade's own picture, at twice the size, for the eyes.

    j8side.py RUN ROM ARCADE OUT [--step N] [--rows R] [--from CX] [--to CX]

RUN: a run of tools/v9k/jy4/j4run.tcl with frames (j4.jyb); ARCADE: a run of step jy1 (j4n the clear walk, j4q the quiet one, j4h the high one);
OUT: the sheets' prefix (OUT_1.png ...), R pairs a sheet (default 3). For each N-th snapshot of the arcade's (one every 20 ticks) the frame of
ours with the nearest camera, RoboCop and number of men; ours left, the arcade's right, its lines 28-239 (layout A). The arcade's HUD stands 20 lines lower
on the play there, as layout A has it: only that differs by design."""
import os
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy4", "jy1")]
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/jy1_runs/mame"))
import fastp1 as F  # noqa: E402
import j4chk as J  # noqa: E402
import jycom  # noqa: E402


def main(argv):
    opt = {a: argv[i + 1] for i, a in enumerate(argv) if a.startswith("--")}
    run, rom, arc, out = argv[1:5]
    L = J.labels(rom)
    pics = {p.n: p for p in J.pictures(Path(run) / "j4.bin")}
    sl = L["SL_LEN"]
    slots = [L["sl_blk"] + sl * i for i in range(2)] + [L["fo_blk"] + sl * i for i in range(5)] + [L["XS_B2"] + sl * i for i in range(9)] + [4 + sl * i for i in range(6)]
    ours = {}
    for x in J.frames(Path(run) / "j4.jyb"):
        p = pics.get(x["n"])
        if p is None or x["n"] in ours:
            continue
        men = sorted((p.w(a + L["en_x"] - L["en_on"]), p.w(a + L["en_y"] - L["en_on"])) for a in slots if p.b(a))
        ours[x["n"]] = ((p.w(L["cam_x"]) + 256, p.w(L["cam_y"]), p.w(L["rx"]), p.w(L["ry"])), men, x)
    m = jycom.Run(arc)
    snaps = sorted(int(f.stem[1:]) for f in m.dir.joinpath("snap").glob("t*.png")) if hasattr(m, "dir") else []
    pairs = []
    lo, hi = int(opt.get("--from", 0)), int(opt.get("--to", 9999))
    for t in snaps[::int(opt.get("--step", 4))]:
        if t not in m.trace or t < 20:
            continue
        a = m.trace[t]
        if not lo <= a["cx"] <= hi:
            continue
        w = [(o["x"], o["y"]) for o in a["objs"].values() if 0 <= o["x"] - a["cx"] < 256]
        best = min(ours, key=lambda n: abs(ours[n][0][0] - a["cx"]) * 4 + abs(ours[n][0][1] - a["cy"]) * 4 + abs(ours[n][0][2] - a["x"]) + abs(ours[n][0][3] - a["y"]) +
                   6 * abs(sum(0 <= x - ours[n][0][0] < 256 for x, _ in ours[n][1]) - len(w)))
        pairs.append((t, best))
    from PIL import Image, ImageDraw
    R = int(opt.get("--rows", 3))
    made = []
    for k in range(0, len(pairs), R):
        im = Image.new("RGB", (2 * 516, R * 440), (70, 0, 70))
        dr = ImageDraw.Draw(im)
        for i, (t, n) in enumerate(pairs[k:k + R]):
            p = F.frame(ours[n][2])[0]
            q = Image.fromarray((p * 255 // 31).astype(np.uint8)).resize((512, 424), 0)
            s = Image.open(m.dir / "snap" / f"t{t:05d}.png").convert("RGB")
            s = s.crop((0, 28, 256, 240)).resize((512, 424), 0)
            im.paste(q, (2, i * 440 + 1))
            im.paste(s, (518, i * 440 + 1))
            dr.text((4, i * 440 + 426), f"ours: picture {n}, camera {ours[n][0][0]},{ours[n][0][1]}, he {ours[n][0][2]},{ours[n][0][3]}", fill=(255, 255, 255))
            a = m.trace[t]
            dr.text((520, i * 440 + 426), f"the arcade: {arc} tick {t}, camera {a['cx']},{a['cy']}, he {a['x']},{a['y']}", fill=(255, 255, 255))
        f = f"{out}_{k // R + 1}.png"
        im.save(f)
        made.append(f)
    print(len(pairs), "pairs:", *made)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
