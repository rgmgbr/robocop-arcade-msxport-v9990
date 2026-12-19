#!/usr/bin/env python3
"""tools/v9k/nft57/mknotes57.py (nft57, 2026-12-19): test ROM 57's files from test ROM 56's sent files.

Usage: mknotes57.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 56's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test56.txt,
           ROBOCOP_ARCADE_V9990_test56_TESTERS.txt, robocop_v9990_test56*.tcl)
  DST:     where test ROM 57's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 57's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=57 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=57 D4=1 CHEAT=1 INVULN=1)

Test ROM 57 is test ROM 56 with round 5, the narcotics factory. Kept word for word from 56's files: the known differences of rounds 1
to 4, and the testers' page from "What you need" on. A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes49 import rewrite_bullet  # noqa: E402

OLD = ("917c775e10ed67a015ec5faeded1ef2647a79c9dc7b02f4f6a7bff18726c0594",
       "902586d7bdc07199c9a8c19fd5ae76e802581dcf27431cd59ebbf5c375a559be",
       "6014659560f7b12fc9e2df2c88ca4dc9504be5e3d03f0a7a28764976f24df97e")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 5, the arcade's narcotics factory, is in. After round 4 the game types \"Narcotics factory is discovered. Uphold the law.\" "
    "and plays the whole round: the street with the police car, the factory's floors with the six stairs between them, the slabs that "
    "fall, the two pairs of clamps that hold RoboCop, the sniper, the bar that drops, the roof with the hostage, and at its end the "
    "crane with its chain and its ball;",
    "every enemy of the arcade's round comes in, at the arcade's places (the MSX2 edition shows one on the floor and one up high);",
    "the sniper's rifle is the arcade's third weapon, as in round 4: once he is gone, pick it up. One shot of it breaks a slab or the "
    "bar;",
    "the crane has 30 of energy: shoot the cab at its window. The ball stops the shots, and its blow throws RoboCop;",
    "the round's end is the arcade's: the crane blows up, STAGE CLEAR, \"A heavy blow for criminals.\", the bonus of 40,000 points and "
    "\"Standby for next call.\";",
    "after round 5 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The "
    "arcade's next stage (the second shooting range) is not in it yet;",
    "to go straight to round 5 (this test ROM only), hold the 5 key down from START until \"Narcotics\" appears. That takes about 17 "
    "seconds: the story and round 1's text come first, and fire does not skip them. The 2, 3 and 4 keys still start at round 2, the "
    "bonus round and round 4;",
    "the test number above his lives and on the turbo R's screen is 57;",
    "but for that, rounds 1 to 4 should look and sound as in test ROM 56."]

CHEATS = [
    "F5 ends the round at once, as if it were cleared, and goes on to the next one (in rounds 1, 2, 4 and 5 the screen closes first; "
    "after round 5 come the name entry and the title); F4 fills RoboCop's energy;",
    "in the INVUL ROM RoboCop also loses no energy and no life, and the clock stops at 0:01 instead of running out (the bonus round's "
    "TIME runs as always). To play invulnerable only, leave F5 alone."]

# the steps' reports (build/archive/nf3 to nf9): what a player can see or hear
KNOWN5 = [
    "an enemy waits out of sight until his sprites have room on the screen's lines: 4 seconds at most if you shoot your way through, up "
    "to 11 if you kill few of them. The crane comes only once everybody who still waits is in;",
    "where a floor is full, the lowest strip of a barrel, of a crate or of the police car beside POWER, or of somebody by them, can be "
    "missing for a moment (a second at most), and a falling slab or a bullet can lose a few lines behind the score. The crate on the "
    "roof lacks a part for one picture if you hit it with four people around it. No character ever disappears whole;",
    "30 pictures a second as the round is played; with everybody left alive, 16 to 24 for some seconds on the second stairs and at the "
    "left end of the long floor above them. The game itself keeps its speed, 30 moves a second, also there, where the arcade slows "
    "down; so TIME can differ from the arcade's by up to 10 seconds;",
    "the colours: the barrels, the tanks, the machines and the roof's slab have fewer shades than the arcade's, the EXIT sign is greyer, "
    "RoboCop's blue-greys are plain grey behind the score, the light on the skin of the sniper and of the man with the chainsaw is a "
    "little more orange, and the dot of the bullets is a lighter red;",
    "the man with the chainsaw walks in front of the rail's legs; of two men, or of two explosions, that overlap the other one may be in "
    "front; the edges of two of the stairs show a tenth of a second early as the view climbs;",
    "the picture stands still for up to a tenth of a second as the crane comes and as STAGE CLEAR appears. An explosion over the dying "
    "crane can come 1/60 second early. As the screen closes after a death the darkest grey turns black at once;",
    "an enemy's grenade flies 1/30 second later in about half the throws; with the three-way gun three shots that hit at once make one "
    "star; the spark of a shot straight up at a ceiling is not upside down; as you take the sniper's rifle the top edge of its icon "
    "turns red 1/60 second after the rest;",
    "if you punch with UP held, RoboCop's legs stay as they were, where the arcade puts them together; at STAGE CLEAR he puts his gun "
    "away a tenth of a second late, and STAGE CLEAR stands 8 lines lower than in the arcade, as in every round;",
    "after a lost life RoboCop has his gun in his hand at once and the tune goes on, as in the other rounds; in the arcade he draws it "
    "again and the tune starts over;",
    "the effects have one channel, as in every round: while you shoot, the sounds of the crane's chain and ball are often cut short; "
    "without an OPL4 the voices share that channel too. In the F5 ROMs without an OPL4, F5 at STAGE CLEAR lets the jingle play on for 4 "
    "seconds;",
    "not a fault: on the factory's lowest floor the view goes on to the left only once you have come down the second stairs again, in the "
    "arcade too."]

WATCH5 = ("**Round 5, the narcotics factory:** whether the scenery is whole and steady while the screen climbs along the stairs, with the "
          "walls and the stairs never a step apart and no block that looks wrong or repeated; whether the stairs' plates cover whoever "
          "climbs behind them; whether the slabs, the clamps, the bar, the crane, its chain and its ball are whole, with no strip or "
          "square of wrong colours on them or beside them, above all while the crane moves and when it turns green at a hit; as the "
          "crane comes in and as STAGE CLEAR appears the picture may hold for a moment (up to 0.1 second) but should never show garbage; "
          "whether thin coloured lines cross the screen just above POWER and ENEMY; whether the screen's closing and the window's opening "
          "move evenly over black, with nothing left on it, after a death anywhere (on a stair and in the clamps too) and at the round's "
          "end; the speed wherever many enemies are on the screen;")
# (nf8's report, "For a real machine with an OPL4": inferred, openMSX cannot show it)
WATCH_OPL = ("**With an OPL4, in every round:** whether, now and then, a few lines just under the score or just above POWER flash in wrong "
             "colours for an instant as a voice, a thud or the crane's chain starts;")

LOOK5 = ("**Round 5, the narcotics factory:** the street, every floor and every stair, up and down again, the slabs, both pairs of clamps "
         "(let them catch you standing, then crouching), the sniper, the bar, the roof with the hostage, then the crane's fight: every "
         "character, machine and object whole and in its colours, any flicker, any sprite missing or cut; STAGE CLEAR while enemies are "
         "still alive (nobody should change colour); a death and the new life, at several places and under the ball; the end of the round "
         "and what comes after it. With the OPL4 and without it: the music, the voices and the effects in round 5 (the clamps, the "
         "crane's chain and its ball among them), and whether any note rings on after GAME OVER, after the round's texts or after a life "
         "lost.")
SPEED5 = ("in round 5 30 as it is played; with everybody left alive 18 to 20 on the second stairs and 16 to 28 at the left end of "
          "the long floor above them")

START_NOTE5 = "round 5, the narcotics factory: hold the 5 key down from START until its text (\"Narcotics\") appears;"
START5 = ("**To start at a later round** (this test ROM only), hold a key of the keyboard's top row down from START until the round's text "
          "appears, then let it go: 2 for round 2 (\"Disturbance in old town.\"), 3 for the bonus round (\"Shooting practice,\"), 4 for "
          "round 4 (\"Gangsters\"), 5 for round 5 (\"Narcotics\"). The story and round 1's text (\"Riot on the downtown main street!\") "
          "come first, and fire does not skip them, so keep the key down all through them, 13 to 17 seconds. Without a key, or with one "
          "let go early, the game starts at round 1. All four are also reached by play; please play it that way at least once.")
INTRO_T = ("Test ROM 57 (on the turbo R's screen: \"ROBOCOP V9K TEST57 OPL4 MONITOR\"): rounds 1 and 2, the shooting bonus round (round 3), "
           "round 4, the junk yard, and round 5, the narcotics factory, complete, the front (the title, the attract, the start, GAME OVER "
           "and the name entry), the rounds' openings (the story, the texts between the rounds, PLAYER 1 READY? and the shutter), with "
           "OPL4 support. After round 5 this test ROM goes back to the title (the name entry first when the score makes the table): the "
           "stages after it come in later test ROMs. In this test ROM only, the 2, 3, 4 and 5 keys held at START start the game at round "
           "2, the bonus round, round 4 and round 5 (see \"Loading and starting\"). File: ROBOCOP_ARCADE_V9990_test57.ROM (2 MiB, Konami "
           "SCC). SHA-256: %s.")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 56 (V9K TEST56)", "test ROM 57 (V9K TEST57)"), ("TEST56", "TEST57"),
                 ("ROBOCOP_ARCADE_V9990_test56", "ROBOCOP_ARCADE_V9990_test57"), ("robocop_v9990_test56", "robocop_v9990_test57"),
                 ('"56" above his lives', '"57" above his lives'), ("the test number (56)", "the test number (57)")):
        s = s.replace(a, b)
    return s


def part(s, a, b):
    """S from A up to B"""
    i = s.index(a)
    return s[i:s.index(b, i)]


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test56.txt")).read(), shas)
    out = s[:s.index("New in test ROM 56:\n")]
    a = "- the story and round 1's text (\"Riot on the downtown main street!\") come first"
    out = once(out, a, wrap(START_NOTE5, "-", "  ") + "\n" + a)
    out += "New in test ROM 57:\n" + bullets(NEW, False) + "\n\n"
    out += "The cheat ROMs (the same code with extra keys):\n" + bullets(CHEATS, False) + "\n\n"
    out += "Known missing or wrong in round 5 (the narcotics factory):\n" + bullets(KNOWN5, False) + "\n\n"
    out += part(s, "Known missing or wrong in round 4 (the junk yard):\n", "What earlier test ROMs changed is in their own notes.")
    out += wrap("What earlier test ROMs changed is in their own notes.", "", "") + "\n\n"
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=57 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test56_TESTERS.txt")).read(), shas)
    out = s[:s.index("Test ROM 56 (on the turbo R's screen")] + wrap(INTRO_T % shas[0], "", "") + "\n\n"
    out += part(s, "This is a fan port of Data East's", "## New in test ROM 56\n")
    out += "## New in test ROM 57\n" + bullets(NEW, True) + "\n\n"
    watch = part(s, "## Please watch on the real machines\n", "## The cheat ROMs (for play tests)\n")
    i = watch.index("- **Round 4, the junk yard:**")
    out += watch[:i] + "".join(wrap(t.rstrip(";.") + ".", "-", "  ") + "\n" for t in (WATCH5, WATCH_OPL)) + watch[i:]
    cheat = part(s, "## The cheat ROMs (for play tests)\n", "## Known missing or wrong in round 4, the junk yard\n")
    out += cheat[:cheat.index("- F5 ends the round at once")] + bullets(CHEATS, True) + "\n\n"
    out += "## Known missing or wrong in round 5, the narcotics factory\n" + bullets(KNOWN5, True) + "\n\n"
    out += part(s, "## Known missing or wrong in round 4, the junk yard\n", "## What you need\n")
    rest = s[s.index("## What you need\n"):]
    i = rest.index("5. **To start at a later round**")
    rest = rest[:i] + wrap(START5, "5.", "   ") + rest[rest.index("\n\n", i):]
    a = "- **The motorcycle** (in round 1"
    rest = once(rest, a, wrap(LOOK5, "-", "  ") + "\n" + a)
    rest = rewrite_bullet(rest, "- **Speed:**", "17 in its slowest second (12 on the FS-A1ST);", "17 in its slowest second (12 on the "
                          "FS-A1ST); " + SPEED5 + ";")
    rest = rewrite_bullet(rest, "- **The front and the opening:**", "the texts, the bonus round) the end of the bonus round (round 4's text, "
                          "PLAYER 1 READY? and the shutter) and the end of round 4 (the arrest, STAGE CLEAR, the texts, the name entry, "
                          "BEST PLAYERS and the title)", "the texts, the bonus round), the end of the bonus round (round 4's text, PLAYER 1 "
                          "READY? and the shutter), the end of round 4 (the arrest, STAGE CLEAR, the texts, PLAYER 1 READY? and the "
                          "shutter of round 5) and the end of round 5 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title)")
    rest = rewrite_bullet(rest, "- what you saw, when", "for round 2, the bonus round and round 4, whether you started there with a key or "
                          "came by play", "for round 2 and every later round, whether you started there with a key or came by play")
    return out + rest


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test57.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test57_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test56.tcl", "robocop_v9990_test56_cheat_F5.tcl", "robocop_v9990_test56_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test56", "test57").replace("TEST56", "TEST57").replace("test ROM 56", "test ROM 57").replace("Test ROM 56", "Test ROM 57")
        s = once(s, "# the 3 key (the shooting bonus round) or the 4 key (round 4, the junk yard) from START until the round's text\n"
                    "# appears.\n",
                 "# the 3 key (the shooting bonus round), the 4 key (round 4, the junk yard) or the 5 key (round 5, the narcotics\n"
                 "# factory) from START until the round's text appears.\n")
        assert not re.search(r"(?i)test ?(rom )?56", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test56", "test57")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test56.txt", "ROBOCOP_ARCADE_V9990_test56_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 56's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])56(?![0-9a-f])", ln):
                print("56? %s:%d: %s" % (f, i, ln[:160]))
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
