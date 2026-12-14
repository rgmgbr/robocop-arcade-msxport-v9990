#!/usr/bin/env python3
"""m2t45 (2026-12-14): a lane45.tcl session's courses in brief.

    check45.py SESSION_DIR NAME[,NAME...]

NAMES are the session's course folders in the order lane45.tcl ran them (cov.txt numbers the courses from 1). For each:
the machine, the end time, the logic ticks at the end and in its last 10 s (k4f_log.txt's S lines: time, ..., ticks),
the longest stretch without a tick after the first one, the round change's times (cov.txt: fl_go, the opening m2_open,
round 2's intro fl_d4i, a new life's closing m2_lcl), and from the change's dumps (chgN/state.txt, one line a VBL:
map, round, score, lives) the first VBL on map 2 with its score and lives, and the last line."""
import re
import sys
from pathlib import Path


def s_lines(p):
    out = []
    if not p.exists():
        return out
    for ln in p.read_text().splitlines():
        if ln.startswith("S "):
            f = ln.split()
            out.append((float(f[1]), int(f[4])))
    return out


def cov(p):
    d = {}
    if not p.exists():
        return d
    for ln in p.read_text().splitlines():
        m = re.match(r"^course (\d+) (\S+) (.*)$", ln)
        if m:
            f = m.group(3).split()
            r = {f[i]: (int(f[i + 1]), f[i + 2]) for i in range(0, len(f) - 2, 3)}
            d[int(m.group(1))] = (m.group(2), r)
    return d


def main(argv):
    sd = Path(argv[1])
    names = argv[2].split(",")
    cv = cov(sd / "cov.txt")
    for k, name in enumerate(names, 1):
        if name == "-":
            continue
        s = s_lines(sd / name / "k4f_log.txt")
        mach, r = cv.get(k, ("?", {}))
        line = f"{name:5s} course {k:2d} {mach:20s}"
        if s:
            t_end, n_end = s[-1]
            last10 = [n for t, n in s if t >= t_end - 10]
            gap, g0, prev = 0.0, None, None
            for t, n in s:
                if n == 0:
                    continue
                if prev is None or n != prev[1]:
                    prev = (t, n)
                else:
                    if t - prev[0] > gap:
                        gap, g0 = t - prev[0], prev[0]
            line += f" end {t_end:6.1f} s ticks {n_end:5d} (last 10 s +{last10[-1] - last10[0]})"
            line += f" longest tickless {gap:4.1f} s" + (f" from {g0:.1f}" if g0 is not None else "")
        ev = " ".join(f"{e} {r[e][1]}" for e in ("fl_hook", "fl_go", "fl_d4i", "m2_open", "m2_lcl", "m2_lopen", "m2_over",
                                                  "m2_eclose") if e in r and r[e][0])
        print(line + ("  | " + ev if ev else ""))
        ch = sd / f"chg{k}" / "state.txt"
        if ch.exists():
            st = [ln.split() for ln in ch.read_text().splitlines() if ln.startswith("C ")]
            m2 = next((x for x in st if x[x.index("map") + 1] == "2"), None)
            if m2:
                print(f"      chg{k}: first VBL on map 2: dump {m2[1]} t {m2[2]} score {m2[m2.index('score') + 1]} "
                      f"lives {m2[m2.index('lives') + 1]}; last: dump {st[-1][1]} t {st[-1][2]} map {st[-1][st[-1].index('map') + 1]} "
                      f"score {st[-1][st[-1].index('score') + 1]} lives {st[-1][st[-1].index('lives') + 1]}")


if __name__ == "__main__":
    main(sys.argv)
