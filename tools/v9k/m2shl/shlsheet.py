#!/usr/bin/env python3
"""tools/v9k/m2shl/shlsheet.py (m2shl, 2026-12-17): a shutter's frames, main's beside the after's, frame by frame.

    shlsheet.py BASE_PICS AFTER_PICS KIND N OUT.png [--bhead NAME] [--ahead NAME] [--title TEXT]
    (~/.venvs/msxports python)

KIND close or open, N the shutter of that kind in each run (tools/v9k/m2shl/shlstep.py's numbering: map 1's openings
count). Frame k of a shutter is the dump taken at the k-th VI after the shutter's first loop-head hit, in each run:
what the player sees k frames into it. Each pair (main left, the after right, tools/v9k/m2dth2/dthcmp.py's true
raster at half size) is labelled with k and the steps each shows (shlstep.py's count); "late" where main shows fewer
steps than the after (or a frame in progress, or the after's shutter is over), "=" where the two pictures are equal."""
import bisect
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2shl"))
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2dth2"))
import dthcmp as C  # noqa: E402
import shlstep as S  # noqa: E402


def frames(R, kind, n):
    """[(k, dump name, names, index, steps, mid)] of the run's n-th shutter of KIND, by VI after its start"""
    sh = [r for kd, r in R.sh if kd == kind][n]
    vi0 = bisect.bisect_right(R.V, sh[0])
    out = []
    for t, name, names, k in R.dumps:
        if not (sh[0] < t <= sh[-1] + 0.02):
            continue
        w = R.where(t)
        vi = bisect.bisect_right(R.V, t) - 1
        out.append((vi - vi0 + 1, name, names, k, w[2] if w else -1, w[3] if w else False))
    return out


def main(argv):
    if len(argv) < 6:
        print(__doc__)
        return 2
    bh = argv[argv.index("--bhead") + 1] if "--bhead" in argv else "vop1"
    ah = argv[argv.index("--ahead") + 1] if "--ahead" in argv else "m2ph1,vop1"
    title = argv[argv.index("--title") + 1] if "--title" in argv else ""
    B, A = S.Run(Path(argv[1]), bh), S.Run(Path(argv[2]), ah)
    kind, n, out = argv[3], int(argv[4]), argv[5]
    fb = {k: x for k, *x in frames(B, kind, n)}
    fa = {k: x for k, *x in frames(A, kind, n)}
    ks = sorted(set(fb) | set(fa))
    cols, pw, ph, lab = 6, 128, 106, 14
    cw, rh = 2 * pw + 6, ph + lab + 4
    rows = (len(ks) + cols - 1) // cols
    img = Image.new("RGB", (cols * (cw + 8), rows * rh + 22), (40, 40, 40))
    dr = ImageDraw.Draw(img)
    dr.text((4, 4), title or f"{kind} {n}: main (left) and the after (right), frame by frame", fill=(255, 255, 255))
    neq = nlate = 0
    for i, k in enumerate(ks):
        x0, y0 = (i % cols) * (cw + 8) + 4, (i // cols) * rh + 22
        pics, st = [], []
        for R, f in ((B, fb.get(k)), (A, fa.get(k))):
            if f is None:
                pics.append(None)
                st.append(None)
                continue
            name, names, kk, s, mid = f
            pics.append(C.render(R.d, names, kk, R.sw)[0])
            st.append((s, mid))
        eq = pics[0] is not None and pics[1] is not None and pics[0].shape == pics[1].shape and not np.any(pics[0] != pics[1])
        late = st[0] is not None and (st[1] is None or st[0][0] < st[1][0] or st[0][1])
        neq += eq
        nlate += late and not eq
        for j, p in enumerate(pics):
            if p is not None:
                im = Image.fromarray(p.astype(np.uint8)).resize((pw, ph), Image.NEAREST)
                img.paste(im, (x0 + j * (pw + 6), y0 + lab))
        sb = "-" if st[0] is None else str(st[0][0]) + ("*" if st[0][1] else "")
        sa = "-" if st[1] is None else str(st[1][0])
        tag = "=" if eq else ("late" if late else "DIFF")
        col = (160, 255, 160) if eq else ((255, 210, 120) if late else (255, 90, 90))
        dr.text((x0, y0), f"{k}: main {sb}  after {sa}  {tag}", fill=col)
    img.save(out)
    print(f"{out}: {len(ks)} frames, equal {neq}, main late {nlate}, other {len(ks) - neq - nlate}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
