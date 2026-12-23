#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes67.py (oc6, 2026-12-23): test ROM 67's files from test ROM 66's sent files.

Usage: mknotes67.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 66's sent files (ROBOCOP_ARCADE_V9990_test66.txt, ROBOCOP_ARCADE_V9990_test66_TESTERS.txt,
           robocop_v9990_test66*.tcl)
  DST:     where test ROM 67's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 67's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=67 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=67 D4=1 CHEAT=1 INVULN=1)

Test ROM 67 is test ROM 66 with round 8, the inside of OMNI's building (steps OC0 to OC7). The older test ROMs' own news stay, under their own
titles. Everything else is word for word 66's, but for what PARTS, NOTES and PAGE change. A text that still waits for a figure holds TODO, and
the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402
from mknotes64 import after, para, swap  # noqa: E402

OLD = ("c8fadee575a7028e91d013bd2984a521d514f421ee8eb778c7beb7035181249f",
       "3f9d44ad9716ddb0e77acf398bd10767fd9a65534e1600980365df4bdfbc6eb7",
       "1642115fbdeacda711ea75e758458fc033a9fb6fe408a26b0e225b805626bc74")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 8, the inside of OMNI's building, is in. After round 7 the game types \"Code 3, OCP police. OMNI security in danger.\" and plays the whole round: seven floors, one "
    "above the other, and the six lifts between them; the thugs in their doorways, the man with the grenades, the sniper, the spikes out of the floor, the lasers from the "
    "ceiling, the bars that drop when he comes near, the turrets under the ceilings, the round robots with their bombs and their fire, up to seven of them on the screen, and on "
    "the top floor two big robots at the same time, ED-209 and a heavy olive one;",
    "the lifts are the arcade's: stand on one and hold up or down; let go, it stays where it is, also between two floors. The screen climbs, goes down and falls with him. "
    "During the last fight the lift down to the floor below still works;",
    "every enemy of the arcade's round comes in, at the arcade's places;",
    "in the last fight the olive robot has 50 of energy and ED-209 30. ENEMY shows the stronger one that is still alive, and stays full until it has 23 left, as in the arcade;",
    "the round's end is the arcade's: once the second robot has blown up, STAGE CLEAR, \"You've saved OMNI.\", the bonus of 60,000 points and \"Watch out. ROBOCOP!\";",
    "after round 8 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 9, the last one, is not in it yet;",
    "to go straight to round 8 (test ROMs only), hold the 8 key down from START until \"Code 3, OCP police.\" appears;",
    "the test number above his lives and on the turbo R's screen is 67;",
    "but for that, rounds 1 to 7 should look and sound as in test ROM 66."]

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet
PARTS = [("after round 7 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 8 is not in it yet",
          "after round 7 test ROMs 65 and 66 ended the game")]

