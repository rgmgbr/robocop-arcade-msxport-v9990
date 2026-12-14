#!/usr/bin/env python3
"""tools/v9k/m2pf3/p3_same.py (m2pf3, 2026-12-14): two builds' pictures at the same logic ticks, by the true raster.

    p3_same.py DIR_A DIR_B [--png OUTDIR] [--max N]      (~/.venvs/msxports python)

DIR_A, DIR_B: tools/v9k/m2pf3/lane_pic.tcl's dump folders (d/spkNNNNN: the picture that closed at round tick NNNNN, as
it was shown). A dump counts only if its frame shows its own picture: taken after the blank that showed it ("shown" in
d/m2k_dumps.txt) and before the next picture's show (a capture queued behind the last one is taken a frame later). For every tick both builds pictured, the two frames by
tools/v9k/m2j4/m2j4_raster.py's true raster (each line's palette where the beam was), compared pixel by pixel over the
window (256 x 212). Prints the ticks each build pictured, the common ones, how many are equal, and each differing tick
with its pixel count and box; --png writes A | B | the difference (x2) for the first N differing ticks (default 6)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2j4_raster as R  # noqa: E402


def ticks(d):
    """{tick: dump prefix} for the dumps whose frame shows their own picture; also the ones left out."""
    shown, out = [], []
    for ln in (Path(d) / "d" / "m2k_dumps.txt").read_text().splitlines():
        f = ln.split()
        if f and f[0] == "shown":
            shown.append((float(f[4]), int(f[2])))
    shown.sort()
    ok = {}
    for i, (ts, n) in enumerate(shown):
        p = Path(d) / "d" / f"spk{n:05d}"
        if not p.with_suffix(".v9").exists():
            continue
        td = float(p.with_suffix(".v9").read_text().split()[1])
        nxt = shown[i + 1][0] if i + 1 < len(shown) else 1e9
        if ts <= td < nxt:
            ok[n] = p
        else:
            out.append(n)
    return ok, out


def main(argv):
    (a, oa), (b, ob) = ticks(argv[1]), ticks(argv[2])
    print(f"p3_same: left out (the frame not the picture's own): A {oa}, B {ob}")
    png = Path(argv[argv.index("--png") + 1]) if "--png" in argv else None
    mx = int(argv[argv.index("--max") + 1]) if "--max" in argv else 6
    com = sorted(set(a) & set(b))
    diff = []
    for t in com:
        pa, pb = R.pic(R.load_true(a[t])), R.pic(R.load_true(b[t]))
        ne = np.any(pa != pb, axis=2)
        n = int(ne.sum())
        if n:
            ys, xs = np.nonzero(ne)
            diff.append((t, n, (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
            if png and len(diff) <= mx:
                png.mkdir(parents=True, exist_ok=True)
                d = np.where(ne[..., None], np.array([255, 0, 255], np.uint8), (pa // 3).astype(np.uint8))
                gap = np.full((pa.shape[0], 2, 3), 255, np.uint8)
                row = np.concatenate([pa, gap, pb, gap, d], 1)
                Image.fromarray(row).resize((2 * row.shape[1], 2 * row.shape[0]), Image.NEAREST).save(
                    png / f"same_t{t:05d}.png")
    print(f"p3_same: A pictured {len(a)} ticks, B {len(b)}; common {len(com)}: equal {len(com) - len(diff)}, "
          f"differing {len(diff)}")
    for t, n, box in diff:
        print(f"  tick {t}: {n} px differ, box {box}")
    return 1 if diff else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
