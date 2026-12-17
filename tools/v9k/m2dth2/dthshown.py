#!/usr/bin/env python3
"""tools/v9k/m2dth2/dthshown.py (m2dth2, 2026-12-17): an opening end's switch frame as the beam shows it, base | after.

    dthshown.py OUT.png T BASE_PICS AFTER_PICS [--title TEXT]   (~/.venvs/msxports python)

T: the switch's time (m2_rap in each run's probe.txt, the nearest to T). For each run, the dump taken at the VI before
the switch (tools/v9k/m2dth/dth_lane.tcl's series) gives D's names (rows 28-54) and the frame's palette bands; the next
dump gives the play's view (R#17-R#20) and D's rows zeroed. A display line shows D's names when the beam starts it
(the VI, 50 lines, 1368 / 21477270 s a line) before its row is done: a row's m2_drz (m2_drzd) is done when the next one
starts (an interrupt in a row holds its writes), the last 0.65 ms after its start; a row zeroed before the switch
(m2_chase's) is done before the frame. Those lines are marked red at the left edge; the count is in the label."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2fix"))
import fxstat as F  # noqa: E402

R = F.R
V = R.V
L = 1368 / 21477270.0
D0 = 50 * L


def probe(d):
    vis, raps, rows = [], [], []
    for ln in open(d / "probe.txt"):
        w = ln.split()
        if len(w) < 2:
            continue
        if w[0] == "V":
            vis.append(float(w[1]))
        elif w[0] == "S" and w[1] == "m2_rap":
            raps.append(float(w[2]))
        elif w[0] == "S" and w[1] in ("m2_drz", "m2_drzd"):
            rows.append((float(w[2]), int(w[3])))
    return sorted(vis), raps, sorted(rows)


def shown(d, t):
    vis, raps, rows = probe(d)
    rap = min(raps, key=lambda x: abs(x - t))
    vi = max(v for v in vis if v <= rap)
    names = sorted(p.name[:-7] for p in d.glob("*.v9vram"))
    tt = {n: float((d / (n + ".v9")).read_text().split()[1]) for n in names if (d / (n + ".v9")).exists()}
    k = min((n for n in tt if tt[n] <= rap), key=lambda n: rap - tt[n])
    nxt = min((n for n in tt if tt[n] > rap), key=lambda n: tt[n] - rap)
    a = R.load_true(str(d / k))
    b = V.load(str(d / nxt))
    regs = list(a.regs)
    regs[17:21] = b.regs[17:21]
    lo, hi = 0x7C000 + 128 * 28, 0x7C000 + 128 * 55
    va = bytearray(a.vram)
    vb = bytearray(a.vram)
    vb[lo:hi] = b.vram[lo:hi]
    pa = np.asarray(R.pic(V.Dump(bytes(va), regs, a.pal, a.info, a.bands))).astype(np.uint8)
    pb = np.asarray(R.pic(V.Dump(bytes(vb), regs, a.pal, a.info, a.bands))).astype(np.uint8)
    done = {}
    near = [(s, r) for s, r in rows if vi - 0.040 <= s <= vi + 0.030]
    for i, (s, r) in enumerate(near):
        if s < rap:
            done[r] = -1.0
        elif r not in done:
            done[r] = near[i + 1][0] if i + 1 < len(near) else s + 0.00065
    scay = (regs[17] + 256 * (regs[18] & 0x1F)) % 512
    out = pb.copy()
    late = []
    for y in range(out.shape[0]):
        r = ((scay + y) % 512) // 8
        if 28 <= r <= 54 and vi + D0 + y * L < done.get(r, -1.0):
            out[y] = pa[y]
            late.append(y)
    for y in late:
        out[y, :4] = (255, 0, 0)
    return out, f"{d.parent.name} switch {rap:.6f} (VI +{(rap - vi) * 1000:.3f} ms): {len(late)} lines show D", late


def main(argv):
    out, t = argv[1], float(argv[2])
    title = argv[argv.index("--title") + 1] if "--title" in argv else ""
    pics = [shown(Path(p), t) for p in argv[3:5]]
    s = 2
    h, w = pics[0][0].shape[:2]
    sheet = Image.new("RGB", (2 * (w * s + 8), h * s + 44), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text((4, 2), title, fill=(0, 0, 0))
    for i, (p, lab, late) in enumerate(pics):
        sheet.paste(Image.fromarray(p).resize((w * s, h * s), Image.NEAREST), (i * (w * s + 8), 40))
        dr.text((i * (w * s + 8) + 4, 22), lab, fill=(0, 0, 0))
        print(lab, "lines", late[:3], "...", late[-3:] if late else "")
    sheet.save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
