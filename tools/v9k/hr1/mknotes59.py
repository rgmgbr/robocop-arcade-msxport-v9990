#!/usr/bin/env python3
"""tools/v9k/hr1/mknotes59.py (hr1, 2026-12-20): test ROM 59's files from test ROM 58's sent files.

Usage: mknotes59.py SRC DST SHA MAIN SHA_F5 SHA_INV
  SRC:     the folder with test ROM 58's sent files (ROBOCOP_ARCADE_V9990_test58.txt, ROBOCOP_ARCADE_V9990_test58_TESTERS.txt,
           robocop_v9990_test58*.tcl)
  DST:     where test ROM 59's text files go (the ROMs are copied beside them by hand: the exact fresh-clone files)
  SHA:     test ROM 59's SHA-256
  MAIN:    the public repository's commit it was built from (short hash)
  SHA_F5:  the cheat ROM's SHA-256 (make rom TAG=59 D4=1 CHEAT=1)
  SHA_INV: the invulnerable cheat ROM's SHA-256 (make rom TAG=59 D4=1 CHEAT=1 INVULN=1)

Test ROM 59 is test ROM 58 with the hardware's standard (docs/HW_V9990.md, docs/HW_OPL4.md): what a real machine showed with test ROM 56 is mended on
every round. Test ROM 58's and 57's own news stay, under their own titles: whoever has not had them reads them here. Everything else is word for word 58's.
A text that still waits for a figure holds TODO, and the script then stops.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, d) for d in ("m2t45", "m2t49", "nft57")]
from mknotes45 import W, wrap, once, bullets  # noqa: E402
from mknotes57 import part  # noqa: E402

OLD = ("167b5516be3814f30122c06c630dbdcfebeb00313b8ba2025a97fda5cf6f7852",
       "d4e5d40ad13f6bbd0ceee18fe246a988926f1bd0fd6277c98ddaf1ca98b043a1",
       "78c543fcbdc53979f90b7b1238466e98c48d21f969a1a07ac13b1655763ffa9a")

# ---- what is new (the notes: a semicolon list; the testers' page: sentences)
NEW = [
    "the pictures of round 2, of the bonus round and of round 4 on a real V9990. Test ROM 56 showed the first two full of stripes there "
    "(the houses, the streets, the shooting range's floor; its back wall was gone). By our reckoning the same cause also spoiled three "
    "things in round 4: the arrested man who walks in at the end (grey stripes on him, or a part of him missing), and at times a "
    "hostage's \"Help!\" and the shotgun's flame; we have no picture of those from a real machine. The cause: "
    "an order to draw in one of the V9990's two layers must also tell it to leave the other one alone. Round 1's play never needed "
    "that, the later rounds did, and openMSX draws them right either way. Now every drawing order of every round, of the texts, of the "
    "closing and opening screens and of the front says so;",
    "the PAUSE key does nothing in the game any more, neither at once nor later. In test ROM 56 a press during the play showed "
    "nothing, but the machine then stood still, its PAUSE light on, on the way into the next round or into the name entry, until the "
    "key was pressed again. The machine's own pause routine no longer runs while the game does;",
    "the music that was missing in round 4 and at the name entry, both times right after such a standstill: the standstill is the one "
    "fault that we found there (round 2, with the same tune and no standstill, was heard), and it cannot happen any more. The bonus "
    "round now also sets up the sound chips from nothing, as every other round does; its first text comes 0.07 second later for it. "
    "The volumes are round 1's on every round and at the name entry, for the music, the voices and the effects: that was checked over "
    "a whole game. Only a real machine can confirm that the music is back;",
    "the three colours of STAGE CLEAR, in every round, and the van's coming in round 2 now use the V9990 in round 1's way: before, a real "
    "machine could show a few dots, or a block, of wrong colours there;",
    "a rare fault that nobody has told us of: now and then (by our estimate, once in several hundred times) the way into round 2 or into "
    "round 5 could leave the picture of that whole round spoiled, with torn figures or wrong colours. It cannot happen any more;",
    "the sound monitor on the turbo R's own screen stays readable to the end of the game. In test ROM 58 and before it, from round 4 on, "
    "loose signs filled that screen and its digits 0 to 4 turned into dots, so a photo of it said little there;",
    "the test number above his lives and on the turbo R's screen is 59;",
    "but for that, rounds 1 to 5 should look and sound as in test ROM 58."]

WATCH = [
    "**Round 2 and the bonus round, first of all:** whether the houses, the streets, the shooting range's floor and its back wall are "
    "whole now, with no stripes. A photo of each helps, right or wrong.",
    "**Round 4's end:** whether the arrested man who walks in after STAGE CLEAR is whole; and if a small fault is still there, what "
    "it looks like and when it comes.",
    "**From one round into the next, and into the name entry:** the machine should never stand still there, whatever keys were pressed "
    "before, PAUSE included. If it does: on which way, and whether the PAUSE light is on.",
    "**With an OPL4, the music:** whether it plays from the start of every round, of the bonus round and of the name entry, and "
    "whether it is as loud against the shots and the voices as in round 1 (the bonus round's and the name entry's tunes are a little "
    "softer by themselves, as in the arcade). If it is missing or too low anywhere, please take a photo of the turbo R's own screen at "
    "that moment (the sound monitor below), and tell us whether you hear RoboCop draw his gun and the cries, or only shots and "
    "explosions, and after which sound the music comes back, if it does.",
    "**With an OPL4, round 4 reached in two ways,** if you can: once with the bonus round played until its time is over (its results "
    "then have no music, as in the arcade: some 25 seconds without any before round 4), and once with the F5 ROM, F5 pressed in the "
    "middle of the bonus round (some 6 seconds without any). Does round 4 have its music both times?",
    "**Rounds 4 and 5:** the same three things. Round 5 has not been on a real machine yet."]

INTRO = "Test ROM 59 (on the turbo R's screen: \"ROBOCOP V9K TEST59 OPL4 MONITOR\")"
TRIED = ("only test ROMs 20, 31, 34, 35, 36, 37, 38 and 39 have been tried so far", "only test ROMs 20, 31, 34 to 39 and 56 have been tried so far")


def common(s, shas):
    for a, b in (*zip(OLD, shas), ("test ROM 58 (V9K TEST58)", "test ROM 59 (V9K TEST59)"), ("TEST58", "TEST59"),
                 ("ROBOCOP_ARCADE_V9990_test58", "ROBOCOP_ARCADE_V9990_test59"), ("robocop_v9990_test58", "robocop_v9990_test59"),
                 ('"58" above his lives', '"59" above his lives'), ("the test number (58)", "the test number (59)"),
                 ("Test ROM 58 (on the turbo R's screen", "Test ROM 59 (on the turbo R's screen")):
        s = s.replace(a, b)
    return s


def news58(t):
    """test ROM 58's own news without its last three items (round 5 as in 57, the number, "but for that"), under the same title"""
    j = max(t.rfind("\n- round 5 is test ROM 57's"), t.rfind("\n- Round 5 is test ROM 57's"))
    assert j > 0
    return t[:j].rstrip(";.") + "."


