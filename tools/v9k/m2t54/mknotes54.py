#!/usr/bin/env python3
"""tools/v9k/m2t54/mknotes54.py (m2t54, 2026-12-18): test ROM 54's files from test ROM 53's sent files.

Usage: mknotes54.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 53's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test53.txt,
           ROBOCOP_ARCADE_V9990_test53_TESTERS.txt, robocop_v9990_test53.tcl)
  DST:     where test ROM 54's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 54's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=54 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=54 D4=1 CHEAT=1 INVULN=1)

Test ROM 54 is test ROM 53 with round 2's last fixes: m2apt's (a thug back from out of sight walks in at the screen's
edge), m2dor's (the doorway thugs come out while their door is in view, else walk in at the edge), m2lim's and m2fin's
(no line over 16 sprites: an enemy's shot waits while its way has no room; the van's wait for walkers capped in every
slot; the van's passengers first on their own lines), and the number 53 -> 54. Round 2's known list changes with them:
the crowd's bullet loses 53's two caveats (and says how a late doorway thug comes), the van's wait is capped for every
walker, the shots' wait is new. Test ROM 53's "New" section becomes "Also in this ROM (new in test ROM 53)"; the
testers' watch paragraph moves to the newest section. Same rules as mknotes45.py to mknotes53.py: no new line over
118 characters, the barred words.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, unwrap, bullets  # noqa: E402,F401
from mknotes49 import cut_bullet, rewrite_bullet  # noqa: E402

OLD_SHA = "f0531b1c3fff82986417a2562a22c805121360909c83babb1d316240557da636"
OLD_F5 = "f04c04327fae67075bfaf6e208dcd42bcc606791bdd5bd294e791dd5ec5bf4a1"
OLD_INV = "39fff5fa00abd1820c5abe9e62ae91b2aa2479b9254d7e3a6e26e2a529b68e6b"

F5_ROM = "ROBOCOP_ARCADE_V9990_test54_cheat_F5.ROM"
INV_ROM = "ROBOCOP_ARCADE_V9990_test54_cheat_INVUL_F5.ROM"
F5_TCL = "robocop_v9990_test54_cheat_F5.tcl"
INV_TCL = "robocop_v9990_test54_cheat_INVUL_F5.tcl"

POPIN = ("in round 2, a thug who waited out of sight now walks in at the screen's edge, as in the arcade: test ROM 53 "
         "could bring him into view inside the screen (in one of our runs the bald grenade thrower came in near the "
         "screen's middle);")
DOOR = ("in round 2, a thug who comes out of a doorway now does so while the doorway is in view; if it has already "
        "scrolled out of view, he walks in at the screen's edge on its side instead (test ROM 53 never showed three "
        "such thugs in two of our runs);")
# the figures come from m2fin's report (build/archive/m2fin/m2fin.md): filled in before the ROM is sent
LINES = None
VAN = None
PASSENGERS = None   # a bullet only if m2fin's passengers' rule changes what a player sees; else ""

CROWD = "ound 2's streets show fewer enemies at once than the arcade in places"
CROWD_53 = ("but a thug who comes out of a doorway may do so after the doorway has scrolled out of "
            "view, and is then never seen (three such thugs in two of our runs), and a thug who waited out of sight can "
            "come into view inside the screen instead of walking in at its edge (in one run the bald grenade thrower "
            "came in near the screen's middle)")
CROWD_54 = ("none is left out, and a thug whose doorway scrolls out of view before he comes out walks in at the "
            "screen's edge on its side instead")

VAN_K = "the van comes only once the street's enemies still to come are in"
VAN_53 = ("about 60 seconds in our runs, and a grenade thrower who stands in the street holds it until he is shot")
VAN_54 = None       # m2fin's: the walkers left on the screen hold it at most about a minute

SHOTS_K = None      # m2fin's: the new known bullet on the enemies' shots that wait or are not fired, put after the crowd's


def new_items():
    items = [POPIN, DOOR, LINES, VAN]
    if PASSENGERS:
        items.append(PASSENGERS)
    return items + ["the test number above his lives and on the turbo R's screen is 54;",
                    "nothing else should look or sound different from test ROM 53."]


WATCH_START = "- **Please watch on the real machines**"

BUILT_OLD = ("Built from the public repository's main at 6e2d325 in a fresh clone (make rom TAG=53 D4=1, make test; the "
             "cheat ROMs\nwith CHEAT=1, and with CHEAT=1 INVULN=1).")


def built_new(main):
    return wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=54 D4=1, make test; the "
                "cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main, "", "")


def top_cheats(n, f5, inv, sha_f5, sha_inv):
    return ("Cheat ROMs for play tests (see \"New in test ROM %s\"), each with its own script:\n"
            "  ROBOCOP_ARCADE_V9990_test%s_cheat_F5.ROM, robocop_v9990_test%s_cheat_F5.tcl\n    SHA-256: %s\n"
            "  ROBOCOP_ARCADE_V9990_test%s_cheat_INVUL_F5.ROM, robocop_v9990_test%s_cheat_INVUL_F5.tcl\n"
            "    SHA-256: %s\n" % (n, f5, f5, sha_f5, inv, inv, sha_inv))


def common(s, sha):
    for a, b in (("test ROM 53 (V9K TEST53)", "test ROM 54 (V9K TEST54)"), ("TEST53", "TEST54"),
                 ("Test ROM 53 (on the turbo R's screen", "Test ROM 54 (on the turbo R's screen"),
                 ("ROBOCOP_ARCADE_V9990_test53", "ROBOCOP_ARCADE_V9990_test54"),
                 ("robocop_v9990_test53", "robocop_v9990_test54"), (OLD_SHA, sha),
                 ('"53" above his lives', '"54" above his lives'), ("the test number (53)", "the test number (54)")):
        s = s.replace(a, b)
    return s


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    assert None not in (LINES, VAN, VAN_54, SHOTS_K, PASSENGERS), "fill in m2fin's figures first"
    os.makedirs(dst, exist_ok=True)
    new = new_items()
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test53.txt")).read(), sha)
    s = once(s, top_cheats("53", "54", "54", OLD_F5, OLD_INV), top_cheats("54", "54", "54", sha_f5, sha_inv))
    s = once(s, "New in test ROM 53:\n", "New in test ROM 54:\n" + bullets(new, False)
             + "\n\nAlso in this ROM (new in test ROM 53):\n")
    s = once(s, BUILT_OLD, built_new(main_sha))
    s = rewrite_bullet(s, "- r" + CROWD, CROWD_53, CROWD_54)
    s = rewrite_bullet(s, "- " + VAN_K, VAN_53, VAN_54)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test54.txt"), "w").write(s)
    # the testers' page: the watch paragraph stays with the newest section
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt")).read(), sha)
    s, watch = cut_bullet(s, WATCH_START)
    s = once(s, "## New in test ROM 53\n", "## New in test ROM 54\n" + bullets(new, True) + "\n" + watch
             + "\n## Also in this ROM (new in test ROM 53)\n")
    s = rewrite_bullet(s, "- R" + CROWD, CROWD_53, CROWD_54)
    s = rewrite_bullet(s, "- The van comes only once", VAN_53, VAN_54)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt"), "w").write(s)
    # the openMSX scripts: test ROM 53's three, renumbered
    for t in ("robocop_v9990_test53.tcl", "robocop_v9990_test53_cheat_F5.tcl", "robocop_v9990_test53_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test53", "test54").replace("TEST53", "TEST54").replace("test ROM 53", "test ROM 54").replace(
            "Test ROM 53", "Test ROM 54")
        assert not any(x in s for x in ("test53", "TEST53", "ROM 53")), s
        open(os.path.join(dst, t.replace("test53", "test54")), "w").write(s)
    # the lines test ROM 53's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test53.txt", "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt", "robocop_v9990_test53.tcl",
              "robocop_v9990_test53_cheat_F5.tcl", "robocop_v9990_test53_cheat_INVUL_F5.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test53", "test54").replace("TEST53", "TEST54").replace("test ROM 53", "test ROM 54").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test54.txt", "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt", "robocop_v9990_test54.tcl",
              F5_TCL, INV_TCL):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160]))
                bad += 1
            elif "53" in ln and "0x53" not in ln and "53000" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
