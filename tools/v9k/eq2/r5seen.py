#!/usr/bin/env python3
"""r5seen.py (eq2r, 2026-12-22): tools/v9k/nf7/n7seen.py with the crane: what blinks, what the line's limit takes, who comes out of nothing, over a
whole course of round 5, the fight on the roof too.

    r5seen.py RUN ROM [--blink PIXELS] [--lost] [--gone] [--sheet OUT.png] [--pics A-B]      n7seen.py's options and answers
    r5seen.py RUN ROM --spoil N                                                                every Nth picture leaves somebody out: each must be told

n7seen.py draws from nf4/n4chk.py's list, which has no crane: in the fight the chain, the ball and the operator were missing from its pictures ("WRONG:
the table has more"). Here the list is nf6/c5chk.py's."""
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("nf4", "nf6", "nf7")]
import c5chk  # noqa: E402
import n4chk  # noqa: E402

n4chk.Check = c5chk.Check
import n7seen  # noqa: E402


class Spoiled(n7seen.Course):
    """The course with the largest body of every Nth picture put out of the window."""
    every, put = 0, None

    def state(self, n):
        st = super().state(n)
        if self.every and n % self.every == 0 and n - 1 in self.c.done and n + 1 in self.c.done:
            who = self.c.d.draw(st, limit=16).who
            k = np.bincount(who[(who > 0) & (who <= len(st["objs"]))].ravel(), minlength=len(st["objs"]) + 1)
            for i, q in enumerate(st["objs"]):
                if self.name(q) in n7seen.FIRE or self.name(q) in ("RoboCop", "ROBO3") or not 24 <= q[1] - st["cam"][0] < 232:
                    k[i + 1] = 0
            i = int(k[1:].argmax()) if len(k) > 1 else 0
            if len(k) > 1 and k[i + 1] >= 150:
                st["objs"] = [list(q) for q in st["objs"]]
                st["objs"][i][1] += 4096
                self.put[n] = self.name(st["objs"][i])
        return st


def spoil(argv, every):
    c = Spoiled(argv[1], argv[2])
    c.every, c.put = every, {}
    told = {(q[0], q[2]) for q in n7seen.once(c)} | {(q[0], q[2]) for q in n7seen.gone(c) if q[1] == "gone"}
    told |= {(n, w.rstrip("*")) for b in n7seen.blinks(c, 40) for n in range(b[0] + 1, b[0] + b[1]) for w in b[4]}      # (in a crowd: the hole he leaves)
    missed = [(n, w) for n, w in sorted(c.put.items()) if (n, w) not in told]
    print(f"{Path(argv[1]).name}: left out {len(c.put)}, told {len(c.put) - len(missed)}; not told {missed[:10]}")
    return bool(missed)


if __name__ == "__main__":
    if "--spoil" in sys.argv:
        sys.exit(spoil(sys.argv, int(sys.argv[sys.argv.index("--spoil") + 1])))
    sys.exit(n7seen.main(sys.argv))
