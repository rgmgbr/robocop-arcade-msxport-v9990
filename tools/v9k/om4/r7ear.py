#!/usr/bin/env python3
"""Sounds of the effects' slot as a recording holds them, beside the arcade's own (om4s): each playing in a run of tools/v9k/eq2/ears.tcl against the ROM's samples,
and its level and length against the same stretch of the command as MAME gives it alone (build/mame/sfx).

  python3 -I tools/v9k/om4/r7ear.py [--base=DB] RUN... [-- COMMAND...]       (hex; as they stand, 29 34 36 and their neighbours)

A line a command and run: asked for, begun, the milliseconds from the request to the first sample (half within, the latest), the longest playing in seconds beside what the ROM has
and the arcade's own length, the samples compared and the wrong ones among them; then the loudest 50 ms and the mean of each playing over those of the same stretch
of the arcade's (dB, K weighted, the median of the playings of 0.1 s and more), under or over what round 1's effects have (--base: ears.py's "round 1's stand";
as it stands +16.6 with an OPL4, +1.9 without). $34 and $36 are $14 and $0A from a later sample on (tools/v9k/om4/mkr7sfx.py), held against that part."""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "eq2"), str(HERE), str(HERE.parents[1])]
import earlib as E  # noqa: E402
import ears  # noqa: E402
import mkr7sfx as mk  # noqa: E402

FEW = [0x29, 0x34, 0x36, 0x20, 0x10, 0x25, 0x28, 0x0F, 0x06, 0x08, 0x0D]
STAND = {True: 16.6, False: 1.9}                                # ears.py on round 1, the same build


def lines(d, cmds, arc, base=None):
    """[(command, {what: figure})] of a run"""
    r = ears.Run(d)
    base = STAND[bool(r.opl)] if base is None else base
    fx, px, wrong = defaultdict(list), r.p("X"), defaultdict(lambda: [0, 0])
    for f in ears.effects_of(r):
        fx[f.c].append(f)
    for f, n, bad, *_ in ears.ring_of(r):
        wrong[f.c][0] += n
        wrong[f.c][1] += bad
    out = []
    for c in cmds:
        l = fx.get(c, [])
        on = [f for f in l if f.z and f.n > 0]
        src, off = mk.REST.get(c, c), mk.LATER / E.FX_RATE if c in mk.REST else 0.0
        a = arc["fx"].get(src)
        top, mean = [], []
        for f in on:
            n = f.n / E.FX_RATE
            if n < 0.1 or a is None:
                continue
            i, k = round(off / E.HOP), round(n / E.HOP)
            x, y = r.cut(px, f.z, f.z + n), a[i:i + k]
            top.append(E.punch(x) - E.punch(y) - base)
            mean.append(float(E.db(np.mean(x)) - E.db(np.mean(y))) - base)
        ms = sorted((f.z - f.t) * 1000 for f in on)
        # the arcade's own length: to its last frame within 40 dB of its loudest
        whole = (np.flatnonzero(a >= a.max() / 1e4)[-1] + 1) * E.HOP - off if a is not None and len(a) else 0.0
        out.append((c, dict(asked=len(l), begun=len(on), ms=(ms[len(ms) // 2], ms[-1]) if ms else (0, 0), longest=max((f.n for f in on), default=0) / E.FX_RATE,
                            rom=(r.rom.row(c)[2] - 64) / E.FX_RATE, arcade=whole, samples=wrong[c][0], wrong=wrong[c][1],
                            top=float(np.median(top)) if top else None, mean=float(np.median(mean)) if mean else None, n=len(top))))
    return r, base, out


def main(argv):
    base = next((float(v.split("=")[1]) for v in argv if v.startswith("--base=")), None)
    argv = [v for v in argv if not v.startswith("--base=")]
    at = argv.index("--") if "--" in argv else len(argv)
    runs, cmds = argv[1:at], [int(v, 16) for v in argv[at + 1:]] or FEW
    if not runs:
        print(__doc__)
        return 1
    arc = E.arcade()
    bad = 0
    for d in runs:
        r, b, l = lines(d, cmds, arc, base)
        print(f"{r.name}: {'with' if r.opl else 'without'} an OPL4 (round 1's effects stand {b:+.1f} dB over the arcade's scale)")
        print("  cmd   asked begun  first sample, ms   longest / the ROM's / the arcade's, s   samples  wrong   over the arcade's, round 1's way 0: loudest 50 ms, mean (of)")
        for c, v in l:
            lv = f"{v['top']:+5.1f} {v['mean']:+5.1f}  ({v['n']})" if v["n"] else "    -     -"
            print(f"  ${c:02X}   {v['asked']:5d} {v['begun']:5d}   {v['ms'][0]:5.1f} {v['ms'][1]:5.1f}        {v['longest']:5.2f} {v['rom']:5.2f} {v['arcade']:5.2f}               {v['samples']:8d} {v['wrong']:5d}   {lv}")
            bad += v["wrong"]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
