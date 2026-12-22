#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes64.py (r6, 2026-12-22): test ROM 64's files from test ROM 63's sent files.

Usage: mknotes64.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 63's sent files (ROBOCOP_ARCADE_V9990_test63.txt, ROBOCOP_ARCADE_V9990_test63_TESTERS.txt,
           robocop_v9990_test63*.tcl)
  DST:     where test ROM 64's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 64's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=64 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=64 D4=1 CHEAT=1 INVULN=1)

Test ROM 64 is test ROM 63 with round 6, the second shooting range (step R6). The older test ROMs' own news stay, under their own titles.
Everything else is word for word 63's, but for what PARTS, NOTES and PAGE change. A text that still waits for a figure holds TODO, and the
script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("1fda7c9816f9b67a7e55444874bdcb97e06756f8ee04795335b378e2db4829aa",
       "a2218f8d6ba886a456b64a31ef86390cd9540830a8955a74a3ef4fec0f2f0c5e",
       "09727351da4b3d97c6ef59f0749ef03edac7b6cb86b5e28dbe754062859f0847")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 6, the arcade's second shooting range, is in: the game goes on after round 5. Once \"A heavy blow for criminals.\", the 40,000 points and "
    "\"Standby for next call.\" are over, \"Shooting practice, ROBOCOP! You are going to be the best.\" is typed and the range opens, with the score and the energy "
    "that RoboCop brings along. In the arcade it is the first range once more, and so it is here: the same targets, the same rules, the same pictures;",
    "every target hit in the first range takes POWER's maximum from 40 to 60, and every target hit in the second one from 60 to 80, a bar of ten parts, as in the arcade. "
    "For a player who comes to the second range with 60, TIME stands one place further to the right there, so that the longer bar has room beside it (in the arcade "
    "TIME stands a line higher);",
    "after round 6 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's round 7, the OMNI "
    "headquarters, is not in it yet;",
    "to go straight to round 6 (test ROMs only), hold the 6 key down from START until \"Shooting practice,\" appears;",
    "the test number above his lives and on the turbo R's screen is 64;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 63."]

