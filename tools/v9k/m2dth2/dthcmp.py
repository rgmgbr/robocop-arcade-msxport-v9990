#!/usr/bin/env python3
"""tools/v9k/m2dth2/dthcmp.py (m2dth2, 2026-12-17): two runs' dense dump series, frame against frame.

    dthcmp.py BASE_PICS AFTER_PICS [--re REGEX] [--npz OUT.npz]   (~/.venvs/msxports python)

tools/v9k/m2dth/dth_lane.tcl's series (dop, dthN, dpoN, dec: NNNN_TAG dumps, NNNN the run's count) are paired by tag
and order (the k-th dump of a tag in each run) and rendered on their true raster (tools/v9k/m2dth/dthdiff.py's way).
A dump is taken at a V9990 VI's exit: the frame in which the opening's end switches layer A to the play's view (m2_rap
in the run's probe.txt within the 50 blank lines after the dump) is rendered as the beam shows it when every D row is
zeroed before the beam reaches it (tools/v9k/m2dth2/dthchase.py checks that): R#17-R#20 and layer A's name rows 28-54
from the run's next dump. One line a series: the pairs, the equal ones, the differing ones (the first ten: k, the
pixels, the two names), the switch frames; then the totals."""
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2fix"))
import fxstat as F  # noqa: E402

R = F.R
V = R.V
L = 1368 / 21477270.0
D0 = 50 * L


def series(d):
    out = {}
    for p in sorted(d.glob("*.v9vram")):
        n = p.name[:-7]
        m = re.match(r"(\d+)_(.+)$", n)
        if not m or not (d / (n + ".v9")).exists():
            continue
        out.setdefault(m.group(2), []).append(n)
    return out


def switches(d):
    t = []
    pr = d / "probe.txt"
    if pr.exists():
        for ln in open(pr):
            w = ln.split()
            if len(w) > 2 and w[0] == "S" and w[1] == "m2_rap":
                t.append(float(w[2]))
    return t


def dtime(d, n):
    return float((d / (n + ".v9")).read_text().split()[1])


def render(d, names, k, sw):
    n = names[k]
    t = dtime(d, n)
    hit = any(t <= s < t + D0 for s in sw)
    if hit and k + 1 < len(names):
        a = R.load_true(str(d / n))
        b = V.load(str(d / names[k + 1]))
        vram = bytearray(a.vram)
        lo, hi = 0x7C000 + 128 * 28, 0x7C000 + 128 * 55
        vram[lo:hi] = b.vram[lo:hi]
        regs = list(a.regs)
        regs[17:21] = b.regs[17:21]
        return np.asarray(R.pic(V.Dump(bytes(vram), regs, a.pal, a.info, a.bands))).astype(np.uint8), True
    p, _ = F.picture(d / n)
    return np.asarray(p).astype(np.uint8), hit


def main(argv):
    db, da = Path(argv[1]), Path(argv[2])
    rx = re.compile(argv[argv.index("--re") + 1] if "--re" in argv else ".")
    sb, sa = series(db), series(da)
    swb, swa = switches(db), switches(da)
    tot = [0, 0, 0]
    for tag in sorted(set(sb) & set(sa)):
        if not rx.search(tag):
            continue
        nb, na = sb[tag], sa[tag]
        k = min(len(nb), len(na))
        eq, diffs, swf = 0, [], []
        for i in range(k):
            pb, hb = render(db, nb, i, swb)
            pa, ha = render(da, na, i, swa)
            if hb or ha:
                swf.append(i)
            px = int((pb != pa).any(axis=2).sum())
            if px == 0:
                eq += 1
            else:
                diffs.append((i, px, nb[i], na[i]))
        tot[0] += k
        tot[1] += eq
        tot[2] += len(diffs)
        dl = " ".join(f"{i}:{px}({b}|{a})" for i, px, b, a in diffs[:10])
        print(f"{tag}: pairs {k} (base {len(nb)}, after {len(na)}) equal {eq} differ {len(diffs)} {dl} switch frames {swf}")
    print(f"total: pairs {tot[0]} equal {tot[1]} differ {tot[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
