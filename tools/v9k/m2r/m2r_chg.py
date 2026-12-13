#!/usr/bin/env python3
"""tools/v9k/m2r/m2r_chg.py (m2r, 2026-12-13): the round's change by its dumps (tools/v9k/m2r/m2r_pl.tcl's DIR: state.txt,
cNNNN.v9vram/.v9regs/.v9pal, one a VBL from fl_go's first run): a timeline of what the V9990 shows, frame by frame.

For each dump: the display (R#8 bit 7), T's characters (layer A's lines 16-231 not black: bytes other than 11h, as the
texts' cells draw them), layer A's Y scroll, the state line's map, round, score, lives and energy. Prints the frames
where any of those change (the texts' first and last characters, the cursor's blink, black, the restart, round 2's
first pictures) and the frame numbers against the arcade's (MAME, map 1 into map 2: docs/ARCADE_ANALYSIS.md, from the
closing's $30 at 5439; D3's hold 96 frames for its 32). With --png N... renders those dumps (tools/v9990screen.py).

Usage: m2r_chg.py DIR [--png N,N,...]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402

ARC = [("closing ($30)", 5439), ("black", 5502), ("clear text: first character", 5508),
       ("clear text: last character", 5556), ("its cursor's last frame (D3: +64)", 5588 + 64),
       ("black (D3: +64)", 5590 + 64), ("intro: first character (+64)", 5603 + 64),
       ("intro: last character (+64)", 5648 + 64), ("PLAYER 1 READY? (+128)", 5681 + 128)]


def state(d):
    out = {}
    for ln in open(os.path.join(d, "state.txt")):
        w = ln.split()
        if w and w[0] == "C":
            out[int(w[1])] = w
    return out


def main(argv):
    d = argv[0]
    st = state(d)
    prev = None
    rows = []
    for n in sorted(st):
        p = os.path.join(d, f"c{n:04d}")
        if not os.path.exists(p + ".v9vram"):
            continue
        with open(p + ".v9vram", "rb") as f:
            vram = f.read()
        regs = [int(x) for x in open(p + ".v9regs").read().split()]
        t = vram[16 * 128:232 * 128]
        chars = sum(1 for b in t if b != 0x11)
        disp = regs[8] >> 7
        sy = regs[17] | (regs[18] & 0x1F) << 8
        w = st[n]
        key = (disp, chars, sy, w[9], w[11], w[13], w[15])
        if key != prev:
            rows.append((n, w[3], disp, chars, sy, " ".join(w[8:18])))
        prev = key
    for r in rows:
        print("%5d t %s disp %d T %6d sy %4d %s" % r)
    print("arcade (frames after the closing's start):", ", ".join(f"{a} {f - 5439}" for a, f in ARC))
    if "--png" in argv:
        for n in argv[argv.index("--png") + 1].split(","):
            p = os.path.join(d, f"c{int(n):04d}")
            pic, warn = V.render(V.load(p))
            V.write_png(p + ".png", pic, 1)
            print("png", p + ".png", "; ".join(warn))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
