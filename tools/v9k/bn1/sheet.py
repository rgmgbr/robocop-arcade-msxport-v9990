#!/usr/bin/env python3
"""Step bn1: the preview sheet of the bonus round: MAME's picture on the left, ours on the right, drawn by the model
(tools/v9k/bn1/p1model.py) from the ROM's own packed data.

Usage: sheet.py BONUS_DIR OUT.png SCALE RUN_DIR:FRAME ... (frames from the round's start, each with a snapshot)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p1model as P  # noqa: E402
from arc import Run, V  # noqa: E402

GAP, LABEL = 16, 34


def main(argv):
    D, out, k = P.Data(argv[1]), argv[2], int(argv[3])
    font = ImageFont.load_default(size=22)
    rows = []
    for item in argv[4:]:
        d, f = item.rsplit(":", 1)
        run = Run(d)
        run.cam256 = False
        i = run.idx(run.b0 + int(f))
        st = P.state_of(run, i)
        ours, most, lost = P.render(D, st)
        ours = V.shown(ours.reshape(-1, 3)).reshape(P.H, P.W, 3).round().astype(np.uint8)
        mame = run.snap(run.b0 + int(f))
        print(f"{Path(d).name} +{f}: {most} sprites a line, box {st['box']}, {len(st['objs'])} targets")
        rows.append((mame, ours))
    w = 2 * 256 * k + 3 * GAP
    h = sum(240 * k + LABEL + GAP for _ in rows) + GAP
    img = Image.new("RGB", (w, h), (40, 40, 44))
    dr = ImageDraw.Draw(img)
    y = GAP
    for mame, ours in rows:
        for x, pic, name in ((GAP, mame, "Arcade"), (2 * GAP + 256 * k, ours, "MSX (V9990)")):
            dr.text((x + 4, y + 3), name, font=font, fill=(235, 235, 235))
            p = Image.fromarray(pic)
            p = p.resize((p.width * k, p.height * k), Image.NEAREST)
            img.paste(p, (x, y + LABEL + (0 if pic.shape[0] == 240 else 16 * k)))      # (the range at one height)
        y += 240 * k + LABEL + GAP
    img.save(out)
    print(out, img.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