# ---- what this ROM changes in the rest: (a piece of a paragraph as it stands, what it becomes), each in one bullet
PARTS = [("after round 5 this test ROM ends the game: the name entry when the score makes the table, BEST PLAYERS and the title. The arcade's next stage (the second "
          "shooting range) is not in it yet", "after round 5 test ROMs 57 to 63 ended the game")]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 63 (V9K TEST63)", "test ROM 64 (V9K TEST64)"), ("TEST63", "TEST64"),
                 ("ROBOCOP_ARCADE_V9990_test63", "ROBOCOP_ARCADE_V9990_test64"), ("robocop_v9990_test63", "robocop_v9990_test64"),
                 ('"63" above his lives', '"64" above his lives'), ("the test number (63)", "the test number (64)"),
                 ("Test ROM 63 (on the turbo R's screen", "Test ROM 64 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news63(t):
    """test ROM 63's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def para(s, start, *pairs, first="", rest=""):
    """the paragraph (or the numbered item) that starts with START, its pieces changed, wrapped again: FIRST is what its first line begins with, REST its others"""
    i = s.index(start)
    lines = s[i:].split("\n")
    n = next(k for k, ln in enumerate(lines) if k and (not ln.strip() or not ln.startswith(rest) or (rest and not ln.startswith(" "))))
    t = " ".join(" ".join(lines[:n]).split())
    for a, b in pairs:
        assert t.count(a) == 1, (a, t)
        t = t.replace(a, b)
    if first:
        assert t.startswith(first + " ")
        t = wrap(t[len(first) + 1:], first, rest)
        t = t.replace(first + " ", first + " ", 1)
    else:
        t = wrap(t, "", "")
    return s[:i] + t + "\n" + "\n".join(lines[n:])


def after(s, start, new):
    """NEW put behind the bullet that starts with START"""
    i = s.index(start)
    lines = s[i:].split("\n")
    n = next(k for k, ln in enumerate(lines) if k and not ln.startswith("  "))
    return s[:i] + "\n".join(lines[:n]) + "\n" + new + "\n" + "\n".join(lines[n:])


def swap(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


F5 = ("after round 5 come the name entry and the title", "after round 6 come the name entry and the title")
KNOWN36 = "in round 6 TIME stands one place further to the right than in round 3 when POWER's maximum is 60 already (see \"New in test ROM 64\"), so that a bar of ten parts has room;"
WATCH6 = ("- **Round 6, the second shooting range:** it runs on the bonus round's own program and pictures, so whatever is right or wrong in that one should be so here too: please tell us "
          "where the two differ. After two perfect ranges POWER's bar has ten parts: does it end right before TIME, with neither touching the other? And does the music play "
          "from GO! on, as in the first range?")


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test63.txt")).read(), shas)
    s = after(s, "- round 5, the narcotics factory: hold the 5 key",
              wrap("round 6, the second shooting range: hold the 6 key down from START until its text (\"Shooting practice,\") appears;", "-", "  "))
    out = part(s, s[:40], "New in test ROM 63:\n")
    out += "New in test ROM 64:\n" + bullets(NEW, False) + "\n\n"
    out += news63(part(s, "New in test ROM 63:\n", "New in test ROM 62:\n")) + "\n\n"
    t = part(s, "New in test ROM 62:\n", "Built from the public repository's main at ")
    for a, b in (*PARTS, F5):
        t = blocks(t, a, b, 1)
    t = swap(t, "Known missing or wrong in round 3 (the bonus round):\n", "Known missing or wrong in rounds 3 and 6 (the shooting ranges):\n")
    t = after(t, "- the lines of text keep the MSX2 edition's places", wrap(KNOWN36, "-", "  "))
    out += t
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=64 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test63_TESTERS.txt")).read(), shas)
    s = para(s, "Test ROM 64 (on the turbo R's screen",
             ("round 4, the junk yard, and round 5, the narcotics factory, complete,", "round 4, the junk yard, round 5, the narcotics factory, and round 6, the second shooting range, complete,"),
             ("After round 5 this test ROM goes back", "After round 6 this test ROM goes back"),
             ("the 2, 3, 4 and 5 keys held at START start the game at round 2, the bonus round, round 4 and round 5",
              "the 2, 3, 4, 5 and 6 keys held at START start the game at round 2, the bonus round, round 4, round 5 and round 6"))
    s = para(s, "5. **To start at a later round**",
             ("5 for round 5 (\"Narcotics\").", "5 for round 5 (\"Narcotics\"), 6 for round 6 (\"Shooting practice,\" once more)."),
             ("All four are also reached by play;", "All five are also reached by play;"), first="5.", rest="   ")
    for a, b in ((*F5,), ("Round 5 has not been on a real machine yet.", "Rounds 5 and 6 have not been on a real machine yet."),
                 ("the shutter of round 5) and the end of round 5 (STAGE CLEAR, the texts, the name entry, BEST PLAYERS and the title).",
                  "the shutter of round 5), the end of round 5 (STAGE CLEAR, the texts, the second shooting range) and the end of round 6 (its results, the name entry, BEST PLAYERS and the title)."),
                 ("**The bonus round** (round 3): the range,", "**The shooting ranges** (the bonus round, round 3, and round 6): the range,"),
                 ("what comes after it (round 4's text, PLAYER 1 READY? and the shutter).",
                  "what comes after it (round 4's text, PLAYER 1 READY? and the shutter; after round 6 the name entry or the title)."),
                 *((a[0].upper() + a[1:], b[0].upper() + b[1:]) for a, b in PARTS)):
        s = blocks(s, a, b, 1)
    s = after(s, "- **The bonus round:** whether the range, the targets,", wrap(WATCH6[2:], "-", "  "))
    s = swap(s, "## Known missing or wrong in the bonus round\n", "## Known missing or wrong in the shooting ranges (the bonus round, round 3, and round 6)\n")
    s = after(s, "- The lines of text keep the MSX2 edition's places", wrap(KNOWN36[0].upper() + KNOWN36[1:-1] + ".", "-", "  "))
    out = s[:s.index("## New in test ROM 63\n")]
    out += "## New in test ROM 64\n" + bullets(NEW, True) + "\n\n"
    out += news63(part(s, "## New in test ROM 63\n", "## New in test ROM 62\n")) + "\n\n"
    return out + s[s.index("## New in test ROM 62\n"):]


KEYS = ("the 3 key (the shooting bonus round), the 4 key (round 4, the junk yard) or the 5 key (round 5, the narcotics\n# factory) from START until the round's text appears.",
        "the 3 key (the shooting bonus round), the 4 key (round 4, the junk yard), the 5 key (round 5, the narcotics\n# factory) or the 6 key (round 6, the second shooting range) from START until the round's text appears.")


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test64.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test64_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test63.tcl", "robocop_v9990_test63_cheat_F5.tcl", "robocop_v9990_test63_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test63", "test64").replace("TEST63", "TEST64").replace("test ROM 63", "test ROM 64").replace("Test ROM 63", "Test ROM 64")
        s = swap(s, *KEYS)
        assert not re.search(r"(?i)test ?(rom )?63", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test63", "test64")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test63.txt", "ROBOCOP_ARCADE_V9990_test63_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 63's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])63(?![0-9a-f])", ln):
                print("63? %s:%d: %s" % (f, i, ln[:160]))
        print("%s: %d lines" % (f, text.count("\n")))
    if bad:
        print("not written:", bad)
        return 1
    for f, text in texts.items():
        open(os.path.join(dst, f), "w").write(text)
    print("written", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
