#!/usr/bin/env python3
"""r7keys.py RUN OUT.tcl (om4s, 2026-12-23): the keys of a MAME run of round 7 (step om1's: $JY_RUNS), tick by tick, for tools/v9k/om4/r7keys.tcl, which plays them in openMSX: what
tools/v9k/om4/r7cmp.py play does in the small machine (his keys, the weapons that he took there, the boss's energy where that run's own pilot set it, his death)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "om1"), str(HERE.parent / "om2"), str(HERE.parent / "sim")]
from r7cmp import death  # noqa: E402


def lists(tr, die):
    """(keys, weapons, energies of the boss's, the ticks from his death's last hit to the new life)"""
    keys, arms, boss, last = [], [], [], None
    for n in sorted(tr):
        q, p = tr[n], tr.get(n - 1, tr[n])
        k = "".join(q["k"]) or "-"
        if k != last:
            keys.append((n, k))
            last = k
        if q["wp"] and (q["wp"] != p["wp"] or int(q["ammo"], 16) > int(p["ammo"], 16)):
            arms.append((n, q["wp"], int(q["ammo"], 16)))
        e0, e1 = ([o["energy"] for o in r["objs"].values() if o["type"] == 0x2D] for r in (p, q))
        if e0 and e1 and e0[0] - e1[0] > 12:
            boss.append((n, e1[0]))
    a, b = death(tr) if die else (None, None)
    return keys, arms, boss, (a or 0, b or max(tr) + 9 if a else 0)


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 1
    from omcom import J
    tr = J.Run(argv[1]).trace
    keys, arms, boss, die = lists(tr, argv[1][:3] in ("n7d", "n7g"))
    say = lambda v: " ".join(str(x) for e in v for x in e)
    Path(argv[2]).write_text(f"# {argv[1]}, by tools/v9k/om4/r7keys.py\nset ::rk_k {{{say(keys)}}}\nset ::rk_w {{{say(arms)}}}\nset ::rk_b {{{say(boss)}}}\nset ::rk_d {{{die[0]} {die[1]}}}\nset ::rk_end {max(tr)}\n")
    print(f"{argv[1]}: {len(keys)} changes of the keys in {max(tr)} ticks, {len(arms)} weapons, the boss's energy at {boss}, his death {die}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
