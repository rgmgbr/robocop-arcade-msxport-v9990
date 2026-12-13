#!/usr/bin/env python3
"""tools/v9k/m2j4/m2j4_swtick.py (m2j4, 2026-12-13): m2k4_sw's stretch switches by frames a logic tick.

    m2j4_swtick.py LABEL COURSE PROBE [LABEL COURSE PROBE ...]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (k4i_pics.txt: "t tick most line" at each picture's end);
PROBE: tools/v9k/m2k4/m2k4_probe.tcl's log ("W 0E29|0E6B t": LOW's run switched). tools/v9k/m2k4/m2k4_sw.py compares
a switch picture's frames with its ten neighbours', so its verdict moves with how many logic ticks each picture carries
(m2j4: switch 2 "held" on the final build with 3 ticks a neighbour, not on b03cf070 with 4). This prints, for each
switch, the switch picture's frames a tick and its tick count against the neighbours' most frames a tick and their
tick counts."""
import sys

FR = 1 / 59.94


def main(argv):
    if len(argv) < 3 or len(argv) % 3:
        print(__doc__)
        return 2
    for lab, c, p in zip(argv[0::3], argv[1::3], argv[2::3]):
        pics = [(float(ln.split()[0]), int(ln.split()[1])) for ln in open(f"{c}/k4i_pics.txt") if ln.strip()]
        ws = [float(e.split()[2]) for e in open(p) if e.startswith("W ") and e.split()[1] in ("0E29", "0E6B")]
        out = []
        for k, w in enumerate(ws):
            i = max(j for j in range(len(pics)) if pics[j][0] < w)

            def fpt(j):
                dt, dn = (pics[j][0] - pics[j - 1][0]) / FR, pics[j][1] - pics[j - 1][1]
                return (dt / dn if dn else None), dn
            sw, nsw = fpt(i)
            nb = [fpt(j) for j in range(i - 5, i + 6) if j != i and 1 <= j < len(pics)]
            nbv = [v for v, _ in nb if v is not None]
            out.append(f"switch {k + 1}: {sw:.2f} frames a tick ({nsw} ticks) against the neighbours' most "
                       f"{max(nbv):.2f} (ticks {[n for _, n in nb]})")
        print(f"{lab}: " + "; ".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
