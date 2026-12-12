#!/usr/bin/env python3
"""CR5 (2026-12-12): test ROM 43's notes, testers' page and openMSX script from test ROM 42's as sent.

    mknotes43.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test42.txt, _TESTERS.txt and robocop_v9990_test42.tcl (tools/v9k/cr4/mknotes42.py's
output); DSTDIR gets the test43 files. Test ROM 42's "New in test ROM 42" becomes "Also in this ROM (new in test ROM
42)", corrected after CR4's review (its "as in the arcade" and its room guarantee overclaimed; the street's start is
below the arcade too); the new part is round 1's last field gunman (record 48) and ED-209's wait for him
(docs/V9990_PLAN.md CR5). The numbers are CR5's runs of test ROM 43 (build/archive/cr5/cr5.md)."""
import os, sys

src, dst, sha = sys.argv[1], sys.argv[2], sys.argv[3]
OLD_SHA = "d4ba8242b3bcc5bc119f0134b639f49ec2b28779d10a81b25e989a37294e10be"
W = 118
# CR5's runs of test ROM 43 (product ROM, energy kept, the gunmen up high shot): build/archive/cr5/cr5.md
CAME = "about 2 to 9 seconds"           # record 48 after the screen stops scrolling
ED = "about 13 to 20 seconds"           # ED-209 after the screen stops scrolling
TIME = "2:10 to 2:21"                   # TIME when ED-209 came
NEW = ["the last gunman up high near the end of round 1's street now comes in: he never came in test ROMs 40 to 42. "
       "ED-209 waits for him too, as it waits for the thugs still to come (test ROM 41), so shoot the gunmen up high: "
       "push up (or up and a side) and fire. In our runs he came " + CAME + " after the screen stopped scrolling, "
       "and ED-209 " + ED + " after it, with TIME at " + TIME + ";",
       "if the gunmen up high are not shot, ED-209 does not come: TIME runs on, and at 0:00 RoboCop loses a life, as in "
       "the arcade when the time runs out. Shoot them and ED-209 comes;",
       "the thugs still waiting at the street's end no longer stay out for good: in one of our runs of test ROMs 41 "
       "and 42 five of them never came in and ED-209 never came; now they come in while ED-209 waits;",
       "nothing else should look or sound different from test ROM 42."]
WATCH = ("**Please watch the street's end:** the last gunman up high comes in when the screen stops scrolling; shoot the "
         "gunmen up high so ED-209 can come. Please tell us if an enemy or a piece of a sprite is missing or cut, if "
         "anything flickers, or if ED-209 never comes although no enemy is left to shoot.")
ALSO = "new in test ROM 42"
# CR4's review: test ROM 42's first bullet, corrected
B42_OLD = ("more thugs at once at the start of round 1's street, as in the arcade: before the cross street, three thugs are "
           "on the screen together in about three pictures out of four in our runs (one in four in test ROM 41), and the "
           "street there shows 2.7 enemies on average (2.1 in test ROM 41). A thug now comes there only when every sprite "
           "it may ever show, with everything else on the screen at its widest, keeps each line within 16 sprites, so no "
           "sprite piece is cut or missing and nothing flickers: in our runs no line carried more than 14;")
B42_NEW = ("more thugs at once at the start of round 1's street: on its first part three thugs are on the screen together "
           "in about three pictures out of four in our runs (one in four in test ROM 41), and the street there shows 2.7 "
           "enemies on average (2.1 in test ROM 41). Before the cross street as a whole the street shows 2.1 enemies on "
           "average, against the arcade's 3.8 with the same keys; three at once is the most there, as the bodies lying "
           "on the street take sprite room too. A thug now comes there only when every sprite it may ever show, with "
           "everything else on the screen at its widest, keeps each line within 16 sprites, but for the motorcycle: it "
           "is counted only from shortly before it comes, so the thugs that came in earlier keep no room for it (as in "
           "test ROM 41); in our runs its lines never carried more than 11 sprites. No sprite piece is cut or missing and "
           "nothing flickers: in our runs no line carried more than 14;")
GUN_OLD = "one gunman near the end of the street still never comes, as in every test ROM so far;"
GUN_NEW = "one gunman near the end of the street still never came (he comes from test ROM 43 on);"
T00_OLD = "and it stops at 0:00 as before"
T00_NEW = "and at 0:00 RoboCop loses a life, as before and as in the arcade"
K_OLD = "- from the cross street on, fewer enemies at once than in the arcade at times (as in test ROM 41);\n"
K_NEW = ("- round 1's street shows fewer enemies at once than the arcade: before the cross street 2.1 on average against the\n"
         "  arcade's 3.8 with the same keys, and from the cross street on at times (as in test ROM 41);\n")
KE_OLD = ("- ED-209 comes later than in the arcade when thugs are still waiting at the street's end (see above), and one gunman\n"
          "  near the street's end never comes;\n")
KE_NEW = ("- ED-209 comes later than in the arcade when thugs or the last gunman up high are still to come at the street's end\n"
          "  (see above); if the gunmen up high are not shot, it does not come before TIME runs out;\n")
