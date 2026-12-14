#!/usr/bin/env python3
"""m2t45 (2026-12-14): test ROM 45's notes, testers' page and openMSX script from test ROM 44's as sent.

    mknotes45.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test44.txt, _TESTERS.txt and robocop_v9990_test44.tcl (tools/v9k/cr6/mknotes44.py's
output, as sent); DSTDIR gets the test45 files. Test ROM 45 is the first with round 2 (map 2): reached by play from
round 1 or, in test ROMs only, with the 2 key held at START (D4, docs/V9990_MAP2_PLAN.md 2.1). Test ROM 44's "New in
test ROM 44" becomes "Also in this ROM (new in test ROM 44)". Round 2's known differences come from the ledger
(docs/V9990_PLAN.md: M2J2, M2R5, M2K5, M2TF, M2TS, M2TS2, M2TG, M2TG2) and their reports in build/archive; only what a
player can see. The same rules as CR6's: no new line over 118 characters, none of the barred words."""
import os
import sys

W = 118
OLD_SHA = "147dd0749bf1d762a974407b6bf11e963ea36a05fbbca659cffc50551a68a0d2"
INTRO2 = '"Disturbance in old town." / "Restore law and order!"'
D4_HOW = ("hold the 2 key (the keyboard's top row) down from START until round 2's text (\"Disturbance in old town.\") "
          "appears, then let it go")
NEW = ["round 2 (the arcade's second round, in old town) is in, and the game goes on into it from round 1 as in the "
       "arcade. When ED-209 is destroyed, STAGE CLEAR now shows over the street in green, with its jingle (no earlier "
       "test ROM showed it); the screen closes, round 1's text is typed (\"Good Job ROBOCOP!\", BONUS 10000, \"Standby "
       "for next call.\") and 10,000 points are added; then round 2's text (" + INTRO2 + "), PLAYER 1 READY? and the "
       "window that opens on round 2's street. The score and the lives carry on;",
       "in this test ROM only, round 2 can be started at once: " + D4_HOW + ". The game then starts at round 2 with a "
       "new game's lives and no points, after round 2's text. Without the key the game starts at round 1 as before; a "
       "release will not have this start;",
       "what round 2 holds, as in the arcade: an upper street, the way down and a lower street, with the thugs, the "
       "groups that come out of the doorways, the gunmen up high in the windows, the chainsaw thugs, the bald throwers, "
       "two motorcycles, two hostages held by thugs (HELP), two bars across the way that only his punches break, the "
       "police car, and the crates and drums that break when shot, with what they hold (two of them hold the arcade's "
       "other guns, each with its shot and its icon in the HUD). The HUD shows every digit of the score;",
       "at the end of the lower street comes the van: its riders and the gunman in its window shoot at RoboCop. When its "
       "energy is gone it stops, its door opens and eight men come out one after another; the round ends when the last "
       "of them is down. STAGE CLEAR shows over the street, with its jingle;",
       "after round 2's STAGE CLEAR: the screen closes, the text \"ROBOCOP upholds the law.\", \"Order is maintained.\", "
       "BONUS 20000, \"Standby for next call.\" is typed and 20,000 points are added; then the name entry, when the score "
       "makes the table of best players (with the table as it is at power-on it does), BEST PLAYERS, and the title. "
       "Round 3 (the arcade's shooting bonus round) and the rounds after it are not in this test ROM: the next game "
       "starts at round 1;",
       "a new life and GAME OVER in round 2 work as in round 1 (the screen closes, the continue screen, the name entry "
       "when the score makes the table, then the title);",
       "in round 1, nothing else should look or sound different from test ROM 44 until ED-209 is destroyed."]
OLD44 = ["ED-209 no longer waits for the last gunman up high near the end of round 1's street. It still waits for the "
         "street's thugs yet to come (test ROM 41), so shoot the thugs behind you. With test ROM 43, if the gunmen up "
         "high were not shot, ED-209 never came, and at TIME 0:00 RoboCop lost a life, as in the arcade when the time "
         "runs out; now ED-209 comes: in our runs that never shot up, about 10 to 17 seconds after the screen stopped "
         "scrolling, with TIME at 2:15 to 2:25, and every round was cleared;",
         "the last gunman up high still comes in only when his sprites have room on the screen's lines, so that no line "
         "carries more than 16: in our runs, once one of the other gunmen up high had been shot, about 2 to 8 seconds "
         "after the screen stopped scrolling, before ED-209 (which came about 16 to 20 seconds after it, with TIME at "
         "2:10 to 2:19). If none of them is shot before ED-209 comes, he does not come in that round, as ED-209's fight "
         "leaves no room for him. In the arcade he comes in just before the screen stops scrolling and stays through "
         "ED-209's fight, so he is still missing for a player who does not shoot up;",
         "nothing else should look or sound different from test ROM 43."]
