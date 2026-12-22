#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes60.py (hr1, 2026-12-21): test ROM 60's files from test ROM 59's sent files.

Usage: mknotes60.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 59's sent files (ROBOCOP_ARCADE_V9990_test59.txt, ROBOCOP_ARCADE_V9990_test59_TESTERS.txt,
           robocop_v9990_test59*.tcl)
  DST:     where test ROM 60's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 60's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=60 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=60 D4=1 CHEAT=1 INVULN=1)

Test ROM 60 is test ROM 59 after a second, independent comparison of round 1 with every other round (step EQ1): what still differed in the way the
V9990, the OPL4 and the turbo R itself are driven is brought to round 1's way. Test ROM 59's, 58's and 57's own news stay, under their own titles:
whoever has not had them reads them here. Everything else is word for word 59's, but for what KNOWN changes.
A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("3d0a5ec2b18694f5ba075c4465695b5231fabb233724228183c00bd8db4f6304",
       "d2de9bb368dab9b948eff2b9e8e4be6884155706a76b60f26a8b352841d73b1a",
       "36d8fcca250ee93dfdf6e774c66b41ad4b2b57a647daad941da5efac38992e66")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 1 is the round that real machines have shown to be right, so after test ROM 59 every other round was compared with it once "
    "more, step by step, in the way it drives the V9990, the OPL4 and the turbo R itself. What still differed is now done as in round 1. "
    "The lines below are what a player could have seen or heard of it. All of it was found by reading the program and by tests in the "
    "emulator: nobody has told us of any of it;",
    "the end of round 4: very rarely the game could stand still at the moment when STAGE CLEAR goes off (by our estimates, somewhere "
    "between once in 30 and once in 300 times). It cannot happen any more. The same cause could put small clicks into the sound of "
    "rounds 4 and 5, when the sniper's rifle is picked up or put away and in round 4's last fight;",
    "the music before the boss, in rounds 2, 4 and 5: the round's tune now plays on for as long as an enemy is still to come, as in "
    "round 1; then it fades and the boss comes with a tune of its own. Before, the tune stopped first and the street stayed without "
    "music until the last enemy was gone: in round 2 for some 10 seconds if you shot everybody, for up to a minute if you did not. The "
    "van of round 2 comes up to 2 seconds later than in test ROM 59;",
    "the end of rounds 2 and 5: after STAGE CLEAR the screen starts to close 0.37 and 0.23 second sooner than in test ROM 59, at the arcade's "
    "moment, as in round 1;",
    "round 2: the black before PLAYER 1 READY? is all black. A dark red line could flash in it once, at the start of the round;",
    "the bonus round: some of the floor's colours changed a little too early, a few times a second, while the lower edge of the picture "
    "was still being drawn. On a real V9990 that could show as dots under the picture;",
    "from one screen to the next (after the texts before rounds 2, 4 and 5, at the end of the bonus round, at the screen's closings and "
    "openings): on a real V9990 one picture there could be wrong for an instant, with the text moved or in another colour, scraps of "
    "scenery, or a few dots above or under the picture. Nothing is changed any more before the screen has been black for a whole "
    "picture, as in round 1;",
    "rounds 2, 4 and 5: about once a minute, for a single picture, the colours of the score's line at the top came a moment late. On a real "
    "V9990 that could show as wrong colours or a few dots along the top edge. Now they come as early as in round 1;",
    "the name entry: every letter that you enter now has its sound, as in the arcade (they had none);",
    "with an OPL4, three keys to try when the music is missing: F1, F2 and F3 (see \"If the music is missing\" in the testers' page). They "
    "are in the test ROMs only;",
    "the test number above his lives and on the turbo R's screen is 60;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 59."]

