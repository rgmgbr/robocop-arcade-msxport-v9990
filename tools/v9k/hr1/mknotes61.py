#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes61.py (hw61, 2026-12-22): test ROM 61's files from test ROM 60's sent files.

Usage: mknotes61.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 60's sent files (ROBOCOP_ARCADE_V9990_test60.txt, ROBOCOP_ARCADE_V9990_test60_TESTERS.txt,
           robocop_v9990_test60*.tcl)
  DST:     where test ROM 61's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 61's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=61 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=61 D4=1 CHEAT=1 INVULN=1)

Test ROM 61 is test ROM 60 with what a night of whole games, watched picture by picture and heard sample by sample, brought out (steps EQ2 and
HW61). Test ROM 60's and 59's own news stay, under their own titles: whoever has not had them reads them here. Everything else is word for word
60's, but for what KNOWN changes. A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, once, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("9b7207bad79fca748ec5b078b8ef9efc602c09e80fce03e273f52c1f69ff19d5",
       "9a90dae26d76ba8fd72a3ee28f49bff960f8b181aadfaf4eb0f41a1111b51c28",
       "ed95344ade80ac98a3862a72adf47b3945c91306441c0aa484e2a2c0dd79806e")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "after test ROM 60 went out, whole games of it were watched picture by picture and listened to sample by sample in the emulator, also with "
    "the machine's two video chips set apart on purpose, as they are on a real machine (in the emulator they always keep in step). The lines "
    "below are what came out of it. Nobody has told us of any of it;",
    "the sound effects, in every round: when the two video chips are out of step, about one effect in 20 came out rough: a crackle or a stutter "
    "over a shot, a hit or, without an OPL4, a voice. Now they stay whole;",
    "the magnet's hum as round 4 opens and the sound of GAME OVER in rounds 4 and 5 were cut to pieces, on every machine. They are whole now;",
    "GAME OVER in rounds 2, 4 and 5: the scene could flash in wrong colours for one picture before the screen went black. It no longer does;",
    "GAME OVER in round 1: the whole screen could turn light grey for one picture as the text went, and a piece of the skyline could stand there "
    "for one picture before the black. Neither shows now;",
    "the sniper's rifle, in rounds 4 and 5: when he is hit it now flies up, falls, bounces twice and lies on the floor, as in the arcade. It "
    "stayed hanging in the air where he had held it, and at times out of RoboCop's reach;",
    "round 5, the clamps: RoboCop no longer shakes when he jumps against them, and a new life that a pair closes on walks free at once, as in "
    "the arcade;",
    "round 5, the falling slabs: when two of them hit RoboCop at the same moment, he is thrown to the side that the arcade throws him to. It could "
    "be the other one;",
    "round 5, the roof: somebody who lies shot at the lower edge of the picture keeps his colours (a hand turned blue there);",
    "BEST PLAYERS: the round that a player reached (RD) is right after rounds 4 and 5. The junk yard showed as 04 and the narcotics factory as "
    "03, the other way round than in the arcade;",
    "the test number above his lives and on the turbo R's screen is 61;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 60."]

WATCH = [
    "**The sound effects, in every round:** does a shot, a hit or a voice still come out rough now and then, with a crackle or a stutter over it? "
    "Please say in which round, how often, and whether the OPL4 is in. A sound recording helps."]

INTRO = "Test ROM 61 (on the turbo R's screen: \"ROBOCOP V9K TEST61 OPL4 MONITOR\")"

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes; in the page alone)
KNOWN = []
PARTS = [("of a barrel, of a crate or of the police car beside POWER", "of a barrel, of a crate, of the sniper's rifle or of the police car beside POWER"),
         ("(a second at most), and a falling slab or a bullet can lose a few lines behind the score.", "(a second at most; two if you stand still as the "
          "round begins), and a falling slab or a bullet can lose a few lines behind the score, as RoboCop's neck can for one picture when a pair of "
          "clamps blows up there. A rifleman's muzzle flash can lack a small piece for one picture."),
         ("with the three-way gun three shots that hit at once make one star", "with the three-way gun three shots that hit at once make one star, and "
          "against a clamp or a slab from close by it is empty sooner than in the arcade (to be mended in the next test ROM)"),
         ("is a little more orange, and the dot of the bullets is a lighter red", "is a little more orange, the dot of the bullets is a lighter red, and the "
          "red shoes of the roof's hostage are brown"),
         ("share one channel, so one may cut another short, as in every round", "share one channel, so one may cut another short, as in every round, and the "
          "tune of the ten seconds after the two vehicles is softer than the arcade's; as the round opens the magnet's hum is heard for 1.2 seconds, where the arcade's "
          "cuts off after 0.14")]
PAGE = [("three keys, new in this test ROM:**", "three keys:**")]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 60 (V9K TEST60)", "test ROM 61 (V9K TEST61)"), ("TEST60", "TEST61"),
                 ("ROBOCOP_ARCADE_V9990_test60", "ROBOCOP_ARCADE_V9990_test61"), ("robocop_v9990_test60", "robocop_v9990_test61"),
                 ('"60" above his lives', '"61" above his lives'), ("the test number (60)", "the test number (61)"),
                 ("Test ROM 60 (on the turbo R's screen", "Test ROM 61 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news60(t):
    """test ROM 60's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def known(s, more=()):
    for a, b in (*KNOWN, *more):
        s = once(s, a, b)
    for a, b in PARTS:
        s = blocks(s, a, b, 1)
    return s


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test60.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 60:\n")
    out += "New in test ROM 61:\n" + bullets(NEW, False) + "\n\n"
    out += news60(part(s, "New in test ROM 60:\n", "New in test ROM 59:\n")) + "\n\n"
    out += known(part(s, "New in test ROM 59:\n", "Built from the public repository's main at "))
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=61 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test60_TESTERS.txt")).read(), shas)
    assert INTRO in s.replace("\n", " "), "the testers' page's first lines"
    out = s[:s.index("## New in test ROM 60\n")]
    out += "## New in test ROM 61\n" + bullets(NEW, True) + "\n\n"
    out += news60(part(s, "## New in test ROM 60\n", "## New in test ROM 59\n")) + "\n\n"
    rest = known(s[s.index("## New in test ROM 59\n"):], PAGE)
    a = "- **With an OPL4, round 4 reached in two ways,**"   # (right after the three keys)
    return out + once(rest, a, "\n".join(wrap(x, "-", "  ") for x in WATCH) + "\n" + a)


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test61.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test61_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test60.tcl", "robocop_v9990_test60_cheat_F5.tcl", "robocop_v9990_test60_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test60", "test61").replace("TEST60", "TEST61").replace("test ROM 60", "test ROM 61").replace("Test ROM 60", "Test ROM 61")
        assert not re.search(r"(?i)test ?(rom )?60", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test60", "test61")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test60.txt", "ROBOCOP_ARCADE_V9990_test60_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 60's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])60(?![0-9a-f])", ln):
                print("60? %s:%d: %s" % (f, i, ln[:160]))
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
