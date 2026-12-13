#!/usr/bin/env python3
"""tools/v9k/m2j4/m2j4_bands.py (m2j4, 2026-12-13): a V9990 dump's raster bands and its sprites' colours line by line.

    m2j4_bands.py PREFIX... [--from LINE] [--bands] [--true]      (~/.venvs/msxports python; from the clone's root)

For each dump: the bands (first line, the entries that differ from the band before, as (bank, entry) old -> new), and
every shown sprite table entry with pixels on lines >= LINE (default 175): its bank, the pens it shows there and, for
each, the colour the dump's band shows against map 2's fit bank (build/v9k/map2_m2f/fit.npz). --bands: each band's
changed entries. --true: the true raster's bands (PREFIX.v9pw, tools/v9k/m2j4/m2j4_raster.py), one a line, not the
dump's (each band's palette at the next interrupt)."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2k"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2k_caps as C  # noqa: E402
import v9990screen as V  # noqa: E402


def main(argv):
    lo = 175
    if "--from" in argv:
        i = argv.index("--from"); lo = int(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    fit = (np.load(ROOT / "build/v9k/map2_m2f/fit.npz")["banks"].astype(np.int64) & 0x1F).tolist()
    show_bands = "--bands" in argv
    true = "--true" in argv
    argv = [a for a in argv if a not in ("--bands", "--true")]
    for pre in argv[1:]:
        d = V.load(pre)
        if true:                                    # (the true raster: tools/v9k/m2j4/m2j4_raster.py)
            import m2j4_raster as TR
            d = V.Dump(d.vram, d.regs, d.pal, d.info, TR.true_bands(pre))
        print(f"== {pre}")
        prev = None
        for b0, p in d.bands:
            q = C.pal64(p).tolist()
            if prev is None:
                print(f"  band {b0}: base")
            else:
                dif = [f"{i // 16}:{i % 16} {tuple(prev[i])}->{tuple(q[i])}" for i in range(64) if q[i] != prev[i]]
                print(f"  band {b0}: {len(dif)} entries differ" + (f": {'; '.join(dif)}" if show_bands else ""))
            prev = q
        lp = V.line_palettes(d)
        C.FRONT.clear()
        C.render(d, d.bands)
        tags = C.sprite_tags(d)
        ent = {}
        for (y, x), (sn, idx) in tags.items():
            if y >= lo:
                ent.setdefault(sn, {}).setdefault(idx, [0, y, y])
                e = ent[sn][idx]
                e[0] += 1; e[1] = min(e[1], y); e[2] = max(e[2], y)
        hud_n = 0
        while hud_n < 125 and d.v(0x3FE00 + 4 * hud_n + 1) >= 176:
            hud_n += 1
        for sn in sorted(ent):
            if sn < hud_n:
                continue
            a = 0x3FE00 + 4 * sn
            yy, n, xx, at = (d.v(a + k) for k in range(4))
            out = []
            for idx in sorted(ent[sn]):
                c, y0, y1 = ent[sn][idx]
                shown = [tuple(lp[y][idx]) for y in (y0, y1)]
                want = tuple(fit[idx // 16][idx % 16])
                shown = [tuple(int(v) for v in s_) for s_ in shown]
                flag = "" if all(s == want for s in shown) else " !!"
                out.append(f"{idx // 16}:{idx % 16} n{c} y{y0}-{y1} {shown[0]}/{shown[1]} fit {want}{flag}")
            print(f"  sprite {sn} y {yy} pat {n} x {xx + 256 * (at & 3)} attr {at:02X}: " + "; ".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
