#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes68.py (ot6, 2026-12-24): test ROM 68's files from test ROM 67's sent files.

Usage: mknotes68.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 67's sent files (ROBOCOP_ARCADE_V9990_test67.txt, ROBOCOP_ARCADE_V9990_test67_TESTERS.txt,
           robocop_v9990_test67*.tcl)
  DST:     where test ROM 68's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 68's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=68 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=68 D4=1 CHEAT=1 INVULN=1)

Test ROM 68 is test ROM 67 with round 9, OMNI's tower, and the arcade's ending (steps OT0 to OT6): the whole game. The older test ROMs' own
news stay, under their own titles. Everything else is word for word 67's, but for what PARTS, NOTES and PAGE change. A text that still waits
for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402
from mknotes64 import after, para, swap  # noqa: E402

OLD = ("05e2a983c53e8078cd4f80850f1d65f3e70b41e81059a1e4d906afc15d7661f0",
       "bd0c65702e336176c689e70d91aff47a3bf92914cd70b2584336fd8807dfcfda",
       "c2989e462ac5ee93ca8e0fd31373f844b757cd1edebfa6f628aee11d98f51763")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 9, the last one, is in, and with it the arcade's ending: the whole game can now be played, from START to THE END. After round 8 the game types \"Code 4, code 4. OMNI president "
    "kidnapped. Protect the innocent.\";",
    "round 9 is the arcade's: seven floors up the shaft of OMNI's tower and the seven lifts between them, one of them a long one with three stops on its way; the thugs in their doorways, "
    "the four with flamethrowers, which they fire straight down from a floor's edge, the men with the grenades, thirty-five turrets, the round robots with their bombs and their fire, the lasers and the spikes; then the top floor, with the "
    "city behind its windows, a last ED-209 with 60 of energy, which now also fires homing missiles, and the kidnapper with OMNI's president;",
    "the missiles follow RoboCop. A shot, a punch or RoboCop himself destroys them;",
    "the kidnapper hides behind the president and can only be hit for the half second in which he leans out to shoot. Then the president thanks RoboCop, with the arcade's words and "
    "its three lines of bonus;",
    "the ending is the arcade's: RoboCop drives through the city while the credits go by, the arcade's own first and whole, then this port's, up to THE END & ALL OVER. After it "
    "270,000 points, the name entry when the score makes the table, BEST PLAYERS and the title;",
    "to go straight to round 9 (test ROMs only), hold the 9 key down from START until \"Code 4, code 4.\" appears; for the ending alone the 0 key, until RoboCop's car appears;",
    "the test number above his lives and on the turbo R's screen is 68;",
    "mended in rounds 4, 5, 7 and 8, and right in round 9 from the start: when the screen closed over RoboCop after a lost life, or opened again, the whole scenery could jump or tear for one "
    "picture, a sixtieth of a second, above all with an OPL4, whose music sometimes held the program at that very moment. The V9990's own signal makes that change now, as it does in "
    "play. Rounds 1 and 2 are as they were: with an OPL4 such a picture can still come there, in our emulator in one death of four in round 1 and in one of twelve in round 2;",
    "but for that, rounds 1 to 8 should look and sound as in test ROM 67."]

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet
PARTS = [("after round 8 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 9, the last one, is not in it yet",
          "after round 8 test ROM 67 ended the game")]

