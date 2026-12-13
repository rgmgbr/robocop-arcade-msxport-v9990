#!/usr/bin/env python3
"""tools/v9k/m2j4/m2j4_raster.py (m2j4, 2026-12-13): a dumped V9990 frame with each line's true palette.

    m2j4_raster.py PREFIX OUT.png [--mame SNAP.png] [--crop X0 Y0 X1 Y1] [--scale N]   (~/.venvs/msxports python)

PREFIX is an rg_dump9 dump with its PREFIX.v9pw (tools/v9k/m2j4/m2j4_lab.tcl: the palette at the VI's exit, the frame's
line interrupts and every write to the palette port 61h with its machine time). openMSX applies a palette write where
the beam is when it is made, so a write in the horizontal blank after line N's picture is in force from line N + 1:
- a write's line is LINE + (time - the entry of the line interrupt before it) / 1,368 master clocks (the HI's LINE);
  bandw (msx/v9k/v9r.asm) writes each entry in a blank, so its fraction lies in 0.8-0.95 (checked: --check);
- a write before the first interrupt in the visible lines is placed back from it (its LINE less the lines between):
  in the blank (the VI's work, the runs at 227) it is in force from line 0. The base is the palette at the frame's VI's
  entry (a VI's work may run past the next interrupts).
The rg_dump9 bands (PREFIX.v9bands) hold each band's palette at the next interrupt's entry, so a renderer that uses
them as they are (tools/v9990screen.py) shows every write of a band's run from its first line. This one does not.

OUT.png: MAME's window (the arcade's lines 28-239, with --mame) | the dump's bands as they are | the true raster, at
--scale (default 2), cropped to the window's X0 Y0 X1 Y1 (default the whole 256 x 212). Prints each write's line."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import v9990screen as V  # noqa: E402

LINE_S = 1368.0 / 21477270.0
VISIBLE = 212


def read_pw(prefix):
    base, hi, ws, vi = None, [], [], None
    for ln in Path(str(prefix) + ".v9pw").read_text().splitlines():
        w = ln.split()
        if not w:
            continue
        if w[0] == "base":
            base = [int(x) for x in w[2:]]
        elif w[0] == "hi":
            hi.append((int(w[1]), float(w[2]), float(w[3])))
        elif w[0] == "vi":
            vi = float(w[1])
        elif w[0] == "vi0":
            pass
        elif w[0] == "w":
            ws.append((float(w[1]), int(w[2]), int(w[3])))
    return base, hi, ws, vi


def writes_by_line(prefix):
    """[(first line in force, byte address, value, line position)] in time order: the pointer that the watchpoint reads
    has already moved past the byte (R, G, B, then the next entry's R), so the byte's own address is the one before."""
    base, hi, ws, _ = read_pw(prefix)
    vis = [h for h in hi if h[0] < VISIBLE]
    out = []
    for t, p, v in ws:
        a = p - 1 if p % 4 else p - 2
        before = [h for h in vis if h[1] <= t]
        il, t0, _ = before[-1] if before else vis[0]
        pos = il + (t - t0) / LINE_S            # (before the first visible interrupt: back from it, into the blank)
        if pos < 0:
            out.append((0, a & 0xFF, v, None))
        else:
            out.append((int(pos) + 1, a & 0xFF, v, pos))
    return base, out


def true_bands(prefix):
    base, ws = writes_by_line(prefix)
    if base is None:
        raise ValueError(f"{prefix}.v9pw: no base palette")
    cur = list(base)
    bands, k = [], 0
    ws = sorted(ws, key=lambda w: w[0])
    while k < len(ws) and ws[k][0] <= 0:
        cur[ws[k][1]] = ws[k][2]
        k += 1
    bands.append((0, list(cur)))
    while k < len(ws):
        line = ws[k][0]
        while k < len(ws) and ws[k][0] == line:
            cur[ws[k][1]] = ws[k][2]
            k += 1
        if line < V.H:
            bands.append((line, list(cur)))
    return bands


def load_true(prefix):
    d = V.load(str(prefix))
    return V.Dump(d.vram, d.regs, d.pal, d.info, true_bands(prefix))


def pic(d):
    p, _ = V.render(d)
    a = np.asarray(p, dtype=np.int64).reshape(len(p), -1, 3)
    return ((a * 255 + 15) // 31).astype(np.uint8)


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    prefix, out = argv[1], argv[2]
    scale = int(argv[argv.index("--scale") + 1]) if "--scale" in argv else 2
    crop = [int(x) for x in argv[argv.index("--crop") + 1:argv.index("--crop") + 5]] if "--crop" in argv else [0, 0, 256, 212]
    x0, y0, x1, y1 = crop
    parts = []
    if "--mame" in argv:
        m = np.asarray(Image.open(argv[argv.index("--mame") + 1]).convert("RGB").crop((0, 28, 256, 240)), dtype=np.uint8)
        parts.append(m[y0:y1, x0:x1])
    parts.append(pic(V.load(prefix))[y0:y1, x0:x1])
    parts.append(pic(load_true(prefix))[y0:y1, x0:x1])
    gap = np.full((y1 - y0, 2, 3), 255, np.uint8)
    row = parts[0]
    for p in parts[1:]:
        row = np.concatenate([row, gap, p], 1)
    Image.fromarray(row).resize((scale * row.shape[1], scale * row.shape[0]), Image.NEAREST).save(out)
    if "--check" in argv:
        _, ws = writes_by_line(prefix)
        fr = [w[3] - int(w[3]) for w in ws if w[3] is not None and w[1] % 4 == 0]
        print(f"{prefix}: {len(ws)} writes, entry starts' line fractions {min(fr):.2f}-{max(fr):.2f}" if fr else "no HI writes")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
