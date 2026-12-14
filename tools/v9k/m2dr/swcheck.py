#!/usr/bin/env python3
"""m2dr: m2r2's switch frames against the V9990's VI, from tools/v9k/m2dr/m2dr_sw.tcl's log.

Usage: swcheck.py SW_LOG

openMSX 22's V9990 (src/video/v9990/V9990.cc, V9990DisplayTiming.hh; P1 is not an overscan mode, R#16 0): a line is
2,736 UC ticks at 42,954,540 Hz (63.695 us), a frame 262 lines; VI (VSCAN) at the frame's line 240, the frame's start
(VSYNC: R#18's and R#22's high scroll bits latched) 22 lines after VI, display line 0 50 lines after VI.

The VI's time is the earliest entry of the V9990's dispatcher (the "V" lines) on the frame grid over the 2 s before each
switch: the true VI is earlier by the dispatcher's least latency (a few us), so every margin below is an upper bound by
that much.

For each switch to D (m2_dshow: "A", then m2_dnam's "D" and its 27 rows "N", layer A rows 28-54 at display lines 0-215):
the switch's time after VI, each row's end against its first display line. For each switch to the own view (m2_sh0:
"P t camx camyw", then m2_dclv's "C" and m2_drz's "R0 t row"/"R1 t"): each zeroed row against its first display line
(camyw mod 512 at display line 0), the rows below line 212 against the next frame's line 0.
"""
import sys

LINE = 2736 / 42954540.0
FRAME = 262 * LINE
LATCH = 22 * LINE
DISP0 = 50 * LINE


def vi_before(vs, t):
    """The VI before time t: the earliest dispatcher entry on the frame grid over the 2 s before t."""
    win = [v for v in vs if t - 2.0 <= v <= t]
    if not win:
        return None, None
    last = win[-1]
    res = []
    for v in win:
        k = round((last - v) / FRAME)
        res.append(v + k * FRAME - last)
    lo = min(res)
    vi = last + lo
    while vi + FRAME <= t:              # frames with no dispatcher entry (the V9990's interrupts off): the grid on
        vi += FRAME
    return vi, max(res) - lo


def main():
    rows = [ln.split() for ln in open(sys.argv[1]) if ln.strip()]
    vs = []
    mach = "?"
    i = 0
    out = []
    worst = {}
    while i < len(rows):
        r = rows[i]
        k = r[0]
        if k == "M":
            mach = r[1]
            vs = []
        elif k == "V":
            vs.append(float(r[1]))
        elif k == "A":
            ta = float(r[1])
            vi, spread = vi_before(vs, ta)
            j = i + 1
            ends = []
            while j < len(rows) and rows[j][0] in ("V", "D", "N", "Z") and len(ends) < 27:
                if rows[j][0] == "N":
                    ends.append(float(rows[j][1]))
                elif rows[j][0] == "V":
                    vs.append(float(rows[j][1]))
                j += 1
            if vi is None:
                out.append(f"{mach} A {ta:.6f}: no VI before")
            else:
                m = [vi + DISP0 + 8 * n * LINE - e for n, e in enumerate(ends)]
                lo = min(m) if m else None
                late = [n for n, x in enumerate(m) if x < 0]
                if late:
                    out.append(f"    late rows (row: margin ms) " + " ".join(f"{n}:{1e3 * m[n]:.3f}" for n in late))
                out.append(f"{mach} A t {ta:.6f}: switch {1e3 * (ta - vi):.3f} ms after VI (latch at {1e3 * LATCH:.3f}, line 0 at "
                           f"{1e3 * DISP0:.3f}); {len(ends)} rows, last end {1e3 * (ends[-1] - vi) if ends else 0:.3f} ms; "
                           f"least margin {1e3 * lo if lo is not None else 0:.3f} ms (row {m.index(lo) if m else -1}); VI spread "
                           f"{1e6 * spread:.1f} us")
                w = worst.setdefault((mach, "A"), [1e9, 0, -1e9, 0])
                if lo is not None:
                    w[0] = min(w[0], lo)
                w[1] += 1
                w[2] = max(w[2], ta - vi)
            i = j
            continue
        elif k == "P":
            tp = float(r[1])
            camyw = int(r[3]) if len(r) > 3 else 0
            vi, spread = vi_before(vs, tp)
            j = i + 1
            zs = []
            t0 = None
            while j < len(rows) and rows[j][0] in ("V", "C", "R0", "R1"):
                if rows[j][0] == "R0":
                    t0 = (int(rows[j][2]), float(rows[j][1]))
                elif rows[j][0] == "R1" and t0:
                    zs.append((t0[0], float(rows[j][1])))
                    t0 = None
                elif rows[j][0] == "V":
                    vs.append(float(rows[j][1]))
                j += 1
            if vi is None:
                out.append(f"{mach} P {tp:.6f}: no VI before")
                i = j
                continue
            s = camyw % 512
            vis = []
            hid = []
            for row, e in zs:
                y = (8 * row - s) % 512
                if y > 512 - 8:
                    y = 0                   # the row across the top: from line 0
                if y < 212:
                    vis.append((vi + DISP0 + y * LINE - e, row, y))
                else:
                    hid.append((vi + FRAME + DISP0 - e, row, y))
            lo = min(vis) if vis else None
            loh = min(hid) if hid else None
            late = sorted((y, row, x) for x, row, y in vis if x < 0)
            if late:
                out.append("    late rows (row@line: margin ms) " + " ".join(f"{row}@{y}:{1e3 * x:.3f}" for y, row, x in late))
            out.append(f"{mach} P t {tp:.6f}: switch {1e3 * (tp - vi):.3f} ms after VI; camyw {camyw} (view top {s}); "
                       f"{len(zs)} rows zeroed ({len(vis)} shown), the last end {1e3 * (zs[-1][1] - vi) if zs else 0:.3f} ms; "
                       f"least margin shown {('%.3f ms (row %d at line %d)' % (1e3 * lo[0], lo[1], lo[2])) if lo else '-'}; "
                       f"hidden rows' least margin to the next frame "
                       f"{('%.3f ms' % (1e3 * loh[0])) if loh else '-'}; VI spread {1e6 * spread:.1f} us")
            w = worst.setdefault((mach, "P"), [1e9, 0, -1e9, 0])
            if lo:
                w[0] = min(w[0], lo[0])
            w[1] += 1
            w[2] = max(w[2], tp - vi)
            if lo and lo[0] < 0:
                w[3] += 1
            i = j
            continue
        i += 1
    for ln in out:
        print(ln)
    print("summary (machine, kind: least margin of a shown row, switches, latest switch after VI, switches with a late row)")
    for (mach, kind), w in sorted(worst.items()):
        print(f"  {mach} {kind}: least margin {1e3 * w[0]:.3f} ms, {w[1]} switches, latest switch {1e3 * w[2]:.3f} ms after VI "
              f"(R#18's latch at {1e3 * LATCH:.3f} ms), late rows in {w[3]}")


if __name__ == "__main__":
    main()
