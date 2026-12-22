#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes62.py (hw62, 2026-12-22): test ROM 62's files from test ROM 61's sent files.

Usage: mknotes62.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 61's sent files (ROBOCOP_ARCADE_V9990_test61.txt, ROBOCOP_ARCADE_V9990_test61_TESTERS.txt,
           robocop_v9990_test61*.tcl)
  DST:     where test ROM 62's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 62's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=62 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=62 D4=1 CHEAT=1 INVULN=1)

Test ROM 62 is test ROM 61 with its small differences from the arcade mended (step HW62): each was told in 61's notes or found by the
sceptics who read it after it had gone out. The older test ROMs' own news stay, under their own titles: whoever has not had them reads them
here. Everything else is word for word 61's, but for what PARTS changes. A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, once, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("71bf7a4ff907b4d2dde7550ccba909f4cc8e110064a0fe86e884aedd6e40ec54",
       "e1f73faa26b0d58f41fd3f35a11cdd403f9105c48f77c2527f9cb4e6a1d0a235",
       "d23b2530bb55c48ca8cf6a62c608f210a37bad924178a7233e81f06847160486")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "small things, most of them told as differences from the arcade in test ROM 61's notes, are as in the arcade now. If you have not tried test ROM 61, "
    "go straight to this one: what 61 changed is in it;",
    "round 5, the three-way gun: a clamp or a falling slab right in front of RoboCop stops one of its three shots and the others fly on. All "
    "three were spent on it, so the gun was empty sooner than in the arcade;",
    "round 5, the man with the chainsaw: one who comes down beside the picture is gone for good now, as in the arcade. He came back into it;",
    "round 5, while a new life blinks: the hostage on the roof and the man who holds her no longer hop back from RoboCop;",
    "round 4, the opening: the magnet hums for a moment right before the shutter's sound, as in the arcade. It hummed behind PLAYER 1 READY? "
    "for 1.2 seconds;",
    "round 4 without an OPL4: the tune of the ten seconds after the two vehicles is as loud as round 1's. It had half that strength;",
    "the opening, as the gun's last shot goes into the fire: a thin light line could stand across the screen for one picture. It is gone;",
    "the cheat ROMs: F5 pressed while a sound key (F1, F2 or F3) is down ends the round, as F5 alone does. The screen went black there and the game did not "
    "come back (test ROMs 60 and 61's cheat ROMs still do that);",
    "the test number above his lives and on the turbo R's screen is 62;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 61."]

INTRO = "Test ROM 62 (on the turbo R's screen: \"ROBOCOP V9K TEST62 OPL4 MONITOR\")"

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet. The second lists: sentences of older
# test ROMs that later ones had overtaken (step HW62YN read both texts against the source)
PARTS = [(", and against a clamp or a slab from close by it is empty sooner than in the arcade (to be mended in the next test ROM)", ""),
         (", and the tune of the ten seconds after the two vehicles is softer than the arcade's; as the round opens the magnet's hum is heard for 1.2 seconds, where the "
          "arcade's cuts off after 0.14", ""),
         ("about 60 seconds in our runs, and a grenade thrower who stands in the street holds it until he is shot",
          "about 60 seconds in our runs, and no longer for a grenade thrower who stands in the street"),
         ("o go straight to round 5 (this test ROM only), hold", "o go straight to round 5 (test ROMs only), hold")]
# (the notes' list of round 1 and the front, which the page takes from there: that page is the television noise before PRIME DIRECTIVES, the arcade's
# own, docs/ARCADE_ANALYSIS.md)
NOTES = [(" a cycle than release 1.0.0's, and one page flashes for a moment (as before)", " a cycle than release 1.0.0's")]
# (the page alone)
PAGE = [("what comes after it (the name entry, BEST PLAYERS, the title).", "what comes after it (round 4's text, PLAYER 1 READY? and the shutter)."),
        ("the end of round 4 (the arrest, STAGE CLEAR, the texts,", "the end of round 4 (STAGE CLEAR, the arrest, the texts,"),
        ("it should play on until the last enemy of the street is gone, then fade,", "it should play on for as long as an enemy is still to come, then fade,"),
        ("(GAME OVER, the continue screen, back to the title)", "(GAME OVER, back to the title)"),
        ("(it waits for every thug of the street to come in)", "(if thugs are still to come then, it waits until they are gone)"),
        ("**Rounds 4 and 5:** the same three things.",
         "**Rounds 4 and 5:** whether the pictures are whole, whether the game never stands still on the way in or out, and whether the music plays from the start."),
        ("Over the weapon that lies in the open no ITEM label shows;", "The weapon that lies in the open has no ITEM label and gives no points;"),
        ("the top edge of its icon turns red 1/60 second after the rest.",
         "the top edge of its icon turns red 1/60 second after the rest. The rifle on the floor lies behind a drum or a crate, where the arcade's lies before it; fired straight up "
         "beside a clamp it counts every shot, in the arcade the first alone.")]
