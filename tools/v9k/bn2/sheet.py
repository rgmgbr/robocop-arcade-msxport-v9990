#!/usr/bin/env python3
"""sheet.py OUT.png COLS DUMP... (bn2): V9990 dumps (tools/v9990screen.py) side by side, each with its name."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import v9990screen as vs
from PIL import Image, ImageDraw


def picture(prefix):
    rows, _ = vs.render(vs.load(str(prefix)))
    im = Image.new("RGB", (vs.W, vs.H))
    im.putdata([tuple(v * 255 // 31 for v in p) for row in rows for p in row])
    return im


def main():
    out, cols, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (vs.W + 6), rows * (vs.H + 18)), (60, 60, 60))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        x, y = i % cols * (vs.W + 6), i // cols * (vs.H + 18)
        sheet.paste(picture(n), (x, y + 14))
        d.text((x + 2, y + 1), Path(n).name, fill=(255, 255, 0))
    sheet.save(out)


if __name__ == "__main__":
    main()