KNOWN = [
    "an enemy waits out of sight until his sprites have room on the screen's lines, as in round 8: on the floors 1F, 3F, 4F, 5F and 9F at most three men stand on one floor at once. It is seen "
    "most on 4F, where the arcade has seven men, who can be seen from 3F already: here there are three, and the five behind that floor's door come out one by one as others fall, the first "
    "after 1.4 to 7 seconds, the others after 8 to 24. On 1F the fourth man comes 3 to 6 seconds late, and the round robot of 5F waits until another enemy there is gone. Whoever still waits "
    "when RoboCop leaves a floor does not come any more;",
    "where a line is full all the same, an explosion, a shot, a grenade, a robot's fire or the flash of RoboCop's gun goes behind somebody or loses some lines for a moment; the turrets always "
    "stand behind the men; somebody who is hit may stay bent for a moment before he falls, and a body may go a little early. No character loses a line;",
    "28 to 30 pictures a second as a rule, on the top floor and in the last fight always; fewer where the screen is full: from 3F to 5F 21 at the least, on the long lift and on 9F 15, with an "
    "OPL4 15 and 13. The game itself keeps its speed, 30 moves a second, also there;",
    "the colours: the warm haze over the city's horizon is plain sky, some low houses have lost the pattern of their windows and the far ones are a shade darker; the lamps on the wall have "
    "fewer yellows; on the top floor the model of the city on its table is darker, with fewer shades, and the bin is browner; the lifts' cages have six neutral greys; the box with the president's words is not quite black;",
    "the last fight and the rescue: the president looks free a thirtieth of a second early, the cursor behind his words blinks by its own clock, and the screen may rest a dot or two further "
    "along than the arcade's;",
    "the sound: the effects share one channel, as in every round, so a new one ends the one before it where the arcade plays several together. In the last fight half of ED-209's shells are "
    "not heard beside its steps and its words, without an OPL4 two thirds of them, more than half of its cannon's shots and two in five of the missiles' launches. A missile's launch "
    "is a little duller and ends a tenth of a second sooner. A round robot that blows up out of the picture is silent;",
    "after a lost life RoboCop has his gun in his hand at once and the tune goes on, as in the other rounds, and he cannot be hit for about a second longer than in the arcade; while a lift "
    "moves RoboCop and its cage are 2 dots further along; one turret of 10F, seldom one of 5F, stands and shoots here that the arcade leaves out in most games because its list of objects is "
    "full;",
    "when RoboCop, already dying, is hit once more in the last quarter of a second before the screen closes on him, he stays green while it closes and opens again, about two seconds, as in "
    "every round;",
    "HI starts at 50000 again in every new game, as in every round and test ROM so far; the arcade keeps the best score until it is switched off;",
    "the ending is 2.2 seconds longer than the arcade's: this port's own lines follow the arcade's credits."]
WATCH = ("**Round 9, OMNI's tower:** whether the scenery is whole and steady while the screen climbs with a lift, goes down and falls, with no row that comes late or stays at the top or the "
         "bottom edge, above all on the long lift; whether the lifts, the lasers, the spikes, the turrets and the round robots are whole and in the right colours, and whether a lift's cage "
         "ever changes by a dot or a shade while it moves; on the top floor, whether the city behind the windows moves evenly, slower than the wall, with no window that shows a piece of "
         "wall or a block that looks wrong; whether ED-209, its missiles, the kidnapper and the president are whole, with no strip or square of wrong colours on them or beside them; whether "
         "thin coloured lines cross the screen just above POWER and ENEMY; whether the screen's closing and the window's opening move evenly over black after a death anywhere; the black box "
         "with the president's words and its letters; the speed wherever many enemies are on the screen.")
ENDING = ("**The ending:** whether the last picture fades to black evenly, with no colour that jumps; whether the car's picture comes up whole; whether the buildings slide by evenly, behind the "
          "window's edge and the car's pillar alone; whether every line of the credits is whole and moves evenly, with no letter cut or left behind; whether the music plays from its start to the "
          "name entry, with the OPL4 and without it.")

LOOK = ("**Round 9, OMNI's tower:** every floor and every lift, up and down, stopped halfway, a jump off it; the long lift with a stop on each of its three floors; the lasers and the spikes (let one "
        "hit you), the turrets (shoot them), the round robots (punch one, let a bomb and the fire hit you), the men with the grenades, the men with the flamethrowers, the thugs in the doorways; on "
        "the top floor walk back and forth before the last fight; then ED-209 from near and from far, its missiles (shoot one, punch one, let one hit you); the kidnapper (shoot while he hides and "
        "while he leans out, punch him); a death and the new life at several places (on a lift, under a laser, beside ED-209, before the kidnapper). With the OPL4 and without it: the music, the "
        "voices and the effects (the missiles, the lasers and ED-209's cannon among them), and whether any note rings on after GAME OVER, after the round's texts or after a life lost.")