# (the page alone, outside its bullets, line ends as they stand)
LINES = [("In this test ROM only, the 2, 3, 4 and 5", "In the test ROMs only, the 2, 3, 4 and 5"),
         ("**To start at a later round** (this test ROM only), hold", "**To start at a later round** (test ROMs only), hold"),
         ("for two seconds; then the game's title runs on the V9990's\n   output. Leave it alone for a minute to see the attract, then press the space bar or the joystick's button to start.",
          "for two seconds; then the game's front runs on the V9990's\n   output: BEST PLAYERS first, the title some 25 seconds later. Leave it alone for a minute to see the attract, then\n"
          "   press the space bar or the joystick's button to start."),
         ("the text screen should come back for two seconds and\n   the title on the V9990 after it.", "the text screen should come back for two seconds and\n   the front on the V9990 after it.")]
# (the notes' list of round 1 and the front, which the page did not have; the boards' item stands in its "What you need")
FRONT = ("Known missing or wrong in round 1 and the front:\n", "What earlier test ROMs changed", "tiny9990")

def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 61 (V9K TEST61)", "test ROM 62 (V9K TEST62)"), ("TEST61", "TEST62"),
                 ("ROBOCOP_ARCADE_V9990_test61", "ROBOCOP_ARCADE_V9990_test62"), ("robocop_v9990_test61", "robocop_v9990_test62"),
                 ('"61" above his lives', '"62" above his lives'), ("the test number (61)", "the test number (62)"),
                 ("Test ROM 61 (on the turbo R's screen", "Test ROM 62 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news61(t):
    """test ROM 61's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def known(s, more=()):
    for a, b in (*PARTS, *more):
        s = blocks(s, a, b, 1)
    return s


def front(src, shas):
    """the page's section on round 1 and the front, from the notes' list"""
    s = known(part(common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test61.txt")).read(), shas), "New in test ROM 60:\n", "Built from the public repository's main at "), NOTES)
    items = [" ".join(x.split()) for x in ("\n" + part(s, *FRONT[:2])[len(FRONT[0]):]).split("\n- ")[1:]]
    assert len(items) > 8 and sum(FRONT[2] in x for x in items) == 1
    return "## " + FRONT[0].rstrip(":\n") + "\n" + bullets([x for x in items if FRONT[2] not in x], True) + "\n\n"


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test61.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 61:\n")
    out += "New in test ROM 62:\n" + bullets(NEW, False) + "\n\n"
    out += news61(part(s, "New in test ROM 61:\n", "New in test ROM 60:\n")) + "\n\n"
    out += known(part(s, "New in test ROM 60:\n", "Built from the public repository's main at "), NOTES)
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=62 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test61_TESTERS.txt")).read(), shas)
    assert INTRO in s.replace("\n", " "), "the testers' page's first lines"
    out = s[:s.index("## New in test ROM 61\n")]
    out += "## New in test ROM 62\n" + bullets(NEW, True) + "\n\n"
    out += news61(part(s, "## New in test ROM 61\n", "## New in test ROM 60\n")) + "\n\n"
    out = once(out + known(s[s.index("## New in test ROM 60\n"):], PAGE), "## What you need\n", front(src, shas) + "## What you need\n")
    for a, b in LINES:
        out = once(out, a, b)
    return out


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test62.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test62_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test61.tcl", "robocop_v9990_test61_cheat_F5.tcl", "robocop_v9990_test61_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test61", "test62").replace("TEST61", "TEST62").replace("test ROM 61", "test ROM 62").replace("Test ROM 61", "Test ROM 62")
        assert not re.search(r"(?i)test ?(rom )?61", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test61", "test62")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test61.txt", "ROBOCOP_ARCADE_V9990_test61_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 61's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])61(?![0-9a-f])", ln):
                print("61? %s:%d: %s" % (f, i, ln[:160]))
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
