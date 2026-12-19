#!/usr/bin/env python3
"""TIME's colour, frame by frame (jytime, 2026-12-19): the recordings of tools/v9k/jytime/clock.tcl.

    clock.py RUN      RUN/red.jyb: the clock through 0:30; RUN/over.jyb, if there: his death at 0:00 and the new life

In every frame the yellow of TIME (28, 28, 0 of 31) and its red (28, 2, 7) are counted in TIME's box (the label and the digits: x 112-143,
lines 16-31) and outside it, and the box's drawn shape is told (a letter or a digit changed). Asked of red.jyb:
- the box goes from yellow to red once and never back, whole: no frame has both colours in it;
- nothing outside the box changes between yellow and red in the frame where it does;
- the red comes with 0:29's digit, or a frame or two before it (the palette goes in at the next blank, the picture when it is done).
Asked of over.jyb: the box is red, dark or yellow, whole, and once the window opens on the new life yellow alone. Exit 1 on a fault.
"""
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "jy4"))
import fastp1 as F  # noqa: E402

YEL, RED = (28, 28, 0), (28, 2, 7)
BOX = (slice(16, 32), slice(112, 144))


def frames(path):
    """each frame's picture (212 x 256 x 3, 5 bits a channel), one at a time (fastp1.py's burst holds a whole recording in memory)"""
    v, cur = None, None
    with open(path, "rb") as f:
        while len(h := f.read(17)) == 17:
            k, _, line, n = struct.unpack("<cdii", h)
            d = f.read(n)
            if k == b"R":
                if line == 0:
                    cur = {"segs": [], "v0": None, "v1": None}
                cur["segs"].append((line, d[:64], d[64:]))
            elif k == b"V":
                v = np.frombuffer(zlib.decompress(d), np.uint8) if n else v
                if line == 0:
                    cur["v0"] = v
                else:
                    cur["v1"] = v
                    yield F.frame(cur)[0]


def look(pic):
    y, r = (pic == YEL).all(2), (pic == RED).all(2)
    out = np.ones(pic.shape[:2], bool)
    out[BOX] = False
    return {"y": int(y[BOX].sum()), "r": int(r[BOX].sum()), "shape": (y | r)[BOX].tobytes(), "oy": y & out, "or": r & out}


def red(run):
    ls = [look(p) for p in frames(run / "red.jyb")]
    both = [i for i, a in enumerate(ls) if a["y"] and a["r"]]
    none = [i for i, a in enumerate(ls) if not a["y"] and not a["r"]]
    turn = [i for i in range(1, len(ls)) if bool(ls[i]["r"]) != bool(ls[i - 1]["r"])]
    digits = [i for i in range(1, len(ls)) if ls[i]["shape"] != ls[i - 1]["shape"]]
    ok = not both and not none and len(turn) == 1 and ls[0]["y"] > 0 and ls[-1]["r"] > 0
    out = 0
    if turn:
        a, b = ls[turn[0] - 1], ls[turn[0]]
        out = int((a["oy"] & b["or"]).sum() + (a["or"] & b["oy"]).sum())
        near = [d - turn[0] for d in digits if 0 <= d - turn[0] <= 2]
        ok = ok and not out and bool(near)
        print(f"{run.name}: {len(ls)} frames: yellow ({ls[0]['y']} pixels) to frame {turn[0] - 1}, red ({ls[-1]['r']}) from {turn[0]} on; the digit "
              f"changes at {digits}; {out} pixels elsewhere between the two colours: {'right' if ok else 'WRONG'}")
    else:
        print(f"{run.name}: {len(ls)} frames, TIME never changes colour: WRONG")
    if both or none:
        print(f"  both colours in frames {both[:10]}, neither in {none[:10]}")
    return ok


def over(run):
    ls = [look(p) for p in frames(run / "over.jyb")]
    seq = ["both" if a["y"] and a["r"] else "red" if a["r"] else "yellow" if a["y"] else "dark" for a in ls]
    runs = []
    for i, k in enumerate(seq):
        if not runs or runs[-1][0] != k:
            runs.append([k, i, i])
        runs[-1][2] = i
    ok = "both" not in seq and seq[0] == "red" and seq[-1] == "yellow" and [k for k, _, _ in runs if k != "dark"] == ["red", "yellow"]
    print(f"{run.name}: his death at 0:00, {len(ls)} frames: " + ", ".join(f"{k} {a}-{b}" for k, a, b in runs) + (": right" if ok else ": WRONG"))
    return ok


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    run = Path(argv[1])
    ok = red(run)
    if (run / "over.jyb").exists():
        ok = over(run) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
