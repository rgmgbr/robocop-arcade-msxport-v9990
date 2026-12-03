#!/usr/bin/env python3
"""The bands' colours line by line (TM2E, 2026-12-03): each dumped picture rendered with the palette each of its lines
showed, rebuilt from tools/v9k/paltime.tcl's log, against the on-time plan and test ROM 22's design.

    palline.py OUT --bands MID,LT,CAR,LOW --design MID,LT,CAR,LOW [--late N] [--png DIR]

OUT holds paltime.txt (each P#1 byte with its value, each R#14 write) and the band dumps dTTT.T* (tools/openmsx_game.tcl
rg_dump9: the VRAM and registers at the VI's exit, the picture of the frame that follows; the palette then). For each
dump the palette is followed from its .v9pal through the frame's writes (R#14's pointer, P#1's bytes: R, G, B, then the
next entry), and each display line takes the palette in force when its picture starts (openMSX's beam: tools/v9k/
paltime.py's phase). Per-line palettes:
- actual: every write where it was made;
- plan: each band burst's k-th entry (one a line, msx/v9k/v9r.asm bandw) in force from line start + k + 1, the band on
  its line (--bands: V9_BL_MID, V9_BL_LT, V9_BL_CAR, V9_BL_LOW); the vertical blank's writes where they were made;
- design: each band's entries all in force from its line in test ROM 22 (--design: its line interrupts, MID 32, the
  light's 55, the car's line, LOW 192), where its writes went out at once;
- late N: the plan with every band N lines late (1 to --late, default 3).
The picture is rendered once to palette indices (tools/v9990screen.py render_p1), then with each palette; each variant
is compared with the plan's picture (pixels that differ, the lines). Exit 0 when every variant matches the plan in
every dump. Frames whose bands began late in the log are counted too (the actual variant covers them when a dump falls
on one).
"""
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import paltime  # noqa: E402
import v9990screen as S  # noqa: E402

UC, L, F, MCLK = paltime.UC, paltime.L, paltime.F, paltime.MCLK
PIC0 = 252 / MCLK                    # a line's picture start after the line's start (openMSX: 1,276 - 1,024 clocks)


def read_log(path):
    H, V, ev = [], [], []
    for line in open(path):
        p = line.split()
        if len(p) < 2:
            continue
        if p[0] == "H":
            H.append(float(p[1]))
        elif p[0] == "V":
            V.append(float(p[1]))
        elif p[0] == "W" and len(p) >= 5:
            ev.append((float(p[1]), 1, int(p[4])))
        elif p[0] == "P" and len(p) >= 3:
            ev.append((float(p[1]), 0, int(p[2])))
    ev.sort()
    return paltime.phase(H, L), paltime.phase(V, F), ev


def bytes_of(ev, t0, t1):
    """The P#1 bytes in [t0, t1) with the entry byte each went to (R#14's pointer: R, G, B, then the next entry)."""
    out, ptr = [], None
    for t, kind, v in ev:
        if t < t0:
            continue
        if t >= t1:
            break
        if kind == 0:
            ptr = v
            continue
        if ptr is None:
            continue                 # (a byte before any pointer in the window: none in practice)
        out.append((t, ptr, v))
        ptr = (ptr + 2) & 0xFF if ptr & 3 == 2 else (ptr + 1) & 0xFF
    return out


def line_pals(pal0, writes, n0):
    """Per display line the 64 (r, g, b): pal0 then each (effective time, pointer, value) in order."""
    pal = list(pal0)
    out, i = [], 0
    writes = sorted(writes, key=lambda w: w[0])
    for y in range(S.H):
        ty = n0 + (50 + y) * L + PIC0
        while i < len(writes) and writes[i][0] < ty:
            pal[writes[i][1]] = writes[i][2]
            i += 1
        out.append(np.array([[pal[4 * e] & 31, pal[4 * e + 1] & 31, pal[4 * e + 2] & 31] for e in range(64)], np.int16))
    return out


