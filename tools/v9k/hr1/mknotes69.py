#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes69.py (ot7, 2026-12-24): test ROM 69's files from test ROM 68's sent files.

Usage: mknotes69.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 68's sent files (ROBOCOP_ARCADE_V9990_test68.txt, ROBOCOP_ARCADE_V9990_test68_TESTERS.txt,
           robocop_v9990_test68*.tcl)
  DST:     where test ROM 69's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 69's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=69 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=69 D4=1 CHEAT=1 INVULN=1)

Test ROM 69 is test ROM 68 with the ending's thanks in the user's final words (the Makefile's ENDING_THANKS and ENDING_TESTERS). The older test
ROMs' own news stay, under their own titles; everything else is word for word 68's, but for the ending's length.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets, blocks  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("09003992c404a44e12b2c77056931ad53a3db8f7d496ca551bd3157e32a4c936",
       "e5f516aa06dcd93cd482d23d2fbfa32b4e8990a064e25f93e5090f09e26f69c8",
       "c87caa20dad8bbb88ca137cedc3ec1e293ef43cd2e91f27eb9ec3f9a82f6aa0b")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "the ending's thanks are the ones that stay: Special Thanks to the Facebook community MSX BRASIL OFICIAL for the tests on real hardware, and behind them the testers by name. They stand "
    "between this port's own line and THE END, and make the ending 12.3 seconds longer than in test ROM 68. To see it alone, hold the 0 key down from START until RoboCop's car appears;",
    "the test number above his lives and on the turbo R's screen is 69;",
    "nothing else is changed: the rounds, their pictures and their sound are test ROM 68's, byte for byte, so whatever was seen or noted there holds here."]

LENGTH = ("the ending is 2.2 seconds longer than the arcade's: this port's own lines follow the arcade's credits",
          "the ending is 14.5 seconds longer than the arcade's: this port's own lines follow the arcade's credits")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 68 (V9K TEST68)", "test ROM 69 (V9K TEST69)"), ("TEST68", "TEST69"),
                 ("ROBOCOP_ARCADE_V9990_test68", "ROBOCOP_ARCADE_V9990_test69"), ("robocop_v9990_test68", "robocop_v9990_test69"),
                 ('"68" above his lives', '"69" above his lives'), ("the test number (68)", "the test number (69)"),
                 ("Test ROM 68 (on the turbo R's screen", "Test ROM 69 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news68(t):
    """test ROM 68's own news without two of its items (the number, "but for that"), under the same title"""
    head, *items = re.split(r"\n(?=- )", t.rstrip("\n"))
    kept = [x for x in items if not re.match(r"- ([Tt]he test number above his lives|[Bb]ut for that)", x)]
    assert len(kept) == len(items) - 2 == 7, len(items)
    return "\n".join([head] + kept).rstrip(";.") + ".\n\n"


def text(src, name, shas, title, up):
    s = common(open(os.path.join(src, name)).read(), shas)
    was, before = title % 68, title % 67
    s = blocks(s, *((LENGTH[0][0].upper() + LENGTH[0][1:], LENGTH[1][0].upper() + LENGTH[1][1:]) if up else LENGTH), 1)
    return s[:s.index(was)] + title % 69 + bullets(NEW, up) + "\n\n" + news68(part(s, was, before)) + s[s.index(before):]


def notes(src, shas, main_sha):
    s = text(src, "ROBOCOP_ARCADE_V9990_test68.txt", shas, "New in test ROM %d:\n", False)
    return s[:s.index("Built from the public repository's main at ")] + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=69 D4=1, make test; the cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test69.txt": notes(src, shas, main_sha),
             "ROBOCOP_ARCADE_V9990_test69_TESTERS.txt": text(src, "ROBOCOP_ARCADE_V9990_test68_TESTERS.txt", shas, "## New in test ROM %d\n", True)}
    old = set()
    for t in ("robocop_v9990_test68.tcl", "robocop_v9990_test68_cheat_F5.tcl", "robocop_v9990_test68_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test68", "test69").replace("TEST68", "TEST69").replace("test ROM 68", "test ROM 69").replace("Test ROM 68", "Test ROM 69")
        assert not re.search(r"(?i)test ?(rom )?68", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test68", "test69")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test68.txt", "ROBOCOP_ARCADE_V9990_test68_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, s in texts.items():
        if any(x in s for x in OLD):
            print("a checksum of test ROM 68's in", f)
            bad += 1
        for i, ln in enumerate(s.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])68(?![0-9a-f])", ln):
                print("68? %s:%d: %s" % (f, i, ln[:160]))
        print("%s: %d lines" % (f, s.count("\n")))
    if bad:
        print("not written:", bad)
        return 1
    for f, s in texts.items():
        open(os.path.join(dst, f), "w").write(s)
    print("written", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:7]))
