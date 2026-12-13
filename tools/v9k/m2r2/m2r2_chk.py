#!/usr/bin/env python3
"""tools/v9k/m2r2/m2r2_chk.py (m2r2, 2026-12-13): a shutter's frames on the V9990 checked line by line (its dumps from
tools/v9k/m2r2/m2r2_pl.tcl: DIR/cNNNN.v9vram/.v9regs/.v9pal, one a VBL, rendered by tools/v9990screen.py).

Each frame shown is either the display off (its backdrop's colour) or lines, each one of: closed (every pixel the
shutter's black, or a text's two colours over it: READY?, GAME OVER), open (equal to the reference picture's line), or
mixed (neither: a wrong column, a colour or a sprite the picture does not have). The closing's reference is the last
frame before its first closed line (the picture held), an opening's the first frame after its last closed line (the
play's first picture, the same one). Prints a line per frame that changes (frame, display, closed/open/mixed counts,
the closed lines' colours, the mixed lines' ranges) and the totals: no mixed line and one black colour = right.

Usage: m2r2_chk.py DIR [--from N] [--to N] [--ref N] [--after N] [--black R,G,B] [--png N,N,...]
(--ref: the closing's picture held; --after: the opening's first play frame; a line equal to either is open)"""
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402

TEXT = {(4, 24, 11), (0, 15, 4)}


def frame(p):
    d = V.load(p)
    on = bool(d.regs[8] & 0x80)
    if not on:
        pal = V.palette64(d)
        return (False, pal[d.regs[15] & 63], None)
    pic, _ = V.render(d)
    return (True, None, [tuple(r) for r in pic])


def ranges(xs):
    out, s, p = [], None, None
    for x in xs:
        if s is None:
            s = p = x
        elif x == p + 1:
            p = x
        else:
            out.append((s, p))
            s = p = x
    if s is not None:
        out.append((s, p))
    return " ".join(f"{a}-{b}" if a != b else f"{a}" for a, b in out)


def main(argv):
    d = argv[0]
    a = dict(zip(argv[1::2], argv[2::2]))
    names = sorted(f[:-7] for f in os.listdir(d) if f.endswith(".v9vram"))
    ns = [int(n[1:]) for n in names]
    lo, hi = int(a.get("--from", 0)), int(a.get("--to", 10 ** 6))
    sel = [(n, os.path.join(d, nm)) for n, nm in zip(ns, names) if lo <= n <= hi]
    with Pool(8) as pool:
        fr = dict(zip([n for n, _ in sel], pool.map(frame, [p for _, p in sel])))
    black = tuple(int(x) for x in a["--black"].split(",")) if "--black" in a else None
    order = [n for n, _ in sel]

    def closed(line):
        cs = set(line)
        base = cs - TEXT
        return len(base) == 1 and (black is None or base == {black}), base

    refs = [fr[int(a[k])][2] for k in ("--ref", "--after") if k in a and fr.get(int(a[k]), (0,))[0]]
    tot_mixed, colours, prev_desc = 0, {}, None
    for n in order:
        on, bd, pic = fr[n]
        if not on:
            desc, mixed = f"off backdrop {bd}", []
        else:
            op, cl, mixed = 0, 0, []
            for j, ln in enumerate(pic):
                if any(ln == r[j] for r in refs):
                    op += 1
                    continue
                base = set(ln) - TEXT
                if len(base) == 1 and (black is None or base == {black}):
                    cl += 1
                    c = next(iter(base))
                    colours[c] = colours.get(c, 0) + 1
                else:
                    mixed.append(j)
            desc = (f"closed {cl} open {op} mixed {len(mixed)}" + (f" lines {ranges(mixed)}" if mixed else ""))
        tot_mixed += len(mixed)
        if desc != prev_desc:
            print(f"{n:5d} {desc}")
            prev_desc = desc
    print(f"frames {len(order)}, mixed lines {tot_mixed}, closed lines' colours "
          + ", ".join(f"{c} x{v}" for c, v in sorted(colours.items(), key=lambda x: -x[1])))
    for s in a.get("--png", "").split(","):
        if s:
            p = os.path.join(d, f"c{int(s):04d}")
            pic, _ = V.render(V.load(p))
            V.write_png(p + ".png", pic, 1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
