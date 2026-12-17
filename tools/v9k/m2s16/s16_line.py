#!/usr/bin/env python3
"""tools/v9k/m2s16/s16_line.py (m2s16, 2026-12-17): a course's pictures from tick T0 to T1, and on each the window lines
L0-L1's counts with their entries by owner (tools/v9k/m2tg2/m2tg2_17.py's blocks: the slot block of each entry's
object id), from tools/v9k/k4m/k4m_go.tcl's k4m_pics.txt.

    s16_line.py COURSE T0 T1 L0 L1"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "m2tg"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "m2tg2"))
import m2tg_over  # noqa: E402
import m2tg2_17  # noqa: E402


def main():
    d, t0, t1, l0, l1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    for line in open(os.path.join(d, "k4m_pics.txt")):
        if not line.startswith("P "):
            continue
        f = line.split("|")
        head = f[0].split()
        tick = int(head[2])
        if not t0 <= tick <= t1:
            continue
        lc = bytes.fromhex(f[1].strip())
        objt = m2tg_over.words(f[2].strip())
        ids = m2tg_over.words(f[3].strip())
        ys = [int(x) for x in f[5].split(",") if x.strip() != ""]
        out = []
        for ln in range(l0, l1 + 1):
            on = [e for e, y in enumerate(ys) if 1 <= ((ln - y) & 255) <= 16]
            comp = {}
            for e in on:
                k = max([i for i, w in enumerate(objt) if (w & 255) <= e], default=None)
                n = "HUD" if k is None else m2tg2_17.block(ids[k] if k < len(ids) else -1)[0]
                if n.startswith("XS_B2") or n in ("sl_blk", "fo_blk", "XS_BB", "shots/RoboCop", "bullets", "rider (VR_BLK)", "van", "solid"):
                    n = "%s:%04X" % (n, ids[k])
                comp[n] = comp.get(n, 0) + 1
            out.append(f"{ln}:{lc[ln]} " + ",".join(f"{k}={v}" for k, v in sorted(comp.items())))
        print(f"t {head[1]} tick {tick} | " + " | ".join(out))


if __name__ == "__main__":
    main()
