#!/usr/bin/env python3
"""SR1 (2026-12-04): test ROM 33's notes, testers' page and openMSX script from test ROM 32's as sent.

    mknotes33.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test32.txt, _TESTERS.txt and robocop_v9990_test32.tcl; DSTDIR gets the test33 files.
Test ROM 32's "New in test ROM 32" becomes "Also in this ROM (new in test ROM 32, which was not published)", above
test ROM 31's; everything else stays as in test ROM 32's notes, "Known missing or wrong" included; built from sr1."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "983999224504da077d15e042026d2efecfd10c34af0caa7c1866aa1d9d8b9054"
NEW = ["with an OPL4, at the start of a tune the music could now and then send one FM value to the wrong register. On "
       "a real OPL4 that may sound as a short wrong note. It is fixed."]
ALSO = "new in test ROM 32, which was not published"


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
    for a, b in (("test ROM 32 (V9K TEST32)", "test ROM 33 (V9K TEST33)"), ("TEST32", "TEST33"),
                 ("ROBOCOP_ARCADE_V9990_test32", "ROBOCOP_ARCADE_V9990_test33"), ("robocop_v9990_test32", "robocop_v9990_test33"),
                 (OLD_SHA, sha), ('"32" above his lives', '"33" above his lives'), ("Test ROM 32 (on", "Test ROM 33 (on"),
                 ("the test number (32)", "the test number (33)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test32.txt")).read())
s = once(s, "New in test ROM 32:\n", "New in test ROM 33:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW)
         + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = once(s, "Built from branch m1c (make rom TAG=32, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch sr1 (make rom TAG=33, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test33.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test32_TESTERS.txt")).read())
new = "## New in test ROM 33\n" + "\n".join(wrap(t[0].upper() + t[1:], "-", "  ") for t in NEW) + "\n"
s = once(s, "## New in test ROM 32\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test33_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test32.tcl")).read()
s = s.replace("test32", "test33").replace("TEST32", "TEST33").replace("test ROM 32", "test ROM 33")
assert not any(x in s for x in ("test32", "TEST32", "ROM 32")), s
open(os.path.join(dst, "robocop_v9990_test33.tcl"), "w").write(s)
for f in ("ROBOCOP_ARCADE_V9990_test33.txt", "ROBOCOP_ARCADE_V9990_test33_TESTERS.txt", "robocop_v9990_test33.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        if "32" in ln and "0x32" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst)
