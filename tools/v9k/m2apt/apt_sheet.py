#!/usr/bin/env python3
"""tools/v9k/m2apt/apt_sheet.py (m2apt, 2026-12-18): a sheet of the port's pictures at a record's entry, main's row above
the fix's, from tools/v9k/m2k/m2k_caps.py's PNGs (their middle panel: the true raster of the picture dump).

    apt_sheet.py OUT.png TITLE ROW [ROW ...]      (~/.venvs/msxports python: PIL)

ROW: "LABEL=CAPSDIR:TICK,TICK,..." (CAPSDIR: m2k_caps' OUT folder, m2k_spkNNNNN.png at each tick). The panel is
x 536-1047 of the caps' 1584-pixel picture (MAME, the port, the differences, 512 each with 24 between), its caption line
kept (the tick, camxw, camyw)."""
import sys
from PIL import Image, ImageDraw

X0, W, H = 536, 512, 520
LAB = 200


def main(out, title, rows):
    parsed = []
    for r in rows:
        label, rest = r.split("=", 1)
        d, ticks = rest.rsplit(":", 1)
        parsed.append((label, d, [int(t) for t in ticks.split(",") if t]))
    n = max(len(t) for _, _, t in parsed)
    sheet = Image.new("RGB", (LAB + n * (W + 8), 28 + len(parsed) * (H + 8)), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    dr.text((8, 6), title, fill=(255, 255, 255))
    for i, (label, d, ticks) in enumerate(parsed):
        y = 28 + i * (H + 8)
        yy = y + 30
        for line in label.split("|"):
            dr.text((8, yy), line, fill=(255, 255, 160))
            yy += 16
        for j, t in enumerate(ticks):
            im = Image.open(f"{d}/m2k_spk{t:05d}.png").convert("RGB")
            sheet.paste(im.crop((X0, 0, X0 + W, H)), (LAB + j * (W + 8), y))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
