#!/usr/bin/env python3
"""tools/v9k/m2t52/mknotes52.py (m2t52, 2026-12-17): test ROM 52's files from test ROM 51's sent files.

Usage: mknotes52.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 51's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test51.txt,
        ROBOCOP_ARCADE_V9990_test51_TESTERS.txt, robocop_v9990_test51.tcl)
  DST:  where test ROM 52's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 52's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 52 is test ROM 51 with m2shl's change (round 2's screen closing and window opening made lighter, so that none
of their pictures is late when the screen is busy) and the number 51 -> 52. Test ROM 51's "New" section becomes "Also
in this ROM (new in test ROM 51)"; the testers' watch paragraph gains the closing and the opening; round 2's known
bullet on the van's wait says what m2vt found (a grenade thrower who stands in the street holds the van until he is
shot). Same rules as mknotes45.py to mknotes51.py: no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes49 import bullet_at, cut_bullet, rewrite_bullet  # noqa: E402

OLD_SHA = "7d255de8f568179afd3ad6d6f3fb42529a2bb5fcede18bdef3122f2583f832b3"

NEW = ["in round 2, the screen's closing and the window's opening keep the arcade's pace when the screen is busy: at a "
       "death with many characters on the screen, test ROM 51's closing ended up to 4 pictures late and its opening up "
       "to 5 (under a tenth of a second); each of their pictures now takes about half the work, so none is late in our "
       "runs;",
       "the test number above his lives and on the turbo R's screen is 52;",
       "nothing else should look or sound different from test ROM 51."]

WATCH_START = "- **Please watch on the real machines**"
WATCH_A = "could not rule out): in round 2, whether the first picture"
WATCH_B = ("could not rule out): in round 2, whether the screen's closing and the window's opening move evenly, one step "
           "a picture, with no row left half drawn and no piece of a character left on the black; whether the first "
           "picture")
VAN = "- the van comes only once the street's enemies still to come are in"
VAN_T = "- The van comes only once the street's enemies still to come are in"
VAN_A = "and if they stay alive the van waits up to about 60 seconds."
VAN_B = ("and if they stay alive the van waits for them: about 60 seconds in our runs, and a grenade thrower who stands "
         "in the street holds it until he is shot.")

BUILT_OLD = "Built from the public repository's main at 927e9f1 in a fresh clone (make rom TAG=51 D4=1, make test)."


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=52 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 51 (V9K TEST51)", "test ROM 52 (V9K TEST52)"), ("TEST51", "TEST52"),
                 ("Test ROM 51 (on the turbo R's screen", "Test ROM 52 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test51", "ROBOCOP_ARCADE_V9990_test52"),
                 ("robocop_v9990_test51", "robocop_v9990_test52"), (OLD_SHA, sha),
                 ('"51" above his lives', '"52" above his lives'), ("the test number (51)", "the test number (52)")):
        s = s.replace(a, b)
    return s


def main(src, dst, sha, main_sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test51.txt")).read(), sha)
    s = once(s, "New in test ROM 51:\n", "New in test ROM 52:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 51):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = rewrite_bullet(s, VAN, VAN_A, VAN_B)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test52.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section, with the closing and the opening in it
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test51_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    text = unwrap(watch[2:])
    assert text.count(WATCH_A) == 1, WATCH_A
    watch = wrap(text.replace(WATCH_A, WATCH_B), "-", "  ") + "\n"
    s = once(s, "## New in test ROM 51\n", "## New in test ROM 52\n" + bullets(NEW, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 51)\n")
    s = rewrite_bullet(s, VAN_T, VAN_A, VAN_B)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test52_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test51.tcl")).read()
    s = s.replace("test51", "test52").replace("TEST51", "TEST52").replace("test ROM 51", "test ROM 52").replace(
        "Test ROM 51", "Test ROM 52")
    assert not any(x in s for x in ("test51", "TEST51", "ROM 51")), s
    open(os.path.join(dst, "robocop_v9990_test52.tcl"), "w").write(s)
    # the lines test ROM 51's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test51.txt", "ROBOCOP_ARCADE_V9990_test51_TESTERS.txt", "robocop_v9990_test51.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test51", "test52").replace("TEST51", "TEST52").replace("test ROM 51", "test ROM 52").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test52.txt", "ROBOCOP_ARCADE_V9990_test52_TESTERS.txt", "robocop_v9990_test52.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "51" in ln and "0x51" not in ln and "51000" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
