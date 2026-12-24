#!/usr/bin/env python3
"""winlog.py LOG... (ot5, 2026-12-24): what tools/v9k/ot5/winview.tcl wrote in openMSX: for each round the windows' changes of layer A's view that came with the display on, and how many lines behind
the V9990's frame interrupt. A frame is 262 lines; the interrupt comes at line 212 and the frame begins at 234 (docs/HW_V9990.md rule 8), so a change is right up to 22 lines behind it. The
interrupt's own moment is the earliest that the frame routine was ever seen, frame for frame. The play's own changes (from page 0's code) are counted apart. Exit 1: a window's is later."""
import collections
import sys


def read(path):
    out, now = [], None
    for ln in open(path):
        q = ln.split()
        if q[0] == "r":
            now = {"round": int(q[1]), "v": [], "w": [], "d": 0, "o": 0}
            out.append(now)
        elif q[0] == "v":
            now["v"].append(float(q[1]))
        elif q[0] == "w":
            now["w"].append((float(q[1]), int(q[2], 16), int(q[3]), int(q[4])))
        elif q[0] in ("d", "o"):
            now[q[0]] += 1
    return out


def behind(v, w):
    """lines from the frame interrupt to each time of W, by the frame routine's times V: the twelve frames to either side say when the interrupt comes, the earliest of them (the routine may come
    late itself, behind a run with the interrupts off)"""
    import numpy as np
    v, out = np.array(v), []
    for t in w:
        d = t - v[np.abs(v - t) < 0.208]
        step = -np.median(np.diff(d))
        out.append(float((d - np.round(d / step) * step).max() / step * 262))
    return out


def main():
    bad = 0
    for path in sys.argv[1:]:
        for q in read(path):
            win = [w for w in q["w"] if w[3] and (0xA000 <= w[1] < 0xC000 or 0x1C20 <= w[1] < 0x1C48)]      # (the front's code runs above C000h, the play's below 1C00h)
            at = behind(q["v"], [w[0] for w in win]) if win else []
            late = [round(float(x), 1) for x in at if x > 22]
            off = collections.Counter("off" if not w[3] else "the play's, the front's" for w in q["w"] if w not in win)
            print(f"{path.split('/')[-1]}: round {q['round']}: {q['d']} lives lost, the front again {q['o']}; {len(win)} changes with the display on, at most {max(at, default=0):.2f} lines behind the "
                  f"interrupt, by {'the interrupt' if all(w[1] < 0x4000 for w in win) else 'the program'}; later than line 234: {len(late)} {late[:6]}; P#5's VR 0 at {sum(not w[2] for w in win)}; others {dict(off)}")
            bad += len(late)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
