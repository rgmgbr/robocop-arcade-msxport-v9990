#!/usr/bin/env python3
"""tools/v9k/jyt55/mknotes55.py (jyt55, 2026-12-18): test ROM 55's files from test ROM 54's sent files.

Usage: mknotes55.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 54's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test54.txt,
           ROBOCOP_ARCADE_V9990_test54_TESTERS.txt, robocop_v9990_test54*.tcl)
  DST:     where test ROM 55's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 55's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=55 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=55 D4=1 CHEAT=1 INVULN=1)

Test ROM 55 is test ROM 54 with round 4, the junk yard. Kept word for word from 54's files: the known differences of
rounds 1, 2 and 3 (but the bonus round's last line: the game goes on now), and the testers' page from "What you need" on.
A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes49 import cut_bullet, rewrite_bullet  # noqa: E402

OLD_SHA = "2b375372977e2d02ebb7d215d4ebed11937b181bc49195dc7ad26876c7e0bf6f"
F5_ROM = "ROBOCOP_ARCADE_V9990_test55_cheat_F5.ROM"
INV_ROM = "ROBOCOP_ARCADE_V9990_test55_cheat_INVUL_F5.ROM"
F5_TCL = "robocop_v9990_test55_cheat_F5.tcl"
INV_TCL = "robocop_v9990_test55_cheat_INVUL_F5.tcl"

# ---- what is new (the notes: after a semicolon list; the testers' page: sentences)
NEW = [
    "round 4, the arcade's junk yard, is in. After the bonus round the game types \"Gangsters in junk yard. Mop them up, "
    "ROBOCOP.\" and plays the whole round: the street with its conveyor and its magnets, the pit with the two presses, the "
    "girders and the sniper, the lift, the upper street with the hostage and the motorcycle, and at its end the two "
    "vehicles with their arms, their claws and their riders;",
    "every enemy of the arcade's round comes in, many of them at once (the MSX2 edition shows one on the street and one up "
    "high);",
    "the sniper's rifle is the arcade's third weapon: once he is gone, pick it up;",
    "the round's end is the arcade's: the last man gives himself up and talks, STAGE CLEAR, \"Super! Robocop!\" and the bonus "
    "of 30,000 points;",
    "after round 4 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. "
    "The arcade's next round (the fifth) is not in it yet;",
    "to go straight to round 4 (this test ROM only), hold the 4 key down from START until \"Gangsters\" appears. That takes "
    "about 17 seconds: the story and round 1's text come first, and fire does not skip them. The 2 key still starts at round 2 "
    "and the 3 key at the bonus round;",
    "in every round, after RoboCop loses a life the window now opens on him standing, as in the arcade. Until now it opened on him "
    "still kneeling, or, every other time, without him until the play started;",
    "with an OPL4, the last note of GAME OVER's tune no longer rings on for 2.5 seconds;",
    "the test number above his lives and on the turbo R's screen is 55;",
    "but for that, rounds 1, 2 and 3 should look and sound as in test ROM 54."]

CHEATS = [
    "F5 ends the round at once, as if it were cleared, and goes on to the next one (in rounds 1, 2 and 4 the screen closes "
    "first; after round 4 come the name entry and the title); F4 fills RoboCop's energy;",
    "in the INVUL ROM RoboCop also loses no energy and no life, and the clock stops at 0:01 instead of running out (the "
    "bonus round's TIME runs as always). To play invulnerable only, leave F5 alone."]

# the steps' reports (build/archive/jy3 to jy10): what a player can see or hear
KNOWN4 = [
    "an enemy waits out of sight until his sprites have room on the screen's lines: about 1 second as a rule, 6 at most in "
    "our runs. He may then walk in from the screen's edge instead of standing at his place;",
    "a player who shoots nobody never sees five to nine of the enemies near the lift: they wait for room on the street and "
    "come in below the view as he rides up. A player who shoots as he goes meets nearly all of them;",
    "the two vehicles come only once everybody who still waits is in;",
    "where the screen's lines are full, a thin strip of a character, of a crate or of the magnet under the score may be "
    "missing for a picture or two: in 1 or 2 pictures of 100, and in about 3 of 10 in the vehicles' fight if everybody else is "
    "still alive. No character ever disappears whole;",
    "in the vehicles' fight some hits do not flash the vehicle green (about 1 in 20 when you meet the left one first, 1 in 3 "
    "when you meet the right one first). Every hit counts;",
    "some explosions of that fight begin a tenth or two of a second late, are a little narrower or end a moment early (about 1 "
    "in 12; 2 in 5 if everybody else is still alive). With both vehicles destroyed within 4 seconds, about 3 of their 60 are "
    "not shown;",
    "a shot of RoboCop's or an enemy's may vanish for one picture where much stands at the same height (about 1 picture in "
    "250);",
    "fewer pictures a second where the crowd is fullest: 28 to 30 as a rule, 17 to 24 on the lift and in the vehicles' fight "
    "with everybody alive, 12 in that fight's slowest second on the FS-A1ST. The game itself keeps its speed (29 to 30 "
    "moves a second), also where the arcade slows down;",
    "the colours: the farthest houses on the horizon and the sky's fine dots take the sky's one colour, one crate's yellow "
    "frame is cream, and the presses, the lift's tower and the concrete have fewer shades than the arcade's;",
    "by the three falling slabs the press's pillars lose their top lines for a moment; a grenade thrown up at a press falls "
    "through its top; the presses run up to 0.15 second ahead of the arcade's;",
    "at the round's end the grenades pass behind the last man's words and behind the score's lines, and STAGE CLEAR stands 8 "
    "lines lower than in the arcade (as in rounds 1 and 2);",
    "after a lost life RoboCop has his gun in his hand at once and the tune goes on, as in rounds 1 and 2; in the arcade he "
    "draws it again and the tune starts over;",
    "TIME stays yellow in its last 30 seconds, as in this port's other rounds; in the arcade it turns red;",
    "after a hit RoboCop is green as long as in the arcade here; in rounds 1 and 2 he still is for twice as long (0.27 "
    "second for the arcade's 0.13);",
    "without an OPL4 the effects and the voices share one channel, so one may cut another short, as in every round;",
    "not a fault: standing still at the round's start costs RoboCop a life in about 9 seconds, in the arcade too."]

WATCH4 = ("**Round 4, the junk yard:** whether the scenery is whole and steady while the screen scrolls, up the lift too, with "
          "no block that looks wrong or repeated; whether the presses, the lift, the magnets and the two vehicles are whole, with "
          "no strip or square of wrong colours on them or beside them, above all while a vehicle moves; when a vehicle turns or the "
          "other one comes to the front, the picture may hold for a moment (about 0.06 second) but should never show garbage; "
          "whether thin coloured lines cross the screen just above POWER and ENEMY; whether the screen's closing and the window's "
          "opening move evenly over black, with nothing left on it, after a death anywhere (in a vehicle's claws too) and at the "
          "round's end; the speed in the fight and wherever many enemies are on the screen;")

LOOK4 = ("- **Round 4, the junk yard:** the street with the conveyor, the pit with the two presses, the girders, the lift, the "
         "upper street, then the two vehicles' fight and the arrest: every character, machine and object whole and in its "
         "colours, any flicker, any sprite missing or cut; the vehicles' claws, which should open and close without trembling (let "
         "one catch you standing, then crouching); STAGE CLEAR while enemies are still alive (nobody should change colour); a death "
         "and the new life, at several places and in the fight; the end of the round and what comes after it. With the OPL4 and "
         "without it: the music, the voices and the effects in round 4, and whether any note rings on after GAME OVER, after the "
         "arrest's texts or after a life lost in the claws.")
SPEED4 = ("28 to 30 on the street, 22 to 30 on the lift, about 26 in the vehicles' fight and 17 in its slowest second (12 on "
          "the FS-A1ST)")

START_NOTES = [
    "round 2: hold the 2 key down from START until round 2's text (\"Disturbance in old town.\") appears;",
    "round 3, the bonus round: hold the 3 key down from START until its text (\"Shooting practice,\") appears;",
    "round 4, the junk yard: hold the 4 key down from START until its text (\"Gangsters\") appears;",
    "the story and round 1's text (\"Riot on the downtown main street!\") come first, and fire does not skip them: keep the "
    "key down all through them, 13 to 17 seconds. Let go early, the game starts at round 1."]
START5 = ("**To start at a later round** (this test ROM only), hold a key of the keyboard's top row down from START until the "
          "round's text appears, then let it go: 2 for round 2 (\"Disturbance in old town.\"), 3 for the bonus round "
          "(\"Shooting practice,\"), 4 for round 4 (\"Gangsters\"). The story and round 1's text (\"Riot on the downtown main "
          "street!\") come first, and fire does not skip them, so keep the key down all through them, 13 to 17 seconds. Without a "
          "key, or with one let go early, the game starts at round 1. "
          "All three are also reached by play; please play it that way at least once.")
INTRO_T = ("Test ROM 55 (on the turbo R's screen: \"ROBOCOP V9K TEST55 OPL4 MONITOR\"): rounds 1 and 2, the shooting bonus round "
           "(round 3) and round 4, the junk yard, complete, the front (the title, the attract, the start, GAME OVER and the "
           "name entry), the rounds' openings (the story, the texts between the rounds, PLAYER 1 READY? and the shutter), with "
           "OPL4 support. After round 4 this test ROM goes back to the title (the name entry first when the score makes the "
           "table): the rounds after it come in later test ROMs. In this test ROM only, the 2, 3 and 4 keys held at START start "
           "the game at round 2, the bonus round and round 4 (see \"Loading and starting\"). File: "
           "ROBOCOP_ARCADE_V9990_test55.ROM (2 MiB, Konami SCC). SHA-256: %s.")
END3_OLD = "- after the closing words the game ends, and the table of best players shows RD 02"
KN3 = "Known missing or wrong in round 3 (the bonus round):\n"
KN2 = "Known missing or wrong in round 2 (map 2):\n"
KN1 = "Known missing or wrong in round 1 and the front:\n"


def top_cheats(sha_f5, sha_inv):
    return ("Cheat ROMs for play tests (see \"The cheat ROMs\"), each with its own script:\n"
            "  %s, %s\n    SHA-256: %s\n  %s, %s\n    SHA-256: %s\n" % (F5_ROM, F5_TCL, sha_f5, INV_ROM, INV_TCL, sha_inv))


def common(s, sha):
    for a, b in (("test ROM 54 (V9K TEST54)", "test ROM 55 (V9K TEST55)"), ("TEST54", "TEST55"),
                 ("ROBOCOP_ARCADE_V9990_test54", "ROBOCOP_ARCADE_V9990_test55"),
                 ("robocop_v9990_test54", "robocop_v9990_test55"), (OLD_SHA, sha),
                 ('"54" above his lives', '"55" above his lives'), ("the test number (54)", "the test number (55)"),
                 ("the test number (54),", "the test number (55),"), ("right after the test number (54)", "right after the test number (55)")):
        s = s.replace(a, b)
    return s


def para(*words):
    return wrap(" ".join(words), "", "")


def notes(src, sha, main_sha, sha_f5, sha_inv):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test54.txt")).read(), sha)
    head = s[:s.index("File: ")]
    kn3 = s[s.index(KN3):s.index(KN2)]
    kn2 = s[s.index(KN2):s.index(KN1)]
    kn1 = s[s.index(KN1):s.index("What earlier test ROMs changed is in their own notes.")]
    kn3, _ = cut_bullet(kn3, END3_OLD)
    kn3 = kn3.rstrip("\n").rstrip(";") + ".\n\n"
    out = head
    out += ("File: ROBOCOP_ARCADE_V9990_test55.ROM (2 MiB, Konami SCC)\nSHA-256: %s\n" % sha) + top_cheats(sha_f5, sha_inv)
    out += s[s.index("\nHow to run: "):s.index("Starting at a later round (test ROMs only)")]
    out += "Starting at a later round (test ROMs only), with the keyboard's top row:\n" + bullets(START_NOTES, False) + "\n\n"
    out += "New in test ROM 55:\n" + bullets(NEW, False) + "\n\n"
    out += "The cheat ROMs (the same code with extra keys):\n" + bullets(CHEATS, False) + "\n\n"
    out += "Known missing or wrong in round 4 (the junk yard):\n" + bullets(KNOWN4, False) + "\n\n"
    out += kn3 + kn2 + kn1
    out += para("What earlier test ROMs changed is in their own notes.") + "\n\n"
    out += para("Built from the public repository's main at %s in a fresh clone (make rom TAG=55 D4=1, make test; the cheat "
                "ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha) + "\n"
    return out


def page(src, sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt")).read(), sha)
    title = s[:s.index("Test ROM 54 (on the turbo R's screen")]
    fan = s[s.index("This is a fan port of Data East's"):s.index("## New in test ROM 54\n")]
    watch = s[s.index("## Please watch on the real machines\n"):s.index("## The cheat ROMs (for play tests)\n")]
    i = watch.index("- **The bonus round:**")
    watch = watch[:i] + wrap(WATCH4.rstrip(";.") + ".", "-", "  ") + "\n" + watch[i:]
    kn3 = s[s.index("## Known missing or wrong in the bonus round\n"):s.index("## Known missing or wrong in round 2\n")]
    kn3, _ = cut_bullet(kn3, "- After the closing words the game ends, and the table of best players shows RD 02")
    kn2 = s[s.index("## Known missing or wrong in round 2\n"):s.index("## What you need\n")]
    rest = s[s.index("## What you need\n"):]
    i = rest.index("5. **To start at a later round**")
    k = rest.index("\n\n", i)
    rest = rest[:i] + wrap(START5, "5.", "   ") + rest[k:]
    rest = once(rest, "- **The motorcycle** (in round 1", wrap(LOOK4[2:], "-", "  ") + "\n- **The motorcycle** (in round 1")
    rest = rewrite_bullet(rest, "- **The front and the opening:**",
                          "and the end of the bonus round (the name entry, BEST PLAYERS and the title)",
                          "the end of the bonus round (round 4's text, PLAYER 1 READY? and the shutter) and the end of round 4 "
                          "(the arrest, STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title)")
    rest = rewrite_bullet(rest, "- what you saw, when", "for round 2 and the bonus round, whether you started there with a key or "
                          "came by play", "for round 2, the bonus round and round 4, whether you started there with a key or came by "
                          "play")
    rest = rewrite_bullet(rest, "- **Speed:**", "17 to 29 in the van's fight;", "17 to 29 in the van's fight; in round 4 " + SPEED4 + ";")
    out = title + para(INTRO_T % sha) + "\n\n" + fan
    out += "## New in test ROM 55\n" + bullets(NEW, True) + "\n\n"
    out += watch
    out += "## The cheat ROMs (for play tests)\n"
    out += para("Two more ROMs, built from the same code with extra keys, each with its own openMSX script: %s and %s."
                % (F5_ROM, INV_ROM)) + "\n" + bullets(CHEATS, True) + "\n\n"
    out += "## Known missing or wrong in round 4, the junk yard\n" + bullets(KNOWN4, True) + "\n\n"
    out += kn3.rstrip("\n") + "\n\n" + kn2 + rest
    return out


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    texts = {"ROBOCOP_ARCADE_V9990_test55.txt": notes(src, sha, main_sha, sha_f5, sha_inv),
             "ROBOCOP_ARCADE_V9990_test55_TESTERS.txt": page(src, sha)}
    # the openMSX scripts: test ROM 54's three, renumbered, the 4 key beside the 2 and 3 keys
    old = set()
    for t in ("robocop_v9990_test54.tcl", "robocop_v9990_test54_cheat_F5.tcl", "robocop_v9990_test54_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test54", "test55").replace("TEST54", "TEST55").replace("test ROM 54", "test ROM 55").replace(
            "Test ROM 54", "Test ROM 55")
        s = once(s, "# robocop_game the V9990's output again. To start at a later round (test ROMs only): hold the 2 key (round 2)\n"
                    "# or the 3 key (the shooting bonus round) from START until the round's text appears.\n",
                 "# robocop_game the V9990's output again. To start at a later round (test ROMs only): hold the 2 key (round 2),\n"
                 "# the 3 key (the shooting bonus round) or the 4 key (round 4, the junk yard) from START until the round's text\n"
                 "# appears.\n")
        assert not re.search(r"(?i)test ?(rom )?54", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test54", "test55")] = s
    # the lines test ROM 54's files already had are not checked for length
    for f in ("ROBOCOP_ARCADE_V9990_test54.txt", "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), sha).split("\n"))
    bad = 0
    for f, text in texts.items():
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])54(?![0-9a-f])", ln):
                print("54? %s:%d: %s" % (f, i, ln[:160]))
        print("%s: %d lines" % (f, text.count("\n")))
    if bad:
        print("not written: barred or long lines", bad)
        return 1
    for f, text in texts.items():
        open(os.path.join(dst, f), "w").write(text)
    print("written", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
