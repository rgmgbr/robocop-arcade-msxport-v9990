#!/usr/bin/env python3
"""tools/v9k/m2t53/mknotes53.py (m2t53, 2026-12-18): test ROM 53's files from test ROM 52's sent files.

Usage: mknotes53.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 52's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test52.txt,
           ROBOCOP_ARCADE_V9990_test52_TESTERS.txt, robocop_v9990_test52.tcl)
  DST:     where test ROM 53's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 53's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=53 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=53 D4=1 CHEAT=1 INVULN=1)

Test ROM 53 is test ROM 52 with m2gar's fix (no sprite the play's last picture did not send shows at round 2's
closings and openings) and the number 52 -> 53; m2apt's fix is not in it (its lines over 16 wait for a step), so round
2's known bullet on the crowd tells what m2apt found (a waiting thug can come into view inside the screen, and doorway
thugs whose door has scrolled away are never seen). With it come two cheat ROMs (the user's request, 2026-12-17): F5 and F4, and F5 and F4 with INVULN; each gets its own
openMSX script, made from the plain ROM's. Test ROM 52's "New" section becomes "Also in this ROM (new in test ROM 52)";
the testers' watch paragraph moves to the newest section. Same rules as mknotes45.py to mknotes52.py: no new line over
118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes49 import cut_bullet, rewrite_bullet  # noqa: E402

OLD_SHA = "5ba5a0372a74141319349c85fadb71895b970cf8c87774e9c94540ee8d1a1b59"

F5_ROM = "ROBOCOP_ARCADE_V9990_test53_cheat_F5.ROM"
INV_ROM = "ROBOCOP_ARCADE_V9990_test53_cheat_INVUL_F5.ROM"
F5_TCL = "robocop_v9990_test53_cheat_F5.tcl"
INV_TCL = "robocop_v9990_test53_cheat_INVUL_F5.tcl"

GARBAGE = ("in round 2, no piece of an old picture shows any more when the screen closes and opens: test ROM 52 showed "
           "bits of characters on the black at the closing after the van's fight (after STAGE CLEAR) and at a death in "
           "the van's fight, where they then stayed on the street until the fight's end; and at a death on the streets "
           "a drum that had left the picture for lack of room could show again;")
CHEATS = ("two cheat ROMs for play tests come with this test ROM, built from the same code. In %s, F5 ends the round at "
          "once (the screen closes and the next round begins, as after a clear; after round 2, the name entry and the "
          "title) and F4 fills RoboCop's energy. %s has the same keys, and in it RoboCop loses no energy when hit and "
          "no life, and the clock stops at 0:01 instead of running out (to play invulnerable only, leave F5 alone). "
          "Each has its own openMSX script, used as the plain ROM's (%s, %s);" % (F5_ROM, INV_ROM, F5_TCL, INV_TCL))


CROWD = "ound 2's streets show fewer enemies at once than the arcade in places"
CROWD_A = "none is left out"
CROWD_B = ("but a thug who comes out of a doorway may do so after the doorway has scrolled out of "
           "view, and is then never seen (three such thugs in two of our runs), and a thug who waited out of sight can "
           "come into view inside the screen instead of walking in at its edge (in one run the bald grenade thrower "
           "came in near the screen's middle)")


def new_items():
    return [GARBAGE, CHEATS,
            "the test number above his lives and on the turbo R's screen is 53;",
            "nothing else should look or sound different from test ROM 52."]


WATCH_START = "- **Please watch on the real machines**"

BUILT_OLD = "Built from the public repository's main at 3db468c in a fresh clone (make rom TAG=52 D4=1, make test)."


def built_new(main):
    return wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=53 D4=1, make test; the "
                "cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main, "", "")


def top_cheats(sha_f5, sha_inv):
    return ("Cheat ROMs for play tests (see \"New in test ROM 53\"), each with its own script:\n"
            "  %s, %s\n    SHA-256: %s\n  %s, %s\n    SHA-256: %s\n"
            % (F5_ROM, F5_TCL, sha_f5, INV_ROM, INV_TCL, sha_inv))


def common(s, sha):
    for a, b in (("test ROM 52 (V9K TEST52)", "test ROM 53 (V9K TEST53)"), ("TEST52", "TEST53"),
                 ("Test ROM 52 (on the turbo R's screen", "Test ROM 53 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test52", "ROBOCOP_ARCADE_V9990_test53"),
                 ("robocop_v9990_test52", "robocop_v9990_test53"), (OLD_SHA, sha),
                 ('"52" above his lives', '"53" above his lives'), ("the test number (52)", "the test number (53)")):
        s = s.replace(a, b)
    return s


def tcl_cheat(s, rom, tcl, what, tag):
    s = once(s, "test ROM 53 (V9K TEST53), for your own openMSX.\n", "test ROM 53 (V9K TEST53), for your own openMSX.\n"
             "# This script's ROM: the cheat ROM with %s (%s).\n" % (what, rom))
    s = once(s, 'source "<folder>/robocop_v9990_test53.tcl"', 'source "<folder>/%s"' % tcl)
    s = once(s, "ROBOCOP_ARCADE_V9990_test53.ROM]", "%s]" % rom)
    return once(s, "ROBOCOP V9K TEST53: video output", "ROBOCOP V9K TEST53 %s: video output" % tag)


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    new = new_items()
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test52.txt")).read(), sha)
    s = once(s, "SHA-256: %s\n" % sha, "SHA-256: %s\n" % sha + top_cheats(sha_f5, sha_inv))
    s = once(s, "New in test ROM 52:\n", "New in test ROM 53:\n" + bullets(new, False)
             + "\n\nAlso in this ROM (new in test ROM 52):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = rewrite_bullet(s, "- r" + CROWD, CROWD_A, CROWD_B)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test53.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test52_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 52\n", "## New in test ROM 53\n" + bullets(new, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 52)\n")
    s = rewrite_bullet(s, "- R" + CROWD, CROWD_A, CROWD_B)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt"), "w").write(s)
    # the openMSX scripts: the plain ROM's, and the cheat ROMs' made from it
    s = open(os.path.join(src, "robocop_v9990_test52.tcl")).read()
    s = s.replace("test52", "test53").replace("TEST52", "TEST53").replace("test ROM 52", "test ROM 53").replace(
        "Test ROM 52", "Test ROM 53")
    assert not any(x in s for x in ("test52", "TEST52", "ROM 52")), s
    open(os.path.join(dst, "robocop_v9990_test53.tcl"), "w").write(s)
    open(os.path.join(dst, F5_TCL), "w").write(tcl_cheat(s, F5_ROM, F5_TCL, "F5 and F4", "CHEAT F5"))
    open(os.path.join(dst, INV_TCL), "w").write(tcl_cheat(s, INV_ROM, INV_TCL, "F5, F4 and invulnerability",
                                                          "CHEAT INVUL F5"))
    # the lines test ROM 52's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test52.txt", "ROBOCOP_ARCADE_V9990_test52_TESTERS.txt", "robocop_v9990_test52.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test52", "test53").replace("TEST52", "TEST53").replace("test ROM 52", "test ROM 53").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test53.txt", "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt", "robocop_v9990_test53.tcl",
              F5_TCL, INV_TCL):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "52" in ln and "0x52" not in ln and "52000" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
