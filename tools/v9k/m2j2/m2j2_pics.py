#!/usr/bin/env python3
"""tools/v9k/m2j2/m2j2_pics.py (m2j2, 2026-12-13): Way A's dumps on an m2c course (tools/v9k/m2j2/m2j2_lab.tcl).

    m2j2_pics.py COURSE OUT        (~/.venvs/msxports python; from the clone's root)

COURSE a course's folder (m2j2.txt and its m2j2_* dumps), OUT a folder. Prints each dump's tick and scroll registers
(layer A's X and Y, layer B's Y); finds the switch (the first dump of the sw series whose layer B's Y moved by 256) and
counts the pixels whose colour changes between the frame before it and the frame of the switch on the layers alone
(the sprites off: R#8 bit 6), with their CIELAB dE; writes OUT/switch.json, the two frames and their difference
(switch.png: before | after | the changed pixels, 2x) and every dump's picture (OUT/<name>.png, 2x)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import v9990screen as S  # noqa: E402
from msxlevel import lab  # noqa: E402
from PIL import Image  # noqa: E402


def pic(d, sprites=True):
    if not sprites:
        d.regs = list(d.regs)
        d.regs[8] |= 0x40
    p, _ = S.render(d)
    return np.asarray(p, dtype=np.uint8).reshape(len(p), -1, 3)


def main(argv):
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    course, out = Path(argv[1]), Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    dumps = []
    for line in (course / "m2j2.txt").read_text().split("\n"):
        f = line.split()
        if f and f[0] == "D":
            dumps.append((f[3], int(f[2])))
    rows, sw = [], []
    for name, tick in dumps:
        d = S.load(str(course / f"m2j2_{name}"))
        ax, ay, bx, by = S.scroll(d.regs)
        rows.append({"dump": name, "tick": tick, "A_x": ax, "A_y": ay, "B_x": bx, "B_y": by})
        Image.fromarray(pic(d)).resize((512, 2 * len(pic(d))), Image.NEAREST).save(out / f"{name}.png")
        if name.startswith("sw"):
            sw.append((name, tick, by))
    for r in rows:
        print(r)
    res = {"dumps": rows}
    k = next((i for i in range(1, len(sw)) if (sw[i][2] - sw[i - 1][2]) % 512 == 256), None)
    if k is None:
        print("m2j2_pics: no switch in the sw series")
    else:
        a = pic(S.load(str(course / f"m2j2_{sw[k - 1][0]}")), False).astype(np.float64)
        b = pic(S.load(str(course / f"m2j2_{sw[k][0]}")), False).astype(np.float64)
        ch = (a != b).any(2)
        de = np.sqrt(((lab(a[ch]) - lab(b[ch])) ** 2).sum(1)) if ch.any() else np.zeros(0)
        res["switch"] = {"before": sw[k - 1][0], "after": sw[k][0], "tick": sw[k][1], "pixels": int(ch.size),
                         "changed": int(ch.sum()),
                         "dE_mean_changed": round(float(de.mean()), 2) if de.size else 0,
                         "dE_mean_all": round(float(de.sum() / ch.size), 3),
                         "dE_p95_changed": round(float(np.percentile(de, 95)), 2) if de.size else 0,
                         "dE_max": round(float(de.max()), 2) if de.size else 0,
                         "over_10": int((de > 10).sum()), "over_5": int((de > 5).sum())}
        diff = np.where(ch[..., None], np.array([255, 0, 255], np.uint8), (b * 0.35).astype(np.uint8))
        gap = np.full((a.shape[0], 6, 3), 255, np.uint8)
        img = np.concatenate([a.astype(np.uint8), gap, b.astype(np.uint8), gap, diff], 1)
        Image.fromarray(img).resize((img.shape[1] * 2, img.shape[0] * 2), Image.NEAREST).save(out / "switch.png")
        print(res["switch"])
    (out / "switch.json").write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
