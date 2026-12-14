#!/usr/bin/env python3
"""tools/v9k/m2fix/fxstat.py (m2fix, 2026-12-14): figures for every dump of m2fix_lane.tcl's dense series.

    fxstat.py PICSDIR [--re REGEX]   (~/.venvs/msxports python)

One line a dump (rendered as tools/v9k/m2v46/v46_sheet.py renders it): its time, R#8, R#13, R#21/R#22 and R#24, the
picture's red pixels (r >= 12, r > 2 g, r > 2 b, in 5 bits: fault 1's red screen), its black pixels, and "tx": the bytes
of layer A's lines 16-231 (T, the texts' screen) with a nibble other than the texts' pens 1, 13 and 14 (fault 2: the
store's cells written into T) when layer A's names show T (row 0's first name 64)."""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2v46"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
sys.path.insert(0, str(ROOT / "tools"))
import v46_sheet as S  # noqa: E402

R = S.R


def picture(p):
    n = Path(str(p))
    if not Path(str(p) + ".v9pw").exists():
        return R.pic(S.top_band(R.V.load(str(p)))), "b"
    try:
        return R.pic(R.load_true(str(p))), ""
    except IndexError:
        return R.pic(R.V.load(str(p))), "B"


def main(argv):
    d = Path(argv[1])
    rx = re.compile(argv[argv.index("--re") + 1] if "--re" in argv else ".")
    names = sorted(p.name[:-7] for p in d.glob("*.v9vram") if rx.search(p.name[:-7]))
    ok = set(range(16)) - {1, 13, 14}
    for n in names:
        p = d / n
        if not (d / (n + ".v9")).exists():
            continue
        t = float((d / (n + ".v9")).read_text().split()[1])
        regs = [int(x) for x in (d / (n + ".v9regs")).read_text().split()]
        vram = (d / (n + ".v9vram")).read_bytes()
        a, tag = picture(p)
        a = np.asarray(a).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        # the picture is 8-bit RGB: back to 5 bits
        r5, g5, b5 = r * 31 // 255, g * 31 // 255, b * 31 // 255
        red = ((r5 >= 12) & (r5 > 2 * g5) & (r5 > 2 * b5)).mean()
        blk = ((r5 <= 1) & (g5 <= 1) & (b5 <= 1)).mean()
        name0 = vram[0x7C000] | (vram[0x7C001] << 8)
        tx = "-"
        if name0 == 64:
            seg = vram[16 * 128:232 * 128]
            tx = sum(1 for x in seg if (x >> 4) in ok or (x & 15) in ok)
        print(f"{n} {t:.4f}{tag} r8 {regs[8]:02X} r13 {regs[13]} r21/22 {regs[21]}/{regs[22]} r24 {regs[24]} "
              f"red {red:.3f} black {blk:.3f} tx {tx}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
