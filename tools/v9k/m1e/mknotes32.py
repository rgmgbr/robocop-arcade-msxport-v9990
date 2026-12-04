#!/usr/bin/env python3
"""M1E (2026-12-04): test ROM 32's notes, testers' page and openMSX script from test ROM 31's as published.

    mknotes32.py SRCDIR DSTDIR SHA256 [--late-close] [--late-restart]

SRCDIR holds ROBOCOP_ARCADE_V9990_test31.txt, _TESTERS.txt and robocop_v9990_test31.tcl; DSTDIR gets the test32 files.
--late-close adds the known delay of a new life's closing (BRIEF_m1e item 3).
--late-restart adds the play's late restart after each opening (M1H: 32-34 frames after the opening's last row, the
arcade's 1)."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
late = "--late-close" in sys.argv
restart = "--late-restart" in sys.argv
OLD_SHA = "ba741212b2d0bb276c4f1f206148c5ca92d12480b25a7b4df4be6c66e307cb7a"
RESTART = "after the window opens, the play starts about half a second later than in the arcade"
LATE = "when a new life starts, the screen begins to close about 0.4 s later than in the arcade"
NEW = ["the screen now closes like a window at the end of the round and when a new life starts, as in the arcade.",
       "a correction: test ROM 31's notes listed a gunman in a window early in round 1 as missing: there is none; that "
       "was the traffic light's red lamp, which the game shows."]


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
    for a, b in (("test ROM 31 (V9K TEST31)", "test ROM 32 (V9K TEST32)"), ("TEST31", "TEST32"),
                 ("ROBOCOP_ARCADE_V9990_test31", "ROBOCOP_ARCADE_V9990_test32"), ("robocop_v9990_test31", "robocop_v9990_test32"),
                 (OLD_SHA, sha), ('"31" above his lives', '"32" above his lives'), ("Test ROM 31 (on", "Test ROM 32 (on"),
                 ("the test number (31)", "the test number (32)")):
        pass
        s = s.replace(a, b)
    return s


# the notes
s = open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test31.txt")).read()
s = common(s)
# the fight's pace is accepted as it is (the user, 2026-12-03): no longer "being worked on"
fight = "about 28); being worked on;\n"
assert fight in s, fight
s = s.replace(fight, "about 28);\n")
s = s.replace("New in test ROM 31:\n", "New in test ROM 32:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW)
              + "\n\nAlso in this ROM (new in test ROM 31):\n", 1)
for gone in ("- the gunman in a window early in round 1 is not in the game yet;\n", "- the closing window at the round's end;\n"):
    assert gone in s, gone
    s = s.replace(gone, "")
if restart:
    s = s.replace("Known missing or wrong:\n", "Known missing or wrong:\n- " + RESTART + ";\n", 1)
if late:
    s = s.replace("Known missing or wrong:\n", "Known missing or wrong:\n- " + LATE + ";\n", 1)
a = "Built from main (make rom TAG=31, make test); a fresh clone of main builds the same ROM."
assert a in s
s = s.replace(a, "Built from branch m1c (make rom TAG=32, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test32.txt"), "w").write(s)
# the testers' page
s = open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test31_TESTERS.txt")).read()
s = common(s)
new = "## New in test ROM 32\n" + "\n".join(wrap(t[0].upper() + t[1:], "-", "  ") for t in NEW) + "\n"
if late:
    new += wrap("Known: " + LATE + ".", "-", "  ") + "\n"
if restart:
    new += wrap("Known: " + RESTART + ".", "-", "  ") + "\n"
s = s.replace("## New in test ROM 31\n", new + "\n## Also in this ROM (new in test ROM 31)\n", 1)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test32_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test31.tcl")).read()
s = s.replace("test31", "test32").replace("TEST31", "TEST32").replace("test ROM 31", "test ROM 32")
assert "31" not in s.replace("0x31", ""), [l for l in s.splitlines() if "31" in l]
open(os.path.join(dst, "robocop_v9990_test32.tcl"), "w").write(s)
print("written", dst)
