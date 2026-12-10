#!/usr/bin/env python3
"""PW1 (2026-12-10): test ROM 37's notes, testers' page and openMSX script from test ROM 36's as sent.

    mknotes37.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test36.txt, _TESTERS.txt and robocop_v9990_test36.tcl (tools/v9k/or2/mknotes36.py's
output); DSTDIR gets the test37 files. Test ROM 36's "New in test ROM 36" becomes "Also in this ROM (new in test ROM
36)", without its line of questions (test ROM 37's questions replace it); the testers get the music question with the
HUD's code (PW1's black box: msx/v9k/v9hud.asm hud_pw) and the hiss question as before. Known: test ROM 36's."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "7203452a7eb1e56468db29974e4910b30cddd864949ecc798c9cbd3d979e7fd6"
NEW = ["with an OPL4 (MoonSound or compatible): when the OPL4 does not answer properly right after the machine is "
       "switched on, the game now tries again, several times in the first second, and again when a game starts;",
       "if the OPL4 is silent after switching on, the game keeps checking it, and starts the music as soon as the chip "
       "responds;",
       "if any of this happened, a small code of three characters shows right after the test number (37) above his "
       "lives during play: please photograph it and tell us what you heard (the music, the voices, and from when);",
       "nothing else should look or sound different from test ROM 36."]
ALSO = "new in test ROM 36"
Q36 = ("with an OPL4, please tell us whether the music plays from the first power-on (the title, the story and round 1), "
       "and whether a hiss is still heard during play; if it is, whether it goes when the OPL4 is taken out")
OLD_MUSIC = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
             "(With test ROM 35 one machine played no music until the game came back to the title after round 1.) "
             "Please switch the machine off for 10 seconds before this test.")
MUSIC = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
         "If it does not, or if it starts late, please photograph the code that shows right after the test number (37) "
         "above his lives during play, and tell us when the music started, if it did. (With test ROM 36 the music was "
         "missing or late after power-on.) Please switch the machine off for 10 seconds before this test.")


def wrap(text, first, rest, width=118):
    out, line = [], first
    for w in text.split():
        if len(line) + len(w) + (0 if line.endswith(" ") else 1) > width and line.strip() not in ("-", ""):
            out.append(line.rstrip())
            line = rest
        line += ("" if line.endswith(" ") else " ") + w
    out.append(line.rstrip())
    return "\n".join(out)


def common(s):
    for a, b in (("test ROM 36 (V9K TEST36)", "test ROM 37 (V9K TEST37)"), ("TEST36", "TEST37"),
                 ("ROBOCOP_ARCADE_V9990_test36", "ROBOCOP_ARCADE_V9990_test37"), ("robocop_v9990_test36", "robocop_v9990_test37"),
                 (OLD_SHA, sha), ('"36" above his lives', '"37" above his lives'), ("Test ROM 36 (on", "Test ROM 37 (on"),
                 ("the test number (36)", "the test number (37)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def unwrap(s):
    return " ".join(s.split())


def swap_par(s, old, new_lines):
    """Replace the wrapped paragraph whose words are OLD (found by its first words) with NEW_LINES."""
    lines = s.split("\n")
    first = old.split()[:6]
    for i, ln in enumerate(lines):
        if ln.split()[1:7] == first or ln.split()[:6] == first or ln.split()[2:8] == first:
            j = i
            while unwrap(" ".join(lines[i:j + 1])).find(unwrap(old)) < 0:
                j += 1
                assert j - i < 8, old
            return "\n".join(lines[:i] + [new_lines] + lines[j + 1:])
    raise AssertionError(old)


def drop_par(s, old):
    """Remove the wrapped paragraph whose words are OLD."""
    lines = s.split("\n")
    first = old.split()[:6]
    for i, ln in enumerate(lines):
        if ln.split()[:6] == first:
            j = i
            while unwrap(" ".join(lines[i:j + 1])).find(unwrap(old)) < 0:
                j += 1
                assert j - i < 8, old
            return "\n".join(lines[:i] + lines[j + 1:])
    raise AssertionError(old)


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test36.txt")).read())
s = drop_par(s, "- " + Q36 + ";")
s = once(s, "New in test ROM 36:\n",
         "New in test ROM 37:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch or2 (make rom TAG=36, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch pw1 (make rom TAG=37, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test37.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test36_TESTERS.txt")).read())
s = drop_par(s, "- " + Q36[0].upper() + Q36[1:] + ".")
new = "## New in test ROM 37\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 36\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = once(s, "only test ROMs 20, 31, 34 and 35 have been tried so far, and your reports led to most of the changes below. Thank you.",
         "only test ROMs 20, 31, 34, 35 and 36 have been tried so far, and your reports led to most of the changes below.\nThank you.")
s = swap_par(s, "- " + OLD_MUSIC, wrap(MUSIC, "-", "  "))
s = once(s, "- the test number (37);\n", "- the test number (37), and the code right after it above his lives if one shows;\n")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test37_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test36.tcl")).read()
s = s.replace("test36", "test37").replace("TEST36", "TEST37").replace("test ROM 36", "test ROM 37")
assert not any(x in s for x in ("test36", "TEST36", "ROM 36")), s
open(os.path.join(dst, "robocop_v9990_test37.tcl"), "w").write(s)
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test37.txt", "ROBOCOP_ARCADE_V9990_test37_TESTERS.txt", "robocop_v9990_test37.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif "36" in ln and "0x36" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred words", bad)
sys.exit(1 if bad else 0)
