#!/usr/bin/env python3
"""r8band.py PREFIX [MODE...] [--opl 0|1] [--drift D] [--slow P] (oc2b, 2026-12-23): how late round 8's bottom band writes its colours, and how late it may.

The band (msx/v9k/v9r.asm bandw, from the line interrupt of V9_BL_LOW on) writes an entry in each line's blank. An interrupt of the V9958 (the tick, the music, a sound effect's ring)
that comes right before the line's own holds it back, and every entry of the band with it. The course is played in the small machine (tools/v9k/sim) while the two chips' frames slip past
one another by D lines a tick, so that the V9958's interrupts come at every place of the V9990's frame; at every write the line is taken. Prints for each stretch how many bands' last
entry went out how many lines late, and the lines that each stretch has to spare (its runs, r8low.json, against the first line that shows each pen). Exit 1 when a band was later."""
import argparse
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("sim", "oc2", "oc3")]
from machine import Build, Machine, enter  # noqa: E402
from r8pilot import Course8  # noqa: E402

LINE = 183                                                      # V9_BL_LOW: the first entry goes out in the blank behind it


def spare(folder=HERE.parents[2] / "build/v9k/r8"):
    """{stretch: the least lines between a write and the first line that shows its colour}"""
    import oc3com  # noqa: F401  (the other steps' folders)
    import jy3_hud
    out = {}
    for name, q in json.loads((Path(folder) / "r8low.json").read_text()).items():
        at = {(b, e): LINE + 1 + k for k, (b, e, _) in enumerate(q["writes"])}
        out[name] = min(jy3_hud.FIRST[int(p)] - at[tuple(v)] for p, v in q["ent"].items() if int(p) in jy3_hud.FIRST and tuple(v) in at)
    return out


def bands(prefix, mode, opl=0, drift=0.37, noise=0, slow=0):
    """{"F" or "G": Counter: how many lines late a band's last entry went out}, and the machine"""
    b = Build(prefix)
    S = b.far(50)
    assert S["V9_BL_LOW"] == LINE
    m = Machine(b, opl, noise=noise, slow=slow)
    m.run(until=8.0)
    enter(m, 8)
    at = S["r0_bwln"] + 28                                      # bw_w2: the line's end has come
    out = collections.defaultdict(collections.Counter)

    def entry(m):
        hl, line, run = m.L.m_get(m.m, 12), m.L.m_get(m.m, 6), m.peek(S["MP_SWO"] + 1, 2)                       # (LOW's run of this picture)
        k, i = 0, run + 1
        for _ in range(m.peek(run) & 31):                       # (the runs: R#14, bytes, data)
            n = m.peek(i + 1)
            if i + 2 <= hl < i + 2 + n:
                k += (hl - i - 2) // 3
                if hl == i + 2 + n - 3 and _ == m.peek(run) - 1:
                    out["G" if m.peek(S["M4_AR"]) else "F"][line - LINE - k] += 1
                return False
            k, i = k + n // 3, i + 2 + n
        return False
    m.stop_at(at, None, entry)
    c = Course8(m, mode, fill=True)
    step = c.step

    def tick():
        assert m.peek(at) == 0x3E, "msx/v9k/v9r.asm: bw_w2 is not 28 bytes behind bw_ln"
        m.L.m_shift(m.m, 0, int(drift * 2736))
        return step()
    c.step = tick
    c.play()
    return out, m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="*", default=["die_boss"])
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.37)
    ap.add_argument("--slow", type=int, default=0)
    z = ap.parse_args()
    may, bad = spare(), False
    print("lines to spare:", may)
    for mode in z.modes:
        out, m = bands(z.prefix, mode, z.opl, z.drift, slow=z.slow)
        for what, n in sorted(out.items()):
            print(f"{mode}, {'with' if z.opl else 'without'} an OPL4, {what}: {sum(n.values())} bands, late by lines: {dict(sorted(n.items()))}")
            bad |= max(n) > min(may[k] for k in may if k[0] == what)
        if m.notes():
            print("  notes:", m.notes())
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
