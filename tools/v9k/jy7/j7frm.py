#!/usr/bin/env python3
"""Every frame of a run's bursts against its pictures (step jy7).

    j7frm.py RUNDIR NAME ... [--v]        bursts OUT/NAME.jyb (tools/v9k/jy7/j7.tcl, ::j7_bursts) of a run that kept every picture (::j7_every 1)

A frame is right when it shows a whole picture: the V9990's memory and registers at its first line and at its last one give the same
entry (bank x 16 + pen) at every pixel, and that is what the memory dumped for one of the run's pictures gives; the pictures come in
their order, none shown twice with another between. tools/v9k/jy7/j7cmp.py holds the pictures against the model; together: every frame
of the stretch is the model's. The palette at each line is held against the one the frames show most at that line.
"""
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy4"))
import fastp1 as F  # noqa: E402


def key(vram, regs):
    out, _ = F.Pic(vram).index(regs)
    return out.astype(np.uint8)


def frames(path):
    """fastp1.burst, a frame at a time (a frame's memory is half a megabyte, twice)."""
    v = cur = None
    with open(path, "rb") as f:
        while True:
            h = f.read(17)
            if len(h) < 17:
                return
            k, t, line, n = struct.unpack("<cdii", h)
            d = f.read(n)
            if k == b"R":
                if line == 0:
                    cur = {"t": t, "segs": [], "v0": None, "v1": None}
                cur["segs"].append((line, d[:64], d[64:]))
            elif k == b"V":
                if n:
                    v = np.frombuffer(zlib.decompress(d), np.uint8)
                cur["v0" if line == 0 else "v1"] = v
                if line:
                    yield cur


def main(argv):
    run = Path(argv[1])
    verb = "--v" in argv
    names = [a for a in argv[2:] if not a.startswith("--")]
    files = sorted(run.glob("p*.v9vram"))
    pics = []
    for f in files:
        r = np.array([int(x) for x in f.with_suffix(".v9regs").read_text().split()], np.int64)
        pics.append(key(np.frombuffer(f.read_bytes(), np.uint8), r))
    num = [int(f.stem[1:]) for f in files]
    tot = wrong = 0
    for name in names:
        n = 0
        at, seen, torn, lost = None, Counter(), [], []
        pal = [Counter() for _ in range(212)]
        lines = []
        for i, x in enumerate(frames(run / f"{name}.jyb")):
            n += 1
            r = np.frombuffer(bytes(x["segs"][0][1]), np.uint8).astype(np.int64)
            a = key(x["v0"], r)
            if x["v1"] is not x["v0"]:
                e = np.frombuffer(bytes(x["segs"][-1][1]), np.uint8).astype(np.int64).copy()
                b = key(x["v1"], e)
                if (a != b).any():
                    torn.append((i, int((a != b).sum())))
            if at is not None and (pics[at] == a).all():
                pass
            else:
                j = 0 if at is None else at + 1
                while j < len(pics) and not (pics[j] == a).all():
                    j += 1
                if j == len(pics):
                    lost.append(i)
                else:
                    if at is not None and j > at + 1 and any((pics[k] != pics[at]).any() for k in range(at + 1, j)):
                        lost.append(-num[j])
                    at = j
            if at is not None:
                seen[num[at]] += 1
            c = 0
            row = []
            s = x["segs"]
            for y in range(212):
                while c + 1 < len(s) and s[c + 1][0] <= y:
                    c += 1
                row.append(bytes(s[c][2]))
            for y in range(212):
                pal[y][row[y]] += 1
            lines.append(row)
            tot += 1
        std = [p.most_common(1)[0][0] for p in pal]
        odd = [(i, [y for y in range(212) if row[y] != std[y]]) for i, row in enumerate(lines)]
        odd = [(i, len(y), y[0]) for i, y in odd if y]
        wrong += len(torn) + len(lost)
        print(f"{name}: {n} frames, {len(seen)} pictures (p{min(seen, default=0)}-p{max(seen, default=0)}); frames that change under the beam {torn[:8]}; "
              f"frames that are no picture, or pictures left out (-) {lost[:8]}; frames with another palette on some line {len(odd)} {odd[:6]}")
        if verb:
            print("   frames a picture:", dict(Counter(seen.values())))
    print(f"{tot} frames, {wrong} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
