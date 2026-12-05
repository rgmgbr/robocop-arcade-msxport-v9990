#!/usr/bin/env python3
"""YM2 (2026-12-05): test ROM 35's notes, testers' page and openMSX script from test ROM 34's as sent.

    mknotes35.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test34.txt, _TESTERS.txt and robocop_v9990_test34.tcl; DSTDIR gets the test35 files.
Test ROM 34's "New in test ROM 34" becomes "Also in this ROM (new in test ROM 34)", above test ROM 33's; everything
else stays as in test ROM 34's notes, "Known missing or wrong" included; built from ym2."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1"
NEW = ["the story's pictures (after START): their drawing now follows the V9990 manual's rule for Yamaha's chip, "
       "where each drawing command may write only the picture layer it is meant for. On a turbo R with Yamaha's "
       "V9990, test ROM 34 showed them as white rectangles;",
       "if a picture still comes out white or blank on a Yamaha chip, please report it, with a photo of the screen;",
       "nothing else should look or sound different from test ROM 34."]
ALSO = "new in test ROM 34"
# (the main thread, 2026-12-05) the ledger's proposal after the first tester's video of test ROM 34, and the hiss
# reported with test ROM 34 on Yamaha's chip and an OPL4 (not found yet)
FPGA = ("on FPGA V9990 boards whose tiny9990 core predates its authors' fix of a palette fault (the "
        "MSX-V9990-WonderTang core's version 0.5), the border and some backgrounds come out blue and a few colours are "
        "wrong: that is the board's core, not the game, and an updated core is the remedy")
HISS = ("with test ROM 34 a background hiss was heard during play (not in the front or the story) on one turbo R with "
        "Yamaha's V9990 and an OPL4; its cause is not found yet, and openMSX does not reproduce it")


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
    for a, b in (("test ROM 34 (V9K TEST34)", "test ROM 35 (V9K TEST35)"), ("TEST34", "TEST35"),
                 ("ROBOCOP_ARCADE_V9990_test34", "ROBOCOP_ARCADE_V9990_test35"), ("robocop_v9990_test34", "robocop_v9990_test35"),
                 (OLD_SHA, sha), ('"34" above his lives', '"35" above his lives'), ("Test ROM 34 (on", "Test ROM 35 (on"),
                 ("the test number (34)", "the test number (35)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test34.txt")).read())
s = once(s, "New in test ROM 34:\n", "New in test ROM 35:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW)
         + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch fz1 (make rom TAG=34, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch ym2 (make rom TAG=35, make test); a fresh clone of the branch builds the same ROM.")
s = once(s, "- after the end of round 1 the game starts round 1 again",
         wrap(FPGA + ";", "-", "  ") + "\n" + wrap(HISS + ";", "-", "  ") + "\n"
         + "- after the end of round 1 the game starts round 1 again")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test35.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test34_TESTERS.txt")).read())
new = "## New in test ROM 35\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 34\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = once(s, "only test ROM 20 has been tried so far, and your reports on it led to most of the changes below. Thank you.",
         "only test ROMs 20, 31 and 34 have been tried so far, and your reports led to most of the changes below. Thank you.")
s = once(s, "interrupt lines to the MSX).\n",
         "interrupt lines to the MSX).\n" + wrap(FPGA[0].upper() + FPGA[1:] + ".", "  ", "  ") + "\n")
s = once(s, "at a good level? Any missing voice, noise or stuck note?\n",
         "at a good level? Any missing voice, noise or stuck note?\n"
         + wrap("Known: " + HISS + ". If you hear it, please say whether it is there without the OPL4 too.", "  ", "  ")
         + "\n")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test35_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test34.tcl")).read()
s = s.replace("test34", "test35").replace("TEST34", "TEST35").replace("test ROM 34", "test ROM 35")
assert not any(x in s for x in ("test34", "TEST34", "ROM 34")), s
open(os.path.join(dst, "robocop_v9990_test35.tcl"), "w").write(s)
for f in ("ROBOCOP_ARCADE_V9990_test35.txt", "ROBOCOP_ARCADE_V9990_test35_TESTERS.txt", "robocop_v9990_test35.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        if "34" in ln and "0x34" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst)