SPEED = ("with everybody left alive 12 to 28 there; note any slowdown", "with everybody left alive 12 to 28 there; in round 9 13 to 30; note any slowdown")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 67 (V9K TEST67)", "test ROM 68 (V9K TEST68)"), ("TEST67", "TEST68"),
                 ("ROBOCOP_ARCADE_V9990_test67", "ROBOCOP_ARCADE_V9990_test68"), ("robocop_v9990_test67", "robocop_v9990_test68"),
                 ('"67" above his lives', '"68" above his lives'), ("the test number (67)", "the test number (68)"),
                 ("Test ROM 67 (on the turbo R's screen", "Test ROM 68 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news67(t):
    """test ROM 67's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


F5 = ("after round 8 come the name entry and the title", "after round 9 comes the ending, then the name entry and the title")


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test67.txt")).read(), shas)
    s = after(s, "- round 8, OMNI's building: hold the 8 key",
              wrap("round 9, OMNI's tower: hold the 9 key down from START until its text (\"Code 4, code 4.\") appears;", "-", "  ") + "\n" +
              wrap("the ending: hold the 0 key down from START until RoboCop's car appears;", "-", "  "))
    out = part(s, s[:40], "New in test ROM 67:\n")
    out += "New in test ROM 68:\n" + bullets(NEW, False) + "\n\n"
    t = news67(part(s, "New in test ROM 67:\n", "New in test ROM 66:\n")) + "\n\n"
    out += blocks(t, *PARTS[0], 1)
    t = part(s, "New in test ROM 66:\n", "Built from the public repository's main at ")
    t = blocks(t, *F5, 1)
    known = "Known missing or wrong in round 8 (OMNI's building):\n"
    assert t.count(known) == 1
    t = t.replace(known, "Known missing or wrong in round 9 (OMNI's tower) and in the ending:\n" + bullets(KNOWN, False) + "\n\n" + known)
    out += t
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=68 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test67_TESTERS.txt")).read(), shas)
    s = para(s, "Test ROM 68 (on the turbo R's screen",
             ("round 7, the OMNI headquarters, and round 8, the inside of OMNI's building, complete,", "round 7, the OMNI headquarters, round 8, the inside of OMNI's building, and round 9, "
              "OMNI's tower, the last one, complete, the ending,"),
             ("After round 8 this test ROM goes back to the title (the name entry first when the score makes the table): the stages after it come in later test ROMs.",
              "It is the whole game: after the ending come the name entry, when the score makes the table, and the title."),
             ("the 2, 3, 4, 5, 6, 7 and 8 keys held at START start the game at round 2, the bonus round, round 4, round 5, round 6, round 7 and round 8",
              "the 2, 3, 4, 5, 6, 7, 8, 9 and 0 keys held at START start the game at round 2, the bonus round, round 4, round 5, round 6, round 7, round 8, round 9 and the ending"))
    s = para(s, "5. **To start at a later round**",
             ("8 for round 8 (\"Code 3, OCP police.\").", "8 for round 8 (\"Code 3, OCP police.\"), 9 for round 9 (\"Code 4, code 4.\"), 0 for the ending (until RoboCop's car appears)."),
             ("All seven are also reached by play;", "All nine are also reached by play;"), first="5.", rest="   ")
    for a, b in ((*F5,), ("Rounds 5 to 8 have not been on a real machine yet.", "Rounds 5 to 9 and the ending have not been on a real machine yet."),
                 ("and the end of round 8 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title).",
                  "the end of round 8 (STAGE CLEAR, the texts, round 9's text) and the end of round 9 (the president's words, the fade, the ending, the name entry, BEST PLAYERS and the title)."),
                 *((a[0].upper() + a[1:], b[0].upper() + b[1:]) for a, b in PARTS)):
        s = blocks(s, a, b, 1)
    s = after(s, "- **Round 8, OMNI's building:** whether the scenery", wrap(WATCH, "-", "  ") + "\n" + wrap(ENDING, "-", "  "))
    s = after(s, "- **Round 8, OMNI's building:** every floor", wrap(LOOK, "-", "  "))
    s = blocks(s, *SPEED, 1)
    known = "## Known missing or wrong in round 8, OMNI's building\n"
    s = swap(s, known, "## Known missing or wrong in round 9, OMNI's tower, and in the ending\n" + bullets(KNOWN, True) + "\n\n" + known)
    out = s[:s.index("## New in test ROM 67\n")]
    out += "## New in test ROM 68\n" + bullets(NEW, True) + "\n\n"
    out += news67(part(s, "## New in test ROM 67\n", "## New in test ROM 66\n")) + "\n\n"
    return out + s[s.index("## New in test ROM 66\n"):]


KEYS = ("the 7 key (round 7, the OMNI headquarters) or the 8 key (round 8,\n# OMNI's building) from START until the round's text appears.",
        "the 7 key (round 7, the OMNI headquarters), the 8 key (round 8,\n# OMNI's building) or the 9 key (round 9, OMNI's tower) from START until the round's text appears; the 0 key for the "
        "ending,\n# until RoboCop's car appears.")


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test68.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test68_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test67.tcl", "robocop_v9990_test67_cheat_F5.tcl", "robocop_v9990_test67_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test67", "test68").replace("TEST67", "TEST68").replace("test ROM 67", "test ROM 68").replace("Test ROM 67", "Test ROM 68")
        s = swap(s, *KEYS)
        assert not re.search(r"(?i)test ?(rom )?67", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test67", "test68")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test67.txt", "ROBOCOP_ARCADE_V9990_test67_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 67's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])67(?![0-9a-f])", ln):
                print("67? %s:%d: %s" % (f, i, ln[:160]))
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