KNOWN = [
    "an enemy waits out of sight until his sprites have room on the screen's lines. The V9990 shows 16 sprites on a line, and on each floor everybody stands on the same lines. If you "
    "shoot your way through, a thug waits one second twice in the whole round. With everybody left alive one or two wait at a time, 2 seconds as a rule, on the ground floor and from the "
    "third to the fifth; the fifth floor then shows seven enemies at the most, where the arcade has up to ten. Whoever still waits when RoboCop leaves a floor does not come any more;",
    "where a line is full all the same, a flame, a bomb's burst, a shot or a grenade loses a few lines for a moment, and an explosion may stand behind somebody. On the ground floor, with two "
    "dead thugs lying side by side, the man beside them may lose the lines of his feet for a quarter of a second; a round robot loses some lines in one picture of 2,900. In the "
    "very fullest pictures of the fifth floor, one in some thousands, a piece of a bomb's burst is left out. No character ever disappears whole;",
    "27 to 30 pictures a second as the round is played, 24 at the least on the fifth floor; with everybody left alive 21 at the least on the fourth floor and 12 to 28 on the fifth, "
    "where the arcade itself falls to 14. The game itself keeps its speed, 30 moves a second, also there, where the arcade slows down; so TIME can differ from the arcade's by some seconds;",
    "the colours: the two big robots of the last fight have 12 shades where the arcade has 15; the cages of the lifts have six greys where the arcade has fourteen, the middle ones a "
    "touch green; the floors are a little more sea-green, and the glass bricks of the ground floor have grey instead of dark blue inside; the small lamps of the spikes are black and "
    "grey instead of blue; the light of the standing lamps is a little smaller, with a harder and cooler edge; the crate on the sixth floor is a lighter brown when you go back down to it "
    "during the fight, and one floor further down ENEMY and its bar are brick red instead of crimson;",
    "when RoboCop, already dying, is hit once more in the last quarter of a second before the screen closes on him, he stays green while it closes and opens again, about two seconds. "
    "It can happen in every round; here it was so in four of ten deaths by the enemies' hits;",
    "if you go back down to the sixth floor during the last fight, the round robots that you left there come in from the screen's edge, where the arcade has them standing in their "
    "places; while a lift moves, RoboCop and its cage are 2 dots further along than in the arcade;",
    "after a lost life RoboCop has his gun in his hand at once and the tune goes on, as in the other rounds; STAGE CLEAR stands 8 lines lower than in the arcade, as in every "
    "round;",
    "the sound: the effects share one channel, as in every round, so a new one ends the one before it where the arcade plays several together. In the last fight the olive robot's cannon is "
    "heard at nearly every shot and cuts its own steps; without an OPL4 the robots' words, which share the channel, cover one shot in three. ED-209's shells are mostly covered by the "
    "steps. Shells of several turrets fired at the same moment sound once, and a round robot that blows up out of the picture is silent."]
WATCH = ("**Round 8, OMNI's building:** whether the scenery is whole and steady while the screen climbs with a lift, goes down and falls, with no row that comes late or stays "
         "at the top or the bottom edge; whether the lifts, the lasers, the spikes, the bars, the turrets and the round robots are whole and in the right colours; whether both "
         "big robots are whole, with no strip or square of wrong colours on them or beside them, above all while they walk, as one turns green at a hit, and when the lift goes "
         "down in the fight and up again; whether thin coloured lines cross the screen just above POWER and ENEMY; whether the screen's closing and the window's opening move "
         "evenly over black, with nothing left on it, after a death anywhere (on a lift between two floors too) and at the round's end; whether the music plays from the start, "
         "fades before the two robots and comes back with a tune of its own; the speed wherever many enemies are on the screen.")


LOOK = ("**Round 8, OMNI's building:** every floor and every lift, up and down, stopped halfway, a jump off it; the lasers and the spikes (let one hit you), the bars (punch "
        "them), the turrets (shoot them), the round robots (punch one, let a bomb and the fire hit you), the man with the grenades, the sniper, the thugs in the doorways, then the "
        "fight with both robots, between them, on either side and from the floor below: every character, machine and object whole and in its colours, any flicker, any sprite "
        "missing or cut; STAGE CLEAR while enemies are still alive (nobody should change colour); a death and the new life, at several places (on a lift, under a laser, between "
        "the two robots); the end of the round and what comes after it. With the OPL4 and without it: the music, the voices and the effects in round 8 (the lasers and both robots' "
        "guns among them), and whether any note rings on after GAME OVER, after the round's texts or after a life lost.")
