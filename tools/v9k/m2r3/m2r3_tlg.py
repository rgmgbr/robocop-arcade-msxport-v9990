#!/usr/bin/env python3
"""m2r3 (2026-12-13): the new game's play of a tlg run (tools/v9k/m2r3/m2r3_pl.tcl cr2_tlg) as play 1, for
tools/v9k/m2a/m2a_tlc.py against a tle run's play 1 (map 1 from power-on).

usage: m2r3_tlg.py TLG_DIR OUT_DIR
TLG_DIR: the run's OUT/TLG (tl.txt, m2r3_tl.txt's "P t play tick st_map st_round lives score" lines, the new game's
dumps p1tNNNNN.*). The new game's play: the first play with st_map 1 after a play with st_map 2. OUT_DIR gets tl.txt
with that play's lines (R, T, U, C, K, E: the play is the third field) numbered 1 and the others left out, and links
to the dumps. Prints the plays (P lines) and the play taken.
"""
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, out = Path(argv[1]), Path(argv[2])
    plays = []
    for line in (src / "m2r3_tl.txt").read_text().splitlines():
        f = line.split()
        if f and f[0] == "P":
            plays.append((int(f[2]), int(f[4]), int(f[5]), int(f[6]), f[7], float(f[1])))
    seen2 = False
    new = None
    for play, smap, rnd, lives, score, t in plays:
        print(f"play {play}: t {t:.2f} map {smap} round {rnd} lives {lives} score {score}")
        if smap == 2:
            seen2 = True
        elif smap == 1 and seen2 and new is None:
            new = play
    if new is None:
        print("no new game on map 1 after map 2")
        return 1
    print(f"the new game's play: {new}")
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(out / "tl.txt", "w") as h:
        for line in (src / "tl.txt").read_text().splitlines():
            f = line.split(" ")
            if len(f) >= 3 and f[0] in "RTUCKE" and len(f[0]) == 1 and f[2] == str(new):
                f[2] = "1"
                h.write(" ".join(f) + "\n")
                n += 1
    k = 0
    for p in sorted(src.glob("p1t*")):
        if p.suffix == ".png":
            continue
        d = out / p.name
        if not d.exists():
            d.symlink_to(p.resolve())
            k += 1
    print(f"{n} lines, {k} dump files linked into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
