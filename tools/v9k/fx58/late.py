#!/usr/bin/env python3
"""late.py (fx58, 2026-12-19): the frames of a run whose colours by lines came late, and what the screen then showed wrong.

    late.py FILE.jyb ... [--sheet OUT.png]

FILE: frames in a row as tools/v9k/jy4/burst.tcl records them (the V9990's memory, and its registers and palette line by line). The lines
in which the play's palette changes fall into bands (MID from line 33, LOW from 184 ...); a band's usual first line is the commonest of
the file's frames. For each frame with a band later than that: the band, how many lines late, and the pixels that differ from the same
frame drawn with that band at its usual lines. Exit 1 if any pixel of any frame is wrong."""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "jy4"), str(HERE.parent / "jy9")]
import fastp1 as F  # noqa: E402
from jylook import rgb, stream  # noqa: E402

GAP = 6                                                         # lines between two bands' changes


def bands(segs):
    """[[the numbers of a band's changes among the frame's]]: changes of the palette at lines past the first"""
    out = []
    for i in range(1, len(segs)):
        if segs[i][2] == segs[i - 1][2]:
            continue
        if out and segs[i][0] - segs[out[-1][-1]][0] < GAP:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def usual(frames):
    """the commonest first lines of the bands, for each number of bands"""
    c = {}
    for x in frames:
        b = [x["segs"][g[0]][0] for g in bands(x["segs"])]
        for k, y in enumerate(b):
            c.setdefault((len(b), k), Counter())[y] += 1
    return {k: v.most_common(1)[0][0] for k, v in c.items()}


def on_time(segs, late):
    """the frame's changes with each late band ({number: lines}) at its usual lines"""
    b = bands(segs)
    by = {i: late[k] for k, g in enumerate(b) if k in late for i in g}
    return sorted(((y - by.get(i, 0), r, p) for i, (y, r, p) in enumerate(segs)), key=lambda s: s[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--sheet", type=Path)
    a = ap.parse_args()
    tiles, names, total = [], [], 0
    for f in a.files:
        fr = [x for x in stream(f) if x["segs"][0][1][8] & 0x80]
        u = usual(fr)
        n = Counter()
        worst = (0, None)
        for x in fr:
            b = bands(x["segs"])
            late = {k: x["segs"][g[0]][0] - u[len(b), k] for k, g in enumerate(b) if x["segs"][g[0]][0] > u[len(b), k]}
            for k, d in late.items():
                n[u[len(b), k], d] += 1
            if not late:
                continue
            p = F.frame(x)[0]
            q = F.draw(x["v0"], on_time(x["segs"], late))[0]
            m = (p != q).any(-1)
            if m.any():
                total += 1
                n["wrong"] += 1
                n["pixels"] += int(m.sum())
                if m.sum() > worst[0]:
                    worst = (int(m.sum()), (p, q, m, x["t"]))
        print(f"{f.parent.name}/{f.name}: {len(fr)} frames; the bands' usual lines {sorted(set(u.values()))}; late: "
              + (", ".join(f"line {y} by {d} in {c}" for (y, d), c in sorted((k, c) for k, c in n.items() if isinstance(k, tuple))) or "none")
              + f"; frames with a wrong pixel {n['wrong']} ({n['pixels']} pixels)")
        if worst[1] and a.sheet:
            p, q, m, t = worst[1]
            ys = np.nonzero(m.any(1))[0]
            print(f"  the worst at {t:.4f} s: {worst[0]} pixels, lines {ys.min()} to {ys.max()}")
            tiles += [p, q]
            names += [f"{f.parent.name} {t:.3f}: as shown", "the same with the band on time"]
    if tiles and a.sheet:
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (2 * 520, len(tiles) // 2 * 444), (70, 0, 70))
        dr = ImageDraw.Draw(im)
        for i, (t, s) in enumerate(zip(tiles, names)):
            at = (i % 2 * 520 + 4, i // 2 * 444)
            im.paste(Image.fromarray(rgb(t)).resize((512, 424), Image.NEAREST), at)
            dr.text((at[0], at[1] + 427), s, fill=(255, 255, 255))
        im.save(a.sheet)
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