SPEED = ("with everybody left alive 15 to 28; note any slowdown", "with everybody left alive 15 to 28; in round 8 27 to 30 as it is played, 24 at the least on the fifth floor; with "
         "everybody left alive 12 to 28 there; note any slowdown")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 66 (V9K TEST66)", "test ROM 67 (V9K TEST67)"), ("TEST66", "TEST67"),
                 ("ROBOCOP_ARCADE_V9990_test66", "ROBOCOP_ARCADE_V9990_test67"), ("robocop_v9990_test66", "robocop_v9990_test67"),
                 ('"66" above his lives', '"67" above his lives'), ("the test number (66)", "the test number (67)"),
                 ("Test ROM 66 (on the turbo R's screen", "Test ROM 67 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news66(t):
    """test ROM 66's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


F5 = ("after round 7 come the name entry and the title", "after round 8 come the name entry and the title")


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test66.txt")).read(), shas)
    s = after(s, "- round 7, the OMNI headquarters: hold the 7 key",
              wrap("round 8, OMNI's building: hold the 8 key down from START until its text (\"Code 3, OCP police.\") appears;", "-", "  "))
    out = part(s, s[:40], "New in test ROM 66:\n")
    out += "New in test ROM 67:\n" + bullets(NEW, False) + "\n\n"
    out += news66(part(s, "New in test ROM 66:\n", "New in test ROM 65:\n")) + "\n\n"
    out += blocks(part(s, "New in test ROM 65:\n", "New in test ROM 64:\n"), *PARTS[0], 1)
    t = part(s, "New in test ROM 64:\n", "Built from the public repository's main at ")
    t = blocks(t, *F5, 1)
    known = "Known missing or wrong in round 7 (the OMNI headquarters):\n"
    assert t.count(known) == 1
    t = t.replace(known, "Known missing or wrong in round 8 (OMNI's building):\n" + bullets(KNOWN, False) + "\n\n" + known)
    out += t
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=67 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test66_TESTERS.txt")).read(), shas)
    s = para(s, "Test ROM 67 (on the turbo R's screen",
             ("round 6, the second shooting range, and round 7, the OMNI headquarters, complete,", "round 6, the second shooting range, round 7, the OMNI headquarters, and round 8, the "
              "inside of OMNI's building, complete,"),
             ("After round 7 this test ROM goes back", "After round 8 this test ROM goes back"),
             ("the 2, 3, 4, 5, 6 and 7 keys held at START start the game at round 2, the bonus round, round 4, round 5, round 6 and round 7",
              "the 2, 3, 4, 5, 6, 7 and 8 keys held at START start the game at round 2, the bonus round, round 4, round 5, round 6, round 7 and round 8"))
    s = para(s, "5. **To start at a later round**",
             ("7 for round 7 (\"Emergency call!\").", "7 for round 7 (\"Emergency call!\"), 8 for round 8 (\"Code 3, OCP police.\")."),
             ("All six are also reached by play;", "All seven are also reached by play;"), first="5.", rest="   ")
    for a, b in ((*F5,), ("Rounds 5, 6 and 7 have not been on a real machine yet.", "Rounds 5 to 8 have not been on a real machine yet."),
                 ("and the end of round 7 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title).",
                  "the end of round 7 (STAGE CLEAR, the texts, round 8's text) and the end of round 8 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title)."),
                 *((a[0].upper() + a[1:], b[0].upper() + b[1:]) for a, b in PARTS)):
        s = blocks(s, a, b, 1)
    s = after(s, "- **Round 7, the OMNI headquarters:** whether the scenery", wrap(WATCH, "-", "  "))
    s = after(s, "- **Round 7, the OMNI headquarters:** the street with the car", wrap(LOOK, "-", "  "))
    s = blocks(s, *SPEED, 1)
    known = "## Known missing or wrong in round 7, the OMNI headquarters\n"
    s = swap(s, known, "## Known missing or wrong in round 8, OMNI's building\n" + bullets(KNOWN, True) + "\n\n" + known)
    out = s[:s.index("## New in test ROM 66\n")]
    out += "## New in test ROM 67\n" + bullets(NEW, True) + "\n\n"
    out += news66(part(s, "## New in test ROM 66\n", "## New in test ROM 65\n")) + "\n\n"
    return out + s[s.index("## New in test ROM 65\n"):]


KEYS = ("the 6 key (round 6, the second shooting range) or the 7 key (round 7, the OMNI headquarters) from START\n# until the round's text appears.",
        "the 6 key (round 6, the second shooting range), the 7 key (round 7, the OMNI headquarters) or the 8 key (round 8,\n# OMNI's building) from START until the round's text appears.")


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test67.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test67_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test66.tcl", "robocop_v9990_test66_cheat_F5.tcl", "robocop_v9990_test66_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test66", "test67").replace("TEST66", "TEST67").replace("test ROM 66", "test ROM 67").replace("Test ROM 66", "Test ROM 67")
        s = swap(s, *KEYS)
        assert not re.search(r"(?i)test ?(rom )?66", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test66", "test67")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test66.txt", "ROBOCOP_ARCADE_V9990_test66_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 66's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])66(?![0-9a-f])", ln):
                print("66? %s:%d: %s" % (f, i, ln[:160]))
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