LOOK_OLD = "how long ED-209 takes to come (new in this test: about two seconds after the scrolling stops)."
LOOK_NEW = ("how long ED-209 takes to come after the scrolling stops (it waits for every thug and gunman of the street to "
            "come in).")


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
    for a, b in (("test ROM 42 (V9K TEST42)", "test ROM 43 (V9K TEST43)"), ("TEST42", "TEST43"),
                 ("ROBOCOP_ARCADE_V9990_test42", "ROBOCOP_ARCADE_V9990_test43"), ("robocop_v9990_test42", "robocop_v9990_test43"),
                 (OLD_SHA, sha), ('"42" above his lives', '"43" above his lives'), ("Test ROM 42 (on", "Test ROM 43 (on"),
                 ("the test number (42)", "the test number (43)")):
        s = s.replace(a, b)
    return s


def once(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def unwrap(s):
    return " ".join(s.split())


def blocks(s, old, new, count):
    """Every block (paragraph or bullet) holding OLD (COUNT of them) with OLD replaced by NEW, wrapped again (as a
    bullet when it starts with "- ")."""
    lines, out, i, n = s.split("\n"), [], 0, 0
    while i < len(lines):
        k = i + 1
        if lines[i].startswith("- ") or (lines[i].strip() and not lines[i].startswith(("#", " "))):
            while k < len(lines) and lines[k].strip() and lines[k].startswith("  ") and not lines[k].startswith("- "):
                k += 1
        text = unwrap(" ".join(lines[i:k]))
        if lines[i].startswith("- ") and unwrap(old) in text:
            body = text.replace(unwrap(old), unwrap(new))
            out.append(wrap(body[2:], "-", "  "))
            n += 1
        else:
            out.extend(lines[i:k])
        i = k
    assert n == count, (old, n, count)
    return "\n".join(out)


def cap(t):
    return t[0].upper() + t[1:]


# the notes
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test42.txt")).read())
s = once(s, "New in test ROM 42:\n",
         "New in test ROM 43:\n" + "\n".join(wrap(t, "-", "  ") for t in NEW) + "\n\nAlso in this ROM (" + ALSO + "):\n")
s = blocks(s, B42_OLD, B42_NEW, 1)
s = blocks(s, GUN_OLD, GUN_NEW, 2)
s = blocks(s, T00_OLD, T00_NEW, 1)
s = once(s, K_OLD, K_NEW)
s = once(s, KE_OLD, KE_NEW)
s = once(s, "Built from branch cr4 (make rom TAG=42, make test); a fresh clone of the branch builds the same ROM.",
         "Built from branch cr5 (make rom TAG=43, make test); a fresh clone of the branch builds the same ROM.")
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test43.txt"), "w").write(s)
# the testers' page
s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test42_TESTERS.txt")).read())
new = ("## New in test ROM 43\n" + "\n".join(wrap(cap(t).rstrip(";.") + ".", "-", "  ") for t in NEW)
       + "\n" + wrap(WATCH, "-", "  ") + "\n")
s = once(s, "## New in test ROM 42\n", new + "\n## Also in this ROM (" + ALSO + ")\n")
s = blocks(s, cap(B42_OLD).rstrip(";") + ".", cap(B42_NEW).rstrip(";") + ".", 1)
s = blocks(s, cap(GUN_OLD).rstrip(";") + ".", cap(GUN_NEW).rstrip(";") + ".", 2)
s = blocks(s, T00_OLD, T00_NEW, 1)
s = blocks(s, LOOK_OLD, LOOK_NEW, 1)
open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test43_TESTERS.txt"), "w").write(s)
# the openMSX script
s = open(os.path.join(src, "robocop_v9990_test42.tcl")).read()
s = s.replace("test42", "test43").replace("TEST42", "TEST43").replace("test ROM 42", "test ROM 43").replace(
    "Test ROM 42", "Test ROM 43")
assert not any(x in s for x in ("test42", "TEST42", "ROM 42")), s
open(os.path.join(dst, "robocop_v9990_test43.tcl"), "w").write(s)
# the lines test ROM 42's files already had are not checked for length
old = set()
for f in ("ROBOCOP_ARCADE_V9990_test42.txt", "ROBOCOP_ARCADE_V9990_test42_TESTERS.txt", "robocop_v9990_test42.tcl"):
    t = common(open(os.path.join(src, f)).read())
    old |= set(t.replace("test42", "test43").replace("TEST42", "TEST43").replace("test ROM 42", "test ROM 43").split("\n"))
bad = 0
for f in ("ROBOCOP_ARCADE_V9990_test43.txt", "ROBOCOP_ARCADE_V9990_test43_TESTERS.txt", "robocop_v9990_test43.tcl"):
    for i, ln in enumerate(open(os.path.join(dst, f)), 1):
        low = ln.lower()
        if "probe" in low or "diagnos" in low or "reference" in low:
            print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
        elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
            print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
        elif "42" in ln and "0x42" not in ln:
            print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
print("written", dst, "barred or long lines", bad)
sys.exit(1 if bad else 0)
