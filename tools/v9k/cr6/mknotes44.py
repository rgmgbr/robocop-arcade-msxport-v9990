#!/usr/bin/env python3
"""CR6 (2026-12-12): test ROM 44's notes, testers' page and openMSX script from test ROM 43's as sent.

    mknotes44.py SRCDIR DSTDIR SHA256

SRCDIR holds ROBOCOP_ARCADE_V9990_test43.txt, _TESTERS.txt and robocop_v9990_test43.tcl (tools/v9k/cr5/mknotes43.py's
output); DSTDIR gets the test44 files. Test ROM 43's "New in test ROM 43" becomes "Also in this ROM (new in test ROM
43)", without its lines on ED-209 waiting for the last gunman up high (test ROM 44 no longer waits for him: CR6F 1,
docs/V9990_PLAN.md CR6). The numbers are CR6's runs of test ROM 44 (build/archive/cr6/cr6.md): the courses that shoot
up (KRGU, KRTU) and those that never do (KRG, KRT), with RoboCop's energy kept."""
import os
import sys

W = 118
OLD_SHA = "d5b97fbf552977d8f4ee6e7b9d6ac01be756e7264a125f6cbf2c40ab3eaee280"
# CR6's runs of test ROM 44 (product ROM, energy kept)
ED_NS = "about 10 to 17 seconds"        # ED-209 after the screen stops scrolling, never shooting up (KRG, KRT)
TIME_NS = "2:15 to 2:25"                # TIME at ED-209's arrival there
CAME = "about 2 to 8 seconds"           # record 48 after the screen stops scrolling, shooting up (KRGU, KRTU)
ED_S = "about 16 to 20 seconds"         # ED-209 after it there
TIME_S = "2:10 to 2:19"
NEW = ["ED-209 no longer waits for the last gunman up high near the end of round 1's street. It still waits for the "
       "street's thugs yet to come (test ROM 41), so shoot the thugs behind you. With test ROM 43, if the gunmen up "
       "high were not shot, ED-209 never came, and at TIME 0:00 RoboCop lost a life, as in the arcade when the time runs "
       "out; now ED-209 comes: in our runs that never shot up, " + ED_NS + " after the screen stopped scrolling, with "
       "TIME at " + TIME_NS + ", and every round was cleared;",
       "the last gunman up high still comes in only when his sprites have room on the screen's lines, so that no line "
       "carries more than 16: in our runs, once one of the other gunmen up high had been shot, " + CAME + " after the "
       "screen stopped scrolling, before ED-209 (which came " + ED_S + " after it, with TIME at " + TIME_S + "). If "
       "none of them is shot before ED-209 comes, he does not come in that round, as ED-209's fight leaves no room for "
       "him. In the arcade he comes in just before the screen stops scrolling and stays through ED-209's fight, so he "
       "is still missing for a player who does not shoot up;",
       "nothing else should look or sound different from test ROM 43."]
OLD43 = ["the last gunman up high near the end of round 1's street came in: he never came in test ROMs 40 to 42. In our "
         "runs he came about 2 to 9 seconds after the screen stopped scrolling, once one of the other gunmen up high had "
         "been shot (push up, or up and a side, and fire);",
         "the thugs still waiting at the street's end no longer stay out for good: in one of our runs of test ROMs 41 "
         "and 42 five of them never came in and ED-209 never came; now they come in while ED-209 waits;",
         "nothing else should look or sound different from test ROM 42."]
WATCH = ("**Please watch the street's end and ED-209's fight:** whether ED-209 comes once the street's thugs are shot or "
         "gone; whether the last gunman up high (the one furthest to the right) comes in, when, and whether you had shot "
         "another gunman up high before; any flicker, any sprite missing or cut, in the fight and while a gunman up high "
         "falls. Please tell us if ED-209 never comes although no thug is left on the screen.")
GUN_OLD = "one gunman near the end of the street still never came (he comes from test ROM 43 on);"
GUN_NEW = ("one gunman near the end of the street still never came (from test ROM 43 on he comes once another gunman up "
           "high is shot);")
KE_OLD = ("- ED-209 comes later than in the arcade when thugs or the last gunman up high are still to come at the street's end\n"
          "  (see above); if the gunmen up high are not shot, it does not come before TIME runs out;\n")
KE_NEW = ["ED-209 comes later than in the arcade when thugs are still to come at the street's end (see above);",
          "the last gunman up high near the street's end comes later than in the arcade, and only if another gunman up "
          "high is shot before ED-209 comes; otherwise he does not come in that round, as ED-209's fight leaves no room "
          "for him on the screen's lines (in the arcade he comes in just before the screen stops scrolling and stays "
          "through the fight);"]
