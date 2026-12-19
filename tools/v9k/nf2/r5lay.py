#!/usr/bin/env python3
"""Round 5's two layers as the V9990 holds them, against nf3's data (nf2, 2026-12-19).

    r5lay.py [--spoil] PREFIX...          frames taken by tools/v9k/bn2/bnshot.tcl in round 5 (their .v9state from r5pilot.tcl's r5_shown: "... cam
                                          X Y ..."); one line a frame that differs, then the count; exit 1 if any does

For each frame: the window's 256 x 212 pixels of layer A (the flights, the crane's cab) and of layer B (the walls) are read out of the VRAM through the
scroll registers, and compared with what tools/v9k/nf3/v9pic5.py makes of build/v9k/game3 at the camera's place: the pen of every pixel, not its colour.
Then the scroll registers against the camera, and the scene: its number and bank 0's 13 colours on line 100 against the one that the camera's place
asks for. A frame in a window (its state says "win") has its scroll and its scene's number looked at alone. Frames with the display off or of another
round are left out.
"--spoil" puts one wrong name into each frame before: the check must then fail.
"""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "nf3"), str(HERE.parent)]
import v9990screen as V  # noqa: E402
import v9pic5 as P5  # noqa: E402

W, H = 256, 212


def layer(vram, names, pats, sx, sy):
    """The pens of the window's pixels, from the names and patterns in the VRAM."""
    y, x = (np.arange(H) + sy) % 512, (np.arange(W) + sx) % 512
    nt = np.frombuffer(vram, "<u2", 4096, names).reshape(64, 64).astype(np.int64) & 0x1FFF
    n = nt[np.ix_(y >> 3, x >> 3)]
    v = np.frombuffer(vram, np.uint8)
    b = v[pats + (n >> 5) * 1024 + (y & 7)[:, None] * 128 + (n & 31) * 4 + ((x & 7) >> 1)[None, :]]
    return np.where((x & 1)[None, :], b & 15, b >> 4)


def state(prefix):
    t = Path(f"{prefix}.v9state").read_text().split()
    return {k: t[t.index(k) + 1:] for k in ("cam", "map", "win", "late", "cab", "scn") if k in t}


def look(data, prefix, spoil=False):
    """None: a frame that is not round 5's play; else the list of its faults."""
    d, s = V.load(prefix), state(prefix)
    if "cam" not in s or int(s["map"][0]) != 3 or not d.regs[8] & 0x80:
        return None
    vram = bytearray(d.vram)
    ax, ay, bx, by = V.scroll(d.regs)
    ay &= 511
    if spoil:
        at = 0x7E000 + 2 * (64 * ((by + 100) % 512 >> 3) + ((bx + 100) % 512 >> 3))
        vram[at] ^= 1
    cx, cy = int(s["cam"][0]) + 256, int(s["cam"][1])
    bad = []
    dx, dy = ((bx & 511) - cx + 256) % 512 - 256, ((by & 511) - (cy + 36) + 256) % 512 - 256     # the picture's camera is the registers' (the
    cx, cy = cx + dx, cy + dy                                                                   # next tick's may be in the RAM already)
    if (ax & 511, ay) != (bx & 511, by & 511) or max(abs(dx), abs(dy)) > 8:
        bad.append(f"scroll A {ax},{ay} B {bx},{by}; the camera is at {cx - dx},{cy - dy}")
    late = bool(int(s["late"][0]))
    cab = s["cab"][0] != "-"
    want = data.layers((cx, cy), late=late)
    got = [layer(vram, 0x7C000, 0, ax, ay), layer(vram, 0x7E000, 0x40000, bx, by)]
    for nm, w, g in zip("AB", want, got):
        if nm == "A" and cab:                   # (the cab is step nf6's: its own check)
            continue
        e = g != w
        if int(s["win"][0]):                    # a window's text lies in a layer too
            continue
        if e.any():
            r, c = np.nonzero(e)
            bad.append(f"layer {nm}: {int(e.sum())} pixels, lines {r.min()}-{r.max()}, x {c.min()}-{c.max()}")
    k = [i for i, (kx, ky, _) in enumerate(data.scenes) if cx >= kx and (cy + 36 - 292) // 4 < ky][-1]
    if cab:                                     # (the roof's switch: the last scene)
        k = len(data.scenes) - 1
    if int(s["scn"][0]) != k:
        bad.append(f"scene {s['scn'][0]}, not {k}")
    if not int(s["win"][0]):
        pal = V.line_palettes(d)[100]
        e = [i for i in range(1, 14) if tuple(pal[i]) != tuple(int(v) for v in data.scenes[k][2][i])]
        if e:
            bad.append(f"bank 0's colours {e} are not scene {k}'s")
    return bad


def main(argv):
    spoil, argv = "--spoil" in argv, [a for a in argv[1:] if a != "--spoil"]
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    data = P5.Data()
    n = off = wrong = 0
    for p in argv:
        p = re.sub(r"\.v9\w*$", "", p)
        bad = look(data, p, spoil)
        if bad is None:
            off += 1
            continue
        n += 1
        if bad:
            wrong += 1
            print(f"{Path(p).name}: cam {' '.join(state(p)['cam'][:2])}: " + "; ".join(bad))
    print(f"{n} frames of round 5's play, {off} others left out: {wrong} differ from nf3's layers")
    return 1 if wrong or not n else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
