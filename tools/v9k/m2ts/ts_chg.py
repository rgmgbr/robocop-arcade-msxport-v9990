#!/usr/bin/env python3
"""tools/v9k/m2ts/ts_chg.py (m2ts, 2026-12-14): round 2's start by frame, from the pictures and by time.

The change's dumps (tools/v9k/m2r/m2r_pl.tcl's DIR/chgN: one at each V9958 VBL interrupt, iv_clock) miss every frame in
which the interrupts are off: the dump numbers (m2r5's frames) are not frames. Here a frame is the time from the
course's mark (the closing's $30 by play, fl_d4i's run on D4) over the VBL period (the median of the dumps' steps), and
each dump's picture (tools/v9990screen.py) is classed:
  off    the display off (R#8 bit 7): the backdrop
  black  the display on, no channel over 3 (5-bit: D's black, entry 5, is (3, 2, 0))
  text   T's pens (white, red) and no READY? green
  ready  READY?'s green and its edge (g > r, g > b) and nothing else bright
  pic    any other picture (the play, the shutters, the closing)
A span with no dump (no VBL interrupt) between two dumps of class off or black is shown black on screen (the display
was off at both ends and nothing writes R#8 with the interrupts off: v9text.asm's fl_rs to m2_open).

Usage: ts_chg.py TS.TXT DIR COURSE [--mark s30|d4i] [--to N]
  TS.TXT: tools/v9k/m2ts/ts_pl.tcl's log; COURSE its course number; DIR the course's chgN folder.
Prints the classes' runs by frame and the ISR gaps, the sites' frames (ts_pl's X lines), the first play tick after the
opening (the first K line after vo_store), and the black frames before READY?."""
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import v9990screen as V  # noqa: E402


def klass(d):
    if not d.regs[8] & 0x80:
        return "off"
    pic, _ = V.render(d)
    bright = green = other = 0
    for row in pic:
        for (r, g, b) in row:
            if max(r, g, b) <= 3:
                continue
            bright += 1
            if g > r and g > b:
                green += 1
            else:
                other += 1
    if bright == 0:
        return "black"
    if green >= 40 and other == 0:
        return "ready"
    if green < 40:
        # T: white and red pens only (the texts' 1, 13, 14)
        return "text" if all((max(r, g, b) <= 3) or (r >= 24 and g >= 24 and b >= 24) or (r >= 24 and g <= 6)
                             for row in pic for (r, g, b) in row) else "pic"
    return "pic"


def main(argv):
    ts, d, cn = argv[0], argv[1], argv[2]
    mark = argv[argv.index("--mark") + 1] if "--mark" in argv else "s30"
    to = int(argv[argv.index("--to") + 1]) if "--to" in argv else 640
    ev = [ln.split() for ln in open(ts) if ln.split() and len(ln.split()) > 2 and ln.split()[0] in "SXKE"]
    st = {}
    for ln in open(os.path.join(d, "state.txt")):
        w = ln.split()
        if w and w[0] == "C":
            st[int(w[1])] = float(w[2])
    ns = sorted(n for n in st if n <= to)
    steps = [st[b] - st[a] for a, b in zip(ns, ns[1:]) if b == a + 1 and st[b] - st[a] < 0.02]
    per = statistics.median(steps)
    t0 = None
    for w in ev:
        if mark == "s30" and w[0] == "S" and w[1] == cn and int(w[4]) >= 0:
            t0 = float(w[2])
            break
        if mark == "d4i" and w[0] == "X" and w[1] == "fl_d4i" and w[2] == cn and int(w[5]) >= 0:
            t0 = float(w[3])
            break
    print(f"course {cn}: VBL period {per * 1000:.3f} ms, mark ({mark}) at {t0:.4f} s")
    fr = lambda t: round((t - t0) / per)  # noqa: E731
    runs = []
    prev_t = None
    for n in ns:
        p = os.path.join(d, f"c{n:04d}")
        if not os.path.exists(p + ".v9vram"):
            continue
        k = klass(V.load(p))
        f = fr(st[n])
        if prev_t is not None and st[n] - prev_t > 1.5 * per:
            g0, g1 = fr(prev_t) + 1, f - 1
            runs.append(["gap", g0, g1, n])
        if runs and runs[-1][0] == k:
            runs[-1][2] = f
        else:
            runs.append([k, f, f, n])
        prev_t = st[n]
    for k, a, b, n in runs:
        print(f"  {k:6s} frames {a:5d}-{b:5d} ({b - a + 1:4d})  from dump {n}")
    print("sites:")
    firstk = None
    vs = None
    for w in ev:
        if w[0] == "X" and w[2] == cn and t0 is not None:
            print(f"  {w[1]:12s} {float(w[3]):9.4f} s  frame {fr(float(w[3])):5d}  dump {w[5]}")
            if w[1] == "vo_store" and float(w[3]) > t0:
                vs = float(w[3])
        if w[0] == "S" and w[1] == cn and t0 is not None and float(w[2]) >= t0:
            print(f"  $30          {float(w[2]):9.4f} s  frame {fr(float(w[2])):5d}")
        if w[0] == "E" and w[1] == cn:
            print(f"  ED_PH 3      {float(w[2]):9.4f} s  frame {fr(float(w[2])):5d}")
        if w[0] == "K" and w[1] == cn and vs is not None and firstk is None and float(w[2]) > vs:
            firstk = float(w[2])
            print(f"  first tick   {firstk:9.4f} s  frame {fr(firstk):5d} (after the opening's store)")
    # the black before READY?: the frames from the last text frame to the first ready frame
    lt = fy = None
    for k, a, b, n in runs:
        if k == "text":
            lt = b
        if k == "ready" and fy is None and lt is not None:
            fy = a
    if lt is not None and fy is not None:
        print(f"black before READY?: frames {lt + 1}-{fy - 1} ({fy - lt - 1}); READY? at frame {fy}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