# round 2's known differences (the ledger's and the reports' figures; GT = FS-A1GT, ST = FS-A1ST)
KNOWN2 = ["the change from round 1 into round 2 takes about 0.9 s longer than in the arcade: the screen stays black for "
          "about 0.7 s before PLAYER 1 READY? (the arcade shows none; about 0.25 s with the 2-key start), and from "
          "READY? the play starts about 0.13 s after the arcade's;",
          "when RoboCop dies in round 2, the screen begins to close about 0.4 s later than in the arcade (as in round 1);",
          "the van comes only once the street's enemies still to come are in and the walkers left on the screen are gone "
          "(shot, or walked off): in our run that shot them the round ended a few seconds later than in the arcade, and "
          "if they stay alive the van waits up to about 60 seconds. TIME runs on meanwhile;",
          "round 2's streets show fewer enemies at once than the arcade in places (on one stretch 0.8 on average against "
          "the arcade's 2.8 with the same keys): an enemy waits out of sight until its sprites have room on the "
          "screen's lines (up to about 14 seconds in our runs); none is left out;",
          "the busiest part of round 2, the end of the lower street just before and after the screen stops scrolling, "
          "is drawn at about 10 to 17 pictures a second (about 19 to 28 elsewhere in round 2, about 17 when the van "
          "comes and 21 to 29 in its fight). The game itself keeps its speed, about 30 moves a second: only fewer of "
          "them are shown, so a short moment (a spark, a crate's last frame) may not be seen;",
          "TIME counts the game's own moves, 29 to a second as in round 1; the arcade's clock also counts the pictures "
          "it is too busy to move in, so in round 2 it runs ahead of ours (about 2 seconds by 1:50);",
          "the van is drawn in the scenery's front layer, and to make room for it the rubble on the van's street lies in "
          "the back layer, behind every character, where the arcade draws it in front of them;",
          "when two crates break at nearly the same moment the arcade shows two explosions, this ROM one at a time; the "
          "first crate breaks about a quarter of a second later than in the arcade; an explosion's first picture is a "
          "flat peach where the arcade's is cream with an orange rim;",
          "a crate that is shot flashes in two greens where the arcade shows four; a gunman in a window flashes partly "
          "light grey when hit, and the spark of a punch on a bar is light grey, where the arcade shows white;",
          "now and then, for a picture or a few, a crate or a drum, a rider on the van or a man coming out of it misses "
          "a thin strip where more than 16 sprites meet on the screen's lines (at most 8 pictures in a round in our "
          "runs; RoboCop and the other characters keep every piece)."]
WATCH = ("**Please watch round 2:** whether every character and object is whole and in its colours (the thugs, the "
         "gunmen up high, the hostages and HELP, the crates and what they hold, the bars, the police car, the van, its "
         "riders and the men who come out of it); any flicker, any sprite missing or cut, any garbage while the screen "
         "scrolls down between the two streets and when the van comes; whether the van comes once the street's walkers "
         "are shot or gone; the sound in round 2, with the OPL4 and without it; the change from round 1 (STAGE CLEAR, the "
         "texts, PLAYER 1 READY?, the window) and the end of round 2 (STAGE CLEAR, the texts, the name entry). Please say "
         "whether you reached round 2 by play or with the 2 key.")
WATCH44 = ("**Please watch the street's end and ED-209's fight:** whether ED-209 comes once the street's thugs are shot or "
           "gone; whether the last gunman up high (the one furthest to the right) comes in, when, and whether you had "
           "shot another gunman up high before; any flicker, any sprite missing or cut, in the fight and while a gunman "
           "up high falls. Please tell us if ED-209 never comes although no thug is left on the screen.")
HEAD_OLD_END = "\n\nThis is a fan port"
HEAD_NEW = ("Test ROM 45 (on the turbo R's screen: \"ROBOCOP V9K TEST45 OPL4 MONITOR\"): rounds 1 and 2 complete, the "
            "front (the title, the attract, the start, GAME OVER and the name entry), the rounds' openings (the story, "
            "the texts between the rounds, PLAYER 1 READY? and the shutter), with OPL4 support. After the end of round 2 "
            "this test ROM goes back to the title (the name entry first when the score makes the table): round 3 and "
            "the rounds after it come in later test ROMs. In this test ROM only, the 2 key held at START starts the game "
            "at round 2 (see \"Loading and starting\"). File: ROBOCOP_ARCADE_V9990_test45.ROM (2 MiB, Konami SCC). "
            "SHA-256: %s.")
