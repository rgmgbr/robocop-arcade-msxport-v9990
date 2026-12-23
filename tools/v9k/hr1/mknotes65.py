#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes65.py (om6, 2026-12-23): test ROM 65's files from test ROM 64's sent files.

Usage: mknotes65.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 64's sent files (ROBOCOP_ARCADE_V9990_test64.txt, ROBOCOP_ARCADE_V9990_test64_TESTERS.txt,
           robocop_v9990_test64*.tcl)
  DST:     where test ROM 65's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 65's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=65 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=65 D4=1 CHEAT=1 INVULN=1)

Test ROM 65 is test ROM 64 with round 7, the OMNI headquarters (steps OM0 to OM6). The older test ROMs' own news stay, under their own titles.
Everything else is word for word 64's, but for what PARTS, NOTES and PAGE change. A text that still waits for a figure holds TODO, and the
script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402
from mknotes64 import after, para, swap  # noqa: E402

OLD = ("1ca6d7e50acba40c154a1e1af823df342836381323b4a9c9c145169610acfcdf",
       "bc1493e92602851e3d6b89e8227c1014ec1413379af9522dba3c7a02d60f35b3",
       "9fb63330c537c8509fda6c1afd0ef2a0fbfcb1fae7a8b0bf1f45f1816f4cb93d")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 7, the arcade's OMNI headquarters, is in. After round 6 the game types \"Emergency call! OMNI Headquarters has been taken.\" and plays the whole round: the "
    "street with the police car, the turrets on the walls, the spikes that rise out of the ground, the two flights of stairs that hide whoever walks behind them, the bridge "
    "with its belt, the troopers who fly in by squadrons, the gunmen who rise in the windows, the men with the flamethrower, the two robots with their bombs and their fire, "
    "and ED-209 at the end, the street's crowd still around it;",
    "every enemy of the arcade's round comes in, at the arcade's places (the MSX2 edition shows one trooper in the air and one enemy on the street);",
    "ED-209 has 40 of energy, shown by ENEMY. It walks to and fro, fires its cannon and throws shells that fall and blow up;",
    "the round's end is the arcade's: ED-209 blows up, STAGE CLEAR, \"Well done. ROBOCOP!\", the bonus of 50,000 points and \"You are a Bad Dude.\";",
    "after round 7 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 8 is not in it yet;",
    "to go straight to round 7 (test ROMs only), hold the 7 key down from START until \"Emergency call!\" appears;",
    "the test number above his lives and on the turbo R's screen is 65;",
    "but for that, rounds 1 to 6 should look and sound as in test ROM 64."]

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet
PARTS = [("after round 6 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 7, the OMNI "
          "headquarters, is not in it yet", "after round 6 test ROM 64 ended the game")]

KNOWN = [
    "an enemy waits out of sight until his sprites have room on the screen's lines. The arcade flies up to eleven troopers at once just where the score stands, and the V9990 "
    "shows 16 sprites on a line, half of which the score's line takes: so the squadrons come in smaller groups, one after the other. If you shoot your way through, an enemy waits 4 "
    "seconds as a rule and 11 at most. At the street's end ED-209 waits for those who are still to come, 20 seconds at the most, so it can come later than in the arcade; "
    "whoever still waits then comes in during its fight as there is room, until it has 12 of its energy left;",
    "where a line is full all the same, an explosion, a grenade or a shot loses a few lines for a moment (in about 3 of 100 pictures), a crate or a robot in about 1 of 400. "
    "No character ever disappears whole;",
    "28 to 30 pictures a second as the round is played, 21 to 27 for some seconds in the thickest crowds; with everybody left alive 15 to 28. The game itself keeps its speed, "
    "30 moves a second, also there, where the arcade slows down; so TIME can differ from the arcade's by some seconds;",
    "the colours: ED-209 has 8 shades where the arcade has 15, so its greens and greys are a little flatter; the men with the flamethrower and the thugs in blue-grey are one "
    "shade darker; beside ED-209 the last lines of the far building at the right edge are plain grey instead of bluish; the crates' edge is khaki, as in round 5, and the dot of "
    "the bullets a lighter red, as in every round;",
    "one dot of a flying trooper's boot is missing in one of his poses;",
    "of two enemies on the same spot the other one may take the shot; the robots turn 2 to 4 dots away from the arcade's place at times; when twenty shots are in the air at "
    "once the next one is not fired;",
    "the crate by the second flight, struck while it is still out of the picture, breaks at once; in the arcade it waits until the picture comes to it;",
    "after a lost life RoboCop has his gun in his hand at once and the tune goes on, as in the other rounds; STAGE CLEAR stands 8 lines lower than in the arcade, as in every "
    "round;",
    "the sound: the effects share one channel, as in every round, so a new one ends the one before it where the arcade plays several together. In the thickest fights many are cut "
    "short; ED-209's cannon and shells are heard just after its step, not with it; and the hiss of a rising spike ends a fifth of a second early, where it is hardly heard any more."]
