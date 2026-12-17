#!/usr/bin/env python3
"""tools/v9k/m2t50/mknotes50.py (m2t50, 2026-12-17): test ROM 50's files from test ROM 49's sent files.

Usage: mknotes50.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 49's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test49.txt,
        ROBOCOP_ARCADE_V9990_test49_TESTERS.txt, robocop_v9990_test49.tcl)
  DST:  where test ROM 50's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 50's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 50 is test ROM 49 with m2s16's two fixes (map 2's crates and drums by the props rule (c) with hysteresis, no
strip lost; the motorcycle's record with the street's queue full no longer drops the eight walkers waiting, on map 2)
and the number 49 -> 50. Test ROM 49's "New" section becomes "Also in this ROM (new in test ROM 49)", and round 2's
known list keeps the strips only for the van's riders and passengers, with a new item for a crate or drum that leaves
the picture for a moment. Same rules as mknotes45.py to mknotes49.py: no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes49 import bullet_at, cut_bullet  # noqa: E402

OLD_SHA = "20c5eca2f08d3f8e59f3b4b41707ec964673a2b7c788e58f5c4b891e2402460f"

NEW = ["in round 2, a crate or a drum no longer misses a thin strip where more than 16 sprites would meet on the "
       "screen's lines: it leaves the picture whole for that moment and comes back, without blinking (once in our runs, "
       "a crate for under a second while a thug walked past it; see round 2's known list);",
       "in round 2, the thugs waiting to come are no longer dropped when the motorcycle comes while eight of them wait: "
       "test ROM 49 lost those eight for good (seen in our runs), so more of round 2's thugs come, as in the arcade;",
       "round 2's thugs may come a little sooner or later than in test ROM 49 (the crates' new check takes a little "
       "time in each picture);",
       "the test number above his lives and on the turbo R's screen is 50;",
       "nothing else should look or sound different from test ROM 49."]

WATCH_START = "- **Please watch on the real machines**"
STRIP = "- now and then, for a picture or a few, a crate or a drum, a rider on the van or a man coming out of it misses"
STRIP_T = "- Now and then, for a picture or a few, a crate or a drum, a rider on the van or a man coming out of it misses"
STRIP_NEW = ("now and then, in the van's fight, for one picture, a rider on the van or a man coming out of it misses a "
             "thin strip where more than 16 sprites meet on the screen's lines (at most 4 pictures in a round in our "
             "runs; RoboCop and the other characters keep every piece)")
CRATE_NEW = ("a crate or a drum leaves the picture for a moment when its sprites would put more than 16 on one of the "
             "screen's lines, and comes back once there is room, without blinking (once in our runs: a crate for under "
             "a second while a thug walked past it), where the arcade shows it all the time")

BUILT_OLD = "Built from the public repository's main at 14203d0 in a fresh clone (make rom TAG=49 D4=1, make test)."


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=50 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 49 (V9K TEST49)", "test ROM 50 (V9K TEST50)"), ("TEST49", "TEST50"),
                 ("Test ROM 49 (on the turbo R's screen", "Test ROM 50 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test49", "ROBOCOP_ARCADE_V9990_test50"),
                 ("robocop_v9990_test49", "robocop_v9990_test50"), (OLD_SHA, sha),
                 ('"49" above his lives', '"50" above his lives'), ("the test number (49)", "the test number (50)")):
        s = s.replace(a, b)
    return s


def strips(s, start, testers):
    """S with round 2's strip bullet split in two: the van's riders and passengers, then the crates and drums."""
    i, old = bullet_at(s, start)
    assert old.rstrip().endswith("keep every piece)."), old
    if testers:
        a = STRIP_NEW[0].upper() + STRIP_NEW[1:] + "."
        b = CRATE_NEW[0].upper() + CRATE_NEW[1:] + "."
    else:
        a = STRIP_NEW + ";"
        b = CRATE_NEW + "."
    new = wrap(a, "-", "  ") + "\n" + wrap(b, "-", "  ") + "\n"
    return s[:i] + new + s[i + len(old):]


def main(src, dst, sha, main_sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test49.txt")).read(), sha)
    s = once(s, "New in test ROM 49:\n", "New in test ROM 50:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 49):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = strips(s, STRIP, False)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test50.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test49_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 49\n", "## New in test ROM 50\n" + bullets(NEW, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 49)\n")
    s = strips(s, STRIP_T, True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test50_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test49.tcl")).read()
    s = s.replace("test49", "test50").replace("TEST49", "TEST50").replace("test ROM 49", "test ROM 50").replace(
        "Test ROM 49", "Test ROM 50")
    assert not any(x in s for x in ("test49", "TEST49", "ROM 49")), s
    open(os.path.join(dst, "robocop_v9990_test50.tcl"), "w").write(s)
    # the lines test ROM 49's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test49.txt", "ROBOCOP_ARCADE_V9990_test49_TESTERS.txt", "robocop_v9990_test49.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test49", "test50").replace("TEST49", "TEST50").replace("test ROM 49", "test ROM 50").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test50.txt", "ROBOCOP_ARCADE_V9990_test50_TESTERS.txt", "robocop_v9990_test50.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "49" in ln and "0x49" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
