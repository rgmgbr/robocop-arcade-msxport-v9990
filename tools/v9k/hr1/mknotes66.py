#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes66.py (om6, 2026-12-23): test ROM 66's files from test ROM 65's sent files.

Usage: mknotes66.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 65's sent files (ROBOCOP_ARCADE_V9990_test65.txt, ROBOCOP_ARCADE_V9990_test65_TESTERS.txt,
           robocop_v9990_test65*.tcl)
  DST:     where test ROM 66's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 66's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=66 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=66 D4=1 CHEAT=1 INVULN=1)

Test ROM 66 is test ROM 65 with one fault of round 7's last fight mended (step ck7a). Everything else is word for word 65's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("6e3faaa91ca831d1984c7e0b17b6b79c5d935c98dc6bdeaab815ce43d3db9ac1",
       "6001a80696d5a6873d4bf302d0b734ff3e9e4352cb7eb0a23215b83038979855",
       "33f00c560031f726d1155b06fc2d9d31128d94d9b9d932057ca29e05848a759d")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 7's last fight: while ED-209 stood past the right edge of the screen and two explosions burst by the door, the crate there vanished and the robot beside it lost "
    "most of its body, for up to a quarter of a second. Now both stay whole; for such a moment an explosion gives way instead, as it does in the rest of the round;",
    "the test number above his lives and on the turbo R's screen is 66;",
    "but for that, the whole game should look and sound as in test ROM 65."]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 65 (V9K TEST65)", "test ROM 66 (V9K TEST66)"), ("TEST65", "TEST66"),
                 ("ROBOCOP_ARCADE_V9990_test65", "ROBOCOP_ARCADE_V9990_test66"), ("robocop_v9990_test65", "robocop_v9990_test66"),
                 ('"65" above his lives', '"66" above his lives'), ("the test number (65)", "the test number (66)"),
                 ("Test ROM 65 (on the turbo R's screen", "Test ROM 66 (on the turbo R's screen"), ("(make rom TAG=65 D4=1", "(make rom TAG=66 D4=1")):
        s = s.replace(a, b)
    return s


def news65(t):
    """test ROM 65's own news without its last two items (the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- the test number above his lives"), t.rfind("\n- The test number above his lives"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test65.txt")).read(), shas)
    s, n = re.subn(r"main at [0-9a-f]{8} in a fresh", "main at %s in a fresh" % main_sha, s)
    assert n == 1, n
    return (part(s, s[:40], "New in test ROM 65:\n") + "New in test ROM 66:\n" + bullets(NEW, False) + "\n\n"
            + news65(part(s, "New in test ROM 65:\n", "New in test ROM 64:\n")) + "\n\n" + s[s.index("New in test ROM 64:\n"):])


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test65_TESTERS.txt")).read(), shas)
    return (s[:s.index("## New in test ROM 65\n")] + "## New in test ROM 66\n" + bullets(NEW, True) + "\n\n"
            + news65(part(s, "## New in test ROM 65\n", "## New in test ROM 64\n")) + "\n\n" + s[s.index("## New in test ROM 64\n"):])


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test66.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test66_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test65.tcl", "robocop_v9990_test65_cheat_F5.tcl", "robocop_v9990_test65_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test65", "test66").replace("TEST65", "TEST66").replace("test ROM 65", "test ROM 66").replace("Test ROM 65", "Test ROM 66")
        assert not re.search(r"(?i)test ?(rom )?65", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test65", "test66")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test65.txt", "ROBOCOP_ARCADE_V9990_test65_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 65's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])65(?![0-9a-f])", ln):
                print("65? %s:%d: %s" % (f, i, ln[:160]))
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