WATCH = ("**Round 7, the OMNI headquarters:** whether the scenery is whole and steady while the screen scrolls, with no block that looks wrong or repeated; whether the turrets, "
         "the spikes, the robots with their fire, the flames and the crates are whole and in the right colours; whether the stairs hide whoever walks behind them; whether "
         "ED-209 is whole, with no strip or square of wrong colours on it or beside it, above all while it walks and as it turns green at a hit; whether thin coloured lines "
         "cross the screen just above POWER and ENEMY; whether the screen's closing and the window's opening move evenly over black, with nothing left on it, after a death "
         "anywhere and at the round's end; whether the music plays from the start, fades before ED-209 and comes back with a tune of its own; the speed wherever many enemies are "
         "on the screen.")


LOOK = ("**Round 7, the OMNI headquarters:** the street with the car, the turrets (shoot them), the spikes, both flights of stairs (walk behind them, and let the others), the "
        "bridge with its belt, the troopers, the windows' gunmen, the men with the flamethrower, the sniper, both robots (punch one, let a bomb and the fire hit you), then "
        "ED-209's fight: every character, machine and object whole and in its colours, any flicker, any sprite missing or cut; STAGE CLEAR while enemies are still alive (nobody "
        "should change colour); a death and the new life, at several places (among the spikes, on the stairs, at ED-209); the end of the round and what comes after it. With the "
        "OPL4 and without it: the music, the voices and the effects in round 7 (the spikes, the flamethrower and ED-209's gun among them), and whether any note rings on after "
        "GAME OVER, after the round's texts or after a life lost.")
