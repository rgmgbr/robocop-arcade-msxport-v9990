#!/usr/bin/env python3
"""tools/v9k/m2t45/mknotes46.py (m2t45, 2026-12-14): test ROM 46's files from test ROM 45's sent files.

Usage: mknotes46.py SRC DST SHA
  SRC: the folder with test ROM 45's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test45.txt,
       ROBOCOP_ARCADE_V9990_test45_TESTERS.txt, robocop_v9990_test45.tcl)
  DST: where test ROM 46's three text files go (the ROM is copied beside them by hand: the exact fresh-clone file)
  SHA: test ROM 46's SHA-256

Test ROM 46 is test ROM 45 (main's 12f7514) with two changes (main's 31dc60d): the datasheet review's fix 1 (m2dr,
756aac8: map 2's closing switched layer A to D mid-display, so the closing's first picture tore) and V9_TESTID 46
(msx/equ.inc: test ROMs 44 and 45 showed 43). Test ROM 45's "New" section becomes "Also in this ROM (new in test ROM
45)"; the datasheet review is done, so the notes say the ROM may go to the testers, and the testers' page gets the
review's "may fail" items as what to watch. Round 2's known list gets the HUD's score with the 2-key start (m2t45's
CLR course: the 10,000s digit missing once the score passes 10,000 in round 2). Same rules as mknotes45.py: no new
line over 118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mknotes45 import W, wrap, once, section, unwrap, cap, bullets  # noqa: E402

OLD_SHA = "7f83121f4db2968359a5cd9bf1bd238f2489e8c027eb0919e40540ef3c956456"

NEW = ["in round 2 the first picture of the screen's closing (when RoboCop loses a life, and at the round's end) no "
       "longer shows its lower part torn: the closing switched the scenery's front layer in the middle of that "
       "picture; it now switches before the picture starts. The review of the V9990's accesses against its datasheet "
       "found it (test ROM 45 had it, in openMSX too);",
       "the test number above his lives and on the turbo R's screen is 46 (test ROMs 44 and 45 showed 43 there by "
       "mistake);",
       "nothing else should look or sound different from test ROM 45."]

WATCH = ("**Please watch on the real machines** (what the review of the V9990's accesses could not rule out): in round "
         "2, whether the first picture of the screen's closing (when RoboCop loses a life, or at the round's end) loses "
         "for that one picture something in the scenery's upper part (the van, during its fight); whether a few stray "
         "dots show for one picture when the window opens on round 2 (at its start or after a new life); whether a "
         "thin strip of wrong colours shows for a moment at the edges of round 2's HUD, as round 1's could; and any "
         "garbage block in the pictures (tell us the V9990 board's name).")

KNOWN_HUD = ("with the 2-key start the score starts at 0, and once it passes 10,000 in round 2 the HUD shows only its "
             "last four digits (its 10,000s digit is missing); by play the score is over 10,000 from round 2's start, "
             "and every digit shows;")
KNOWN_ANCHOR = "- when RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in round 1);\n"
KNOWN_ANCHOR_T = ("- When RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in "
                  "round 1).\n")

DS_OLD = ("The datasheet review for real machines (step m2dr) runs beside this test ROM: its result decides whether this "
          "ROM may go to the testers.")
DS_NEW = ("The datasheet review for real machines is done: with its fix (new in this test ROM) this ROM may go to the "
          "testers.")

BUILT_OLD = ("Built from the public repository's main at 12f7514 in a fresh clone (make v9m2f, make rom TAG=45 D4=1, make\n"
             "test). The same commit built in another clone gives the same ROM, byte for byte.")
BUILT_NEW = "Built from the public repository's main at 31dc60d in a fresh clone (make v9m2f, make rom TAG=46 D4=1, make test)."


def common(s, sha):
    for a, b in (("test ROM 45 (V9K TEST45)", "test ROM 46 (V9K TEST46)"), ("TEST45", "TEST46"),
                 ("Test ROM 45 (on the turbo R's screen", "Test ROM 46 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test45", "ROBOCOP_ARCADE_V9990_test46"),
                 ("robocop_v9990_test45", "robocop_v9990_test46"), (OLD_SHA, sha),
                 ('"45" above his lives', '"46" above his lives'), ("the test number (45)", "the test number (46)")):
        s = s.replace(a, b)
    return s


def known_line(s, anchor, text, page):
    """S with TEXT as a new bullet right after the bullet that starts with ANCHOR (the round 2 list)."""
    assert s.count(anchor) == 1, anchor
    i = s.index(anchor) + len(anchor)
    while s[i:i + 2] == "  ":                      # the anchor bullet's continuation lines
        i = s.index("\n", i) + 1
    return s[:i] + bullets([text], page) + "\n" + s[i:]


def main(src, dst, sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test45.txt")).read(), sha)
    s = once(s, "New in test ROM 45:\n", "New in test ROM 46:\n" + bullets(NEW, False)
             + "\n\nAlso in this ROM (new in test ROM 45):\n")
    i = s.index("How to run:")
    k = s.index("\n\n", i)
    lines = s[i:k].split("\n")
    j = next(n for n, ln in enumerate(lines) if ln.startswith("To start at round 2"))
    rest = unwrap(" ".join(lines[2:j]))
    assert rest.count(DS_OLD) == 1
    rest = rest.replace(DS_OLD, DS_NEW)
    s = s[:i] + "\n".join(lines[:2]) + "\n" + wrap(rest, "", "") + "\n" + "\n".join(lines[j:]) + s[k:]
    s = known_line(s, KNOWN_ANCHOR, KNOWN_HUD, False)
    s = once(s, BUILT_OLD, BUILT_NEW)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test46.txt"), "w").write(s)
    # the testers' page
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test45_TESTERS.txt")).read(), sha)
    s = once(s, "## New in test ROM 45\n", "## New in test ROM 46\n" + bullets(NEW, True) + "\n" + wrap(WATCH, "-", "  ")
             + "\n\n## Also in this ROM (new in test ROM 45)\n")
    s = known_line(s, KNOWN_ANCHOR_T, KNOWN_HUD, True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test46_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test45.tcl")).read()
    s = s.replace("test45", "test46").replace("TEST45", "TEST46").replace("test ROM 45", "test ROM 46").replace(
        "Test ROM 45", "Test ROM 46")
    assert not any(x in s for x in ("test45", "TEST45", "ROM 45")), s
    open(os.path.join(dst, "robocop_v9990_test46.tcl"), "w").write(s)
    # the lines test ROM 45's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test45.txt", "ROBOCOP_ARCADE_V9990_test45_TESTERS.txt", "robocop_v9990_test45.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test45", "test46").replace("TEST45", "TEST46").replace("test ROM 45", "test ROM 46").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test46.txt", "ROBOCOP_ARCADE_V9990_test46_TESTERS.txt", "robocop_v9990_test46.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "45" in ln and "0x45" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
