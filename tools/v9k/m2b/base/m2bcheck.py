#!/usr/bin/env python3
"""Step m2b: map 2's front layer, as tools/v9k/v9layers.py assembles it, against every MAME snapshot (2026-12-12).

    V9K_MAP=2 m2bcheck.py SET LAYERSDIR CAPTURE [CAPTURE ...]

For each snapshot snap/tTTTTT.png of a capture (tools/v9k/mamev9k.lua beside tools/mamewalk.lua, a snapshot every 20
ticks; MAME's picture is the arcade's raster lines 8-247 by x 0-255), the arcade's picture is rebuilt from the data:
- the front layer from LAYERSDIR/layers.npz's world (front_rgb, front_opaque: the arcade's colours, from the program's
  block maps, the set's tiles and the capture's palette RAM) at the frame's scroll registers (v9conv.camera(): the
  window's world top left = (FXW, FYW + raster line));
- where the front is transparent, black: the back layer's pen 0 (map 2's back has no block);
- the sprites (MXC06 lists, v9k_sprites.txt, cut into cells as MAME's deco_mxc06 draws them) and the text layer
  (v9k_text_TTTTT.bin, the characters as tools/v9k/v9hud.py colours them) are masked out: they are over the tile
  layers. The snapshot may show the list of the tick before or after (it is taken at a frame notifier), so the lists of
  ticks t-1, t and t+1 are masked; the text dumps come every 20 ticks and the HUD blinks (1UP), so the HUD's rows
  (1-5, 29-30) are masked where any dump of the run has a character pixel, and the other rows by the dumps at t-20, t
  and t+20 (the round's texts).
The snapshot's frame is not logged, so the frames logged with the tick (v9k_scroll.txt) and the frame before are
tried, and the best is kept (its offset from the tick's first frame is reported: -1 the frame before). Every unmasked pixel must match exactly: the front's opaque pixels test
the world and the scroll, the transparent ones test the empty back.
Writes LAYERSDIR/check.json (per snapshot: the frame's offset, the pixels compared, the mismatches on the front's
opaque and transparent pixels) and prints the totals.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))          # tools/v9k
sys.path.insert(0, str(HERE.parent.parent.parent))   # tools
import v9conv as V  # noqa: E402
from msxhud import char_ROM  # noqa: E402
from robocop_frames import sprite_cells  # noqa: E402
from v9hud import hud_picture  # noqa: E402


def sprite_mask(cells, entries):
    """The opaque pixels of a tick's sprites on MAME's picture (raster lines 8-247 as rows 0-239)."""
    m = np.zeros((240, 256), bool)
    for code, _, fx, fy, x, y in V.cells_of(entries):
        c = V.cell_pens(cells, code, fx, fy) != 0
        r0, c0 = y - V.VIS0, x
        a0, a1, b0, b1 = max(0, r0), min(240, r0 + 16), max(0, c0), min(256, c0 + 16)
        if a0 < a1 and b0 < b1:
            m[a0:a1, b0:b1] |= c[a0 - r0:a1 - r0, b0 - c0:b1 - c0]
    return m


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    zip_path, ldir, caps = argv[1], Path(argv[2]), [Path(a) for a in argv[3:]]
    L = np.load(ldir / "layers.npz", allow_pickle=True)
    rgb, opq = L["front_rgb"], L["front_opaque"]
    x0, y0, x1, y1 = (int(v) for v in L["front_box"])
    cells = sprite_cells(Path(zip_path))
    rom = char_ROM(zip_path)
    rep, tot = {}, {}
    for cap in caps:
        pal = V.load_palette(cap)
        cam = V.camera(cap)
        ticks = V.read_ticks(cap)
        snaps = sorted(int(p.stem[1:]) for p in (cap / "snap").glob("t*.png"))
        texts = {int(f.stem[-5:]): hud_picture(rom, struct.unpack(">4096H", f.read_bytes()), pal, range(1, 31)) >= 0
                 for f in sorted(cap.glob("v9k_text_*.bin"))}
        hud_rows = np.zeros((240, 256), bool)
        for r in (1, 2, 3, 4, 5, 29, 30):
            hud_rows[8 * (r - 1):8 * r] = True
        hud_any = np.logical_or.reduce(list(texts.values())) & hud_rows
        rows = []
        for t in snaps:
            snap = np.asarray(Image.open(cap / "snap" / f"t{t:05d}.png").convert("RGB"))
            if t not in ticks:
                continue
            mask = hud_any.copy()
            for u in (t - 1, t, t + 1):
                if u in ticks:
                    mask |= sprite_mask(cells, ticks[u][2])
            for u in (t - 20, t, t + 20):
                if u in texts:
                    mask |= texts[u]
            same = np.nonzero(cam[:, 1] == t)[0]
            if not len(same):
                continue
            first = int(same[0])
            cand = ([first - 1] if first > 0 else []) + [int(i) for i in same]
            best = None
            for i in cand:
                wx, wy = int(cam[i, 4]), int(cam[i, 8]) + V.VIS0
                exp = np.zeros((240, 256, 3), np.uint8)
                eo = np.zeros((240, 256), bool)
                ra0, ra1, ca0, ca1 = max(wy, y0), min(wy + 240, y1), max(wx, x0), min(wx + 256, x1)
                if ra0 < ra1 and ca0 < ca1:
                    exp[ra0 - wy:ra1 - wy, ca0 - wx:ca1 - wx] = rgb[ra0 - y0:ra1 - y0, ca0 - x0:ca1 - x0]
                    eo[ra0 - wy:ra1 - wy, ca0 - wx:ca1 - wx] = opq[ra0 - y0:ra1 - y0, ca0 - x0:ca1 - x0]
                bad = (exp != snap).any(-1) & ~mask
                r = (int(bad.sum()), i - first, int((bad & eo).sum()), int((bad & ~eo).sum()), int((~mask & eo).sum()), int((~mask & ~eo).sum()),
                     wx, wy - V.VIS0)
                if best is None or r[0] < best[0]:
                    best = r
            rows.append({"tick": t, "mismatch": best[0], "frame_offset": best[1], "front_bad": best[2],
                         "back_bad": best[3], "front_compared": best[4], "back_compared": best[5],
                         "fxw": best[6], "fyw": best[7]})
        rep[cap.name] = rows
        tot[cap.name] = {"snapshots": len(rows), "with_mismatch": sum(1 for r in rows if r["mismatch"]),
                         "front_compared": sum(r["front_compared"] for r in rows),
                         "front_bad": sum(r["front_bad"] for r in rows),
                         "back_compared": sum(r["back_compared"] for r in rows),
                         "back_bad": sum(r["back_bad"] for r in rows),
                         "frame_offsets": {str(k): sum(1 for r in rows if r["frame_offset"] == k)
                                           for k in sorted({r["frame_offset"] for r in rows})},
                         "ticks_with_mismatch": [r["tick"] for r in rows if r["mismatch"]]}
        print(f"m2bcheck: {cap.name}: {tot[cap.name]}")
    json.dump({"totals": tot, "snapshots": rep}, open(ldir / "check.json", "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
