#!/usr/bin/env python3
"""FZ1 (2026-12-04): test ROM 34's notes, testers' page and openMSX script from test ROM 33's as sent.

    mknotes34.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test33.txt, _TESTERS.txt and robocop_v9990_test33.tcl; DSTDIR gets the test34 files.
Test ROM 33's "New in test ROM 33" becomes "Also in this ROM (new in test ROM 33, which was not published)", above
test ROM 32's; everything else stays as in test ROM 33's notes, "Known missing or wrong" included; built from fz1."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "c59bcb92f646e9d55d4fe814662043e96ed18b25361be5d127ddb98d78833c9f"
NEW = ["the attract no longer stops at BEST PLAYERS on some V9990 boards (it stopped a few seconds in, while the ranking "
       "was being typed). The cause: while a sound effect played, the routine that feeds it changed two bytes of the "
       "attract's interrupt routine for a moment; where the V9990's frames run at a slightly different rate from the "
       "turbo R's own video chip (as on an FPGA V9990), a V9990 interrupt could come in that moment, and the machine "
       "jumped to a wrong address. That routine is no longer touched in the attract. Also, the attract's clock now goes "
       "on from the turbo R's own video chip if the V9990's frame interrupt ever stops coming, and every wait of the "
       "attract has a time limit, so none of them can hang."]
ALSO = "new in test ROM 33, which was not published"


def wrap(text, first, rest, width=118):
    out, line = [], first
    for w in text.split():
        if len(line) + len(w) + (0 if line.endswith(" ") else 1) > width and line.strip() not in ("-", ""):
            out.append(line.rstrip())
            line = rest
        line += ("" if line.endswith(" ") else " ") + w
    out.append(line.rstrip())
    return "\n".join(out)


def common(s):
    for a, b in (("test ROM 33 (V9K TEST33)", "test ROM 34 (V9K TEST34)"), ("TEST33", "TEST34"),
                 ("ROBOCOP_ARCADE_V9990_test33", "ROBOCOP_ARCADE_V9990_test34"), ("robocop_v9990_test33", "robocop_v9990_test34"),
                 (OLD_SHA, sha), ('"33" above his lives', '"34" above his lives'), ("Test ROM 33 (on", "Test ROM 34 (on"),
                 ("the test number (33)", "the test number (34)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test33.txt")).read())
s = once(s, "New in test ROM 33:\n", "New in test ROM 34:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW)
         + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch sr1 (make rom TAG=33, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch fz1 (make rom TAG=34, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test34.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test33_TESTERS.txt")).read())
new = "## New in test ROM 34\n" + "\n".join(wrap(t[0].upper() + t[1:], "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 33\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test34_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test33.tcl")).read()
s = s.replace("test33", "test34").replace("TEST33", "TEST34").replace("test ROM 33", "test ROM 34")
assert not any(x in s for x in ("test33", "TEST33", "ROM 33")), s
open(os.path.join(dst, "robocop_v9990_test34.tcl"), "w").write(s)
for f in ("ROBOCOP_ARCADE_V9990_test34.txt", "ROBOCOP_ARCADE_V9990_test34_TESTERS.txt", "robocop_v9990_test34.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        if "33" in ln and "0x33" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst)
