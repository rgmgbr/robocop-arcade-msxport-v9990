#!/usr/bin/env python3
"""tools/v9k/m2t51/mknotes51.py (m2t51, 2026-12-17): test ROM 51's files from test ROM 50's sent files.

Usage: mknotes51.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 50's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test50.txt,
        ROBOCOP_ARCADE_V9990_test50_TESTERS.txt, robocop_v9990_test50.tcl)
  DST:  where test ROM 51's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 51's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 51 is test ROM 50 with m2van's fix (in round 2's van fight a passenger waits inside the van until its way out
has room on the screen's lines, so no rider or passenger misses a strip; the passengers and STAGE CLEAR come later than
in the arcade) and the number 50 -> 51. Test ROM 50's "New" section becomes "Also in this ROM (new in test ROM 50)", and
round 2's known list trades the van's strips for the passengers' lateness. Same rules as mknotes45.py to mknotes50.py:
no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes49 import bullet_at, cut_bullet  # noqa: E402

OLD_SHA = "1e1693d36473331363b7c93b28543a064e68e725c1d2c4bd492dd4ad3b90b21a"

NEW = ["in round 2's van fight, the riders on the van and the men coming out of it no longer miss a thin strip: a man "
       "waits inside the van until his way out has room on the screen's lines, so the last of the eight comes out up to "
       "about 4 to 6 seconds later than in the arcade, and STAGE CLEAR comes later by as much (see round 2's known list);",
       "the test number above his lives and on the turbo R's screen is 51;",
       "nothing else should look or sound different from test ROM 50."]

WATCH_START = "- **Please watch on the real machines**"
STRIP = "- now and then, in the van's fight, for one picture, a rider on the van or a man coming out of it misses"
STRIP_T = "- Now and then, in the van's fight, for one picture, a rider on the van or a man coming out of it misses"
LATE_NEW = ("in the van's fight the eight men come out of the van later than in the arcade when the screen's lines by its "
            "door have no room for them (the last one up to about 4 to 6 seconds later in our runs), so STAGE CLEAR comes "
            "later by as much; none is left out and nobody misses a piece")

BUILT_OLD = "Built from the public repository's main at efeec41 in a fresh clone (make rom TAG=50 D4=1, make test)."


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=51 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 50 (V9K TEST50)", "test ROM 51 (V9K TEST51)"), ("TEST50", "TEST51"),
                 ("Test ROM 50 (on the turbo R's screen", "Test ROM 51 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test50", "ROBOCOP_ARCADE_V9990_test51"),
                 ("robocop_v9990_test50", "robocop_v9990_test51"), (OLD_SHA, sha),
                 ('"50" above his lives', '"51" above his lives'), ("the test number (50)", "the test number (51)")):
        s = s.replace(a, b)
    return s


def late(s, start, testers):
    """S with round 2's known strip bullet (not the list's last) replaced by the passengers' lateness."""
    i, old = bullet_at(s, start)
    assert old.rstrip().endswith("keep every piece);" if not testers else "keep every piece)."), old
    text = (LATE_NEW[0].upper() + LATE_NEW[1:] + ".") if testers else (LATE_NEW + ";")
    return s[:i] + wrap(text, "-", "  ") + "\n" + s[i + len(old):]


def main(src, dst, sha, main_sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test50.txt")).read(), sha)
    s = once(s, "New in test ROM 50:\n", "New in test ROM 51:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 50):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = late(s, STRIP, False)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test51.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test50_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 50\n", "## New in test ROM 51\n" + bullets(NEW, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 50)\n")
    s = late(s, STRIP_T, True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test51_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test50.tcl")).read()
    s = s.replace("test50", "test51").replace("TEST50", "TEST51").replace("test ROM 50", "test ROM 51").replace(
        "Test ROM 50", "Test ROM 51")
    assert not any(x in s for x in ("test50", "TEST50", "ROM 50")), s
    open(os.path.join(dst, "robocop_v9990_test51.tcl"), "w").write(s)
    # the lines test ROM 50's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test50.txt", "ROBOCOP_ARCADE_V9990_test50_TESTERS.txt", "robocop_v9990_test50.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test50", "test51").replace("TEST50", "TEST51").replace("test ROM 50", "test ROM 51").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test51.txt", "ROBOCOP_ARCADE_V9990_test51_TESTERS.txt", "robocop_v9990_test51.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "50" in ln and "0x50" not in ln and "50000" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
