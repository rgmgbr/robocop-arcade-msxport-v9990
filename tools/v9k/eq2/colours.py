#!/usr/bin/env python3
"""The colours that a film (tools/v9k/eq2/eyes.tcl) shows where the known films show others (eq2v, 2026-12-22): a palette entry with a colour that it never has in that round.

    colours.py KNOWN... -- RUN... [--least N]

KNOWN: runs of a build whose colours are right (test ROM 60's); RUN: any runs of another build, whatever was played there. For each round and passage, each palette entry (0-63: bank x 16 + entry) and each colour: in how many pictures its
dots were seen, how many at the most (N, 40, or more are told). beside.py needs the same keys in both films; this does not.

It was written for what a build between two test ROMs did: entry 0 of bank 0, the black behind round 5's factory, was bright green all through the round. look.py's kinds are flashes, jumps and wrong cells: a colour that is wrong from
the round's first picture to its last is none of them. What a build is meant to change shows here as well (a rifle's or a dead man's own colours): read the list."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from film import Film  # noqa: E402
from look import place  # noqa: E402

LEAST = 40


def seen(run):
    """(round, entry, colour) -> [pictures, the most dots, that picture's time, the first time]; kept in RUN/colours.json"""
    run = Path(run)
    kept = run / "colours.json"
    if kept.exists() and kept.stat().st_mtime > (run / "ey.bin").stat().st_mtime:
        return {tuple([k.split()[0], *map(int, k.split()[1:])]): v for k, v in json.loads(kept.read_text()).items()}
    d = {}
    for fr in Film(run / "ey.bin").frames(amid=False):
        if not fr.on or not fr.fresh:
            continue
        at = place(fr.s)
        k, n = np.unique(fr.idx.astype(np.uint32) << 16 | fr.rgb, return_counts=True)
        for a, b in zip(k.tolist(), n.tolist()):
            q = d.setdefault((at, a >> 16, a & 0x7FFF), [0, 0, 0.0, round(fr.t, 3)])
            q[0] += 1
            if b > q[1]:
                q[1], q[2] = b, round(fr.t, 3)
    try:
        kept.write_text(json.dumps({" ".join(map(str, k)): v for k, v in d.items()}))
    except OSError:
        pass
    return d


def new(known, d, least=LEAST):
    """what D shows and KNOWN (a set of (round, entry, colour)) does not, the most dots first; a round that KNOWN has not at all is left out"""
    rounds = {k[0] for k in known}
    return sorted(((k, v) for k, v in d.items() if k[0] in rounds and k not in known and v[1] >= least), key=lambda x: -x[1][1])


def main(argv):
    least = LEAST
    if "--least" in argv:
        i = argv.index("--least")
        least = int(argv[i + 1])
        del argv[i:i + 2]
    i = argv.index("--")
    known = set()
    for r in argv[:i]:
        known |= set(seen(r))
    was = defaultdict(set)
    for at, e, c in known:
        was[at, e].add(c)
    bad = 0
    for r in argv[i + 1:]:
        l = new(known, seen(r), least)
        bad += len(l)
        print(f"{r}: {len(l)} colours that the known films do not show at that entry in that round")
        for (at, e, c), (n, most, t, first) in l:
            w = sorted(was[at, e])
            print(f"  round {at}, entry {e} (bank {e // 16}, {e % 16}): ({c >> 10},{c >> 5 & 31},{c & 31}), {most} dots at {t:.3f} s, {n} pictures from {first:.3f} s; known there: "
                  + (" ".join(f"({x >> 10},{x >> 5 & 31},{x & 31})" for x in w[:6]) + (f" and {len(w) - 6} more" if len(w) > 6 else "") or "never shown"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
