#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes72.py (fx72, 2026-12-30): test ROM 72's files from test ROM 71's sent files.

Usage: mknotes72.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 71's sent files (ROBOCOP_ARCADE_V9990_test71.txt, ROBOCOP_ARCADE_V9990_test71_TESTERS.txt,
           robocop_v9990_test71*.tcl)
  DST:     where test ROM 72's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 72's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=72 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=72 D4=1 CHEAT=1 INVULN=1)

Test ROM 72 is test ROM 71 with one fault mended that a player heard: ED-209's shots had no sound. The known differences of the
rounds' sound follow it. The older test ROMs' own news stay, under their own titles; everything else is word for word 71's.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("hr1", "m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("39aedc2f9950e5908403e5b79d49573474a8925740c93bd21eb7a502c69fd269",
       "afe11c654fa09def4ea3fc61a22279ffbf92960798165e3796923363111112ba",
       "c1befffb50219f2388ae48ac71c458c117dc31061c1b838c9373c16e8e3fd6fa")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "ED-209's shots are heard, in rounds 1, 8 and 9. With an OPL4 every one of them sounds, beside RoboCop's gun and ED-209's steps, as loud against the music as in the arcade. Until test ROM 71 "
    "RoboCop's shots and the steps kept most of them out of the one channel that the effects share, and the few that came were softer than the tune;",
    "without an OPL4 (or with one of 128 KB of memory) the effects still share that channel. About two shells in three are heard now, louder than before; they take turns with RoboCop's shots and the steps;",
    "the shots of round 2's van and of the turrets in rounds 7, 8 and 9 are the same sound and gain by it in the same way;",
    "the test number above his lives and on the turbo R's screen is 72;",
    "nothing else is changed since test ROM 71."]
# ---- the known differences that it changes, round 9's and round 8's: as test ROM 71's notes had them, and as they are now
KNOWN = [
    ("In the last fight half of ED-209's shells are not heard beside its steps and its words, without an OPL4 two thirds of them, more than half of its cannon's shots and two in five of the missiles' launches.",
     "ED-209's and the turrets' shells alone have a channel of their own with an OPL4. Without one more than a third of ED-209's shells, more than half of its cannon's shots and two in five of the missiles' launches are not heard "
     "beside its steps and its words."),
    ("ED-209's shells are mostly covered by the steps. Shells of several turrets fired at the same moment sound once,",
     "ED-209's and the turrets' shells have a channel of their own with an OPL4; without one nearly nine in ten are heard. Shells of several turrets fired at the same moment sound once,")]


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 71 (V9K TEST71)", "test ROM 72 (V9K TEST72)"), ("TEST71", "TEST72"),
                 ("ROBOCOP_ARCADE_V9990_test71", "ROBOCOP_ARCADE_V9990_test72"), ("robocop_v9990_test71", "robocop_v9990_test72"),
                 ('"71" above his lives', '"72" above his lives'), ("the test number (71)", "the test number (72)"),
                 ("Test ROM 71 (on the turbo R's screen", "Test ROM 72 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news71(t):
    """test ROM 71's own news without two of its items (the number, "nothing else"), under the same title"""
    head, *items = re.split(r"\n(?=- )", t.rstrip("\n"))
    kept = [x for x in items if not re.match(r"- ([Tt]he test number above his lives|[Nn]othing else is changed)", x)]
    assert len(kept) == len(items) - 2 == 2, len(items)
    return "\n".join([head] + kept).rstrip(";.") + ".\n\n"


def text(src, name, shas, title, up):
    s = common(open(os.path.join(src, name)).read(), shas)
    was, before = title % 71, title % 70
    s = s[:s.index(was)] + title % 72 + bullets(NEW, up) + "\n\n" + news71(part(s, was, before)) + s[s.index(before):]
    for old, new in KNOWN:
        s = again(s, old, new)
    return s


def again(s, old, new):
    """the item of a list that holds the words OLD, whatever its lines' ends, with NEW in their place, wrapped anew"""
    words = re.compile(r"\s+".join(map(re.escape, old.split())))
    assert len(words.findall(s)) == 1, old
    at = words.search(s).start()
    a = s.rindex("\n- ", 0, at) + 1
    b = min(k for k in (s.find("\n- ", at), s.find("\n\n", at)) if k > 0)
    item = " ".join(words.sub(lambda m: new, s[a:b]).split())
    return s[:a] + wrap(item[2:], "-", "  ") + s[b:]


def notes(src, shas, main_sha):
    s = text(src, "ROBOCOP_ARCADE_V9990_test71.txt", shas, "New in test ROM %d:\n", False)
    return s[:s.index("Built from the public repository's main at ")] + wrap(
        "Built from the public repository's main at %s in a fresh clone (make rom TAG=72 D4=1, make test; the cheat ROMs with CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test72.txt": notes(src, shas, main_sha),
             "ROBOCOP_ARCADE_V9990_test72_TESTERS.txt": text(src, "ROBOCOP_ARCADE_V9990_test71_TESTERS.txt", shas, "## New in test ROM %d\n", True)}
    old = set()
    for t in ("robocop_v9990_test71.tcl", "robocop_v9990_test71_cheat_F5.tcl", "robocop_v9990_test71_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test71", "test72").replace("TEST71", "TEST72").replace("test ROM 71", "test ROM 72").replace("Test ROM 71", "Test ROM 72")
        assert not re.search(r"(?i)test ?(rom )?71", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test71", "test72")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test71.txt", "ROBOCOP_ARCADE_V9990_test71_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, s in texts.items():
        if any(x in s for x in OLD):
            print("a checksum of test ROM 71's in", f)
            bad += 1
        for i, ln in enumerate(s.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])71(?![0-9a-f])", ln):
                print("71? %s:%d: %s" % (f, i, ln[:160]))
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
