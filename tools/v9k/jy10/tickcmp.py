#!/usr/bin/env python3
"""tickcmp.py ROMA RUNA ROMB RUNB [--also ROMA2:RUNA2]: two runs of tools/v9k/jy10/tickst.tcl compared tick by tick: every byte of the logic's RAM that
differs, by label, with the first tick it differs at. What hangs on the time alone (the sound, the V9990's frames, the stack, a
self-modified operand) is listed apart: the labels of TIME. Exit 1 when anything else differs.
RUN: the folder with ticks.bin. ROM: the ROM's prefix (its labels)."""
import argparse
import bisect
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

import numpy as np


def ticks(run):
    b, i, out = (Path(run) / "ticks.bin").read_bytes(), 0, []
    while i < len(b) and b[i:i + 4] == b"TKS1":
        n, ln = struct.unpack_from("<ii", b, i + 4)
        if i + 12 + ln > len(b):
            break
        out.append((n, b[i + 12:i + 12 + ln]))
        i += 12 + ln
    return out


def labels(pre):
    out = {}
    for f in (pre + ".labels", pre + ".ram2.labels", pre + ".ramx.labels"):
        for ln in open(f):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m and int(m[2], 16) >= 0xC000 and not re.search(r"_(LEN|END|SET)$", m[1]):
                out.setdefault(int(m[2], 16), m[1])
    return sorted(out.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roma"), ap.add_argument("runa"), ap.add_argument("romb"), ap.add_argument("runb")
    ap.add_argument("--noise", nargs=2, action="append", default=[], help="two runs of one ROM at different speeds: what differs there is time's")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    lab = labels(a.roma)
    at = [x for x, _ in lab]

    def addr(k):
        return 0xC000 + k if k < 0x4000 else k - 0x4000 if k < 0x4100 else 0x3FC0 + k - 0x4100

    def name(k):
        x = addr(k)
        if x < 0x4000:
            return f"page0:{x:04X}"
        i = bisect.bisect_right(at, x) - 1
        return f"{lab[i][1]}+{x - lab[i][0]}" if i >= 0 else f"{x:04X}"

    def diff(ra, rb):
        ta, tb = ticks(ra), ticks(rb)
        n = min(len(ta), len(tb))
        first, cnt = {}, collections.Counter()
        for (na, da), (nb, db) in zip(ta, tb):
            if da == db:
                continue
            x, y = np.frombuffer(zlib.decompress(da), np.uint8), np.frombuffer(zlib.decompress(db), np.uint8)
            for k in np.flatnonzero(x != y):
                first.setdefault(int(k), (na, int(x[k]), int(y[k])))
                cnt[int(k)] += 1
        return n, len(ta), len(tb), first, cnt

    noise = set()
    for x, y in a.noise:
        _, _, _, f, _ = diff(x, y)
        noise |= set(f)
    n, la, lb, first, cnt = diff(a.runa, a.runb)
    bad = {k: v for k, v in first.items() if k not in noise}
    print(f"{n} ticks compared ({la}, {lb}); {len(first)} bytes differ somewhere, {len(first) - len(bad)} of them time's own; left: {len(bad)}")
    for k in sorted(bad, key=lambda k: bad[k][0])[:200 if a.list else 40]:
        print(f"  {addr(k):04X} {name(k):22} first at tick {bad[k][0]}: {bad[k][1]:02X} {bad[k][2]:02X}; {cnt[k]} ticks")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