def main(argv):
    out = argv[1]
    bands = [int(v) for v in argv[argv.index("--bands") + 1].split(",")]
    design = [int(v) for v in argv[argv.index("--design") + 1].split(",")]
    nlate = int(argv[argv.index("--late") + 1]) if "--late" in argv else 3
    png = argv[argv.index("--png") + 1] if "--png" in argv else None
    ph, pv, ev = read_log(os.path.join(out, "paltime.txt"))
    order = sorted(range(len(bands)), key=lambda i: bands[i])
    bands, design = [bands[i] for i in order], [design[i] for i in order]
    idxpal = [[(e, 0, 0) for e in range(64)]] * S.H
    bad = 0
    late_frames = 0
    dumps = sorted(p[:-3] for p in glob.glob(os.path.join(out, "d*.v9")))
    for prefix in dumps:
        d = S.load(prefix)
        T = float(open(prefix + ".v9").read().split()[1])
        n = int((T - pv) // F)
        n0 = pv + n * F
        if T - n0 > 50 * L:
            print(f"{os.path.basename(prefix)}: the VI's work ends past the display's start ({(T - n0) / L:.1f} lines): skipped")
            continue
        if not d.regs[8] & 0x80 or d.regs[6] & 0xC0:
            continue                 # (the display off, or a bitmap mode: no bands)
        pal0 = [int(v) for v in open(prefix + ".v9pal").read().split()]
        wr = bytes_of(ev, T, n0 + F)
        # the bursts: writes on the display's lines (not the vertical blank), lines at most 2 apart
        blank, bursts, prev = [], [], None
        for t, ptr, v in wr:
            k = int((t - n0) // L)
            if 15 <= k <= 35 or k >= 262:
                blank.append((t, ptr, v))
                continue
            kb = int((t - n0 - paltime.PEND) // L)          # the blank after line kb's picture
            dl = kb - 50 if kb >= 50 else 212 + kb
            if prev is None or not 0 <= dl - prev <= 2:
                start = max((b for b in bands if b <= dl), default=None)
                bursts.append([start, dl, []])
            bursts[-1][2].append((t, ptr, v))
            prev = dl
        late = max([dl - s for s, dl, _ in bursts if s is not None], default=0)
        late_frames += late > 0

        def at(line):
            return n0 + (50 + line) * L + PIC0 - 1e-9
        plan, des, lat = list(blank), list(blank), {k: list(blank) for k in range(1, nlate + 1)}
        for s, _dl, ws in bursts:
            if s is None:
                plan += ws
                des += ws
                for k in lat:
                    lat[k] += ws
                continue
            dz = design[bands.index(s)]
            for j, (t, ptr, v) in enumerate(ws):
                plan.append((at(s + j // 3 + 1), ptr, v))
                des.append((at(dz), ptr, v))
                for k in lat:
                    lat[k].append((at(s + k + j // 3 + 1), ptr, v))
        idx = np.array([[c[0] for c in row] for row in S.render_p1(d, idxpal)], np.int16)
        rows = np.arange(S.H)[:, None]

        def pic(writes):
            lp = np.stack(line_pals(pal0, writes, n0))          # [line][entry][rgb]
            return lp[rows, idx]
        ref = pic(plan)
        res = []
        for name, w in [("actual", wr), ("design", des)] + [(f"late{k}", lat[k]) for k in lat]:
            diff = (pic(w) != ref).any(2)
            nd = int(diff.sum())
            bad += nd > 0
            ys = np.nonzero(diff.any(1))[0]
            res.append(f"{name} {nd}" + (f" (lines {ys.min()}-{ys.max()}, {len(ys)})" if nd else ""))
        if png:
            os.makedirs(png, exist_ok=True)
            S.write_png(os.path.join(png, os.path.basename(prefix) + "_plan.png"), ref.tolist())
        print(f"{os.path.basename(prefix)}: bursts {[(s, dl - s if s is not None else None) for s, dl, _ in bursts]}; "
              f"pixels off the plan's picture: " + ", ".join(res))
    print(f"palline: {len(dumps)} dumps, {late_frames} with a band late; "
          f"{'every variant matches the plan' if not bad else f'{bad} variant(s) DIFFER'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
