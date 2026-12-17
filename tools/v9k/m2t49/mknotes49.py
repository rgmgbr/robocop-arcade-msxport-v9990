#!/usr/bin/env python3
"""tools/v9k/m2t49/mknotes49.py (m2t49, 2026-12-17): test ROM 49's files from test ROM 48's sent files.

Usage: mknotes49.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 48's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test48.txt,
        ROBOCOP_ARCADE_V9990_test48_TESTERS.txt, robocop_v9990_test48.tcl)
  DST:  where test ROM 49's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 49's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 49 is test ROM 48 with m2dth2's fix (no rows of the closed screen left in the last picture of a round 2 opening
after a new life) and m1end's (map 1's end closing switches in the V9990's blank, the user's order of 2026-12-17), and
the number 48 -> 49. Test ROM 48's "New" section becomes "Also in this ROM (new in test ROM 48)", its "rare case is
left" pointer and its round 1 "Known:" line go (both fixed), and the known lists lose the two items fixed here; the
streets' darkest brown while the window moves stays known (m2dth2: no palette room). Same rules as mknotes45.py to
mknotes48.py: no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401

OLD_SHA = "8bb06e688184572a21e6f138b36471c76ca5c6fbf72ed81ac76d72ffd1abc004"

NEW = ["the last picture of the window's opening after a new life in round 2 no longer shows a few lines of the closed "
       "screen: test ROM 48 still showed them now and then (twice in 16 openings in our runs: a few lines near the top "
       "of the street, or 4 lines of the van's lower front in its fight);",
       "at round 1's end, after ED-209, the first picture of the screen's closing no longer changes the scenery halfway "
       "through the picture: the glitch of one picture that test ROMs 44 to 48 showed there is gone, as at a death (the "
       "closing may start 1/60 s later than in test ROM 48);",
       "after a new life in the van's fight, the play no longer loses a picture at the end of the window's opening, so it "
       "goes on 1/60 s sooner than in test ROM 48;",
       "the test number above his lives and on the turbo R's screen is 49;",
       "nothing else should look or sound different from test ROM 48."]

WATCH_START = "- **Please watch on the real machines**"
LATE = "- now and then, in the last picture of the window's opening after a new life in round 2"
LATE_T = "- Now and then, in the last picture of the window's opening after a new life in round 2"
R1 = "- at round 1's end, after ED-209, the first picture of the screen's closing may still change"
R1_T = "- Known: at round 1's end, after ED-209, the first picture of the screen's closing may still change"
GLITCH = "- the glitch of one picture when RoboCop loses a life is gone"
GLITCH_T = "- The glitch of one picture when RoboCop loses a life is gone"
RARE_OLD = "(a rare case is left: see round 2's known list)"
RARE_NEW = "(a rare case left in test ROM 48 is gone in test ROM 49)"

BUILT_OLD = "Built from the public repository's main at 52fdc13 in a fresh clone (make rom TAG=48 D4=1, make test)."


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=49 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 48 (V9K TEST48)", "test ROM 49 (V9K TEST49)"), ("TEST48", "TEST49"),
                 ("Test ROM 48 (on the turbo R's screen", "Test ROM 49 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test48", "ROBOCOP_ARCADE_V9990_test49"),
                 ("robocop_v9990_test48", "robocop_v9990_test49"), (OLD_SHA, sha),
                 ('"48" above his lives', '"49" above his lives'), ("the test number (48)", "the test number (49)")):
        s = s.replace(a, b)
    return s


def bullet_at(s, start):
    """The index and the text (its continuation lines too) of the one bullet that starts with START."""
    assert s.count(start) == 1, start
    i = s.index(start)
    k = s.index("\n", i) + 1
    while s[k:k + 2] == "  ":
        k = s.index("\n", k) + 1
    return i, s[i:k]


def cut_bullet(s, start):
    i, b = bullet_at(s, start)
    return s[:i] + s[i + len(b):], b


def rewrite_bullet(s, start, a, b):
    """S with the bullet that starts with START wrapped again with A replaced by B."""
    i, old = bullet_at(s, start)
    text = unwrap(old[2:])
    assert text.count(a) == 1, a
    return s[:i] + wrap(text.replace(a, b), "-", "  ") + "\n" + s[i + len(old):]


def main(src, dst, sha, main_sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test48.txt")).read(), sha)
    s = rewrite_bullet(s, GLITCH, RARE_OLD, RARE_NEW)
    s = once(s, "New in test ROM 48:\n", "New in test ROM 49:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 48):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s, _ = cut_bullet(s, LATE)
    s, _ = cut_bullet(s, R1)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test49.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test48_TESTERS.txt")).read(), sha)
    s = rewrite_bullet(s, GLITCH_T, RARE_OLD, RARE_NEW)
    s, _ = cut_bullet(s, R1_T)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 48\n", "## New in test ROM 49\n" + bullets(NEW, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 48)\n")
    s, _ = cut_bullet(s, LATE_T)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test49_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test48.tcl")).read()
    s = s.replace("test48", "test49").replace("TEST48", "TEST49").replace("test ROM 48", "test ROM 49").replace(
        "Test ROM 48", "Test ROM 49")
    assert not any(x in s for x in ("test48", "TEST48", "ROM 48")), s
    open(os.path.join(dst, "robocop_v9990_test49.tcl"), "w").write(s)
    # the lines test ROM 48's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test48.txt", "ROBOCOP_ARCADE_V9990_test48_TESTERS.txt", "robocop_v9990_test48.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test48", "test49").replace("TEST48", "TEST49").replace("test ROM 48", "test ROM 49").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test49.txt", "ROBOCOP_ARCADE_V9990_test49_TESTERS.txt", "robocop_v9990_test49.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "48" in ln and "0x48" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
