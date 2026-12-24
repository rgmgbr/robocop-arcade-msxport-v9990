#!/usr/bin/env python3
"""r9keys.py PREFIX RUN OUT.tcl (ots, 2026-12-24): a MAME run of round 9 (step ot1's: $OT_RUNS, else ~/msxports-work/v9k/ot1_runs/mame) for openMSX, tick by tick: tools/v9k/ots/r9keys.tcl plays
it there. The run is played in the small machine first (tools/v9k/ots/r9snd.py play: the way by r9cmp.py, the fight, the rescue and the talk by fight9.py), and whatever that play puts into the
main memory (his energy, his place at a parting, the weapons, ED-209's energy, the length of the kidnapper's walk) is written down with its tick beside his keys: the file has both.
PREFIX: the build's; the file goes with that build alone (addresses)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r9snd  # noqa: E402  (first: the runs' folder)
from r9snd import r7cmp, r7snd, r9cmp  # noqa: E402
from r7keys import lists  # noqa: E402


class Told(r7snd.Ear):
    """the machine, with what is put into its memory and at which tick"""

    def stop_at(self, a, bank=None, fn=None):
        if a == "tk_go":
            self.n, self.seen, self.put = 0, (-1, 0.0), {}
        super().stop_at(a, bank, fn)

    def run(self, *a, **k):
        r = super().run(*a, **k)
        if r is not None and hasattr(self, "put"):
            now = self.peek("cr_tk"), self.t                    # (r8cmp.play's own rule for a tick that stops twice)
            if not (self.n > 3 and now[0] == self.seen[0] and now[1] - self.seen[1] < 0.012):
                self.n, self.seen = self.n + 1, now
        return r

    def poke(self, a, *v):
        super().poke(a, *v)
        if hasattr(self, "put"):
            a = self.b.g[a] if isinstance(a, str) else a
            for i, x in enumerate(v):
                self.put.setdefault(self.n, {})[a + i] = int(x) & 255


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        return 1
    prefix, run = argv[1:3]
    r9snd.r8cmp.Machine = Told
    r9snd.NOW[0] = run
    die = run[2:3] in ("d", "g")
    tr = r9cmp.trace(run)
    lg = r9snd.play(prefix, tr, die=die, opl=1)
    if r7cmp.CUT[0]:
        tr = {r7cmp.at(n): q for n, q in tr.items() if r7cmp.at(n)}
    keys, last = lists(tr, False)[0], max(lg.T)
    keys = [(n, k) for n, k in keys if n <= last]
    out = []
    for n in sorted(lg.m.put):
        out.append((n, " ".join(f"{a} {v}" for a, v in sorted(lg.m.put[n].items()))))
    same = {}
    for n, q in out:
        same.setdefault(q, []).append(n)
    often = max(same, key=lambda q: len(same[q]))
    each = " ".join(f"{n} {{{q}}}" for n, q in out if q != often)
    say = " ".join(str(x) for e in keys for x in e)
    Path(argv[3]).write_text(f"# {run} on {Path(prefix).name}, by tools/v9k/ots/r9keys.py\nset ::rk_k {{{say}}}\nset ::rk_e {{{often}}}\nset ::rk_p {{{each}}}\nset ::rk_end {last}\n")
    print(f"{run}: {len(keys)} changes of the keys in {last} ticks; put into the memory at {len(out)} ticks, at {len(same[often])} the same {len(often.split()) // 2} bytes" + (f"; ended: {lg.end}" if lg.end else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
