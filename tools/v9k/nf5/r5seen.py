#!/usr/bin/env python3
"""r5seen.py (nf5, 2026-12-19): does anybody vanish inside the picture, or come out of nothing in it? Read from a run's log (r5p5.tcl).

Usage: r5seen.py RUN...      a line a run: its ticks; who was alive and in the window in their last tick ("gone"); who stood in the window in
                             their first ("came", the clamps apart: the arcade's pairs do); how near the window's edge the newcomers stand
                             in their first tick, those whom the gate had held and the others; records made twice; the longest wait
exit 1: somebody gone, come or made twice.

A killed one whose place takes the flying body ($02) is not gone; a doorway's thug who waits undrawn (action 254, 255) has not come yet. After a
new life the arcade clears nobody either, but its clamps let go of him and stand round him anew: the clamps' jumps are not counted.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r5log5 import CROWD, Log  # noqa: E402

CLAMP, FLYING = 0x13, 2
FLIERS = {1, 9, 0x1D, 0x2B}             # whom a deadly hit turns into a flying body
UNDRAWN = (254, 255)


def inside(t, o, m=0):
    """o in the window of the tick t (256 pixels wide, the arcade's lines 28 to 239), m pixels more on each side"""
    x = t["cx"] + 256
    return x - m < o["x"] < x + 256 + m and t["cy"] + 28 < o["y"] and o["y"] - 60 < t["cy"] + 240


def seen(lg):
    ticks = sorted(lg.T)
    gone, came, near, prev = [], [], [], {}
    for n in ticks:
        now = {o["slot"]: o for o in lg.O.get(n, []) if o["type"] in CROWD}
        for s in set(prev) | set(now):
            o, p = prev.get(s), now.get(s)
            if o and p:
                if p["type"] == o["type"] and abs(p["x"] - o["x"]) <= 24 and abs(p["y"] - o["y"]) <= 40:
                    if o["act"] in UNDRAWN and p["act"] not in UNDRAWN:
                        pass                                    # (he comes out of his door)
                    continue
                if p["type"] == FLYING and o["type"] in FLIERS and abs(p["x"] - o["x"]) < 24:
                    continue
            if o and not o["dead"] and o["type"] != CLAMP and inside(lg.T[n - 1], o):
                gone.append((n - 1, s, f"${o['type']:02X}", o["x"], o["y"]))
            if p and n > ticks[0] + 2 and p["type"] != CLAMP and p["act"] not in UNDRAWN:
                t = lg.T[n]
                if inside(t, p, -2):
                    came.append((n, s, f"${p['type']:02X}", p["x"], p["y"]))
                elif inside(t, p, 64):
                    x = t["cx"] + 256
                    near.append((max(x - p["x"], p["x"] - x - 256), n, f"${p['type']:02X}"))
        prev = now
    return gone, came, sorted(near)


def waits(lg):
    """the longest wait in the gate's list (ticks, record), the list as it changes"""
    since, best = {}, (0, None)
    for n in sorted(lg.W):
        now = {r & 127 for r in lg.W[n]}
        for r in [r for r in since if r not in now]:
            best = max(best, (n - since.pop(r), r))
        for r in now:
            since.setdefault(r, n)
    return best


def main():
    bad = 0
    for a in sys.argv[1:]:
        lg = Log(a)
        gone, came, near = seen(lg)
        made = [r[1] for r in lg.N]
        twice = sorted({r for r in made if made.count(r) > 1})
        bad += bool(gone or came or twice)
        print(f"{Path(a).name}: {len(lg.T)} ticks; gone {len(gone)} {gone[:6]}; came {len(came)} {came[:6]}; nearest newcomers {near[:3]}; "
              f"twice {twice}; records {len(set(made))}; the longest wait {waits(lg)}; errors {len(lg.err)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