SPEED = ("left end of the long floor above them; note any slowdown", "left end of the long floor above them; in round 7 28 to 30 as it is played, "
         "21 at the least; with everybody left alive 15 to 28; note any slowdown")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 64 (V9K TEST64)", "test ROM 65 (V9K TEST65)"), ("TEST64", "TEST65"),
                 ("ROBOCOP_ARCADE_V9990_test64", "ROBOCOP_ARCADE_V9990_test65"), ("robocop_v9990_test64", "robocop_v9990_test65"),
                 ('"64" above his lives', '"65" above his lives'), ("the test number (64)", "the test number (65)"),
                 ("Test ROM 64 (on the turbo R's screen", "Test ROM 65 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news64(t):
    """test ROM 64's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


F5 = ("after round 6 come the name entry and the title", "after round 7 come the name entry and the title")


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test64.txt")).read(), shas)
    s = after(s, "- round 6, the second shooting range: hold the 6 key",
              wrap("round 7, the OMNI headquarters: hold the 7 key down from START until its text (\"Emergency call!\") appears;", "-", "  "))
    out = part(s, s[:40], "New in test ROM 64:\n")
    out += "New in test ROM 65:\n" + bullets(NEW, False) + "\n\n"
    t = news64(part(s, "New in test ROM 64:\n", "New in test ROM 63:\n")) + "\n\n"
    out += blocks(t, *PARTS[0], 1)
    t = part(s, "New in test ROM 63:\n", "Built from the public repository's main at ")
    t = blocks(t, *F5, 1)
    known = "Known missing or wrong in round 5 (the narcotics factory):\n"
    assert t.count(known) == 1
    t = t.replace(known, "Known missing or wrong in round 7 (the OMNI headquarters):\n" + bullets(KNOWN, False) + "\n\n" + known)
    out += t
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=65 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test64_TESTERS.txt")).read(), shas)
    s = para(s, "Test ROM 65 (on the turbo R's screen",
             ("round 5, the narcotics factory, and round 6, the second shooting range, complete,", "round 5, the narcotics factory, round 6, the second shooting range, and round 7, the OMNI "
              "headquarters, complete,"),
             ("After round 6 this test ROM goes back", "After round 7 this test ROM goes back"),
             ("the 2, 3, 4, 5 and 6 keys held at START start the game at round 2, the bonus round, round 4, round 5 and round 6",
              "the 2, 3, 4, 5, 6 and 7 keys held at START start the game at round 2, the bonus round, round 4, round 5, round 6 and round 7"))
    s = para(s, "5. **To start at a later round**",
             ("6 for round 6 (\"Shooting practice,\" once more).", "6 for round 6 (\"Shooting practice,\" once more), 7 for round 7 (\"Emergency call!\")."),
             ("All five are also reached by play;", "All six are also reached by play;"), first="5.", rest="   ")
    for a, b in ((*F5,), ("Rounds 5 and 6 have not been on a real machine yet.", "Rounds 5, 6 and 7 have not been on a real machine yet."),
                 ("the second shooting range) and the end of round 6 (its results, the name entry, BEST PLAYERS and the title).",
                  "the second shooting range), the end of round 6 (its results, round 7's text) and the end of round 7 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title)."),
                 ("after round 6 the name entry or the title).", "after round 6 round 7's text)."),
                 *((a[0].upper() + a[1:], b[0].upper() + b[1:]) for a, b in PARTS)):
        s = blocks(s, a, b, 1)
    s = after(s, "- **Round 5, the narcotics factory:** whether the scenery", wrap(WATCH, "-", "  "))
    s = after(s, "- **Round 5, the narcotics factory:** the street, every floor", wrap(LOOK, "-", "  "))
    s = blocks(s, *SPEED, 1)
    known = "## Known missing or wrong in round 5, the narcotics factory\n"
    s = swap(s, known, "## Known missing or wrong in round 7, the OMNI headquarters\n" + bullets(KNOWN, True) + "\n\n" + known)
    out = s[:s.index("## New in test ROM 64\n")]
    out += "## New in test ROM 65\n" + bullets(NEW, True) + "\n\n"
    out += news64(part(s, "## New in test ROM 64\n", "## New in test ROM 63\n")) + "\n\n"
    return out + s[s.index("## New in test ROM 63\n"):]


KEYS = ("the 5 key (round 5, the narcotics\n# factory) or the 6 key (round 6, the second shooting range) from START until the round's text appears.",
        "the 5 key (round 5, the narcotics\n# factory), the 6 key (round 6, the second shooting range) or the 7 key (round 7, the OMNI headquarters) from START\n# until the round's text appears.")


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test65.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test65_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test64.tcl", "robocop_v9990_test64_cheat_F5.tcl", "robocop_v9990_test64_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test64", "test65").replace("TEST64", "TEST65").replace("test ROM 64", "test ROM 65").replace("Test ROM 64", "Test ROM 65")
        s = swap(s, *KEYS)
        assert not re.search(r"(?i)test ?(rom )?64", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test64", "test65")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test64.txt", "ROBOCOP_ARCADE_V9990_test64_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 64's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])64(?![0-9a-f])", ln):
                print("64? %s:%d: %s" % (f, i, ln[:160]))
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
