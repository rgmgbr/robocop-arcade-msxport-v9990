#!/usr/bin/env python3
"""r8keys.py RUN OUT.tcl (ocs, 2026-12-23): the keys of a MAME run of round 8 (step oc1's: $JY_RUNS, else ~/msxports-work/v9k/oc1_runs/mame), tick by tick, for tools/v9k/ocs/r8keys.tcl, which
plays them in openMSX: what tools/v9k/oc2/r8cmp.py play does in the small machine (his keys, the weapons that he took there, the two robots' energies where that run's own pilot set them, his death).
The lists are tools/v9k/om4/r7keys.py's; the robots' here: the tick, the robot (0 $2A, 1 $2C), its energy."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/oc1_runs/mame"))
sys.path[:0] = [str(HERE.parent / "oc2"), str(HERE.parent / "om4"), str(HERE.parent / "sim")]
import r8cmp  # noqa: E402  (first: it gives r7cmp the runs of round 8)
from r7keys import lists  # noqa: E402


def robots(tr):
    out = []
    for n in sorted(tr):
        q, p = tr[n], tr.get(n - 1, tr[n])
        for k, t in enumerate((0x2A, 0x2C)):
            e0, e1 = ([o["energy"] for o in r["objs"].values() if o["type"] == t] for r in (p, q))
            if e0 and e1 and e0[0] - e1[0] > 12:
                out.append((n, k, e1[0]))
    return out


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 1
    tr = r8cmp.occom.J.Run(argv[1]).trace
    keys, arms, _, die = lists(tr, argv[1][:3] in ("n8d", "n8g"))
    rob = robots(tr)
    say = lambda v: " ".join(str(x) for e in v for x in e)
    Path(argv[2]).write_text(f"# {argv[1]}, by tools/v9k/ocs/r8keys.py\nset ::rk_k {{{say(keys)}}}\nset ::rk_w {{{say(arms)}}}\nset ::rk_b {{{say(rob)}}}\n"
                             f"set ::rk_d {{{die[0]} {die[1]}}}\nset ::rk_end {max(tr)}\n")
    print(f"{argv[1]}: {len(keys)} changes of the keys in {max(tr)} ticks, {len(arms)} weapons, the robots' energies at {rob}, his death {die}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
