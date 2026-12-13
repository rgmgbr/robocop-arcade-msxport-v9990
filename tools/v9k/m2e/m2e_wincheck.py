#!/usr/bin/env python3
"""tools/v9k/m2e/m2e_wincheck.py (m2e, 2026-12-13): map 2's window at every picture's blank against L5c's columns.

Usage: m2e_wincheck.py WIN V9P [MAME_TRACE]
  WIN    tools/v9k/m2e/m2e_probe.tcl m2e_win_on's OUT (OUT.txt, OUT.bin: 28 name rows of layer A, then of B, a picture)
  V9P    build/v9k/game2/v9p.bin (tools/v9k/m2g/mkv9p2.py: 320 columns of 64 entries, A's world columns 32-191, then B's)
  MAME_TRACE  build/v9k/mame2/m2n/trace.txt: the arcade's camera by tick beside the port's (the course's tick n)
For each picture: the scroll registers against the camera (R#19-R#20 and R#23-R#24 from camxw, both layers' x the same
on map 2; R#17-R#18 and R#21-R#22 = camyw mod 512), and every name entry the 256 x 212 window shows, both layers: the
entry of world column camxw / 8 + t (layer B: tmpw's), world row camyw / 8 + k, at name row (world row mod 64) and column
(world column mod 64), against the column's entry (world row mod 64). Prints the totals, the worst pictures and one verdict
line; with MAME_TRACE, the ticks where the port's window (camxw, camyw - 36 + 256... as cam x, cam y) and MAME's differ."""
import re
import sys
from pathlib import Path

import numpy as np

ROWB = 28 * 128


def main(a):
    win = Path(a[1])
    lines = [ln.split() for ln in (win.parent / (win.name + ".txt")).read_text().splitlines() if ln.startswith("W ")]
    blob = np.frombuffer((win.parent / (win.name + ".bin")).read_bytes(), np.uint8)
    cols = np.frombuffer(Path(a[2]).read_bytes(), "<u2").reshape(-1, 64)          # stream index -> 64 entries
    assert len(blob) == len(lines) * 2 * ROWB, (len(blob), len(lines))
    bad_reg = bad_a = bad_b = shown = 0
    worst, ms_max, ms_over = [], 0.0, 0
    first_bad = None
    slow = []
    for i, f in enumerate(lines):
        k, t, n, cxw, cyw, tmpw = int(f[1]), float(f[2]), int(f[3]), int(f[4]), int(f[5]), int(f[6])
        r = [int(v) for v in f[7:15]]
        ms = float(f[15]) if len(f) > 15 else 0.0
        if ms < 100:
            ms_max = max(ms_max, ms)
            ms_over += ms > 3.0
            if ms > 3.0 and i:
                slow.append((ms, k, n, cxw - int(lines[i - 1][4]), cyw - int(lines[i - 1][5])))
        regs_ok = (r[0] + 256 * (r[1] & 1) == cyw % 512 and r[4] + 256 * (r[5] & 1) == cyw % 512 and
                   r[2] == cxw & 7 and r[3] == (cxw >> 3) & 63 and r[6] == cxw & 7 and r[7] == (cxw >> 3) & 63)
        tmpw = cxw                                           # (tmpw is a scratch word at the blank: layer B's x is camxw)
        bad_reg += not regs_ok
        nb = [0, 0]
        for lay, x, off in ((0, cxw, 0), (1, tmpw, 160)):
            rows = blob[(2 * i + lay) * ROWB:(2 * i + lay + 1) * ROWB].view("<u2").reshape(28, 64)
            yreg = (r[0] + 256 * (r[1] & 1)) if lay == 0 else (r[4] + 256 * (r[5] & 1))
            r0 = yreg >> 3                                   # the blob's row 0: name row r0
            for wr in range(cyw >> 3, ((cyw + 211) >> 3) + 1):
                kk = (wr - r0) % 64
                if kk >= 28:
                    nb[lay] += 33
                    continue
                for wc in range(x >> 3, ((x + 255) >> 3) + 1):
                    shown += 1
                    want = cols[off + wc - 32][wr % 64] if 32 <= wc < 192 else None
                    if want is not None and rows[kk][wc % 64] != want:
                        nb[lay] += 1
        bad_a += nb[0]
        bad_b += nb[1]
        if nb[0] or nb[1] or not regs_ok:
            worst.append((nb[0] + nb[1], k, n, cxw, cyw, nb, regs_ok))
            if first_bad is None:
                first_bad = (k, n, cxw, cyw, nb, regs_ok, r)
    worst.sort(reverse=True)
    print(f"pictures {len(lines)}, name entries shown {shown}, wrong: layer A {bad_a}, layer B {bad_b}; registers wrong "
          f"in {bad_reg}; the blank's work since the VI: at most {ms_max:.3f} ms, {ms_over} pictures over 3.0 ms")
    for w in worst[:8]:
        print(f"  picture {w[1]} tick {w[2]} camxw {w[3]} camyw {w[4]}: A {w[5][0]} B {w[5][1]} regs {'ok' if w[6] else 'WRONG'}")
    if slow:
        slow.sort(reverse=True)
        cross = sum(1 for _, _, _, dx, _ in slow if dx)
        print(f"  over 3.0 ms: {len(slow)} pictures, {cross} of them after an x move; the slowest:",
              ", ".join(f"{ms:.2f} ms (picture {k}, tick {n}, dx {dx}, dy {dy})" for ms, k, n, dx, dy in slow[:5]))
    if first_bad:
        print("  first:", first_bad)
    ys = sorted({int(f[5]) for f in lines})
    xs = sorted({int(f[4]) for f in lines})
    print(f"  camxw {xs[0]}-{xs[-1]}, camyw {ys[0]}-{ys[-1]} ({len(ys)} values): the way down included" if ys[-1] > ys[0]
          else "  camyw never moved")
    if len(a) > 3:
        M = {}
        for ln in open(a[3]):
            m = re.match(r"T (\d+) .*\| cam (\d+) (\d+) ", ln)
            if m:
                M[int(m.group(1))] = (int(m.group(2)), int(m.group(3)))
        same = diff = 0
        for f in lines:
            n, cxw, cyw = int(f[3]), int(f[4]), int(f[5])
            if n in M:
                if M[n] == (cxw, cyw - 36):
                    same += 1
                else:
                    diff += 1
        print(f"  beside MAME m2n by tick: the window at the arcade's (cam x, cam y) in {same} pictures, elsewhere in {diff}")
    print(f"m2e_wincheck: {bad_a + bad_b} wrong name entries shown, {bad_reg} pictures with wrong scroll registers")
    return 1 if bad_a + bad_b + bad_reg else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
