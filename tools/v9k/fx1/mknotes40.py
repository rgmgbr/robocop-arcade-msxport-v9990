#!/usr/bin/env python3
"""FX1 (2026-12-12): test ROM 40's notes, testers' page and openMSX script from test ROM 39's as sent.

    mknotes40.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test39.txt, _TESTERS.txt and robocop_v9990_test39.tcl (tools/v9k/lv1/mknotes39.py's
output); DSTDIR gets the test40 files. Test ROM 39's "New in test ROM 39" becomes "Also in this ROM (new in test ROM
39)"; the testers get, with an OPL4, the effects and the OKI's phrases up by the music's rise of test ROM 39 (msx/equ.inc
OPL_UP), each to its full at most, and the question whether they are now heard well over the music."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "466d3ba64f7a2e38caabf068d52920ccbafe1ba642e56faddf6ac7b426697011"
W = 118
NEW = ["with an OPL4: the sound effects that played softly now play louder, to go with the music, which plays at the "
       "OPL4's usual level since test ROM 39: each up by about 16 dB (the music's rise in test ROM 39), or up to its full "
       "where that is less. The window that opens at the round's start now plays about 14 dB louder. The loudest effects "
       "(his shots among them) were already at their full and are as before, so the quieter ones (the enemies' shots "
       "among them) now come close to them;",
       "with an OPL4: the voices on the OPL4 (the speech, the cries, the punches) now all play at their full: the quieter "
       "ones up by up to 7.5 dB (some of ED-209's words by about 4 dB), the others as before;",
       "why: with test ROM 39 the OPL4's sound no longer went silent on the real turbo R where test ROMs 37 and 38 had "
       "silenced it, but the effects and the quieter voices were hard to hear over the louder music, the window at the "
       "round's start the most;",
       "please tell us whether the effects and the voices are now heard well over the music, whether any sound is too "
       "loud or distorted, and whether the OPL4's sound still plays all the time (see \"With an OPL4\" in the testers' "
       "page);",
       "without an OPL4 nothing changes, and nothing else should look or sound different from test ROM 39. On the sound "
       "monitor, the TL column of the voices' lines (S0 to S3) now reads 00 or 01 while a voice plays (up to 29 before; "
       "the lower, the louder)."]
ALSO = "new in test ROM 39"
TRIED_OLD = "only test ROMs 20, 31, 34, 35, 36, 37 and 38 have been tried so far,"
TRIED_NEW = "only test ROMs 20, 31, 34, 35, 36, 37, 38 and 39 have been tried so far,"
MUSIC_OLD = ("**With an OPL4:** does its sound (the music and the voices) play all the time, from the first power-on? "
             "Please switch the machine off for 10 seconds, then let the title and the attract play for a minute, start, "
             "play round 1 and lose every life (GAME OVER, the continue screen, back to the title), start again and, if "
             "you can, reach the end of the round. If the OPL4's sound goes silent at any moment, please film the turbo "
             "R's own screen (the sound monitor, above) while it is silent and again once it plays, photograph the code "
             "that shows right after the test number (40) above his lives during play, and tell us when it went silent "
             "and what brought it back. (With test ROMs 37 and 38 it went silent after power-on, after GAME OVER or after "
             "the round, and came back only with RoboCop's cry or his punch.) Is the music distorted when a voice plays "
             "over it?")
MUSIC_NEW = ("**With an OPL4:** are the sound effects and the voices now heard well over the music: the window that opens "
             "at the round's start and the other effects, RoboCop's, ED-209's and the thugs' voices? Is any sound too "
             "loud, distorted or cut short? Is the music distorted when a voice or an effect plays over it? And does the "
             "OPL4's sound still play all the time, from the first power-on? Please switch the machine off for 10 "
             "seconds, then let the title and the attract play for a minute, start, play round 1 and lose every life "
             "(GAME OVER, the continue screen, back to the title), start again and, if you can, reach the end of the "
             "round. If the OPL4's sound goes silent at any moment, please film the turbo R's own screen (the sound "
             "monitor, above) while it is silent and again once it plays, photograph the code that shows right after the "
             "test number (40) above his lives during play, and tell us when it went silent and what brought it back. "
             "(With test ROMs 37 and 38 it went silent after power-on, after GAME OVER or after the round, and came back "
             "only with RoboCop's cry or his punch; with test ROM 39 it no longer did.)")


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
    for a, b in (("test ROM 39 (V9K TEST39)", "test ROM 40 (V9K TEST40)"), ("TEST39", "TEST40"),
                 ("ROBOCOP_ARCADE_V9990_test39", "ROBOCOP_ARCADE_V9990_test40"), ("robocop_v9990_test39", "robocop_v9990_test40"),
                 (OLD_SHA, sha), ('"39" above his lives', '"40" above his lives'), ("Test ROM 39 (on", "Test ROM 40 (on"),
                 ("the test number (39)", "the test number (40)")):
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
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test39.txt")).read())
s = once(s, "New in test ROM 39:\n",
         "New in test ROM 40:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch lv1 (make rom TAG=39, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch fx1 (make rom TAG=40, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test40.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test39_TESTERS.txt")).read())
s = par(s, TRIED_OLD, TRIED_NEW)
new = "## New in test ROM 40\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 39\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = par(s, MUSIC_OLD, MUSIC_NEW)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test40_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test39.tcl")).read()
s = s.replace("test39", "test40").replace("TEST39", "TEST40").replace("test ROM 39", "test ROM 40").replace(
    "Test ROM 39", "Test ROM 40")
assert not any(x in s for x in ("test39", "TEST39", "ROM 39")), s
open(os.path.join(dst, "robocop_v9990_test40.tcl"), "w").write(s)
# the lines test ROM 39's files already had are not checked for length
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test39.txt", "ROBOCOP_ARCADE_V9990_test39_TESTERS.txt", "robocop_v9990_test39.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test39", "test40").replace("TEST39", "TEST40").replace("test ROM 39", "test ROM 40").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test40.txt", "ROBOCOP_ARCADE_V9990_test40_TESTERS.txt", "robocop_v9990_test40.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "39" in ln and "0x39" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
