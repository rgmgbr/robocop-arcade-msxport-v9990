#!/usr/bin/env python3
"""tools/v9k/m2h4/m2h4_sheet.py (m2h4, 2026-12-13): MAME | V9990 (new) | V9990 (before) at the same ticks, one row a tick,
from tools/v9k/m2j4/m2j4_vsmame.py's vs_tNNNNN.png pictures (MAME | V9990 | faults, 3x; each panel 768 x 636 with an
8 px gap; MAME's at the same brightness as vsmame shows it).
Usage: m2h4_sheet.py VS_NEW VS_OLD OUT.png SCALE TICK...   (~/.venvs/msxports python; SCALE: 1 = the screen's pixels)"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main(argv):
    new, old, out, sc = Path(argv[1]), Path(argv[2]), argv[3], float(argv[4])
    ticks = [int(t) for t in argv[5:]]
    w, h, g = int(256 * sc), int(212 * sc), 6
    sheet = Image.new("RGB", (3 * w + 4 * g + 40, len(ticks) * (h + g) + g), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for r, t in enumerate(ticks):
        y = g + r * (h + g)
        d.text((4, y + 4), str(t), fill=(255, 255, 0))
        a = Image.open(new / f"vs_t{t:05d}.png").convert("RGB")
        b = Image.open(old / f"vs_t{t:05d}.png").convert("RGB")
        for k, im in enumerate((a.crop((0, 0, 768, 636)), a.crop((776, 0, 1544, 636)), b.crop((776, 0, 1544, 636)))):
            sheet.paste(im.resize((w, h), Image.NEAREST), (40 + g + k * (w + g), y))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main(sys.argv)
