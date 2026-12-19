#!/usr/bin/env python3
"""c9split.py (nf9, 2026-12-19): a run with two games in it as two runs. The picture counter starts again with a game, and the checkers
(tools/v9k/nf4/n4chk.py, tools/v9k/nf6/c5chk.py) know a picture by its number.

    c9split.py RUN T OUT1 OUT2

RUN: a run of tools/v9k/nf9/c9lab.tcl's k_again (j4.bin, j4.jyb: tools/v9k/jy4/j4run.tcl, tools/v9k/jy4/burst.tcl); T: a time between the two
(OUT/r5_log.txt: after "flow 0", before "a new game"). OUT1 and OUT2 are made, with the logs of the whole run."""
import shutil
import struct
import sys
from pathlib import Path


def pictures(d, t):
    """j4.bin's records before the time T, and the others."""
    out, i = [bytearray(), bytearray()], 0
    while i < len(d):
        if d[i:i + 4] != b"J4P1":
            raise SystemExit(f"c9split: no record at {i}")
        n, t0, _ = struct.unpack_from("<Idd", d, i + 6)
        out[t0 >= t] += d[i:i + 26 + n]
        i += 26 + n
    return out


def frames(d, t):
    """j4.jyb's, the same; the second part's first VRAM is written out where the file says "as the last one"."""
    out, i, last, seen = [bytearray(), bytearray()], 0, None, [0, 0]
    while i + 17 <= len(d):
        k, tt, line, n = struct.unpack_from("<cdii", d, i)
        rec, p = d[i:i + 17 + n], tt >= t
        if k == b"V":
            if n:
                last = rec[17:]
            elif not seen[p]:
                rec = struct.pack("<cdii", k, tt, line, len(last)) + last
            seen[p] += 1
        out[p] += rec
        i += 17 + n
    return out


def main(argv):
    if len(argv) != 4:
        raise SystemExit(__doc__)
    run, t = Path(argv[0]), float(argv[1])
    for o, a, b in zip(argv[2:], pictures((run / "j4.bin").read_bytes(), t), frames((run / "j4.jyb").read_bytes(), t)):
        o = Path(o)
        o.mkdir(parents=True, exist_ok=True)
        (o / "j4.bin").write_bytes(a)
        (o / "j4.jyb").write_bytes(b)
        for f in ("r5_log.txt", "bn_log.txt"):
            shutil.copy(run / f, o / f)


if __name__ == "__main__":
    main(sys.argv[1:])
