#!/usr/bin/env python3
"""tools/v9k/m2t48/mknotes48.py (m2t48, 2026-12-17): test ROM 48's files from test ROM 47's sent files.

Usage: mknotes48.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 47's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test47.txt,
        ROBOCOP_ARCADE_V9990_test47_TESTERS.txt, robocop_v9990_test47.tcl)
  DST:  where test ROM 48's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 48's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 48 is test ROM 47 with m2dth's fixes of the four faults the user reported in test ROM 47 (round 2's start on
brown; the brown at every death on map 2; the garbage at a death in the van's fight; the one-picture glitch at every
death; with the van's copy, m2fix's suspect 3 too: the van kept at map 2's end closing) and the number 48 (make rom
TAG=48). Test ROM 47's "New" section becomes "Also in this ROM (new in test ROM 47)",
and the testers' page keeps its "Please watch" paragraph in the new section. Round 2's known list gets m2dth's two items
left (the streets' darkest brown black while the window moves; the rare late rows at an opening's end), and the general
list round 1's end closing, which m2dth measured switching mid-picture (as in test ROM 47; map 1 is closed). Same rules
as mknotes45.py to mknotes47.py: no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes46 import known_line  # noqa: E402

OLD_SHA = "b5da5c74c3ce6e60d7b6743885823a34a6babe32b8b3870d046cb522447c2260"

NEW = ["round 2's start, PLAYER 1 READY? and the window that opens on the street, is on black, as in the arcade: test "
       "ROM 47 showed it on brown;",
       "when RoboCop loses a life in round 2, the screen's closing, the dark moment after it and the window's opening "
       "are on black, as in the arcade (test ROM 47: brown); so is the closing at round 2's end, after STAGE CLEAR;",
       "when RoboCop loses a life in the van's fight, no garbage is left: the van stays whole and in its place through "
       "the closing, the opening and the play after them. Test ROM 47 left pieces of its wheels on the screen, then the "
       "van drove in again about five seconds later and showed all green when hit;",
       "at round 2's end, after STAGE CLEAR, the van stays in its place, with its bullet holes, until the screen's "
       "closing covers it: test ROM 47 took the van away about a quarter of a second after STAGE CLEAR and left its "
       "bullet holes and its rear door in the air for about 0.8 s;",
       "the glitch of one picture when RoboCop loses a life is gone: the closing's first picture (rounds 1 and 2) and "
       "the last picture of the window's opening (round 2) now change the scenery before the picture starts, where they "
       "could change it halfway through the picture (a rare case is left: see round 2's known list);",
       "the test number above his lives and on the turbo R's screen is 48;",
       "nothing else should look or sound different from test ROM 47."]

KNOWN_R1_T = ("Known: at round 1's end, after ED-209, the first picture of the screen's closing may still change the scenery "
              "halfway through the picture, a glitch of one picture (1/60 s), as in test ROM 47.")

WATCH_START = "- **Please watch on the real machines**"
VAN_GONE = "- at round 2's end, about a quarter of a second after STAGE CLEAR, the van vanishes"
VAN_GONE_T = "- At round 2's end, about a quarter of a second after STAGE CLEAR, the van vanishes"

KNOWN_BROWN = ("while the window opens at round 2's start, and while the screen closes and opens when RoboCop loses a life "
               "on its streets, the streets' darkest brown shows black (about 3 % of their pixels): the black cover takes "
               "that colour's place in the palette for that time;")
KNOWN_LATE = ("now and then, in the last picture of the window's opening after a new life in round 2, a few lines near the "
              "top of the play (1 to 7 in our runs) still show the closed screen for that one picture (1/60 s): once in 16 "
              "openings in our runs, when the machine was busier than usual in that picture;")
KNOWN_R1 = ("at round 1's end, after ED-209, the first picture of the screen's closing may still change the scenery halfway "
            "through the picture, a glitch of one picture (1/60 s), as in test ROM 47;")

KNOWN_ANCHOR = "- when RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in round 1);\n"
KNOWN_ANCHOR_T = ("- When RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in "
                  "round 1).\n")
KNOWN_R1_ANCHOR = "- when a new life starts in round 1, the screen begins to close about 0.4 s later than in the arcade;\n"

BUILT_OLD = ("Built from the public repository's main at 21a0bb1 in a fresh clone (make rom TAG=47 D4=1, make test).")


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=48 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 47 (V9K TEST47)", "test ROM 48 (V9K TEST48)"), ("TEST47", "TEST48"),
                 ("Test ROM 47 (on the turbo R's screen", "Test ROM 48 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test47", "ROBOCOP_ARCADE_V9990_test48"),
                 ("robocop_v9990_test47", "robocop_v9990_test48"), (OLD_SHA, sha),
                 ('"47" above his lives', '"48" above his lives'), ("the test number (47)", "the test number (48)")):
        s = s.replace(a, b)
    return s


def cut_bullet(s, start):
    """S without the bullet that starts with START (its continuation lines too), and that bullet's text."""
    assert s.count(start) == 1, start
    i = s.index(start)
    k = s.index("\n", i) + 1
    while s[k:k + 2] == "  ":
        k = s.index("\n", k) + 1
    return s[:i] + s[k:], s[i:k]


def main(src, dst, sha, main_sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test47.txt")).read(), sha)
    s = once(s, "New in test ROM 47:\n", "New in test ROM 48:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 47):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s, _ = cut_bullet(s, VAN_GONE)
    s = known_line(s, KNOWN_ANCHOR, KNOWN_LATE, False)
    s = known_line(s, KNOWN_ANCHOR, KNOWN_BROWN, False)
    s = known_line(s, KNOWN_R1_ANCHOR, KNOWN_R1, False)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test48.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test47_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 47\n", "## New in test ROM 48\n" + bullets(NEW, True) + "\n"
             + wrap(KNOWN_R1_T, "-", "  ") + "\n" + watch + "\n## Also in this ROM (new in test ROM 47)\n")
    s, _ = cut_bullet(s, VAN_GONE_T)
    s = known_line(s, KNOWN_ANCHOR_T, KNOWN_LATE, True)
    s = known_line(s, KNOWN_ANCHOR_T, KNOWN_BROWN, True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test48_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test47.tcl")).read()
    s = s.replace("test47", "test48").replace("TEST47", "TEST48").replace("test ROM 47", "test ROM 48").replace(
        "Test ROM 47", "Test ROM 48")
    assert not any(x in s for x in ("test47", "TEST47", "ROM 47")), s
    open(os.path.join(dst, "robocop_v9990_test48.tcl"), "w").write(s)
    # the lines test ROM 47's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test47.txt", "ROBOCOP_ARCADE_V9990_test47_TESTERS.txt", "robocop_v9990_test47.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test47", "test48").replace("TEST47", "TEST48").replace("test ROM 47", "test ROM 48").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test48.txt", "ROBOCOP_ARCADE_V9990_test48_TESTERS.txt", "robocop_v9990_test48.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "47" in ln and "0x47" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