LOOK_OLD = ("the thugs, the gunmen on the ledge, then ED-209: any flicker, any sprite missing or cut, how long ED-209 takes "
            "to come after the scrolling stops (it waits for every thug and gunman of the street to come in).")
LOOK_NEW = ("the thugs, the gunmen on the ledge and up high, then ED-209 and its fight: any flicker, any sprite missing or "
            "cut, how long ED-209 takes to come after the scrolling stops (it waits for every thug of the street to come "
            "in), and whether the last gunman up high (the one furthest to the right) comes in, and when.")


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
    for a, b in (("test ROM 43 (V9K TEST43)", "test ROM 44 (V9K TEST44)"), ("TEST43", "TEST44"),
                 ("ROBOCOP_ARCADE_V9990_test43", "ROBOCOP_ARCADE_V9990_test44"), ("robocop_v9990_test43", "robocop_v9990_test44"),
                 (OLD_SHA, sha), ('"43" above his lives', '"44" above his lives'), ("Test ROM 43 (on", "Test ROM 44 (on"),
                 ("the test number (43)", "the test number (44)")):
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
    """Every bullet holding OLD (COUNT of them) with OLD replaced by NEW, wrapped again."""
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
    # the notes
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test43.txt")).read(), sha)
    s = section(s, "New in test ROM 43:\n", "Also in this ROM (new in test ROM 42):\n",
                "New in test ROM 44:\n" + bullets(NEW, False) + "\n\nAlso in this ROM (new in test ROM 43):\n"
                + bullets(OLD43, False) + "\n\n")
    s = blocks(s, GUN_OLD, GUN_NEW, 2)
    s = once(s, KE_OLD, bullets(KE_NEW, False) + "\n")
    s = once(s, "Built from branch cr5 (make rom TAG=43, make test); a fresh clone of the branch builds the same ROM.",
             "Built from branch cr6 (make rom TAG=44, make test); a fresh clone of the branch builds the same ROM.")
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test44.txt"), "w").write(s)
    # the testers' page
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test43_TESTERS.txt")).read(), sha)
    s = section(s, "## New in test ROM 43\n", "## Also in this ROM (new in test ROM 42)\n",
                "## New in test ROM 44\n" + bullets(NEW, True) + "\n" + wrap(WATCH, "-", "  ")
                + "\n\n## Also in this ROM (new in test ROM 43)\n" + bullets(OLD43, True) + "\n\n")
    s = blocks(s, cap(GUN_OLD).rstrip(";") + ".", cap(GUN_NEW).rstrip(";") + ".", 2)
    s = blocks(s, LOOK_OLD, LOOK_NEW, 1)
    open(os.path.join(dst, "ROBOCOP_ARCADE_V9990_test44_TESTERS.txt"), "w").write(s)
    # the openMSX script
    s = open(os.path.join(src, "robocop_v9990_test43.tcl")).read()
    s = s.replace("test43", "test44").replace("TEST43", "TEST44").replace("test ROM 43", "test ROM 44").replace(
        "Test ROM 43", "Test ROM 44")
    assert not any(x in s for x in ("test43", "TEST43", "ROM 43")), s
    open(os.path.join(dst, "robocop_v9990_test44.tcl"), "w").write(s)
    # the lines test ROM 43's files already had are not checked for length
    old = set()
    for f in ("ROBOCOP_ARCADE_V9990_test43.txt", "ROBOCOP_ARCADE_V9990_test43_TESTERS.txt", "robocop_v9990_test43.tcl"):
        t = common(open(os.path.join(src, f)).read(), sha)
        old |= set(t.replace("test43", "test44").replace("TEST43", "TEST44").replace("test ROM 43", "test ROM 44").split("\n"))
    bad = 0
    for f in ("ROBOCOP_ARCADE_V9990_test44.txt", "ROBOCOP_ARCADE_V9990_test44_TESTERS.txt", "robocop_v9990_test44.tcl"):
        for i, ln in enumerate(open(os.path.join(dst, f)), 1):
            low = ln.lower()
            if "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160])); bad += 1
            elif len(ln.rstrip("\n")) > W and ln.rstrip("\n") not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln.rstrip()), ln.rstrip()[:160])); bad += 1
            elif "43" in ln and "0x43" not in ln:
                print("%s:%d: %s" % (f, i, ln.rstrip()[:160]))
    print("written", dst, "barred or long lines", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
