#!/usr/bin/env python3
"""tools/v9k/m2pf2/m2pf2_logcmp.py (m2pf2, 2026-12-13): the logic's logs of two map 2 courses, line by line, but for
the times: every token with a decimal point (the emulated seconds tools/v9k/m2c/m2c_pilot.tcl prints) and the
renderer's camera word at 3911h that the lines carry beside the logic (camxw: m2c_log.txt's T lines' 11th token, the 4th
of cr5_hits.txt's L lines and of cr5_ev.txt's and k4j_ed.txt's lines: k4j_hdr's), the picture's own state.

    m2pf2_logcmp.py COURSE_A COURSE_B [LOG ...]

The logs (default): m2c_log.txt (a line a tick: T, R, C, Z, B, D ...), cr5_hits.txt, cr5_ev.txt, k4i_keys.txt,
k4j_ed.txt, m2c_lines.txt, cr2_log.txt. Prints each log's verdict (EQUAL with its lines, or its first differing line
in both, and the count of differing lines) and, for m2c_log.txt, the T lines' ticks compared. Exit 1 when any log
differs. m2c_lines.txt (a line a picture) is the pictures' log, not the logic's."""
import re
import sys

LOGS = ["m2c_log.txt", "cr5_hits.txt", "cr5_ev.txt", "k4i_keys.txt", "k4j_ed.txt", "cr2_log.txt"]
CAMXW = {"m2c_log.txt": ("T", 10), "cr5_hits.txt": ("L", 3), "cr5_ev.txt": ("", 3), "k4j_ed.txt": ("", 3)}
FLT = re.compile(r"^-?\d+\.\d+$")


def norm(ln, f):
    w = ["t" if FLT.match(x) else x for x in ln.split()]
    tag, k = CAMXW.get(f, (None, 0))
    if tag is not None and len(w) > k and (tag == "" or w[0] == tag):
        w[k] = "w"
    return " ".join(w)


def main():
    a, b = sys.argv[1], sys.argv[2]
    logs = sys.argv[3:] or LOGS
    bad = 0
    for f in logs:
        try:
            la = [norm(x, f) for x in open(f"{a}/{f}")]
            lb = [norm(x, f) for x in open(f"{b}/{f}")]
        except FileNotFoundError as e:
            print(f"{f:14s} MISSING {e.filename}")
            bad = 1
            continue
        n = min(len(la), len(lb))
        k = next((i for i in range(n) if la[i] != lb[i]), None)
        if k is None and len(la) == len(lb):
            extra = ""
            if f == "m2c_log.txt":
                t = [x for x in la if x.startswith("T ")]
                extra = f", {len(t)} ticks ({t[0].split()[1]}-{t[-1].split()[1]})" if t else ""
            print(f"{f:14s} EQUAL {len(la)} lines{extra}")
            continue
        bad = 1
        k = n if k is None else k
        nd = sum(1 for i in range(n) if la[i] != lb[i]) + abs(len(la) - len(lb))
        print(f"{f:14s} DIFFER at line {k + 1} ({len(la)} / {len(lb)} lines, {nd} differ)")
        print(f"    A: {la[k] if k < len(la) else '(end)'}")
        print(f"    B: {lb[k] if k < len(lb) else '(end)'}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
