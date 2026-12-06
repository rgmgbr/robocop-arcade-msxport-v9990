#!/usr/bin/env python3
"""OR2 (2026-12-06): test ROM 36's notes, testers' page and openMSX script from test ROM 35's as sent.

    mknotes36.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test35.txt, _TESTERS.txt and robocop_v9990_test35.tcl; DSTDIR gets the test36 files.
Test ROM 35's "New in test ROM 35" becomes "Also in this ROM (new in test ROM 35)"; the hiss's known line is updated
and the testers get the two questions (the music from the first power-on, the hiss with and without the OPL4); the
section and the line about the extra ROM that went with test ROM 35 go (none goes with this one); built from or2."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ym2"))

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "c267b8c211ba7379217f52d9a4f2a9c8acea1a4de2105acad44a0091c2b770e1"
NEW = ["with an OPL4 (MoonSound or compatible): its start-up and every write to it now follow Yamaha's manual and the "
       "practice of an OPL4 game that plays right on real machines. At every start the whole chip is set up, whatever "
       "it held before, and each write waits until the chip says it is ready;",
       "each speech or effect on the OPL4 now stops cleanly at its end (before, its voice stayed on, silent);",
       "with an OPL4, please tell us whether the music plays from the first power-on (the title, the story and round "
       "1), and whether a hiss is still heard during play; if it is, whether it goes when the OPL4 is taken out;",
       "nothing else should look or sound different from test ROM 35."]
ALSO = "new in test ROM 35"
OLD_HISS = ("with test ROM 34 a background hiss was heard during play (not in the front or the story) on one turbo R with "
            "Yamaha's V9990 and an OPL4; its cause is not found yet, and openMSX does not reproduce it")
HISS = ("with test ROMs 34 and 35 a faint background hiss was heard during play on turbo R machines with an OPL4; "
        "openMSX does not reproduce it. Its first suspect, an OPL4 voice left on after a speech or an effect, is gone "
        "in test ROM 36")
MUSIC = ("**With an OPL4:** does the music play from the first power-on: on the title, in the story and in round 1? "
         "(With test ROM 35 one machine played no music until the game came back to the title after round 1.) Please "
         "switch the machine off for 10 seconds before this test.")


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
    for a, b in (("test ROM 35 (V9K TEST35)", "test ROM 36 (V9K TEST36)"), ("TEST35", "TEST36"),
                 ("ROBOCOP_ARCADE_V9990_test35", "ROBOCOP_ARCADE_V9990_test36"), ("robocop_v9990_test35", "robocop_v9990_test36"),
                 (OLD_SHA, sha), ('"35" above his lives', '"36" above his lives'), ("Test ROM 35 (on", "Test ROM 36 (on"),
                 ("the test number (35)", "the test number (36)")):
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


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test35.txt")).read())
s = once(s, "New in test ROM 36:\n" if "New in test ROM 36:\n" in s else "New in test ROM 35:\n",
         "New in test ROM 36:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch ym2 (make rom TAG=35, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch or2 (make rom TAG=36, make test); a fresh clone of the branch builds the same ROM.")
s = swap_par(s, "For players with the real machines: ROBOCOP_ARCADE_V9990_test36_TESTERS.txt (what to set up, what to "
             "look at, how to report), and the probe that goes with it, ROBOCOP_V9990_PROBE4.ROM with its page "
             "ROBOCOP_V9990_PROBE4.txt (to run once on the real machines).",
             wrap("For players with the real machines: ROBOCOP_ARCADE_V9990_test36_TESTERS.txt (what to set up, what to "
                  "look at, how to report).", "", "").replace("\n ", "\n").lstrip())  # (no indent: wrap's "" start)
s = swap_par(s, "- " + OLD_HISS + ";", wrap(HISS + ";", "-", "  "))
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test36.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test35_TESTERS.txt")).read())
new = "## New in test ROM 36\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 35\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = once(s, "only test ROMs 20, 31 and 34 have been tried so far, and your reports led to most of the changes below. Thank you.",
         "only test ROMs 20, 31, 34 and 35 have been tried so far, and your reports led to most of the changes below. Thank you.")
s = once(s, "- **With an OPL4:** does the music play (on the title, in the play)?\n", wrap(MUSIC, "-", "  ") + "\n")
s = swap_par(s, "Known: " + OLD_HISS + ". If you hear it, please say whether it is there without the OPL4 too.",
             wrap("Known: " + HISS + ". If you still hear it, please say whether it goes when the OPL4 is taken out.",
                  "  ", "  "))
a = s.index("## The probe (please run it once too)\n")
b = s.index("## How to report\n")
s = s[:a] + s[b:]
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test36_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test35.tcl")).read()
s = s.replace("test35", "test36").replace("TEST35", "TEST36").replace("test ROM 35", "test ROM 36")
assert not any(x in s for x in ("test35", "TEST35", "ROM 35")), s
open(os.path.join(dst, "robocop_v9990_test36.tcl"), "w").write(s)
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test36.txt", "ROBOCOP_ARCADE_V9990_test36_TESTERS.txt", "robocop_v9990_test36.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif "35" in ln and "0x35" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred words", bad)
sys.exit(1 if bad else 0)
