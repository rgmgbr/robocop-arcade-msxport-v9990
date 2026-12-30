#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes71.py (fx71, 2026-12-30): test ROM 71's files from test ROM 70's sent files.

Usage: mknotes71.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 70's sent files (ROBOCOP_ARCADE_V9990_test70.txt, ROBOCOP_ARCADE_V9990_test70_TESTERS.txt,
           robocop_v9990_test70*.tcl)
  DST:     where test ROM 71's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 71's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=71 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=71 D4=1 CHEAT=1 INVULN=1)

Test ROM 71 is test ROM 70 with two faults mended that a player saw: ED-209's shells and the flash at its gun in round 1, and
RoboCop's double shot in round 2. Two known differences of rounds 1 and 2 seen on the way are named now. The older test ROMs' own news
stay, under their own titles; everything else is word for word 70's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("0a6d7f276a8aff60284d1c99056ba1cfb6ef7a476f5b422250bd154b35a8a4d1",
       "a0374ac963bb70b4143b38c27b10dc54d859656eaba7588158cff7bf2da7a115",
       "78e81e3055c51aebb269ac7579963dfddb965f3e31f1e7a19c130cc0f94da1f6")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 1, ED-209: its shells leave the muzzle of its gun, and the gun flashes with each of them, as in the arcade. Until test ROM 70 they came out up to 19 pixels beside the muzzle, "
    "and there was no flash. They pass in front of RoboCop now, as in the arcade;",
    "round 2, the double shot (the weapon out of a crate whose shots go through the enemies): it is the arcade's in every direction. Aimed up to one side or down to one side it showed a quarter of its picture, "
    "in the other directions half of it, and RoboCop's ordinary bullet stood on it. In rounds 5, 7, 8 and 9 it was right already;",
    "the test number above his lives and on the turbo R's screen is 71;",
    "nothing else is changed since test ROM 70, which is release candidate 1 of 1.0.0."]
# ---- two known differences that no notes had named (round 1's list, its last item but the attract's)
KNOWN = [
    "in rounds 1 and 2 the gunmen's bullets, the flash of their guns and their sparks pass behind RoboCop, where the arcade shows them in front of him, and stand a pixel up and to the left;",
    "the area in which RoboCop's shots hit ED-209, and in which it hurts him by touch, is four fifths of the arcade's, the size of the MSX2 edition's smaller ED-209;"]
BEFORE = {False: "\n- the attract runs a few frames shorter a cycle", True: "\n- The attract runs a few frames shorter a cycle"}


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 70 (V9K TEST70)", "test ROM 71 (V9K TEST71)"), ("TEST70", "TEST71"),
                 ("ROBOCOP_ARCADE_V9990_test70", "ROBOCOP_ARCADE_V9990_test71"), ("robocop_v9990_test70", "robocop_v9990_test71"),
                 ('"70" above his lives', '"71" above his lives'), ("the test number (70)", "the test number (71)"),
                 ("Test ROM 70 (on the turbo R's screen", "Test ROM 71 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news70(t):
    """test ROM 70's own news without two of its items (the number, "nothing else"), under the same title"""
    head, *items = re.split(r"\n(?=- )", t.rstrip("\n"))
    kept = [x for x in items if not re.match(r"- ([Tt]he test number above his lives|[Nn]othing else is changed)", x)]
    assert len(kept) == len(items) - 2 == 1, len(items)
    return "\n".join([head] + kept).rstrip(";.") + ".\n\n"


def text(src, name, shas, title, up):
    s = common(open(os.path.join(src, name)).read(), shas)
    was, before = title % 70, title % 69
    s = s[:s.index(was)] + title % 71 + bullets(NEW, up) + "\n\n" + news70(part(s, was, before)) + s[s.index(before):]
    assert s.count(BEFORE[up]) == 1, "the known differences' place"
    return s.replace(BEFORE[up], "\n" + bullets(KNOWN, up) + BEFORE[up])


def notes(src, shas, main_sha):
    s = text(src, "ROBOCOP_ARCADE_V9990_test70.txt", shas, "New in test ROM %d:\n", False)
    return s[:s.index("Built from the public repository's main at ")] + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=71 D4=1, make test; the cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test71.txt": notes(src, shas, main_sha),
             "ROBOCOP_ARCADE_V9990_test71_TESTERS.txt": text(src, "ROBOCOP_ARCADE_V9990_test70_TESTERS.txt", shas, "## New in test ROM %d\n", True)}
    old = set()
    for t in ("robocop_v9990_test70.tcl", "robocop_v9990_test70_cheat_F5.tcl", "robocop_v9990_test70_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test70", "test71").replace("TEST70", "TEST71").replace("test ROM 70", "test ROM 71").replace("Test ROM 70", "Test ROM 71")
        assert not re.search(r"(?i)test ?(rom )?70", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test70", "test71")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test70.txt", "ROBOCOP_ARCADE_V9990_test70_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, s in texts.items():
        if any(x in s for x in OLD):
            print("a checksum of test ROM 70's in", f)
            bad += 1
        for i, ln in enumerate(s.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])70(?![0-9a-f])", ln):
                print("70? %s:%d: %s" % (f, i, ln[:160]))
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
