#!/usr/bin/env python3
"""tools/v9k/m2j3/m2j3_pics.py (m2j3, 2026-12-13): the van's dumps on an m2c course (tools/v9k/m2j3/m2j3_lab.tcl) and
MAME m2n's snapshots beside them.

    m2j3_pics.py COURSE MAME OUT       (~/.venvs/msxports python; from the clone's root)

COURSE a course's folder (m2j3.txt and its m2j3_* dumps), MAME m2n's folder (build/v9k/mame2/m2n: snap/tNNNNN.png every
20 ticks), OUT a folder. Writes OUT/<name>.png (each dump's picture, 2x) and, for a dump named after a MAME tick
(tNNNNN), OUT/vs_<name>.png: MAME's window (the arcade's lines 28-239, layout A) | the V9990's picture, both 2x, as they
are (no brightness change on either side). Prints each dump's tick and its sprite table: the entries shown, those behind
layer A (byte 3 bit 5) and the most on a line (the HUD's included).
(m2j4) A dump with PREFIX.v9pw (tools/v9k/m2j4/m2j4_lab.tcl) is pictured on its true raster (tools/v9k/m2j4/
m2j4_raster.py). Without it, the dump's bands are drawn from their first lines as tools/v9990screen.py does: each holds
its band's palette at the next interrupt, so the bottom band shows all 13 of LOW's writes from line 183, where the screen
takes them one a line from 184 (m2j3's m2j3_vs_t01840.png and m2j3_vs_t02340.png showed RoboCop's feet in the bottom
HUD's colours that way); the picture is then marked "bands" in its name (vsb_NAME.png)."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import v9990screen as S  # noqa: E402
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2j4"))
import m2j4_raster as TR  # noqa: E402
from PIL import Image  # noqa: E402

SAT = 0x3FE00


def pic(d):
    """The picture in 8 bits a channel: v * 255 / 31, rounded (tools/v9990screen.py write_png's ch)."""
    p, _ = S.render(d)
    a = np.asarray(p, dtype=np.int64).reshape(len(p), -1, 3)
    return ((a * 255 + 15) // 31).astype(np.uint8)


def sat(d):
    shown, back, lines = 0, 0, [0] * 212
    for i in range(125):
        y, _, _, a = (d.v(SAT + 4 * i + k) for k in range(4))
        if a & 0x10:
            continue
        top = y + 1 if y < 240 else y + 1 - 256
        if top >= 212 or top + 16 <= 0:
            continue
        shown += 1
        back += 1 if a & 0x20 else 0
        for ln in range(max(top, 0), min(top + 16, 212)):
            lines[ln] += 1
    return shown, back, max(lines)


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    course, mame, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for line in (course / "m2j3.txt").read_text().split("\n"):
        f = line.split()
        if not f or f[0] != "D":
            continue
        tick, name = int(f[1]), f[2]
        prefix = course / f"m2j3_{name}"
        if not prefix.with_suffix(".v9vram").exists():
            print(f"{name}: tick {tick}: no dump")
            continue
        true = Path(str(prefix) + ".v9pw").exists()
        d = TR.load_true(prefix) if true else S.load(str(prefix))
        p = pic(d)
        Image.fromarray(p).resize((2 * p.shape[1], 2 * p.shape[0]), Image.NEAREST).save(out / f"{name}.png")
        shown, back, most = sat(d)
        note = ""
        if name.startswith("t") and name[1:].isdigit():
            snap = mame / "snap" / f"t{int(name[1:]):05d}.png"
            if snap.exists():
                m = np.asarray(Image.open(snap).convert("RGB").crop((0, 28, 256, 240)), dtype=np.uint8)
                gap = np.full((212, 4, 3), 255, np.uint8)
                g = p[:212, :256]
                img = np.concatenate([m, gap, g], 1)
                Image.fromarray(img).resize((2 * img.shape[1], 2 * img.shape[0]), Image.NEAREST).save(
                    out / (f"vs_{name}.png" if true else f"vsb_{name}.png"))
                note = f"; beside MAME's {snap.name}"
        print(f"{name}: tick {tick}; sprites shown {shown}, behind layer A {back}, most on a line {most}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
