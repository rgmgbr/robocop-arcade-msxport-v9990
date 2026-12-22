#!/usr/bin/env python3
"""startany.py PREFIX [--from S] [--to S] [--step S] [--opl 0|1] [--phase LINES] [--out DIR] (hw63f, 2026-12-22): START at every moment of the attract. The story's four pictures, each
with its text typed, and the riot's text must be those after a START on the title, whatever stood on the screen when the key went down. PREFIX: a build with its label files.

Found with it: after START amid PRIME DIRECTIVES, BEST PLAYERS or COMMAND.COM the story's first picture had a black square of 8 x 8 dots (tests/test_hw63f.py). A press that no code reads
(BEST PLAYERS' closing, under a second) is counted, not told as a fault."""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine import Build, Machine, png, press  # noqa: E402

TITLE = 34.0                                                                # (seconds from the power-on: the title stands)


def story(m):
    """the story's four pictures, each taken at its flash (msx/far3.asm fs_flash), and the riot's text; None when START was not read"""
    f3, bank, out = m.b.far(3), m.b.g["FAR3_BANK"], []
    press(m)
    m.stop_at(f3["fs_flash"], bank)
    for _ in range(4):
        if m.run(sec=14.0) is None:
            return None
        out.append(m.picture())
        m.run(0.001)
    m.go_on(f3["fs_flash"])
    m.run(sec=3.0)
    return out + [m.picture()]


def sweep(build, moments, opl=1, phase=0):
    """[(moment, [dots unlike of the five pictures] or None, the pictures)], and the title's own five"""
    def on():
        m = Machine(build, opl=opl)
        m.run(3.0)
        if phase:
            m.shift(phase)
        return m
    m = on()
    m.run(until=TITLE)
    ref, base, out = story(m), on(), []
    if not ref:
        raise RuntimeError("no story after START on the title")
    for t in sorted(moments):
        base.run(until=t)
        p = story(base.clone())
        out.append((t, p and [int((a != b).sum()) for a, b in zip(p, ref)], p))
    return out, ref


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefix")
    ap.add_argument("--from", type=float, default=5.5, dest="a")
    ap.add_argument("--to", type=float, default=44.0, dest="z")
    ap.add_argument("--step", type=float, default=0.25)
    ap.add_argument("--opl", type=int, default=1)
    ap.add_argument("--phase", type=int, default=0)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    got, ref = sweep(Build(a.prefix), [a.a + k * a.step for k in range(int((a.z - a.a) / a.step))], a.opl, a.phase)
    bad = [g for g in got if g[1] and any(g[1])]
    where = collections.Counter(tuple(i for i, n in enumerate(k) if n) for _, k, _ in bad)
    print(f"startany: {len(got)} moments from {a.a} to {a.z} s, OPL4 {a.opl}, {a.phase} lines: {len(bad)} with a wrong picture"
          + (f" (at most {max(max(k) for _, k, _ in bad)} dots; the pictures {dict(where)}; the moments {[round(t, 2) for t, _, _ in bad][:12]})" if bad else "")
          + f", {sum(k is None for _, k, _ in got)} presses not read")
    if a.out and bad:
        a.out.mkdir(parents=True, exist_ok=True)
        t, k, p = bad[0]
        i = max(range(5), key=lambda j: k[j])
        png(a.out / f"start_{t:.2f}.png", p[i])
        png(a.out / "start_title.png", ref[i])
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
