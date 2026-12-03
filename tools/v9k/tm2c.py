#!/usr/bin/env python3
"""tools/v9k/tm2c.tcl's runs compared (TM2C, 2026-12-02): two builds' V9990 pictures at the same moments.

    tm2c.py OUT BASE NEW [SHEET.png]

For each dump OUT/BASE/dTTT.T that OUT/NEW also has: both rendered as openMSX 22 shows them (tools/v9990screen.py,
the play's raster bands included) and compared pixel for pixel; the logs' lines that time the flow (READY, PLAY),
the pace (PACE) and the state samples (S) side by side (GAMEOVER's and later lines differ with the forced death's
moment, which the play's random word decides: the dumps gT after it are timed from GAMEOVER). SHEET.png: NEW's pictures, one in four,
at half size, eight a row (which screens the run passed through). Exit 1 when a picture differs or a dump is missing."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import v9990screen as V  # noqa: E402


def dumps(d):
    return sorted(f[:-7] for f in os.listdir(d) if f.endswith(".v9vram"))


def log(path):
    out = []
    for line in open(path):
        w = line.split()
        if w and w[0] in ("READY", "PLAY", "PACE", "S", "MISS"):
            out.append(line.rstrip())
    return out


def main(argv):
    out, base, new = argv[:3]
    a, b = dumps(os.path.join(out, base)), dumps(os.path.join(out, new))
    missing = sorted(set(a) ^ set(b))
    same, diff, modes, sheet = 0, [], {}, []
    for i, n in enumerate(sorted(set(a) & set(b))):
        pa, _ = V.render(V.load(os.path.join(out, base, n)))
        pb, _ = V.render(V.load(os.path.join(out, new, n)))
        r = V.load(os.path.join(out, new, n)).regs
        m = f"{r[6]:02X}" if r[8] & 0x80 else "off"
        modes[m] = modes.get(m, 0) + 1
        if pa == pb:
            same += 1
        else:
            px = sum(1 for ra, rb in zip(pa, pb) for ca, cb in zip(ra, rb) if ca != cb)
            diff.append(f"{n} ({px} pixels)")
        if i % 4 == 0:
            sheet.append([row[::2] for row in pb[::2]])
    print(f"{base} vs {new}: {same} pictures identical, {len(diff)} differ, {len(missing)} dumps in one run only;"
          f" R#6 (display on) {modes}")
    for d in diff[:20]:
        print(f"  differs: {d}")
    for m in missing[:20]:
        print(f"  only one run: {m}")
    la, lb = log(os.path.join(out, base + ".txt")), log(os.path.join(out, new + ".txt"))
    for x, y in zip(la, lb):
        print(f"  {'=' if x == y else '!'} {x}" + ("" if x == y else f"\n    {y}"))
    if len(la) != len(lb):
        print(f"  ! log lines {len(la)} vs {len(lb)}")
    if len(argv) > 3 and sheet:
        h, w, k = len(sheet[0]), len(sheet[0][0]), 8
        rows = (len(sheet) + k - 1) // k
        pic = [[(8, 8, 8)] * (k * (w + 2)) for _ in range(rows * (h + 2))]
        for i, p in enumerate(sheet):
            y0, x0 = (i // k) * (h + 2), (i % k) * (w + 2)
            for y, row in enumerate(p):
                pic[y0 + y][x0:x0 + w] = row
        V.write_png(argv[3], pic)
        print(f"  sheet {argv[3]}: {len(sheet)} pictures")
    return 1 if diff or missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
