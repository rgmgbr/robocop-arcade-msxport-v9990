#!/usr/bin/env python3
"""LV1 (2026-12-11): test ROM 39's notes, testers' page and openMSX script from test ROM 38's as sent.

    mknotes39.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test38.txt, _TESTERS.txt and robocop_v9990_test38.tcl (tools/v9k/mn1/mknotes38.py's
output); DSTDIR gets the test39 files. Test ROM 38's "New in test ROM 38" becomes "Also in this ROM (new in test ROM
38)"; the testers get the OPL4's music at the chip's own level (msx/equ.inc OPL_BAL 0) and the question whether the
OPL4's sound still goes silent, with the moments that silenced it in test ROMs 37 and 38."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "5aa6436fa19323a7e84f690244d23b5ed10182eab0ecfcb77bd79f2594fe2aa3"
W = 118
NEW = ["with an OPL4: its music now plays at the OPL4's usual level, about 16 dB louder than in test ROM 38. The voices "
       "(the speech, the cries, the punches) are as loud as before, so against the music they now sound quieter than in "
       "the arcade;",
       "why: with test ROMs 37 and 38 on a real turbo R with an OPL4, the OPL4's sound went silent after power-on, after "
       "GAME OVER or after the end of the round, while the chip itself kept playing (the sound monitor showed it), and it "
       "came back only with the game's loudest voices (RoboCop's cry when he dies, his punch), never with the music or "
       "the quieter voices. The music played about 16 dB under the OPL4's usual level, to keep the arcade's balance "
       "against the voices. This test ROM checks whether the music at the usual level keeps the sound on;",
       "please tell us whether the OPL4's sound ever goes silent (see \"With an OPL4\" in the testers' page), and "
       "whether the music sounds distorted when a voice plays over it;",
       "nothing else should look or sound different from test ROM 38. The sound monitor stays: its CHIP line now reads "
       "1B under F8 (36 before) and its PLAY line 00 under LV (0A before)."]
ALSO = "new in test ROM 38"
TRIED_OLD = "only test ROMs 20, 31, 34, 35, 36 and 37 have been tried so far,"
TRIED_NEW = "only test ROMs 20, 31, 34, 35, 36, 37 and 38 have been tried so far,"
MUSIC_OLD = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
             "If it does not, or if it starts late, please film the turbo R's own screen (the sound monitor, above) "
             "while it is missing and again once it plays, photograph the code that shows right after the test number "
             "(39) above his lives during play, and tell us when the music started, if it did. (With test ROM 37 the "
             "music and the voices were missing after power-on until RoboCop's first death, and again after the round.) "
             "Please switch the machine off for 10 seconds before this test.")
MUSIC_NEW = ("**With an OPL4:** does its sound (the music and the voices) play all the time, from the first power-on? "
             "Please switch the machine off for 10 seconds, then let the title and the attract play for a minute, start, "
             "play round 1 and lose every life (GAME OVER, the continue screen, back to the title), start again and, if "
             "you can, reach the end of the round. If the OPL4's sound goes silent at any moment, please film the turbo "
             "R's own screen (the sound monitor, above) while it is silent and again once it plays, photograph the code "
             "that shows right after the test number (39) above his lives during play, and tell us when it went silent "
             "and what brought it back. (With test ROMs 37 and 38 it went silent after power-on, after GAME OVER or after "
             "the round, and came back only with RoboCop's cry or his punch.) Is the music distorted when a voice plays "
             "over it?")
REPORT_OLD = "  the device that ran the ROM and its slot; any slot expander; how the video is connected;\n"
REPORT_NEW = ("  the device that ran the ROM and its slot; any slot expander; how the video is connected, and how you hear the\n"
              "  OPL4 (through the machine's own sound, or from the OPL4 cartridge's own audio output, and into what);\n")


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
    for a, b in (("test ROM 38 (V9K TEST38)", "test ROM 39 (V9K TEST39)"), ("TEST38", "TEST39"),
                 ("ROBOCOP_ARCADE_V9990_test38", "ROBOCOP_ARCADE_V9990_test39"), ("robocop_v9990_test38", "robocop_v9990_test39"),
                 (OLD_SHA, sha), ('"38" above his lives', '"39" above his lives'), ("Test ROM 38 (on", "Test ROM 39 (on"),
                 ("the test number (38)", "the test number (39)")):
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
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test38.txt")).read())
s = once(s, "New in test ROM 38:\n",
         "New in test ROM 39:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch mn1 (make rom TAG=38, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch lv1 (make rom TAG=39, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test39.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test38_TESTERS.txt")).read())
s = par(s, TRIED_OLD, TRIED_NEW)
new = "## New in test ROM 39\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 38\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = par(s, MUSIC_OLD, MUSIC_NEW)
s = once(s, REPORT_OLD, REPORT_NEW)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test39_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test38.tcl")).read()
s = s.replace("test38", "test39").replace("TEST38", "TEST39").replace("test ROM 38", "test ROM 39").replace(
    "Test ROM 38", "Test ROM 39")
assert not any(x in s for x in ("test38", "TEST38", "ROM 38")), s
open(os.path.join(dst, "robocop_v9990_test39.tcl"), "w").write(s)
# the lines test ROM 38's files already had are not checked for length
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test38.txt", "ROBOCOP_ARCADE_V9990_test38_TESTERS.txt", "robocop_v9990_test38.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test38", "test39").replace("TEST38", "TEST39").replace("test ROM 38", "test ROM 39").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test39.txt", "ROBOCOP_ARCADE_V9990_test39_TESTERS.txt", "robocop_v9990_test39.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "38" in ln and "0x38" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
