#!/usr/bin/env python3
"""m2dr: two builds' new-life dumps (tools/v9k/m2r2/m2r2_pl.tcl's DIR/lifeN_M, one a VBL) compared picture by picture.

Usage: lifecmp.py DIR_A DIR_B [--to N]
Renders each frame with tools/v9990screen.py (the display off: its backdrop colour), then prints how many frames of A
have an identical picture in B at the same index, at index - 1 and at index + 1 (B a frame late or early), and the
frames of A that have none of the three (with B's nearest frame by differing lines). Fix 1 (m2dr) delays the closing's
switch by up to one frame, so B (the fixed build) should match A at the same index or one later throughout."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def pics(d, to):
    names = sorted(f[:-7] for f in os.listdir(d) if f.endswith(".v9vram"))
    out = {}
    for nm in names:
        n = int(nm[1:])
        if n > to:
            continue
        x = V.load(os.path.join(d, nm))
        if not (x.regs[8] & 0x80):
            out[n] = ("off", V.palette64(x)[x.regs[15] & 63])
        else:
            pic, _ = V.render(x)
            out[n] = ("on", tuple(tuple(r) for r in pic))
    return out


def diff(a, b):
    if a[0] != b[0]:
        return 999
    if a[0] == "off":
        return 0 if a[1] == b[1] else 999
    return sum(1 for x, y in zip(a[1], b[1]) if x != y)


def main():
    a, b = sys.argv[1], sys.argv[2]
    to = int(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else 10 ** 6
    pa, pb = pics(a, to), pics(b, to)
    same = late = early = 0
    bad = []
    for n in sorted(pa):
        d0 = diff(pa[n], pb[n]) if n in pb else 999
        d1 = diff(pa[n], pb[n + 1]) if n + 1 in pb else 999
        dm = diff(pa[n], pb[n - 1]) if n - 1 in pb else 999
        if d0 == 0:
            same += 1
        elif d1 == 0:
            late += 1
        elif dm == 0:
            early += 1
        else:
            bad.append((n, min(d0, d1, dm)))
    print(f"{len(pa)} frames of A: {same} equal to B's at the same index, {late} to B's next, {early} to B's previous, "
          f"{len(bad)} to none")
    for n, k in bad[:40]:
        print(f"  frame {n}: {k} lines differ from B's nearest (same, +1, -1)")


if __name__ == "__main__":
    main()
