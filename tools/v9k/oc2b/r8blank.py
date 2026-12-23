#!/usr/bin/env python3
"""r8blank.py PREFIX [MODE...] [--opl 0|1] [--drift D] (oc2b, 2026-12-23): how much of the V9990's blank round 8's pictures take.

The blank (msx/v9k/v9r.asm v9_irq from its VI on) writes layer A's bank, the scene, the scroll, the sprites' table and then, by H4_VBL, the queue of names (msx/v9k/v9pic8.asm: the ring's row, the
beams and the spikes); H8_ROB is called behind it (the big robots' names: tools/v9k/oc5/fightblank.py). All of it has to be over before the next picture's first line (261 lines and the border's: line 0). The course is played in the small
machine while the two chips' frames slip past one another by D lines a tick; at H8_ROB the V9990's line is taken. Prints the lines by the bytes that the queue held, the latest of each."""
import argparse
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("sim", "oc2")]
from machine import Build, Machine, enter  # noqa: E402
from r8pilot import Course8  # noqa: E402


def ends(prefix, mode, opl=0, drift=0.37, patch=None):
    """{bytes in the queue: Counter of the line on which it had been sent}; patch: a function of the build (tests/test_oc2b.py: a wrong input)"""
    b = Build(prefix)
    if patch:
        patch(b)
    S = b.far(50)
    m = Machine(b, opl)
    m.run(until=8.0)
    enter(m, 8)
    out, held = collections.defaultdict(collections.Counter), [0]
    here = lambda: m.peek(S["H8_ROB"]) in (0xC9, 0xC3) and m.peek(S["M8_SEND"], 2) == 0xB77E                            # (the pictures' page 0, not the rules', whose code has these addresses too)  # noqa: E731

    def start(m):
        if not here():
            return False
        n = m.peek(S["m8_qp"], 2) - S["M8_NQ"]
        held[0] = n if m.peek(S["M8_NQ"]) else 0
        return False

    def end(m):
        if here():
            out[held[0]][m.L.m_get(m.m, 6)] += 1
        return False
    m.stop_at(S["M8_VBL"], None, start)
    m.stop_at(S["H8_ROB"], None, end)
    c = Course8(m, mode, fill=True)
    step = c.step

    def tick():
        m.L.m_shift(m.m, 0, int(drift * 2736))
        return step()
    c.step = tick
    c.play()
    return out, m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="*", default=["lifts"])
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.37)
    z = ap.parse_args()
    for mode in z.modes:
        out, m = ends(z.prefix, mode, z.opl, z.drift)
        late = lambda n: max((v if v >= 200 else v + 262) for v in out[n])                                        # noqa: E731
        print(f"{mode}, {'with' if z.opl else 'without'} an OPL4: the blank's work is over on line, at the latest, by the queue's bytes: " +
              ", ".join(f"{n}: {late(n)} ({sum(out[n].values())})" for n in sorted(out)) + "; the next picture begins on 262")
        if m.notes():
            print("  notes:", m.notes())


if __name__ == "__main__":
    main()
