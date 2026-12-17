#!/usr/bin/env python3
"""tools/v9k/m2dth/dthdiff.py (m2dth, 2026-12-17): a dense dump series' frames on their true raster, frame against frame.

    dthdiff.py PICSDIR [--re REGEX] [--t T0 T1] [--npz OUT.npz] [--brown]   (~/.venvs/msxports python)

Each dump is rendered as tools/v9k/m2v46/v46_sheet.py renders it. One line a dump: its name, time, R#8, the pixels that
differ from the dump before ("d-"), from the one after ("d+"), between its two neighbours ("dn"), a flag "SPIKE" when
the dump differs from both neighbours by more than 200 pixels and by over 4 times what they differ between them (a
picture shown for one frame only), and with --brown the pixels of the cover's old colour (map 2's entry 5, (3, 2, 0) in
5 bits, (25, 16, 0) as rendered) and the black ones (all three channels 0). --t: the dumps of every tag with frame times in [T0, T1], in time order. --npz keeps the pictures (uint8) for sheets."""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2fix"))
import fxstat as F  # noqa: E402


def main(argv):
    d = Path(argv[1])
    rx = re.compile(argv[argv.index("--re") + 1] if "--re" in argv else ".")
    names = sorted(p.name[:-7] for p in d.glob("*.v9vram") if rx.search(p.name[:-7]))
    names = [n for n in names if (d / (n + ".v9")).exists()]
    if "--t" in argv:
        t0, t1 = (float(x) for x in argv[argv.index("--t") + 1:argv.index("--t") + 3])
        tt = {n: float((d / (n + ".v9")).read_text().split()[1]) for n in names}
        names = sorted((n for n in names if t0 <= tt[n] <= t1), key=lambda n: (tt[n], n))
    pics, meta = [], []
    for n in names:
        t = float((d / (n + ".v9")).read_text().split()[1])
        regs = [int(x) for x in (d / (n + ".v9regs")).read_text().split()]
        a, tag = F.picture(d / n)
        pics.append(np.asarray(a).astype(np.uint8))
        meta.append((n, t, regs[8], tag))
    k = len(pics)

    def diff(i, j):
        return int((pics[i] != pics[j]).any(axis=2).sum())

    for i in range(k):
        dm = diff(i, i - 1) if i > 0 else -1
        dp = diff(i, i + 1) if i + 1 < k else -1
        dn = diff(i - 1, i + 1) if 0 < i < k - 1 else -1
        flag = ""
        if dm > 200 and dp > 200 and dn >= 0 and min(dm, dp) > 4 * max(dn, 1):
            flag = " SPIKE"
        ex = ""
        if "--brown" in argv:
            p = pics[i]
            br = ((p[..., 0] == 25) & (p[..., 1] == 16) & (p[..., 2] == 0)).mean()
            bk = (pics[i].max(axis=2) == 0).mean()
            ex = f" brown {br:.3f} black {bk:.3f}"
        n, t, r8, tag = meta[i]
        print(f"{n} {t:.4f}{tag} r8 {r8:02X} d- {dm} d+ {dp} dn {dn}{ex}{flag}")
    if "--npz" in argv:
        np.savez_compressed(argv[argv.index("--npz") + 1], pics=np.stack(pics), names=np.array([m[0] for m in meta]),
                            t=np.array([m[1] for m in meta]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
