#!/usr/bin/env python3
"""CR2 (2026-12-12): test ROM 41's notes, testers' page and openMSX script from test ROM 40's as sent.

    mknotes41.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test40.txt, _TESTERS.txt and robocop_v9990_test40.tcl (tools/v9k/fx1/mknotes40.py's
output); DSTDIR gets the test41 files. Test ROM 40's "New in test ROM 40" becomes "Also in this ROM (new in test ROM
40)"; the new part is round 1's street end (the user's way A, docs/V9990_PLAN.md CR2): the thugs still waiting come in
before ED-209, which waits for them, and no enemy comes once ED-209 is destroyed. The numbers are CR2's runs of test
ROM 41 (build/archive/cr2/cr2.md)."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "870c9259effc40883722e3c82b688cd96c17a63ef159aab2d1cd0baa587a75fe"
W = 118
NEW = ["round 1's street end: the thugs still waiting when the street ends now come in before ED-209, which waits for "
       "them. It comes once every thug of the street has come in and none is left on the screen (shot, or gone off the "
       "screen), so no thug of the street is left out. ED-209 therefore comes later than in the arcade by that time: in "
       "our runs, with a player who shoots the thugs on both sides of RoboCop, about 8 to 18 seconds after the screen "
       "stops scrolling (about 2 seconds in the arcade and in test ROM 40);",
       "if thugs stay alive on the screen, for example the bald thugs who throw from behind RoboCop, ED-209 waits until "
       "they are shot: turn round and shoot them. The clock (TIME) runs on while ED-209 waits: in our runs it showed "
       "2:13 to 2:26 when ED-209 came (2:31 to 3:00 in test ROM 40), and it stops at 0:00 as before;",
       "no enemy comes in any more once ED-209 is destroyed: the round ends there, as in the arcade (test ROM 40 let a "
       "few waiting thugs in as ED-209 went off the screen, frozen until the round's end);",
       "one gunman near the end of the street still never comes, as in every test ROM so far;",
       "nothing else should look or sound different from test ROM 40."]
WATCH = ("**Please watch the street's end:** when the screen stops scrolling, the thugs still waiting come in, then "
         "ED-209 once they are all shot or gone. Please tell us if a thug or a piece of a sprite is missing or cut, if "
         "anything flickers, if any enemy comes in after ED-209 is destroyed, or if ED-209 never comes although no thug "
         "is left on the screen.")
ALSO = "new in test ROM 40"
K_OLD = ("the thugs still waiting when ED-209 arrives wait outside the screen through its fight, and may never come "
         "(see above);")
K_NEW = ("ED-209 comes later than in the arcade when thugs are still waiting at the street's end (see above), and one "
         "gunman near the street's end never comes;")
R25_OLD = "they wait through its fight, and if the round ends first they never come."
R25_NEW = "until test ROM 40 they waited through its fight, and if the round ended first they never came."
T25_OLD = ("The thugs still waiting when ED-209 arrives wait through its fight (and may never come if the round ends "
           "first);")
T25_NEW = ("Until test ROM 40 the thugs still waiting when ED-209 arrived waited through its fight (and might never come "
           "if the round ended first);")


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
    for a, b in (("test ROM 40 (V9K TEST40)", "test ROM 41 (V9K TEST41)"), ("TEST40", "TEST41"),
                 ("ROBOCOP_ARCADE_V9990_test40", "ROBOCOP_ARCADE_V9990_test41"), ("robocop_v9990_test40", "robocop_v9990_test41"),
                 (OLD_SHA, sha), ('"40" above his lives', '"41" above his lives'), ("Test ROM 40 (on", "Test ROM 41 (on"),
                 ("the test number (40)", "the test number (41)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def unwrap(s):
    return " ".join(s.split())


def block(s, first, old, new):
    """In the block (paragraph or bullet) whose first line starts with FIRST, OLD replaced by NEW, the block wrapped
    again (as a bullet when it starts with "- ")."""
    lines = s.split("\n")
    starts = [i for i, ln in enumerate(lines) if ln.startswith(first)]
    assert len(starts) == 1, (first, starts)
    i = starts[0]
    k = i + 1
    while k < len(lines) and lines[k].strip() and not lines[k].startswith(("- ", "#")):
        k += 1
    text = unwrap(" ".join(lines[i:k]))
    assert text.count(unwrap(old)) == 1, (old, text)
    body = text.replace(unwrap(old), unwrap(new))
    new_lines = wrap(body[2:], "-", "  ") if lines[i].startswith("- ") else wrap(body, "", "")
    return "\n".join(lines[:i] + [new_lines] + lines[k:])


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test40.txt")).read())
s = once(s, "New in test ROM 40:\n",
         "New in test ROM 41:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = block(s, "Also in this ROM, from test ROM 25:", R25_OLD, R25_NEW)
s = block(s, "- the thugs still waiting when ED-209 arrives", K_OLD, K_NEW)
s = once(s, "Built from branch fx1 (make rom TAG=40, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch cr2 (make rom TAG=41, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test41.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test40_TESTERS.txt")).read())
new = ("## New in test ROM 41\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW)
       + "\n" + wrap(WATCH, "-", "  ") + "\n")
s = once(s, "## New in test ROM 40\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = block(s, "- **What still waits:**", T25_OLD, T25_NEW)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test41_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test40.tcl")).read()
s = s.replace("test40", "test41").replace("TEST40", "TEST41").replace("test ROM 40", "test ROM 41").replace(
    "Test ROM 40", "Test ROM 41")
assert not any(x in s for x in ("test40", "TEST40", "ROM 40")), s
open(os.path.join(dst, "robocop_v9990_test41.tcl"), "w").write(s)
# the lines test ROM 40's files already had are not checked for length
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test40.txt", "ROBOCOP_ARCADE_V9990_test40_TESTERS.txt", "robocop_v9990_test40.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test40", "test41").replace("TEST40", "TEST41").replace("test ROM 40", "test ROM 41").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test41.txt", "ROBOCOP_ARCADE_V9990_test41_TESTERS.txt", "robocop_v9990_test41.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "40" in ln and "0x40" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