def notes(src, shas, main_sha):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test58.txt")).read(), shas)
    out = part(s, s[:40], "New in test ROM 58:\n")
    out += "New in test ROM 59:\n" + bullets(NEW, False) + "\n\n"
    out += news58(part(s, "New in test ROM 58:\n", "New in test ROM 57:\n")) + "\n\n"
    out += part(s, "New in test ROM 57:\n", "Built from the public repository's main at ")
    out += wrap("Built from the public repository's main at %s in a fresh clone (make rom TAG=59 D4=1, make test; the cheat ROMs with "
                "CHEAT=1, and with CHEAT=1 INVULN=1)." % main_sha, "", "") + "\n"
    return out


def rewrap(s, a, b):
    """replaces A by B in the one paragraph that holds it (its line breaks as they may be), and wraps that paragraph again"""
    ps = s.split("\n\n")
    hit = [i for i, p in enumerate(ps) if a in p.replace("\n", " ")]
    assert len(hit) == 1, (a, len(hit))
    ps[hit[0]] = wrap(ps[hit[0]].replace("\n", " ").replace(a, b), "", "")
    return "\n\n".join(ps)


def page(src, shas):
    s = common(open(os.path.join(src, "ROBOCOP_ARCADE_V9990_test58_TESTERS.txt")).read(), shas)
    assert INTRO in s.replace("\n", " "), "the testers' page's first lines"
    s = rewrap(s, *TRIED)
    out = s[:s.index("## New in test ROM 58\n")]
    out += "## New in test ROM 59\n" + bullets(NEW, True) + "\n\n"
    out += news58(part(s, "## New in test ROM 58\n", "## New in test ROM 57\n")) + "\n\n"
    rest = s[s.index("## New in test ROM 57\n"):]
    a = "The emulator cannot show these; what you see decides:\n"
    return out + once(rest, a, a + "\n".join(wrap(x, "-", "  ") for x in WATCH) + "\n")


def main(src, dst, sha, main_sha, sha_f5, sha_inv):
    os.makedirs(dst, exist_ok=True)
    shas = (sha, sha_f5, sha_inv)
    texts = {"ROBOCOP_ARCADE_V9990_test59.txt": notes(src, shas, main_sha), "ROBOCOP_ARCADE_V9990_test59_TESTERS.txt": page(src, shas)}
    old = set()
    for t in ("robocop_v9990_test58.tcl", "robocop_v9990_test58_cheat_F5.tcl", "robocop_v9990_test58_cheat_INVUL_F5.tcl"):
        s = open(os.path.join(src, t)).read()
        s = s.replace("test58", "test59").replace("TEST58", "TEST59").replace("test ROM 58", "test ROM 59").replace("Test ROM 58", "Test ROM 59")
        assert not re.search(r"(?i)test ?(rom )?58", s), s
        old |= set(s.split("\n"))
        texts[t.replace("test58", "test59")] = s
    for f in ("ROBOCOP_ARCADE_V9990_test58.txt", "ROBOCOP_ARCADE_V9990_test58_TESTERS.txt"):
        old |= set(common(open(os.path.join(src, f)).read(), shas).split("\n"))
    bad = 0
    for f, text in texts.items():
        if any(x in text for x in OLD):
            print("a checksum of test ROM 58's in", f)
            bad += 1
        for i, ln in enumerate(text.split("\n"), 1):
            low = ln.lower()
            if "todo" in low or "probe" in low or "diagnos" in low or "reference" in low:
                print("BARRED %s:%d: %s" % (f, i, ln.rstrip()[:160]))
                bad += 1
            elif len(ln) > W and ln not in old:
                print("LONG %s:%d (%d): %s" % (f, i, len(ln), ln[:160]))
                bad += 1
            elif re.search(r"(?<![0-9a-f])58(?![0-9a-f])", ln):
                print("58? %s:%d: %s" % (f, i, ln[:160]))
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
