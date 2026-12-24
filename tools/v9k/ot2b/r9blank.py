#!/usr/bin/env python3
"""r9blank.py PREFIX [MODE...] [--opl 0|1] [--drift D] [--slow P] [--only blank|band] (ot2b, 2026-12-24): round 9's two races with the V9990's beam, at their worst.

blank: on which line the blank's work is over (the scroll, the sprites' table, then the queue of names: the ring's rows, the beams, the spike, the lifts' cages, the front's and the fight's
names), by the bytes that the queue held (tools/v9k/oc2b/r8blank.py); with --slow on a processor so many per cent slower. The next picture's first line comes on 262.
band: how late the bottom band writes its colours, and how late it may (tools/v9k/oc2b/r8band.py).
MODE: a course of tools/v9k/ot2/r9pilot.py, or rowN, looseN, dropN (r9walk.py). The two chips' frames slip past one another by D lines a tick, so that the V9958's interrupts come at every
place of the V9990's frame. Exit 1 when a band came too late, or a blank's work ended behind line 261."""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ot2"), str(HERE.parent / "oc2b"), str(HERE.parent / "sim")]
import machine  # noqa: E402
import r8band  # noqa: E402
import r8blank  # noqa: E402
import r9walk  # noqa: E402
from r9pilot import Course9  # noqa: E402


class Build(machine.Build):
    """round 9's page 0 where the two tools ask for round 8's"""
    def far(self, n):
        return super().far(54 if n == 50 else n)


SLOW = [0]


def course(m, mode, fill=True):
    m.L.m_set(m.m, 12, SLOW[0])                                 # (--slow: the processor by so many per cent)
    return (r9walk.PILOT(mode) if mode.startswith(("loose", "row", "drop")) else Course9)(m, mode, fill=fill)


for w in (r8band, r8blank):
    w.Build, w.Course8, w.enter = Build, course, lambda m, n: machine.enter(m, 9)


def spare(folder=HERE.parents[2] / "build/v9k/r9"):
    """{stretch: the least lines between a write and the first line that shows its colour}"""
    r8band.spare()                                              # (it brings the folders of jy3_hud.py)
    import jy3_hud
    out = {}
    for name, q in json.loads((Path(folder) / "r9low.json").read_text()).items():
        at = {(b, e): r8band.LINE + 1 + k for k, (b, e, _) in enumerate(q["writes"])}
        out[name] = min(jy3_hud.FIRST[int(p)] - at[tuple(v)] for p, v in q["ent"].items() if int(p) in jy3_hud.FIRST and tuple(v) in at)
    return out


def line(v):
    return v if v >= 200 else v + 262


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix")
    ap.add_argument("modes", nargs="*", default=["lifts"])
    ap.add_argument("--opl", type=int, default=0)
    ap.add_argument("--drift", type=float, default=0.37)
    ap.add_argument("--slow", type=int, default=0)
    ap.add_argument("--only", choices=("blank", "band"))
    z = ap.parse_args()
    bad, may, SLOW[0] = False, spare(), z.slow
    print("the bottom band's lines to spare:", may)
    for mode in z.modes:
        head = f"{mode}, {'with' if z.opl else 'without'} an OPL4"
        if z.only != "band":
            out, m = r8blank.ends(z.prefix, mode, z.opl, z.drift)
            late = {n: max(map(line, out[n])) for n in out}
            most = max(late, key=late.get)
            print(f"{head}: {sum(sum(q.values()) for q in out.values())} blanks, over at the latest on line {late[most]} ({most} bytes in the queue); the fullest queue {max(out)} bytes, over on "
                  f"{late[max(out)]}" + (f"; notes {m.notes()}" if m.notes() else ""))
            bad |= late[most] > 261
        if z.only != "blank":
            out, m = r8band.bands(z.prefix, mode, z.opl, z.drift, slow=z.slow)
            for what, n in sorted(out.items()):
                print(f"{head}, stretch {what}: {sum(n.values())} bands, late by lines: {dict(sorted(n.items()))}" + (f"; notes {m.notes()}" if m.notes() else ""))
                bad |= max(n) > min(may[k] for k in may if k[0] == what)
        sys.stdout.flush()
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
