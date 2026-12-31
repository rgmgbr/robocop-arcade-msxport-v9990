#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes73.py (fx73, 2026-12-31): test ROM 73's files from test ROM 72's sent files.

Usage: mknotes73.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 72's sent files (ROBOCOP_ARCADE_V9990_test72.txt, ROBOCOP_ARCADE_V9990_test72_TESTERS.txt,
           robocop_v9990_test72*.tcl)
  DST:     where test ROM 73's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 73's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=73 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=73 D4=1 CHEAT=1 INVULN=1)

Test ROM 73 is test ROM 72 with round 1's ED-209 corrected by the user's order: it is hit, touches RoboCop and is reached by his fist by
the arcade's own boxes, and once beaten it is harmless. The known difference that this mends goes. The older test ROMs' own news stay,
under their own titles; everything else is word for word 72's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("4fd272152485959a3e5f8fcd163c39ee6b1c0cbe2dfda41d74ba00f5a868b613",
       "0131f09ab468f9451fdf4b9b94fecaf94269364c36def9f7df645e9be867b661",
       "5d71d188bb55378231f842a4a704fd0042696bcfe42c2cb8e2b532b2a9492a25")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "round 1, ED-209: RoboCop's shots hit it where it is drawn, and it hurts him by touch where its body stands in each of its steps, as in the arcade. Until test ROM 72 both areas were four fifths of the "
    "arcade's, the size of the MSX2 edition's smaller ED-209, so shots passed through its edges;",
    "in a jump beside it he reaches it with his fist, as in the arcade: a punch costs it as much as four shots. From the ground he does not reach it, nor does he in the arcade;",
    "beaten, smoking and on its way out, it no longer hurts him;",
    "the test number above his lives and on the turbo R's screen is 73;",
    "nothing else is changed since test ROM 72."]
# ---- the known difference that is none any more
GONE = "the area in which RoboCop's shots hit ED-209, and in which it hurts him by touch, is four fifths of the arcade's, the size of the MSX2 edition's smaller ED-209"


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 72 (V9K TEST72)", "test ROM 73 (V9K TEST73)"), ("TEST72", "TEST73"),
                 ("ROBOCOP_ARCADE_V9990_test72", "ROBOCOP_ARCADE_V9990_test73"), ("robocop_v9990_test72", "robocop_v9990_test73"),
                 ('"72" above his lives', '"73" above his lives'), ("the test number (72)", "the test number (73)"),
                 ("Test ROM 72 (on the turbo R's screen", "Test ROM 73 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news72(t):
    """test ROM 72's own news without two of its items (the number, "nothing else"), under the same title"""
    head, *items = re.split(r"\n(?=- )", t.rstrip("\n"))
    kept = [x for x in items if not re.match(r"- ([Tt]he test number above his lives|[Nn]othing else is changed)", x)]
    assert len(kept) == len(items) - 2 == 3, len(items)
    return "\n".join([head] + kept).rstrip(";.") + ".\n\n"


def text(src, name, shas, title, up):
    s = common(open(os.path.join(src, name)).read(), shas)
    was, before = title % 72, title % 71
    s = s[:s.index(was)] + title % 73 + bullets(NEW, up) + "\n\n" + news72(part(s, was, before)) + s[s.index(before):]
    return without(s, GONE)


def without(s, old):
    """S less the item of a list that holds the words OLD, whatever its lines' ends"""
    words = re.compile(r"\s+".join(map(re.escape, old.split())), re.I)
    assert len(words.findall(s)) == 1, old
    at = words.search(s).start()
    a = s.rindex("\n- ", 0, at) + 1
    b = min(k for k in (s.find("\n- ", at), s.find("\n\n", at)) if k > 0) + 1
    assert " ".join(s[a:b].split()).lower().strip("- ;.") == old.lower(), s[a:b]
    return s[:a] + s[b:]


def notes(src, shas, main_sha):
    s = text(src, "ROBOCOP_ARCADE_V9990_test72.txt", shas, "New in test ROM %d:\n", False)
    return s[:s.index("Built from the public repository's main at ")] + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=73 D4=1, make test; the cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test73.txt": notes(src, shas, main_sha),
             "ROBOCOP_ARCADE_V9990_test73_TESTERS.txt": text(src, "ROBOCOP_ARCADE_V9990_test72_TESTERS.txt", shas, "## New in test ROM %d\n", True)}
    old = set()
    for t in ("robocop_v9990_test72.tcl", "robocop_v9990_test72_cheat_F5.tcl", "robocop_v9990_test72_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test72", "test73").replace("TEST72", "TEST73").replace("test ROM 72", "test ROM 73").replace("Test ROM 72", "Test ROM 73")
        assert not re.search(r"(?i)test ?(rom )?72", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test72", "test73")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test72.txt", "ROBOCOP_ARCADE_V9990_test72_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, s in texts.items():
        if any(x in s for x in OLD):
            print("a checksum of test ROM 72's in", f)
            bad += 1
        for i, ln in enumerate(s.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])72(?![0-9a-f])", ln):
                print("72? %s:%d: %s" % (f, i, ln[:160]))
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
