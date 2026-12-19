#!/usr/bin/env python3
"""tools/v9k/jyt56/mknotes56.py (jyt56, 2026-12-19): test ROM 56's files from test ROM 55's sent files.

Usage: mknotes56.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 55's sent files (the iCloud folder's build/msx: ROBOCOP_ARCADE_V9990_test55.txt,
           ROBOCOP_ARCADE_V9990_test55_TESTERS.txt, robocop_v9990_test55*.tcl)
  DST:     where test ROM 56's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 56's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=56 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=56 D4=1 CHEAT=1 INVULN=1)

Test ROM 56 is test ROM 55 with TIME red under 0:30 (step jytime). Test ROM 55's own news stay, under their own title: it went out a few
hours before. Everything else is 55's, word for word, but for the line of round 4's known differences that said TIME stays yellow.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t45"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "m2t49"))
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes49 import cut_bullet  # noqa: E402

OLD = ("e5b04ecbb1bc86ae1eebe9b70e1c465d426a35bdea5f4893c8fdea9132c759f9",
       "db20d788f65ace768a62b6c56138120058d9491105e40f867890b0ea60d3ff7e",
       "01e45d6d55e26cb8a888bf6741f3c4ca991eb0014e2126c7d3261d135c3136dc")
NEW = ["in rounds 1, 2 and 4, TIME turns red in its last 30 seconds (from 0:29 on), as in the arcade, and is yellow again with a new life "
       "or a new round;",
       "the test number above his lives and on the turbo R's screen is 56;",
       "everything else is test ROM 55's."]
YELLOW = "- TIME stays yellow in its last 30 seconds"


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("TEST55", "TEST56"), ("ROBOCOP_ARCADE_V9990_test55", "ROBOCOP_ARCADE_V9990_test56"),
                 ("robocop_v9990_test55", "robocop_v9990_test56"), ('"55" above his lives', '"56" above his lives'),
                 ("the test number (55)", "the test number (56)")):
        s = s.replace(a, b)
    return s


def news(s, title, new, old, page):
    """the list of test ROM 55's news after test ROM 56's, without the two lines that were 55's alone"""
    i = s.index(title)
    k = s.index("\n\n", i)
    part = s[i + len(title):k + 1]
    for start in ("- The test number above his lives", "- But for that, rounds 1, 2 and 3") if page else (
            "- the test number above his lives", "- but for that, rounds 1, 2 and 3"):
        part, _ = cut_bullet(part, start)
    part = part.rstrip("\n")
    part = part if page else part.rstrip(";") + "."
    return s[:i] + new + bullets(NEW, page) + "\n\n" + old + part + s[k:]


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test55.txt")).read(), shas)
    s = once(s, "test ROM 55 (V9K TEST56)", "test ROM 56 (V9K TEST56)")
    s = news(s, "New in test ROM 55:\n", "New in test ROM 56:\n", "New in test ROM 55 (2026-12-19, a few hours before):\n", False)
    s, _ = cut_bullet(s, YELLOW)
    i = s.index("What earlier test ROMs changed is in their own notes.")
    return s[:i] + wrap("What earlier test ROMs changed is in their own notes.", "", "") + "\n\n" + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=56 D4=1, make test; the cheat ROMs with CHEAT=1, and "
        "with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test55_TESTERS.txt")).read(), shas)
    s = once(s, "Test ROM 55 (on the turbo R's screen", "Test ROM 56 (on the turbo R's screen")
    s = news(s, "## New in test ROM 55\n", "## New in test ROM 56\n", "## New in test ROM 55 (a few hours before)\n", True)
    s, _ = cut_bullet(s, YELLOW)
    return s


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test56.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test56_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test55.tcl", "robocop_v9990_test55_cheat_F5.tcl", "robocop_v9990_test55_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test55", "test56").replace("TEST55", "TEST56").replace("test ROM 55", "test ROM 56").replace("Test ROM 55", "Test ROM 56")
        assert not re.search(r"(?i)test ?(rom )?55", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test55", "test56")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test55.txt", "ROBOCOP_ARCADE_V9990_test55_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 55's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])55(?![0-9a-f])", ln):
                print("55? %s:%d: %s" % (f, i, ln[:160]))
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