WATCH = [
    "**Round 4's last fight:** when the first of the two vehicles is blown up while the other one is still there, does its wreck look "
    "like a wreck for the 4 seconds that it lies there, or is it garbled, or gone? A photo helps: no real machine has shown us that "
    "wreck yet.",
    "**The music before the bosses of rounds 2, 4 and 5:** it should play on until the last enemy of the street is gone, then fade, and the "
    "boss should come with a tune of its own. With an OPL4: is the boss's tune there every time?"]

KEYS = ("**If the music is missing (with an OPL4), three keys, new in this test ROM:** at that very moment press F1, F2 and F3 on the turbo R's own "
        "keyboard, one at a time, with some 3 seconds between them, and tell us what you hear after each one. F1 plays one loud sound, RoboCop "
        "drawing his gun. F2 makes the music a step louder at every press: three steps, and the fourth press brings the normal level back. F3 sets "
        "the OPL4 up again from nothing and starts the tune from its beginning. After that, please, the photo of the turbo R's own screen: its log "
        "keeps a line for each key (KEY1, KEY2, KEY3). It is the best clue you can give us: each key that brings the music back, or does not, "
        "leaves fewer possible causes. Without an OPL4 the three keys do nothing.")

INTRO = "Test ROM 60 (on the turbo R's screen: \"ROBOCOP V9K TEST60 OPL4 MONITOR\")"

# ---- the known differences that this ROM changes: (a piece of the paragraph as it stands, what it becomes)
KNOWN = [("until he is shot. TIME runs on meanwhile", "until he is shot. The round's tune plays on meanwhile, and TIME runs")]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 59 (V9K TEST59)", "test ROM 60 (V9K TEST60)"), ("TEST59", "TEST60"),
                 ("ROBOCOP_ARCADE_V9990_test59", "ROBOCOP_ARCADE_V9990_test60"), ("robocop_v9990_test59", "robocop_v9990_test60"),
                 ('"59" above his lives', '"60" above his lives'), ("the test number (59)", "the test number (60)"),
                 ("Test ROM 59 (on the turbo R's screen", "Test ROM 60 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news59(t):
    """test ROM 59's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def known(s):
    for a, b in KNOWN:
        s = once(s, a, b)
    return s


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test59.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 59:\n")
    out += "New in test ROM 60:\n" + bullets(NEW, False) + "\n\n"
    out += news59(part(s, "New in test ROM 59:\n", "New in test ROM 58:\n")) + "\n\n"
    out += known(part(s, "New in test ROM 58:\n", "Built from the public repository's main at "))
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=60 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test59_TESTERS.txt")).read(), shas)
    assert INTRO in s.replace("\n", " "), "the testers' page's first lines"
    out = s[:s.index("## New in test ROM 59\n")]
    new = [x.replace("in the testers' page)", "below)") for x in NEW]
    out += "## New in test ROM 60\n" + bullets(new, True) + "\n\n"
    out += news59(part(s, "## New in test ROM 59\n", "## New in test ROM 58\n")) + "\n\n"
    rest = known(s[s.index("## New in test ROM 58\n"):])
    a = "The emulator cannot show these; what you see decides:\n"
    b = "- **Rounds 4 and 5:** the same three things."      # test ROM 59's last item of its own list: these go before it
    c = "- **With an OPL4, round 4 reached in two ways,**"   # (right after "With an OPL4, the music")
    assert a in rest
    rest = once(rest, b, "\n".join(wrap(x, "-", "  ") for x in WATCH) + "\n" + b)
    return out + once(rest, c, wrap(KEYS, "-", "  ") + "\n" + c)


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test60.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test60_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test59.tcl", "robocop_v9990_test59_cheat_F5.tcl", "robocop_v9990_test59_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test59", "test60").replace("TEST59", "TEST60").replace("test ROM 59", "test ROM 60").replace("Test ROM 59", "Test ROM 60")
        assert not re.search(r"(?i)test ?(rom )?59", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test59", "test60")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test59.txt", "ROBOCOP_ARCADE_V9990_test59_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 59's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])59(?![0-9a-f])", ln):
                print("59? %s:%d: %s" % (f, i, ln[:160]))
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
