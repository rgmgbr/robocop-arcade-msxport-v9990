#!/usr/bin/env python3
"""tools/v9k/nft58/mknotes58.py (nft58, 2026-12-19): test ROM 58's files from test ROM 57's sent files.

Usage: mknotes58.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 57's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test57.txt,
           ROBOCOP_ARCADE_V9990_test57_TESTERS.txt, robocop_v9990_test57*.tcl)
  DST:     where test ROM 58's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 58's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=58 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=58 D4=1 CHEAT=1 INVULN=1)

Test ROM 58 is test ROM 57 with step fx58's three corrections. Test ROM 57's own news (round 5) stay, under their own title: whoever has not had it
reads them here. Everything else is word for word 57's. A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("49c759bdf61a423ae1df67231e3f3d7677c0ce485702c74c4aa72e98033dd309",
       "c239e89021417203fc382442c827d7cef3b0e941c635e203dcf1c5d6ffb1740c",
       "2ecc7fe6592786709beb4b67dc8571795a3e66a1586773abc75c178f99817484")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 4, the junk yard: the light on the police car's roof turns, as in the arcade (it stood still);",
    "round 4: the gunmen in blue and in grey keep their colours while they are thrown through the air and as they lie (they turned "
    "khaki);",
    "in every round, on a real machine with an OPL4: a voice or a thud that starts should no longer make a few lines beside the score or "
    "POWER flash in wrong colours for an instant. openMSX never showed it, because its two video chips keep in step and a real "
    "machine's do not; set apart on purpose they showed it there too, and with this test ROM they no longer do. Only a real machine can "
    "confirm it;",
    "round 5 is test ROM 57's: whatever you have already tried there holds;",
    "the test number above his lives and on the turbo R's screen is 58;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 57."]

# two of round 4's small differences that test ROM 57's notes did not name (steps nf7's and nf8's notes on round 4)
KNOWN4 = ("over the weapon that lies in the open no ITEM label shows; a shot of RoboCop's that hits disappears 1/30 second early; the "
          "gunmen's bullets stand a pixel up and to the left of the arcade's, the flash of a gun behind its bullet;")

WATCH_OLD = "- **With an OPL4, in every round:**"
WATCH_OPL = ("**With an OPL4, in every round:** whether a few lines just under the score or just above POWER still flash in wrong colours for an "
             "instant, now and then, as a voice, a thud or the crane's chain starts. Test ROM 58 should have ended it: if you saw it in an "
             "earlier test ROM, please tell us that too;")
INTRO = "Test ROM 58 (on the turbo R's screen: \"ROBOCOP V9K TEST58 OPL4 MONITOR\")"


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 57 (V9K TEST57)", "test ROM 58 (V9K TEST58)"), ("TEST57", "TEST58"),
                 ("ROBOCOP_ARCADE_V9990_test57", "ROBOCOP_ARCADE_V9990_test58"), ("robocop_v9990_test57", "robocop_v9990_test58"),
                 ('"57" above his lives', '"58" above his lives'), ("the test number (57)", "the test number (58)"),
                 ("Test ROM 57 (on the turbo R's screen", "Test ROM 58 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news57(s, end):
    """test ROM 57's own news without its last two items (the number, "but for that"), under the same title"""
    i = s.index(end)
    t = s[:i]
    j = max(t.rfind("\n- the test number above"), t.rfind("\n- The test number above"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test57.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 57:\n")
    out += "New in test ROM 58:\n" + bullets(NEW, False) + "\n\n"
    new57 = part(s, "New in test ROM 57:\n", "The cheat ROMs (the same code with extra keys):\n")
    out += news57(new57 + "END", "END") + "\n\n"
    rest = part(s, "The cheat ROMs (the same code with extra keys):\n", "Built from the public repository's main at ")
    a = "- not a fault: standing still at the round's start costs RoboCop a life in about 9 seconds"
    rest = once(rest, a, wrap(KNOWN4, "-", "  ") + "\n" + a)
    out += rest
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=58 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test57_TESTERS.txt")).read(), shas)
    assert INTRO in s.replace("\n", " "), "the testers' page's first lines"
    out = s[:s.index("## New in test ROM 57\n")]
    out += "## New in test ROM 58\n" + bullets(NEW, True) + "\n\n"
    new57 = part(s, "## New in test ROM 57\n", "## Please watch on the real machines\n")
    out += news57(new57 + "END", "END") + "\n\n"
    rest = s[s.index("## Please watch on the real machines\n"):]
    i = rest.index(WATCH_OLD)
    j = rest.index("\n- **", i + 1) + 1
    rest = rest[:i] + wrap(WATCH_OPL.rstrip(";.") + ".", "-", "  ") + "\n" + rest[j:]
    a = "- Not a fault: standing still at the round's start costs RoboCop a life in about 9 seconds"
    rest = once(rest, a, wrap((KNOWN4[0].upper() + KNOWN4[1:]).rstrip(";") + ".", "-", "  ") + "\n" + a)
    return out + rest


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test58.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test58_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test57.tcl", "robocop_v9990_test57_cheat_F5.tcl", "robocop_v9990_test57_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test57", "test58").replace("TEST57", "TEST58").replace("test ROM 57", "test ROM 58").replace("Test ROM 57", "Test ROM 58")
        assert not re.search(r"(?i)test ?(rom )?57", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test57", "test58")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test57.txt", "ROBOCOP_ARCADE_V9990_test57_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 57's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])57(?![0-9a-f])", ln):
                print("57? %s:%d: %s" % (f, i, ln[:160]))
        print("%s: %d lines" % (f, text.count("\n")))
    if bad:
        print("not written:", bad)
        return 1
    for f, text in texts.items():
        open(os.path.join(dst, f), "w").write(text)
    print("written", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
