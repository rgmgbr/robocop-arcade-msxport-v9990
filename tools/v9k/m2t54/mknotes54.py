#!/usr/bin/env python3
"""tools/v9k/m2t54/mknotes54.py (bnt54, 2026-12-18): test ROM 54's files from test ROM 53's sent files.

Usage: mknotes54.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 53's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test53.txt,
           ROBOCOP_ARCADE_V9990_test53_TESTERS.txt, robocop_v9990_test53*.tcl)
  DST:     where test ROM 54's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 54's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=54 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=54 D4=1 CHEAT=1 INVULN=1)

Test ROM 54 is test ROM 53 with round 3, the arcade's shooting bonus round. From this test ROM on the files say what the
ROM is and what is new in it, and no longer carry every earlier test ROM's "New in" list (those were 28 sections, 300 of
392 lines): each test ROM's own files keep its list. What a section still says that a player needs (the cheat ROMs, what
to watch on real machines) has its own place now. Kept word for word from 53's files: the known differences of rounds 1
and 2, and the testers' page from "What you need" on. No new line over 118 characters; the barred words as before.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes49 import cut_bullet, rewrite_bullet  # noqa: E402

OLD_SHA = "f0531b1c3fff82986417a2562a22c805121360909c83babb1d316240557da636"
F5_ROM = "ROBOCOP_ARCADE_V9990_test54_cheat_F5.ROM"
INV_ROM = "ROBOCOP_ARCADE_V9990_test54_cheat_INVUL_F5.ROM"
F5_TCL = "robocop_v9990_test54_cheat_F5.tcl"
INV_TCL = "robocop_v9990_test54_cheat_INVUL_F5.tcl"

# ---- what is new (the notes: after a semicolon list; the testers' page: sentences)
NEW = [
    "round 3, the arcade's shooting bonus round, is in. After round 2's text the game types \"Shooting practice, ROBOCOP! "
    "You are going to be the best.\" and shows the shooting range: PLAYER 1 GET READY!, GO!, then about 39 seconds of "
    "targets while TIME counts from 30 to 00 and the music quickens. The score, the lives and the energy come from round "
    "2;",
    "the directions move the sight; the fire button shoots three shots at each press. With the sight on a target the "
    "target turns green, a box closes on it and a beep sounds: a shot then hits it. The sight moves slower while it is on "
    "a target, as in the arcade;",
    "at TIME OVER: TARGET with the percentage hit, the BONUS POINTS (200 for each per cent, 20,000 at 100 %, with "
    "PERFECT SHOOTER!) that are paid into the score, his POWER filled by the same percentage, and the closing words (\"Too bad.\" under 50 %, "
    "\"Not too bad.\" from 50 %, \"Excellent!\" at 100 %, which also makes his POWER bar longer for the rest of the game);",
    "after the bonus round this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and "
    "the title. The arcade's next round (the fourth) is not in it yet;",
    "to go straight to the bonus round (this test ROM only), hold the 3 key down from START until \"Shooting practice,\" "
    "appears. That takes about 13 seconds, because the story plays first and fire does not skip it. The 2 key still starts "
    "at round 2;",
    "the test number above his lives and on the turbo R's screen is 54;",
    "rounds 1 and 2 should look and sound as in test ROM 53."]

CHEATS = [
    "F5 ends the round at once, as if it were cleared, and goes on to the next one (in round 1 and round 2 the screen "
    "closes first; after the bonus round come the name entry and the title); F4 fills RoboCop's energy;",
    "in the INVUL ROM RoboCop also loses no energy and no life, and the clock stops at 0:01 instead of running out (the "
    "bonus round's TIME runs as always). To play invulnerable only, leave F5 alone."]

# bn1's and bn2's reports (build/archive/bn1/bn1.md, bn2/bn2.md): what a player can see or hear
KNOWN3 = [
    "twelve blue-grey shades of the targets are the nearest the picture has room for (side by side with the arcade's they "
    "look the same); every other colour of the range, the gun, the sight and the texts is the arcade's;",
    "the lines of text keep the MSX2 edition's places: HI beside the score, and TARGET, POWER and TIME on one line (the "
    "screen has 212 of the arcade's 240 lines). The box that closes on a target, when it is large and near the edge, "
    "passes behind them;",
    "the first text stays about 1.7 seconds after its last letter (the arcade's 0.6), as every round's text in this port. "
    "Pressing fire while its first letters are typed skips it, and the black after it then lasts up to 0.1 second longer;",
    "the texts typed on black have one white where the arcade has two close ones; the cursor and 1UP blink at another "
    "moment than in the arcade;",
    "on the first picture of TIME OVER (1/60 second) a target that is just bursting shows its two palest shades in white;",
    "the sound effects share one voice, as in every round of this port: the beep of a target under the sight and the shots "
    "or the hits alternate, where the arcade mixes them; a hit's sound ends at 0.6 of its 0.9 seconds, and the count of "
    "the points is softer than in the arcade;",
    "after the closing words the game ends, and the table of best players shows RD 02, as after round 2 in test ROM 53."]

WATCH = [
    "**The bonus round:** whether the range, the targets, the gun and the sight's two green lines are whole and steady, "
    "with no flicker and no piece missing, above all when many targets stand in a row; whether the sight's horizontal "
    "line stays unbroken while it moves up and down; whether a strip of wrong colours shows across the picture near the "
    "range's middle (just under the panel with the three windows) or at its lower edge, where the colours change; the "
    "tune, the shots and the beeps, with the OPL4 and without it. The round moves at 60 pictures a second: any slowdown is "
    "worth a report;",
    "**Round 2:** whether the screen's closing and the window's opening move evenly, one step a picture, with no row left "
    "half drawn and no piece of a character left on the black; whether a thin strip of wrong colours shows for a moment "
    "at the edges of the HUD; whether every character and object is whole and in its colours; any flicker, and any "
    "garbage while the screen scrolls down between the two streets and when the van comes;",
    "Any garbage block in the pictures (tell us the V9990 board's name)."]


def top_cheats(sha_f5, sha_inv):
    return ("Cheat ROMs for play tests (see \"The cheat ROMs\"), each with its own script:\n"
            "  %s, %s\n    SHA-256: %s\n  %s, %s\n    SHA-256: %s\n" % (F5_ROM, F5_TCL, sha_f5, INV_ROM, INV_TCL, sha_inv))


def common(s, sha):
    for a, b in (("test ROM 53 (V9K TEST53)", "test ROM 54 (V9K TEST54)"), ("TEST53", "TEST54"),
                 ("ROBOCOP_ARCADE_V9990_test53", "ROBOCOP_ARCADE_V9990_test54"),
                 ("robocop_v9990_test53", "robocop_v9990_test54"), (OLD_SHA, sha),
                 ('"53" above his lives', '"54" above his lives'), ("the test number (53)", "the test number (54)")):
        s = s.replace(a, b)
    return s


def cut(s, start, end):
    """S without its text from START up to END (END kept); each found once."""
    assert s.count(start) == 1 and s.count(end) == 1, (start, s.count(start), end, s.count(end))
    i, k = s.index(start), s.index(end)
    assert i < k, (start, end)
    return s[:i] + s[k:]


def para(*words):
    return wrap(" ".join(words), "", "")


def notes(src, sha, main_sha, sha_f5, sha_inv):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test53.txt")).read(), sha)
    head = s[:s.index("File: ")]
    kn1 = s[s.index("Known missing or wrong:\n"):s.index("Known missing or wrong in round 2 (map 2):\n")]
    kn2 = s[s.index("Known missing or wrong in round 2 (map 2):\n"):s.index("Built from the public repository's main")]
    kn1 = kn1.replace("Known missing or wrong:\n", "Known missing or wrong in round 1 and the front:\n")
    kn1, _ = cut_bullet(kn1, "- after the end of round 2 the game goes back to the title")
    # its "see above" was test ROM 42's "New in" list, which these files no longer carry
    kn1 = once(kn1, "- ED-209 comes later than in the arcade when thugs are still to come at the street's end (see above);\n",
               wrap("ED-209 comes later than in the arcade when thugs are still to come at the street's end: it waits until "
                    "they are gone;", "-", "  ") + "\n")
    kn1 = kn1.rstrip("\n").rstrip(";") + ".\n\n"
    out = head
    out += ("File: ROBOCOP_ARCADE_V9990_test54.ROM (2 MiB, Konami SCC)\nSHA-256: %s\n" % sha) + top_cheats(sha_f5, sha_inv)
    out += "\nHow to run: put the ROM and robocop_v9990_test54.tcl in one folder; in openMSX's console (F10):\n"
    out += '  source "<folder>/robocop_v9990_test54.tcl"\n'
    out += para("The script sets up the FS-A1GT with the gfx9000 extension and a MoonSound (put a # before \"ext moonsound\" "
                "to play without it), puts the ROM in slot 1 and, a second after the reset, picks the V9990's video output by "
                "name. The test number shows as \"54\" above his lives (where 1UP was) during play. The turbo R's own screen "
                "shows the sound monitor: in openMSX's console, robocop_monitor shows that output and robocop_game the "
                "game's again. For players with the real machines: ROBOCOP_ARCADE_V9990_test54_TESTERS.txt.") + "\n\n"
    out += "Starting at a later round (test ROMs only), with the keyboard's top row:\n"
    out += bullets(["round 2: hold the 2 key down from START until round 2's text (\"Disturbance in old town.\") appears;",
                    "round 3, the bonus round: hold the 3 key down from START until its text (\"Shooting practice,\") "
                    "appears;",
                    "the story plays first (about 13 seconds, and fire does not skip it): keep the key down all through "
                    "it. Let go early, the game starts at round 1."], False) + "\n\n"
    out += "New in test ROM 54:\n" + bullets(NEW, False) + "\n\n"
    out += "The cheat ROMs (the same code with extra keys):\n" + bullets(CHEATS, False) + "\n\n"
    out += "Known missing or wrong in round 3 (the bonus round):\n" + bullets(KNOWN3, False) + "\n\n"
    out += kn2.rstrip("\n") + "\n\n" + kn1
    out += para("What earlier test ROMs changed is in their own notes.") + "\n\n"
    out += para("Built from the public repository's main at %s in a fresh clone (make rom TAG=54 D4=1, make test; the cheat "
                "ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha) + "\n"
    return out


INTRO_T = ("Test ROM 54 (on the turbo R's screen: \"ROBOCOP V9K TEST54 OPL4 MONITOR\"): rounds 1 and 2 and the shooting bonus "
           "round (round 3) complete, the front (the title, the attract, the start, GAME OVER and the name entry), the "
           "rounds' openings (the story, the texts between the rounds, PLAYER 1 READY? and the shutter), with OPL4 support. "
           "After the bonus round this test ROM goes back to the title (the name entry first when the score makes the "
           "table): the rounds after it come in later test ROMs. In this test ROM only, the 2 key held at START starts the "
           "game at round 2 and the 3 key at the bonus round (see \"Loading and starting\"). File: "
           "ROBOCOP_ARCADE_V9990_test54.ROM (2 MiB, Konami SCC). SHA-256: %s.")
START5 = ("5. **To start at a later round** (this test ROM only), hold a key of the keyboard's top row down from START until "
          "the round's text appears, then let it go: 2 for round 2 (\"Disturbance in old town.\"), 3 for the bonus round "
          "(\"Shooting practice,\"). The story plays first (about 13 seconds, and fire does not skip it), so keep the key down "
          "all through it. Without a key, or with one let go early, the game starts at round 1. Both are also reached by "
          "play, after round 1's and round 2's ends; please play it that way at least once.")
LOOK3 = ("- **The bonus round** (round 3): the range, the targets in every place (the floor, the ceiling, the three windows), "
         "the gun and its flash, the sight's two lines and the box that closes on a target: whole, in their colours, no "
         "flicker; the results and the closing words; what comes after it (the name entry, BEST PLAYERS, the title). With "
         "the OPL4 and without it: the tune, the shots, the beeps and the hits.")


def page(src, sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt")).read(), sha)
    title = s[:s.index("Test ROM 53 (on the turbo R's screen")]
    fan = s[s.index("This is a fan port of Data East's"):s.index("## New in test ROM 53\n")]
    i = fan.index("This is a fan port of Data East's")
    words = " ".join(fan[i:].split())
    fan = fan[:i] + para(once(words, "your reports led to most of the changes below. Thank you.",
                              "your reports led to many of the changes made since. Thank you.")) + "\n\n"
    kn2 = s[s.index("## Known missing or wrong in round 2\n"):s.index("## Also in this ROM (new in test ROM 44)\n")]
    rest = s[s.index("## What you need\n"):]
    i = rest.index("5. **To start at round 2**")
    k = rest.index("\n\n", i)
    rest = rest[:i] + wrap(START5[3:], "5.", "   ").replace("5. ", "5. ", 1) + rest[k:]
    rest = once(rest, "- **The motorcycle** (in round 1", wrap(LOOK3[2:], "-", "  ") + "\n- **The motorcycle** (in round 1")
    rest = rewrite_bullet(rest, "- **The front and the opening:**",
                          "and the shutter of round 2) and the end of round 2 (STAGE CLEAR, the texts, the name entry, BEST "
                          "PLAYERS and the title)", "and the shutter of round 2), the end of round 2 (STAGE CLEAR, the texts, the bonus round) and the end of the bonus round (the "
                          "name entry, BEST PLAYERS and the title)")
    rest = rewrite_bullet(rest, "- what you saw, when", "for round 2, whether you started it with the 2 key or reached it by "
                          "play", "for round 2 and the bonus round, whether you started there with a key or came by play")
    out = title + para(INTRO_T % sha) + "\n\n" + fan
    out += "## New in test ROM 54\n" + bullets(NEW, True) + "\n\n"
    out += "## Please watch on the real machines\nThe emulator cannot show these; what you see decides:\n"
    out += "\n".join(wrap(t.rstrip(";.") + ".", "-", "  ") for t in WATCH) + "\n\n"
    out += "## The cheat ROMs (for play tests)\n"
    out += para("Two more ROMs, built from the same code with extra keys, each with its own openMSX script: %s and %s."
                % (F5_ROM, INV_ROM)) + "\n" + bullets(CHEATS, True) + "\n\n"
    out += "## Known missing or wrong in the bonus round\n" + bullets(KNOWN3, True) + "\n\n"
    out += kn2 + rest
    return out


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    assert KNOWN3, "fill in the bonus round's known differences first"
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test54.txt"), "w").write(notes(src, sha, main_sha, sha_f5, sha_inv))
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt"), "w").write(page(src, sha))
    # the openMSX scripts: test ROM 53's three, renumbered, the 3 key beside the 2 key
    old = set()
    for t in ("robocop_v9990_test53.tcl", "robocop_v9990_test53_cheat_F5.tcl", "robocop_v9990_test53_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test53", "test54").replace("TEST53", "TEST54").replace("test ROM 53", "test ROM 54").replace(
            "Test ROM 53", "Test ROM 54")
        s = once(s, "# robocop_game the V9990's output again. To start at round 2 (test ROMs only): hold the 2 key from START\n"
                    "# until round 2's text appears.\n",
                 "# robocop_game the V9990's output again. To start at a later round (test ROMs only): hold the 2 key (round 2)\n"
                 "# or the 3 key (the shooting bonus round) from START until the round's text appears.\n")
        assert not re.search(r"(?i)test ?(rom )?53", s), s
        old |= set(s.split("\n"))
        open(os.path.join(dst, t.replace("test53", "test54")), "w").write(s)
    # the lines test ROM 53's files already had are not checked for length
    for f in ("ROBOCOP_ARCADE_V9990_test53.txt", "ROBOCOP_ARCADE_V9990_test53_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), sha).split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test54.txt", "ROBOCOP_ARCADE_V9990_test54_TESTERS.txt", "robocop_v9990_test54.tcl",
              F5_TCL, INV_TCL):
        text = open(os.path.join(dst, f)).read()
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif "53" in ln and "0x53" not in ln and "53000" not in ln:
                print("%s:%d: %s" % (f, i, ln[:160]))
        print("%s: %d lines" % (f, text.count("\n")))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
