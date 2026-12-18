#!/usr/bin/env python3
"""r5end.py (jy5, 2026-12-18): round 4's end in a run of the port: its moments, ticks and VBLs after the silence.

Usage: r5end.py LOG...   (tools/v9k/jy5/r4crowd.tcl's logs). MAME's (j4e's frames after $01, j4n's ticks): $4C 4, STAGE CLEAR and $3B
96, off 414, the man and $31 416; his frame 9 when within 48 px, RoboCop 2 px a tick to within 8, the lift, the box a tick
after it, a character a tick from the second on, 12, the hold of 33, 24, the end a tick after.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from r5log import CROWD, Log


def main(argv):
    for a in argv[1:]:
        lg = Log(a)
        print("==", lg.path.parent.name)
        ks = sorted(lg.T)
        p, n0, e0 = None, None, None
        for n in ks:
            t = lg.T[n]
            if t["ar"] and n0 is None:
                n0, e0 = n - 1, t["en"]
                print(f"  the silence's tick {n0}; energy {e0}, lives {t['lives']}, alive:",
                      [(f"${o['type']:02X}", o["slot"], o["x"], o["y"]) for o in lg.O.get(n, []) if o["type"] in CROWD | {4} and not o["dead"]])
            s = (t["ar"], t["ed"], t["st"], t["lives"], t["flow"]) + ((t["en"],) if n0 else ())
            if n0 and s != p:
                m = [(o["x"], o["y"], o["frame"], o["face"]) for o in lg.O.get(n, []) if o["slot"] == "A"]
                print(f"  +{n - n0} ticks, {t['clr']} VBLs: AR_ST {t['ar']} ED_PH {t['ed']} he {t['x']},{t['y']} st {t['st']} energy {t['en']} lives {t['lives']} man {m}")
            p = s
        print("  sounds:", [(n - n0, f"{s:02X}") for n, s in lg.S if n0 and n >= n0 - 1])
        k = [x for x in lg.K if n0 and x[0] > n0]
        print("  talk:", [(x[0] - n0,) + x[1:] for x in k[:3]], "...", [(x[0] - n0,) + x[1:] for x in k[-2:]], len(k), "changes")
        h = [n for n in ks if n0 and n > n0 and lg.T[n]["close"]]
        print("  ", lg.Q[-3:], lg.err[:2], "touching ticks", len(h))


if __name__ == "__main__":
    main(sys.argv)
