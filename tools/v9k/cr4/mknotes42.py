#!/usr/bin/env python3
"""CR4 (2026-12-12): test ROM 42's notes, testers' page and openMSX script from test ROM 41's as sent.

    mknotes42.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test41.txt, _TESTERS.txt and robocop_v9990_test41.tcl (tools/v9k/cr2/mknotes41.py's
output); DSTDIR gets the test42 files. Test ROM 41's "New in test ROM 41" becomes "Also in this ROM (new in test ROM
41)"; the new part is round 1's first stretch of street (docs/V9990_PLAN.md CR4): the crowd gate by exact reserves
before the cross street, up to three thugs at once. The numbers are CR4's runs of test ROM 42 (build/archive/cr4/cr4.md)."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "e37b5574e0cf1cf0a07dfcd3044b46bf2582e4a30647c0810a3b9d37d1e0550d"
W = 118
NEW = ["more thugs at once at the start of round 1's street, as in the arcade: before the cross street, three thugs are "
       "on the screen together in about three pictures out of four in our runs (one in four in test ROM 41), and the "
       "street there shows 2.7 enemies on average (2.1 in test ROM 41). A thug now comes there only when every sprite it "
       "may ever show, with everything else on the screen at its widest, keeps each line within 16 sprites, so no sprite "
       "piece is cut or missing and nothing flickers: in our runs no line carried more than 14;",
       "from the cross street on, the crowds are as in test ROM 41; ED-209 can come a few seconds earlier or later "
       "than in test ROM 41 (up to about six in our runs) when thugs are still waiting at the street's end;",
       "one gunman near the end of the street still never comes, as in every test ROM so far;",
       "nothing else should look or sound different from test ROM 41."]
WATCH = ("**Please watch the start of the street:** up to three thugs come together before the cross street. Please "
         "tell us if a thug or a piece of a sprite is missing or cut there, or if anything flickers.")
ALSO = "new in test ROM 41"
K_AT = "- ED-209 comes later than in the arcade when thugs are still waiting at the street's end"
K_NEW = "- from the cross street on, fewer enemies at once than in the arcade at times (as in test ROM 41);\n"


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
    for a, b in (("test ROM 41 (V9K TEST41)", "test ROM 42 (V9K TEST42)"), ("TEST41", "TEST42"),
                 ("ROBOCOP_ARCADE_V9990_test41", "ROBOCOP_ARCADE_V9990_test42"), ("robocop_v9990_test41", "robocop_v9990_test42"),
                 (OLD_SHA, sha), ('"41" above his lives', '"42" above his lives'), ("Test ROM 41 (on", "Test ROM 42 (on"),
                 ("the test number (41)", "the test number (42)")):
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
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test41.txt")).read())
s = once(s, "New in test ROM 41:\n",
         "New in test ROM 42:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, K_AT, K_NEW + K_AT)
s = once(s, "Built from branch cr2 (make rom TAG=41, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch cr4 (make rom TAG=42, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test42.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test41_TESTERS.txt")).read())
new = ("## New in test ROM 42\n" + "\n".join(wrap(t[0].upper() + t[1:].rstrip(";.") + ".", "-", "  ") for t in NEW)
       + "\n" + wrap(WATCH, "-", "  ") + "\n")
s = once(s, "## New in test ROM 41\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test42_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test41.tcl")).read()
s = s.replace("test41", "test42").replace("TEST41", "TEST42").replace("test ROM 41", "test ROM 42").replace(
    "Test ROM 41", "Test ROM 42")
assert not any(x in s for x in ("test41", "TEST41", "ROM 41")), s
open(os.path.join(dst, "robocop_v9990_test42.tcl"), "w").write(s)
# the lines test ROM 41's files already had are not checked for length
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test41.txt", "ROBOCOP_ARCADE_V9990_test41_TESTERS.txt", "robocop_v9990_test41.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test41", "test42").replace("TEST41", "TEST42").replace("test ROM 41", "test ROM 42").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test42.txt", "ROBOCOP_ARCADE_V9990_test42_TESTERS.txt", "robocop_v9990_test42.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "41" in ln and "0x41" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
