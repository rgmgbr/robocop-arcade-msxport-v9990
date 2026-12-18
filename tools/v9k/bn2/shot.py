#!/usr/bin/env python3
"""A frame captured by tools/v9k/bn2/bnshot.tcl as the V9990 shows it (bn2, 2026-12-18): tools/v9990screen.py's P1 with the
palette and R#13 each line starts with.

    shot.py --pairs A B                   the pictures of one name in two folders compared pixel by pixel (bnfront.tcl)
    shot.py OUT.png COLS PREFIX...        a sheet of pictures (a row of COLS), their names under them; prints each one's notes
frame(PREFIX): the picture (212 x 256 x 3, 5 bits a channel) and its notes (the 16-a-line rule's drops, palette bytes
written while a line was drawn, VRAM bytes written in the picture's lines).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import v9990screen as V  # noqa: E402


def frame(prefix):
    d = V.load(str(prefix))
    r13, notes = {}, {}
    for ln in open(f"{prefix}.v9r13"):
        p = ln.split()
        if p[0] in ("bad", "vram", "lines"):
            notes[p[0]] = [int(x) for x in p[1:]]
        else:
            r13[int(p[0])] = int(p[1])
    if not d.regs[8] & 0x80:                    # the display off
        return np.zeros((212, 256, 3), np.int64), notes | {"off": 1}
    pics = {}
    for v in set(r13.values()):
        d.regs[13] = v
        out = V.render(d)
        pics[v] = np.array(out[0], np.int64).reshape(212, 256, 3)
        info = out[1] if len(out) > 1 else {}
        notes.setdefault("info", info)
    pic, v = np.zeros((212, 256, 3), np.int64), None
    for y in range(212):
        v = r13.get(y, v)
        pic[y] = pics[v][y]
    return pic, notes


def pairs(a, b):
    """The same names in two folders: each of A's pictures against B's of that time, then against B's neighbours."""
    names = sorted(p.stem for p in a.glob("*.v9bands") if (b / p.name).exists())
    pa, pb = [frame(a / n)[0] for n in names], [frame(b / n)[0] for n in names]
    equal, near, bad = 0, [], []
    for i, n in enumerate(names):
        d = [int((pa[i] != pb[j]).any(2).sum()) for j in (i, i - 1, i + 1) if 0 <= j < len(names)]
        if d[0] == 0:
            equal += 1
        elif min(d) == 0:
            near.append(n)
        else:
            bad.append((n, min(d)))
    print(f"{len(names)} pairs, {len({p.tobytes() for p in pa})} different pictures: {equal} equal, {len(near)} equal to a neighbour "
          f"{near[:20]}, {len(bad)} differ {bad[:20]}")
    return 1 if bad else 0


def main(argv):
    from PIL import Image, ImageDraw
    if len(argv) == 4 and argv[1] == "--pairs":
        return pairs(Path(argv[2]), Path(argv[3]))
    if len(argv) < 4:
        print(__doc__, file=sys.stderr)
        return 2
    cols, names = int(argv[2]), argv[3:]
    rows = -(-len(names) // cols)
    sheet = Image.new("RGB", (cols * 260, rows * 226), (70, 0, 70))
    dr = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        pic, notes = frame(n)
        x, y = i % cols * 260 + 2, i // cols * 226 + 1
        sheet.paste(Image.fromarray((pic * 255 // 31).astype(np.uint8)), (x, y))
        dr.text((x, y + 213), Path(n).name, fill=(255, 255, 255))
        print(Path(n).name, {k: v for k, v in notes.items()})
    sheet.save(argv[1])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
