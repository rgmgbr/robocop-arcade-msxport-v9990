#!/usr/bin/env python3
"""tools/v9k/m2t47/mknotes47.py (m2t47, 2026-12-14): test ROM 47's files from test ROM 46's sent files.

Usage: mknotes47.py SRC DST SHA MAIN
  SRC:  the folder with test ROM 46's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test46.txt,
        ROBOCOP_ARCADE_V9990_test46_TESTERS.txt, robocop_v9990_test46.tcl; the notes as sent again on 2026-12-14)
  DST:  where test ROM 47's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA:  test ROM 47's SHA-256
  MAIN: the public repository's commit it was built from (short hash)

Test ROM 47 is test ROM 46 with m2fix's fixes (the two faults m2v46 found in test ROM 46 by play and from the 2-key
start) and the number 47, which since m2mk comes from `make rom TAG=47` (no make v9m2f first). Test ROM 46's "New"
section becomes "Also in this ROM (new in test ROM 46)", and the testers' page keeps its "Please watch" paragraph in
the new section. Round 2's known list gets m2fix's suspect 3 (the van's bullet holes and rear door left in the air
after STAGE CLEAR). Same rules as mknotes45.py and mknotes46.py: no new line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402
from mknotes46 import known_line  # noqa: E402

OLD_SHA = "5b11b5cbf105669f4c7317263790e02423acbf30f2c2fc1e5782bc44659c7aef"

NEW = ["at round 1's end, between its bonus text and round 2's text, one picture no longer shows the whole screen red: "
       "round 2's colours were loaded while the bonus text was still on the screen; the screen is now dark before they "
       "load (test ROM 46 had it, in openMSX too);",
       "after round 2's STAGE CLEAR, its text (\"ROBOCOP upholds the law.\" ... \"Standby for next call.\") is typed on "
       "a black screen, as round 1's: in test ROM 46 the rows between its lines showed round 2's scenery, scrambled, "
       "for about two and a half seconds;",
       "the test number above his lives and on the turbo R's screen is 47;",
       "nothing else should look or sound different from test ROM 46."]

WATCH_START = "- **Please watch on the real machines**"

KNOWN_VAN = ("at round 2's end, about a quarter of a second after STAGE CLEAR, the van vanishes while its bullet holes and "
             "its rear door stay in the air for about 0.8 s, until the screen's closing covers them;")
KNOWN_ANCHOR = "- when RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in round 1);\n"
KNOWN_ANCHOR_T = ("- When RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in "
                  "round 1).\n")

DS_OLD = ("The datasheet review for real machines is done: with its fix (new in this test ROM) this ROM may go to the "
          "testers.")
DS_NEW = ("The datasheet review for real machines is done: with its fix (new in test ROM 46) this ROM may go to the "
          "testers.")

BUILT_OLD = ("Built from the public repository's main at 31dc60d in a fresh clone (make v9m2f, make rom TAG=46 D4=1, "
             "make test).")


def built_new(main):
    return "Built from the public repository's main at %s in a fresh clone (make rom TAG=47 D4=1, make test)." % main


def common(s, sha):
    for a, b in (("test ROM 46 (V9K TEST46)", "test ROM 47 (V9K TEST47)"), ("TEST46", "TEST47"),
                 ("Test ROM 46 (on the turbo R's screen", "Test ROM 47 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test46", "ROBOCOP_ARCADE_V9990_test47"),
                 ("robocop_v9990_test46", "robocop_v9990_test47"), (OLD_SHA, sha),
                 ('"46" above his lives', '"47" above his lives'), ("the test number (46)", "the test number (47)")):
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
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test46.txt")).read(), sha)
    s = once(s, "New in test ROM 46:\n", "New in test ROM 47:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 46):\n")
    i = s.index("How to run:")
    k = s.index("\n\n", i)
    lines = s[i:k].split("\n")
    j = next(n for n, ln in enumerate(lines) if ln.startswith("To start at round 2"))
    rest = unwrap(" ".join(lines[2:j]))
    assert rest.count(DS_OLD) == 1
    rest = rest.replace(DS_OLD, DS_NEW)
    s = s[:i] + "\n".join(lines[:2]) + "\n" + wrap(rest, "", "") + "\n" + "\n".join(lines[j:]) + s[k:]
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = known_line(s, KNOWN_ANCHOR, KNOWN_VAN, False)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test47.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test46_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 46\n", "## New in test ROM 47\n" + bullets(NEW, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 46)\n")
    s = known_line(s, KNOWN_ANCHOR_T, KNOWN_VAN, True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test47_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test46.tcl")).read()
    s = s.replace("test46", "test47").replace("TEST46", "TEST47").replace("test ROM 46", "test ROM 47").replace(
        "Test ROM 46", "Test ROM 47")
    assert not any(x in s for x in ("test46", "TEST46", "ROM 46")), s
    open(os.path.join(dst, "robocop_v9990_test47.tcl"), "w").write(s)
    # the lines test ROM 46's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test46.txt", "ROBOCOP_ARCADE_V9990_test46_TESTERS.txt", "robocop_v9990_test46.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test46", "test47").replace("TEST46", "TEST47").replace("test ROM 46", "test ROM 47").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test47.txt", "ROBOCOP_ARCADE_V9990_test47_TESTERS.txt", "robocop_v9990_test47.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "46" in ln and "0x46" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
