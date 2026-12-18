#!/usr/bin/env python3
"""The round's tune against the arcade's (bn2): bntune.tcl's log of the game's sound ticks, made into the tune's sequencer
ticks as msx/opl4/player.asm or msx/sound.asm counts them, beside the ticks' times in MAME's capture of the tune.

  python3 -I tools/v9k/bn2/bntune.py <build/mame/tunes/sound.txt> <OUT>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def main(argv):
    import msxmusic
    writes, cmds = msxmusic.load(argv[1])
    seg, _ = msxmusic.segment(writes, cmds, 0x3A)
    first = {}
    for t, k in ((s[0], s[1]) for s in seg):
        first.setdefault(k, t)
    ks = np.array(sorted(first))
    arc = np.interp(np.arange(ks[0], ks[-1] + 1), ks, [first[k] for k in ks])
    arc -= arc[0]
    ticks, on, acc = [], False, 0
    for ln in open(Path(argv[2]) / "bt.txt"):
        v = ln.split()
        t = float(v[0])
        if v[1] in ("start", "stop"):
            on = v[1] == "start"
            acc = 0x0FFF
            if not on and ticks:
                break
            last = None
        elif on and v[1] == "o":
            if last is None:                    # (op_cmd's own write: the accumulator's start)
                last = t
                continue
            acc += int(v[2])
            ticks += [t] * (acc >> 12)
            acc &= 0x0FFF
        elif on and v[1] == "s":
            if last is None:                    # (mus_cmd's: 0)
                last = 0
                continue
            ticks += [t] * (1 + (int(v[3]) < last))
            last = int(v[3])
    ours = np.array(ticks) - ticks[0]
    n = min(len(ours), len(arc))
    d = (ours[:n] - arc[:n]) * 1000
    print(f"{argv[2]}: {len(ours)} ticks played, the arcade's tune {len(arc)}; the tick {n}: ours {ours[n - 1]:.3f} s, the arcade's {arc[n - 1]:.3f} s")
    print("  ours less the arcade's, ms, every 150 ticks: " + " ".join(f"{d[k]:+.0f}" for k in range(0, n, 150)))
    print(f"  from {d.min():+.0f} to {d.max():+.0f} ms; mean {d.mean():+.1f}")


if __name__ == "__main__":
    main(sys.argv)