RUN_OLD = ("look at, how to report).\n")
RUN_NEW = ("look at, how to report). The datasheet review for real machines (step m2dr) runs beside this test ROM: its "
           "result decides whether this ROM may go to the testers.\n"
           "To start at round 2 (this test ROM only): " + D4_HOW + ". To reach it by play, clear round 1.\n")
KE_END_OLD = "- after the end of round 1 the game starts round 1 again (the other rounds come later).\n"
KE_END_NEW = ["after the end of round 2 the game goes back to the title (round 3, the arcade's shooting bonus round, and "
              "the rounds after it come later; the next game starts at round 1)."]
LIFE_OLD = "- when a new life starts, the screen begins to close about 0.4 s later than in the arcade;\n"
LIFE_NEW = "- when a new life starts in round 1, the screen begins to close about 0.4 s later than in the arcade;\n"
PLAY_OLD = "- after the window opens, the play starts about half a second later than in the arcade;\n"
PLAY_NEW = "- after the window opens on round 1, the play starts about half a second later than in the arcade;\n"
SPEED_OLD = ("about 30 pictures a second in the street, about 29 near its end, about 26 in ED-209's fight; note any "
             "slowdown and where it happens.")
SPEED_NEW = ("about 30 pictures a second in the street, about 29 near its end, about 26 in ED-209's fight; in round 2 "
             "about 19 to 28, about 10 to 17 at the end of the lower street and 17 to 29 in the van's fight; note any "
             "slowdown and where it happens (the round and the place).")
FRONT_OLD = "the end of round 1 (the ROM then starts round 1 again)."
FRONT_NEW = ("the end of round 1 (STAGE CLEAR, the texts, PLAYER 1 READY? and the shutter of round 2) and the end of round "
             "2 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title).")
ROUND2_LOOK = ("**Round 2:** the upper street, the way down and the lower street, then the van's fight: every character "
               "and object whole and in its colours, any flicker, any sprite missing or cut, any garbage while the screen "
               "scrolls down; the hostages and HELP; the crates and drums and what comes out of them; the bars (punch "
               "them); the van, its riders, the gunman in its window and the eight men who come out of it; the end of the "
               "round. With the OPL4 and without it: the music, the voices and the effects in round 2.")
LOAD_OLD = ("   If you load ROMs with a menu or loader on the same machine, tell us too whether the game starts normally after it.\n")
LOAD_NEW = ("5. **To start at round 2** (this test ROM only): " + D4_HOW + ". Without the key the game starts at round 1. "
            "Round 2 is also reached by play, after round 1's end; please play it that way at least once.\n")
REP_OLD = "- what you saw, when (minutes into play, the place in the map), and how often;"
REP_NEW = ("- what you saw, when (the round, minutes into play, the place in the map), and how often; for round 2, whether "
           "you started it with the 2 key or reached it by play;")


def wrap(text, first, rest, width=W):
    """TEXT's words in lines of at most WIDTH, the first after FIRST ("-" for a bullet, "" for a paragraph), the others
    after REST."""
    out, line = [], first
    for w in text.split():
        if line.strip() in ("-", ""):
            line = (line + " " if line else "") + w
        elif len(line) + 1 + len(w) > width:
            out.append(line.rstrip())
            line = rest + w
        else:
            line += " " + w
    out.append(line.rstrip())
    return "\n".join(out)


