#!/usr/bin/env python3
"""What the V9990's frame interrupt did in runs of tools/v9k/eq1m/frm.tcl (EQ1): its frm.txt, a few lines a run.

    frm.py FOLDER...            the figures of each run
    frm.py --check FOLDER...    exit 1 when, in a run's play, the frame's work maps a bank (round 1's never does; amid a sound effect's
                                refill the bank under the refill goes), code is read above B800h with the sound's bank at 8000h, R#13 is
                                written after line R13, or the stack has under LEFT bytes to its room's end
"""
import collections
import sys
from pathlib import Path

LEFT = 64               # bytes the stack's deepest point leaves in its room (CE52h-CFCEh)
R13 = 215.0             # the VI rises at line 212 of the V9990's frame: its R#13 is out by this one


def read(folder):
    by = collections.defaultdict(list)
    for ln in (Path(folder) / "frm.txt").read_text().splitlines():
        p = ln.split()
        by[p[0]].append(p[1:])
    return by


def span(v):
    return "%.1f-%.1f" % (min(v), max(v))


def show(folder, by):
    amid = [x for x in by["M"] if x[3] == "1"]
    print(f"{folder}: the frame's work maps a bank {len(by['M'])} times, {len(amid)} of them amid a refill")
    for x in amid[:4]:
        print("    amid a refill: t %s pc %s bank %s line %s" % (x[0], x[1], x[2], x[4]))
    pal = collections.defaultdict(list)
    for x in by["P"]:
        pal[x[2], x[3], x[4]].append(float(x[1]))
    print("    palette bytes on the drawn border: %d" % sum(int(x[4]) for x in by["P"]))
    for (pc, bank, n), v in sorted(pal.items(), key=lambda q: -len(q[1]))[:6]:
        print(f"        pc {pc} bank {bank}: {n} bytes, {len(v)} times, lines {span(v)}")
    r13 = collections.defaultdict(list)
    for x in by["R"]:
        r13[x[2]].append(float(x[1]))
    for pc, v in sorted(r13.items()):
        print(f"    R#13 at pc {pc}: {len(v)} times, lines {span(v)}")
    print("    reads above B800h with the sound's bank at 8000h: %d, at %d places" % (sum(int(x[4]) for x in by["H"]), len(by["H"])))
    for x in by["S"]:
        print(f"    the stack up to {x[1]} at t {x[0]} ({x[2]}): deepest {x[3]}h, {x[4]} bytes left")


def faults(by):
    bad = []
    if by["M"]:
        bad.append(f"{len(by['M'])} banks mapped by the frame's work")
    if by["H"]:
        bad.append(f"code above B800h with the sound's bank at 8000h, {len(by['H'])} places")
    late = [x for x in by["R"] if float(x[1]) > R13]
    if late:
        bad.append(f"R#13 written after line {R13:.0f}, {len(late)} times")
    few = [x for x in by["S"] if len(x) > 5 and int(x[4]) < LEFT]
    if few:
        bad.append(f"the stack leaves {min(int(x[4]) for x in few)} bytes")
    if not by["Z"]:
        bad.append("no end: the run was cut")
    return bad


def main(argv):
    check = "--check" in argv
    worst = 0
    for d in [a for a in argv if a != "--check"]:
        by = read(d)
        if not check:
            show(d, by)
            continue
        bad = faults(by)
        worst |= bool(bad)
        print(f"{'FAULT' if bad else 'right'}  {d}: {'; '.join(bad) if bad else 'as round 1'}")
    return worst


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1:]))
