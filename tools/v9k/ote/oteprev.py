#!/usr/bin/env python3
"""oteprev.py CAP OUT (step ote, 2026-12-23): the ending's previews: MAME's frame beside the V9990's picture (the model's, otemodel.py: what the machine shows dot for dot), three times
their size. The arcade's frames are 240 lines, of which the V9990's 212 are shown on both sides."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otecheck as K  # noqa: E402
import otecom as C  # noqa: E402
import otemodel as O  # noqa: E402

SHOTS = (("1_first_picture", 1113), ("2_credits_a", 1560), ("3_credits_b", 2760), ("4_port_lines", 3625), ("5_the_end", 3823))
ZOOM, GAP, HEAD = 3, 24, 40


def rgb(p):
    q = p.astype(int)
    return (np.stack([q >> 10, q >> 5 & 31, q & 31], -1) * 255 + 15) // 31


def main():
    m = O.Model()
    s, out = K.Mame(sys.argv[1], m), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(26)
    for name, f in SHOTS:
        im = Image.new("RGB", (2 * 256 * ZOOM + GAP, 212 * ZOOM + HEAD), (60, 60, 60))
        d = ImageDraw.Draw(im)
        for i, (t, p) in enumerate((("arcade", s.frame(f, port=False)[14:226]), ("V9990", rgb(m.picture(f))))):
            x = i * (256 * ZOOM + GAP)
            im.paste(Image.fromarray(p.astype(np.uint8)).resize((256 * ZOOM, 212 * ZOOM), Image.NEAREST), (x, HEAD))
            d.text((x + 8, 5), t, font=font, fill=(255, 255, 255))
        im.save(out / f"{name}.png")
        print(name, f)


if __name__ == "__main__":
    main()
