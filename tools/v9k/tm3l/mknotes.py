#!/usr/bin/env python3
"""TM3L: test ROM 31's notes from test ROM 30's as sent. mknotes.py SRC_DIR DST_DIR SHA256 BLINK(0|1)"""
import sys, os
src, dst, sha, blink = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
OLD = "989b84cc36d11441617f0addc63e2be2e030f3e84d0af817a4363d2de3ae75da"
NEW_TXT = ("- the title, the attract, the story, the high-score table and the name entry are now drawn in the same V9990 mode\n"
           "  as the play; the game no longer reads the V9990's memory after its start-up check, and the V9990 no longer\n"
           "  changes mode. They should look exactly as in test ROM 30.\n")
NEW_TST = ("- The title, the attract, the story, the high-score table and the name entry are now drawn in the same V9990 mode\n"
           "  as the play: the game no longer reads the V9990's memory after its start-up check, and the V9990 no longer\n"
           "  changes mode. They should look exactly as in test ROM 30.\n"
           "- If any of them looks different from test ROM 30 (wrong colours, pieces of other pictures, a black or flickering\n"
           "  screen), please report it, with the machine and the V9990 cartridge you use.\n")
BLINK_TXT = ("- the name entry: the blinking colours of the name being typed change one picture (a sixtieth of a second) late,\n"
             "  twice, at the entry's start (as in the arcade otherwise);\n")
def rd(n): return open(os.path.join(src, n), encoding="utf-8").read()
def wr(n, s): open(os.path.join(dst, n), "w", encoding="utf-8").write(s)
def common(s):
    s = s.replace(OLD, sha).replace("ROBOCOP_ARCADE_V9990_test30", "ROBOCOP_ARCADE_V9990_test31")
    s = s.replace("robocop_v9990_test30.tcl", "robocop_v9990_test31.tcl").replace("TEST30", "TEST31")
    return s
t = common(rd("ROBOCOP_ARCADE_V9990_test30.txt"))
for a, b in [("test ROM 30 (V9K TEST31)", "test ROM 31 (V9K TEST31)"), ('shows as "30" above', 'shows as "31" above'),
             ("New in test ROM 30:\n", "New in test ROM 31:\n" + NEW_TXT + "\nAlso in this ROM (new in test ROM 30):\n"),
             ("Built by step C2 (make rom TAG=30 and make test in its clone); a fresh clone of main builds the same ROM.",
              "Built by step TM3L (make rom TAG=31 and make test in its clone).")]:
    assert t.count(a) == 1, a; t = t.replace(a, b)
if blink:
    a = "Known missing or wrong:\n"; assert t.count(a) == 1; t = t.replace(a, a + BLINK_TXT)
wr("ROBOCOP_ARCADE_V9990_test31.txt", t)
u = common(rd("ROBOCOP_ARCADE_V9990_test30_TESTERS.txt"))
for a, b in [("Test ROM 30 (on the turbo R's screen", "Test ROM 31 (on the turbo R's screen"),
             ("## New in test ROM 30\n", "## New in test ROM 31\n" + NEW_TST + (
                 "- Known: the blinking colours of the name being typed in the name entry change one picture late, twice, at\n"
                 "  the entry's start.\n" if blink else "") + "\n## Also in this ROM (new in test ROM 30)\n"),
             ("- the test number (30);", "- the test number (31);")]:
    assert u.count(a) == 1, a; u = u.replace(a, b)
wr("ROBOCOP_ARCADE_V9990_test31_TESTERS.txt", u)
v = common(rd("robocop_v9990_test30.tcl")).replace("test ROM 30 (V9K TEST31)", "test ROM 31 (V9K TEST31)")
assert "test30" not in v and "30" not in v.replace("31", ""); wr("robocop_v9990_test31.tcl", v)
for n, s in [("txt", t), ("TESTERS", u), ("tcl", v)]:
    assert "test30" not in s.replace("test ROM 30", ""), n
print("notes ok")
