#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes63.py (hw63, 2026-12-22): test ROM 63's files from test ROM 62's sent files.

Usage: mknotes63.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 62's sent files (ROBOCOP_ARCADE_V9990_test62.txt, ROBOCOP_ARCADE_V9990_test62_TESTERS.txt,
           robocop_v9990_test62*.tcl)
  DST:     where test ROM 63's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 63's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=63 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=63 D4=1 CHEAT=1 INVULN=1)

Test ROM 63 is test ROM 62 without the black square in the story's first picture and with four more of round 5's small differences from the
arcade mended (step HW63). The older test ROMs' own news stay, under their own titles: whoever has not had them reads them here. Everything
else is word for word 62's, but for what PARTS, NOTES and PAGE change. A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("81dd1c40758647ceaf160c5f854f419ebcbb58431041364ca034f05bff0a18fc",
       "e8cddb2494b37da6543cc344dd60fa26be013aca1444c331789fe22e446b1604",
       "d870e4b8e4ce71fe80376d9832d6badcf10131a8c8156a9eb6c9232d38de473e")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "a fault of the opening is gone, and four more small things of round 5 are as in the arcade. If you have not tried test ROMs 61 and 62, go straight to this "
    "one: what they changed is in it;",
    "the story: START pressed while BEST PLAYERS or PRIME DIRECTIVES was still being typed left a small black square in the story's first picture, the city, "
    "for almost two seconds. The test ROMs before this one do that;",
    "round 5, the stairs: the edges of the third and the fifth come into view when they do in the arcade. They came a tenth of a second too early, "
    "or stood there for as long as the view waited beside them;",
    "round 5, a man with a clamp or a falling slab close behind him: the shot is the man's where the arcade gives it to him. The slab always took it, and the "
    "man lived;",
    "round 5, a punch with UP held: RoboCop's legs stand together, as in the arcade;",
    "round 5, the spark of a shot straight up at a ceiling is upside down, as in the arcade;",
    "the test number above his lives and on the turbo R's screen is 63;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 62."]

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet
PARTS = [("; the edges of two of the stairs show a tenth of a second early as the view climbs", ""),
         # (the icon's edge has been right since test ROM 60: step HW63P)
         ("; the spark of a shot straight up at a ceiling is not upside down; as you take the sniper's rifle the top edge of its icon turns red 1/60 second after the rest", "")]
NOTES = [("if you punch with UP held, RoboCop's legs stay as they were, where the arcade puts them together; at STAGE CLEAR he puts", "at STAGE CLEAR RoboCop puts")]
PAGE = [("If you punch with UP held, RoboCop's legs stay as they were, where the arcade puts them together; at STAGE CLEAR he puts", "At STAGE CLEAR RoboCop puts")]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 62 (V9K TEST62)", "test ROM 63 (V9K TEST63)"), ("TEST62", "TEST63"),
                 ("ROBOCOP_ARCADE_V9990_test62", "ROBOCOP_ARCADE_V9990_test63"), ("robocop_v9990_test62", "robocop_v9990_test63"),
                 ('"62" above his lives', '"63" above his lives'), ("the test number (62)", "the test number (63)"),
                 ("Test ROM 62 (on the turbo R's screen", "Test ROM 63 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news62(t):
    """test ROM 62's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def known(s, more):
    for a, b in (*PARTS, *more):
        s = blocks(s, a, b, 1)
    return s


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test62.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 62:\n")
    out += "New in test ROM 63:\n" + bullets(NEW, False) + "\n\n"
    out += news62(part(s, "New in test ROM 62:\n", "New in test ROM 61:\n")) + "\n\n"
    out += known(part(s, "New in test ROM 61:\n", "Built from the public repository's main at "), NOTES)
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=63 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test62_TESTERS.txt")).read(), shas)
    out = s[:s.index("## New in test ROM 62\n")]
    out += "## New in test ROM 63\n" + bullets(NEW, True) + "\n\n"
    out += news62(part(s, "## New in test ROM 62\n", "## New in test ROM 61\n")) + "\n\n"
    return out + known(s[s.index("## New in test ROM 61\n"):], PAGE)


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test63.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test63_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test62.tcl", "robocop_v9990_test62_cheat_F5.tcl", "robocop_v9990_test62_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test62", "test63").replace("TEST62", "TEST63").replace("test ROM 62", "test ROM 63").replace("Test ROM 62", "Test ROM 63")
        assert not re.search(r"(?i)test ?(rom )?62", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test62", "test63")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test62.txt", "ROBOCOP_ARCADE_V9990_test62_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 62's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])62(?![0-9a-f])", ln):
                print("62? %s:%d: %s" % (f, i, ln[:160]))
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
