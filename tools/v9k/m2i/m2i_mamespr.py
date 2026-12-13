#!/usr/bin/env python3
"""tools/v9k/m2i/m2i_mamespr.py (m2i): a MAME run's sprite lists drawn alone (the MXC06 entries of v9k_sprites.txt
over the nearest snap's picture darkened, every entry with its palette), for ticks with no snap: the hit flashes.

    m2i_mamespr.py RUN OUT.png TICK [TICK...]      (~/.venvs/msxports python; arcade/robocop.zip in the clone)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k"))
import v9conv as V  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402


def render(cells, pal, ents, bg):
    img = (bg.astype(np.float64) * 0.35).astype(np.uint8)
    for code, p, fx, fy, x, y in V.cells_of(ents):
        px = V.cell_pens(cells, code, fx, fy)
        for r in range(16):
            for c in range(16):
                v = int(px[r, c])
                if v and 0 <= y + r < 256 and 0 <= x + c < 256:
                    img[y + r, x + c] = pal[256 + 16 * p + v]
    return img


def main():
    run, out, ticks = Path(sys.argv[1]), sys.argv[2], [int(t) for t in sys.argv[3:]]
    cells = sprite_cells(ROOT / "arcade" / "robocop.zip")
    tk = V.read_ticks(run)
    tiles = []
    for t in ticks:
        pt = min((int(p.stem[8:]) for p in run.glob("v9k_pal_*.bin")), key=lambda v: abs(v - t))
        pal = V.load_palette(run, pt)
        st = min((int(p.stem[1:]) for p in (run / "snap").glob("t*.png")), key=lambda v: abs(v - t))
        bg = np.array(Image.open(run / "snap" / f"t{st:05d}.png").convert("RGB").resize((256, 256)))
        img = Image.fromarray(render(cells, pal, tk[t][2], bg)).resize((512, 512), Image.NEAREST)
        ImageDraw.Draw(img).text((4, 4), f"MAME {run.name} tick {t} (sprites; snap {st} dimmed)", fill=(255, 255, 255))
        tiles.append(img)
    strip = Image.new("RGB", (512 * len(tiles), 512))
    for i, im in enumerate(tiles):
        strip.paste(im, (512 * i, 0))
    strip.save(out)


main()
