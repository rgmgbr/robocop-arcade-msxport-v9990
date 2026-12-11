#!/usr/bin/env python3
"""MN1 (2026-12-11): test ROM 38's notes, testers' page and openMSX script from test ROM 37's as sent.

    mknotes38.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test37.txt, _TESTERS.txt and robocop_v9990_test37.tcl (tools/v9k/pw1/mknotes37.py's
output); DSTDIR gets the test38 files. Test ROM 37's "New in test ROM 37" becomes "Also in this ROM (new in test ROM
37)"; the testers get the sound monitor on the turbo R's own screen (msx/opl4/pwmon.asm): how to see it, what to film,
how its log reads; the music question asks for its videos. The openMSX script gets robocop_monitor and robocop_game
(the turbo R's output, the V9990's). Known: test ROM 37's."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "3522bd2126b95487d8840d1a95c1ceb2977bb74c766894627ca091370e675c16"
W = 118
NEW = ["a sound monitor on the turbo R's own video output (the machine's own video connector, not the V9990 "
       "cartridge's), while the game plays on the V9990 as before. It shows what the OPL4 holds, read back from the chip, "
       "what the game's music player holds, and a log of the sound's events (each start-up of the OPL4, each tune asked "
       "for, each speech) with the time of the machine's clock;",
       "with an OPL4, when its music or its voices are missing, please film that screen for about ten seconds, and again "
       "once the sound plays (the testers' page says how). You need not understand the numbers: a sharp video or photo "
       "is enough;",
       "the monitor only watches: it reads the OPL4 and writes only one register of a voice the game never uses, to check "
       "that writes reach the chip. It repairs nothing, so the sound should behave as with test ROM 37;",
       "its work makes the game about half a percent slower in the busiest moments (0.3 seconds a minute); nothing else "
       "should look or sound different from test ROM 37."]
ALSO = "new in test ROM 37"
RUN_OLD = ("The script sets up the FS-A1GT with the gfx9000 extension and a MoonSound (put a # before \"ext moonsound\" to "
           "play without it), puts the ROM in slot 1 and, a second after the reset, picks the V9990's video output by "
           "name. The test number shows as \"38\" above his lives (where 1UP was) during play; the turbo R's own screen "
           "shows \"ROBOCOP V9K TEST38\". For players with the real machines: ROBOCOP_ARCADE_V9990_test38_TESTERS.txt "
           "(what to set up, what to look at, how to report).")
RUN_NEW = ("The script sets up the FS-A1GT with the gfx9000 extension and a MoonSound (put a # before \"ext moonsound\" to "
           "play without it), puts the ROM in slot 1 and, a second after the reset, picks the V9990's video output by "
           "name. The test number shows as \"38\" above his lives (where 1UP was) during play. The turbo R's own screen "
           "shows the sound monitor (\"ROBOCOP V9K TEST38 OPL4 MONITOR\"): in openMSX's console, robocop_monitor shows "
           "that output and robocop_game the game's again. For players with the real machines: "
           "ROBOCOP_ARCADE_V9990_test38_TESTERS.txt (what to set up, what to look at, how to report).")
INTRO_OLD = "Test ROM 38 (on the turbo R's screen: \"ROBOCOP V9K TEST38\"): round 1 complete,"
INTRO_NEW = "Test ROM 38 (on the turbo R's screen: \"ROBOCOP V9K TEST38 OPL4 MONITOR\"): round 1 complete,"
TRIED_OLD = "only test ROMs 20, 31, 34, 35 and 36 have been tried so far,"
TRIED_NEW = "only test ROMs 20, 31, 34, 35, 36 and 37 have been tried so far,"
SCREEN_OLD = ("- The turbo R's own output only shows a text screen: \"ROBOCOP V9K TEST38 / THE PICTURE IS ON THE V9990 "
              "(GFX9000) OUTPUT\". If that is all you see, the V9990's output is not connected or not selected.")
SCREEN_NEW = ("- The turbo R's own output shows the sound monitor (see below): \"ROBOCOP V9K TEST38 OPL4 MONITOR\", \"GAME "
              "ON THE V9990 OUTPUT\" and rows of numbers. If that is all you see, the V9990's output is not connected or "
              "not selected.")
MONITOR = ["While the game plays on the V9990's output, the turbo R's own video output shows what the OPL4 and the "
           "game's music player hold, and a log of the sound's events. To see it, connect the turbo R's own video "
           "output (the machine's own connector, not the V9990 cartridge's) to a second screen, or switch your TV to "
           "that input when you want to film it. The game does not need it. If you cannot see it, please tell us: the rest of the test still "
           "helps.",
           "**What to film, with an OPL4** (switch the machine off for 10 seconds first): when the title or the attract "
           "plays without its music, about ten seconds of the turbo R's screen; in round 1 while the music is missing, "
           "again about ten seconds; and if the sound comes back (for example when RoboCop dies), ten seconds after it "
           "does. The values are refreshed one group at a time, all of them within about four seconds, so ten seconds "
           "of video show each of them. Please tell us what you heard at each moment you filmed: the music, the voices, "
           "the effects, or nothing.",
           "**The log** (the nine lines at the bottom): each line starts with the time of the machine's own clock "
           "(shown at the top right). The newest line is marked with \">\"; the lines below it are older, and the log "
           "goes on at its top when it reaches the bottom.",
           "Please make sure the video or photo shows the whole screen sharply; you do not need to understand the "
           "numbers."]
MUSIC_OLD = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
             "If it does not, or if it starts late, please photograph the code that shows right after the test number "
             "(38) above his lives during play, and tell us when the music started, if it did. (With test ROM 36 the "
             "music was missing or late after power-on.) Please switch the machine off for 10 seconds before this test.")
MUSIC_NEW = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
             "If it does not, or if it starts late, please film the turbo R's own screen (the sound monitor, above) "
             "while it is missing and again once it plays, photograph the code that shows right after the test number "
             "(38) above his lives during play, and tell us when the music started, if it did. (With test ROM 37 the "
             "music and the voices were missing after power-on until RoboCop's first death, and again after the round.) "
             "Please switch the machine off for 10 seconds before this test.")
REPORT_OLD = "- the test number (38), and the code right after it above his lives if one shows;\n"
REPORT_NEW = REPORT_OLD + "- the videos or photos of the turbo R's own screen (the sound monitor), each with what you heard then;\n"
TCL_HEAD_OLD = "# land on the turbo R's own output).\n"
TCL_HEAD_NEW = (TCL_HEAD_OLD + "# Test ROM 38: the turbo R's own output shows the OPL4 monitor; in the console robocop_monitor shows it,\n"
                "# robocop_game the V9990's output again.\n")
TCL_PROCS = '''proc robocop_monitor {} {
    foreach v [lindex [openmsx_info setting videosource] 2] {
        if {$v ne "none" && ![string match -nocase "*gfx9000*" $v]} {
            set ::videosource $v
            return "video output = $v"
        }
    }
    return "no other video output: [lindex [openmsx_info setting videosource] 2]"
}
proc robocop_game {} {
    foreach v [lindex [openmsx_info setting videosource] 2] {
        if {[string match -nocase "*gfx9000*" $v]} { set ::videosource $v; return "video output = $v" }
    }
    return "no GFX9000 video output: [lindex [openmsx_info setting videosource] 2]"
}
'''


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


def common(s):
    for a, b in (("test ROM 37 (V9K TEST37)", "test ROM 38 (V9K TEST38)"), ("TEST37", "TEST38"),
                 ("ROBOCOP_ARCADE_V9990_test37", "ROBOCOP_ARCADE_V9990_test38"), ("robocop_v9990_test37", "robocop_v9990_test38"),
                 (OLD_SHA, sha), ('"37" above his lives', '"38" above his lives'), ("Test ROM 37 (on", "Test ROM 38 (on"),
                 ("the test number (37)", "the test number (38)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def unwrap(s):
    return " ".join(s.split())


def par(s, old, new):
    """OLD replaced by NEW in the block that starts with OLD's first words: from that line to the next blank line, bullet
    ("- "), heading or numbered step; the block wrapped again, as a bullet when it starts with "- "."""
    lines = s.split("\n")
    first = " ".join(old.split()[:4])
    starts = [i for i, ln in enumerate(lines) if unwrap(ln).startswith((first, "- " + first))]
    assert len(starts) == 1, (first, starts)
    i = starts[0]
    k = i + 1
    while k < len(lines) and lines[k].strip() and not lines[k].startswith(("- ", "#")) and \
            not lines[k].split(".")[0].isdigit():
        k += 1
    text = unwrap(" ".join(lines[i:k]))
    assert text.count(unwrap(old)) == 1, (old, text)
    body = text.replace(unwrap(old), unwrap(new))
    new_lines = wrap(body[2:], "-", "  ") if lines[i].startswith("- ") else wrap(body, "", "")
    return "\n".join(lines[:i] + [new_lines] + lines[k:])


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test37.txt")).read())
s = par(s, RUN_OLD, RUN_NEW)
s = once(s, "New in test ROM 37:\n",
         "New in test ROM 38:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch pw1 (make rom TAG=37, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch mn1 (make rom TAG=38, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test38.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test37_TESTERS.txt")).read())
s = par(s, INTRO_OLD, INTRO_NEW)
s = par(s, TRIED_OLD, TRIED_NEW)
new = "## New in test ROM 38\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 37\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = par(s, SCREEN_OLD, SCREEN_NEW)
s = once(s, "\n## Loading and starting\n",
         "\n## The sound monitor on the turbo R's own screen (new in test ROM 38)\n\n"
         + "\n".join(wrap(t, "-", "  ") for t in MONITOR) + "\n\n## Loading and starting\n")
s = par(s, MUSIC_OLD, MUSIC_NEW)
s = once(s, REPORT_OLD, REPORT_NEW)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test38_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test37.tcl")).read()
s = s.replace("test37", "test38").replace("TEST37", "TEST38").replace("test ROM 37", "test ROM 38")
s = once(s, TCL_HEAD_OLD, TCL_HEAD_NEW)
s = once(s, "after realtime 1 {", TCL_PROCS + "after realtime 1 {")
assert not any(x in s for x in ("test37", "TEST37", "ROM 37")), s
open(os.path.join(dst, "robocop_v9990_test38.tcl"), "w").write(s)
# the lines test ROM 37's files already had are not checked for length (some were 119-123 columns)
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test37.txt", "ROBOCOP_ARCADE_V9990_test37_TESTERS.txt", "robocop_v9990_test37.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test37", "test38").replace("TEST37", "TEST38").replace("test ROM 37", "test ROM 38").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test38.txt", "ROBOCOP_ARCADE_V9990_test38_TESTERS.txt", "robocop_v9990_test38.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "37" in ln and "0x37" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