def common(s, sha):
    for a, b in (("test ROM 44 (V9K TEST44)", "test ROM 45 (V9K TEST45)"), ("TEST44", "TEST45"),
                 ("ROBOCOP_ARCADE_V9990_test44", "ROBOCOP_ARCADE_V9990_test45"), ("robocop_v9990_test44", "robocop_v9990_test45"),
                 (OLD_SHA, sha), ('"44" above his lives', '"45" above his lives'), ("the test number (44)", "the test number (45)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def section(s, start, end, new):
    """S with its text from START up to END (END kept) replaced by NEW; each found once."""
    assert s.count(start) == 1 and s.count(end) == 1, (start, end)
    i, k = s.index(start), s.index(end)
    assert i < k
    return s[:i] + new + s[k:]


def unwrap(s):
    return " ".join(s.split())


def blocks(s, old, new, count):
    """Every bullet holding OLD (COUNT of them) with OLD replaced by NEW, wrapped again (the bullet's own indent)."""
    lines, out, i, n = s.split("\n"), [], 0, 0
    while i < len(lines):
        k = i + 1
        if lines[i].startswith("- ") or (lines[i].strip() and not lines[i].startswith(("#", " "))):
            while k < len(lines) and lines[k].strip() and lines[k].startswith("  ") and not lines[k].startswith("- "):
                k += 1
        text = unwrap(" ".join(lines[i:k]))
        if lines[i].startswith("- ") and unwrap(old) in text:
            out.append(wrap(text.replace(unwrap(old), unwrap(new))[2:], "-", "  "))
            n += 1
        else:
            out.extend(lines[i:k])
        i = k
    assert n == count, (old, n, count)
    return "\n".join(out)


def cap(t):
    return t[0].upper() + t[1:]


def bullets(items, page):
    if page:                                    # the testers' page: sentences
        return "\n".join(wrap(cap(t).rstrip(";.") + ".", "-", "  ") for t in items)
    return "\n".join(wrap(t, "-", "  ") for t in items)


def main(src, dst, sha):
    os.makedirs(dst, exist_ok=True)
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test44.txt")).read(), sha)
    s = section(s, "New in test ROM 44:\n", "Also in this ROM (new in test ROM 43):\n",
                "New in test ROM 45:\n" + bullets(NEW, False) + "\n\nAlso in this ROM (new in test ROM 44):\n"
                + bullets(OLD44, False) + "\n\n")
    # the "How to run" paragraph: its first two lines (the console command) kept, the rest wrapped again
    i = s.index("How to run:")
    k = s.index("\n\n", i)
    assert (s[i:k] + "\n").count(RUN_OLD) == 1
    lines = s[i:k].split("\n")
    rest = unwrap(" ".join(lines[2:]))
    assert rest.count(unwrap(RUN_OLD)) == 1
    rest = rest.replace(unwrap(RUN_OLD), unwrap(RUN_NEW.split("\n")[0]))
    newpara = "\n".join(lines[:2]) + "\n" + wrap(rest, "", "") + "\n" + wrap(RUN_NEW.split("\n")[1], "", "")
    s = s[:i] + newpara + s[k:]
    s = once(s, LIFE_OLD, LIFE_NEW)
    s = once(s, PLAY_OLD, PLAY_NEW)
    s = once(s, KE_END_OLD, bullets(KE_END_NEW, False) + "\n\nKnown missing or wrong in round 2 (map 2):\n"
             + bullets(KNOWN2, False) + "\n")
    s = once(s, "Built from branch cr6 (make rom TAG=44, make test); a fresh clone of the branch builds the same ROM.",
             "Built from the public repository's main at 12f7514 in a fresh clone (make v9m2f, make rom TAG=45 D4=1, make\n"
             "test). The same commit built in another clone gives the same ROM, byte for byte.")
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test45.txt"), "w").write(s)
    # the testers' page
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test44_TESTERS.txt")).read(), sha)
    s = section(s, "Test ROM 44 (on the turbo R's screen", HEAD_OLD_END, wrap(HEAD_NEW % sha, "", ""))
    s = section(s, "## New in test ROM 44\n", "## Also in this ROM (new in test ROM 43)\n",
                "## New in test ROM 45\n" + bullets(NEW, True) + "\n" + wrap(WATCH, "-", "  ")
                + "\n\n## Known missing or wrong in round 2\n" + bullets(KNOWN2, True)
                + "\n\n## Also in this ROM (new in test ROM 44)\n" + bullets(OLD44, True) + "\n" + wrap(WATCH44, "-", "  ")
                + "\n\n")
    s = blocks(s, SPEED_OLD, SPEED_NEW, 1)
    s = blocks(s, FRONT_OLD, FRONT_NEW, 1)
    look = "- **The motorcycle** (in round 1 and when it is played again)"
    s = once(s, look, wrap(ROUND2_LOOK, "-", "  ") + "\n" + look)
    s = once(s, LOAD_OLD, LOAD_OLD + wrap(LOAD_NEW, "", "   ") + "\n")
    s = blocks(s, REP_OLD, REP_NEW, 1)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test45_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test44.tcl")).read()
    s = s.replace("test44", "test45").replace("TEST44", "TEST45").replace("test ROM 44", "test ROM 45").replace(
        "Test ROM 44", "Test ROM 45")
    s = once(s, "# robocop_game the V9990's output again.\n",
             "# robocop_game the V9990's output again. To start at round 2 (test ROMs only): hold the 2 key from START\n"
             "# until round 2's text appears.\n")
    assert not any(x in s for x in ("test44", "TEST44", "ROM 44")), s
    open(os.path.join(dst, "robocop_v9990_test45.tcl"), "w").write(s)
    # the lines test ROM 44's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test44.txt", "ROBOCOP_ARCADE_V9990_test44_TESTERS.txt", "robocop_v9990_test44.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test44", "test45").replace("TEST44", "TEST45").replace("test ROM 44", "test ROM 45").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test45.txt", "ROBOCOP_ARCADE_V9990_test45_TESTERS.txt", "robocop_v9990_test45.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
            elif "44" in ln and "0x44" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
