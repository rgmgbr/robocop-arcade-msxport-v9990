#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes70.py (ot7, 2026-12-25): test ROM 70's files from test ROM 69's sent files.

Usage: mknotes70.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 69's sent files (ROBOCOP_ARCADE_V9990_test69.txt, ROBOCOP_ARCADE_V9990_test69_TESTERS.txt,
           robocop_v9990_test69*.tcl)
  DST:     where test ROM 70's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 70's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=70 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=70 D4=1 CHEAT=1 INVULN=1)

Test ROM 70 is test ROM 69 with two words of the ending's thanks corrected. The older test ROMs' own news stay, under their own titles;
everything else is word for word 69's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("c2dc9995073ea8fe865c3981dbd9678e7faf16196475c649f7fca9b078ef9db1",
       "bcc641c25c1e54f548b274347a59756b89e73cb13d8a33e3c7c248f958ae8a3a",
       "0079996205190ddb3ac71fb10394247cb59b1e00684dc5061c1a6886613d0179")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "two words of the ending's thanks are corrected: \"testing\" where \"testings\" stood, and \"TESTERS\" for \"TESTER\" over the names;",
    "the test number above his lives and on the turbo R's screen is 70;",
    "nothing else is changed since test ROM 69, and the rounds are still test ROM 68's, byte for byte, so whatever was seen or noted there holds here."]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 69 (V9K TEST69)", "test ROM 70 (V9K TEST70)"), ("TEST69", "TEST70"),
                 ("ROBOCOP_ARCADE_V9990_test69", "ROBOCOP_ARCADE_V9990_test70"), ("robocop_v9990_test69", "robocop_v9990_test70"),
                 ('"69" above his lives', '"70" above his lives'), ("the test number (69)", "the test number (70)"),
                 ("Test ROM 69 (on the turbo R's screen", "Test ROM 70 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news69(t):
    """test ROM 69's own news without two of its items (the number, "nothing else"), under the same title"""
    head, *items = re.split(r"\n(?=- )", t.rstrip("\n"))
    kept = [x for x in items if not re.match(r"- ([Tt]he test number above his lives|[Nn]othing else is changed)", x)]
    assert len(kept) == len(items) - 2 == 1, len(items)
    return "\n".join([head] + kept).rstrip(";.") + ".\n\n"


def text(src, name, shas, title, up):
    s = common(open(os.path.join(src, name)).read(), shas)
    was, before = title % 69, title % 68
    return s[:s.index(was)] + title % 70 + bullets(NEW, up) + "\n\n" + news69(part(s, was, before)) + s[s.index(before):]


def notes(src, shas, main_sha):
    s = text(src, "ROBOCOP_ARCADE_V9990_test69.txt", shas, "New in test ROM %d:\n", False)
    return s[:s.index("Built from the public repository's main at ")] + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=70 D4=1, make test; the cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test70.txt": notes(src, shas, main_sha),
             "ROBOCOP_ARCADE_V9990_test70_TESTERS.txt": text(src, "ROBOCOP_ARCADE_V9990_test69_TESTERS.txt", shas, "## New in test ROM %d\n", True)}
    old = set()
    for t in ("robocop_v9990_test69.tcl", "robocop_v9990_test69_cheat_F5.tcl", "robocop_v9990_test69_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test69", "test70").replace("TEST69", "TEST70").replace("test ROM 69", "test ROM 70").replace("Test ROM 69", "Test ROM 70")
        assert not re.search(r"(?i)test ?(rom )?69", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test69", "test70")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test69.txt", "ROBOCOP_ARCADE_V9990_test69_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, s in texts.items():
        if any(x in s for x in OLD):
            print("a checksum of test ROM 69's in", f)
            bad += 1
        for i, ln in enumerate(s.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])69(?![0-9a-f])", ln):
                print("69? %s:%d: %s" % (f, i, ln[:160]))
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
