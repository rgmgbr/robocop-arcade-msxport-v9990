#!/usr/bin/env python3
"""e8last.py (nf8, 2026-12-19): the three runs of tools/v9k/nf8/e8last.tcl judged, a line each.

    e8last.py FOLDER ROM      exit 1 when one of them is not right

ROM: the build's prefix. MAME's runs n5q and n5n: $JY_RUNS and $NF_RUNS (~/msxports-work/v9k/nf1_runs/mame).
n5q: every tick's whole picture is the arcade's (e8arc.py), no sound asked with the queue full (jysnd.py); n5n: every frame of the three
changes and of the end (c5rows.py --end); e_crowd: every frame of the three deaths' windows (c5win.py)."""
import os
import re
import subprocess
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]


def run(tool, *a):
    r = subprocess.run([sys.executable, str(K / "tools/v9k" / tool), *map(str, a)], capture_output=True, text=True, timeout=900)
    return r.stdout + r.stderr


def judge(name, text):
    """(right, what it says) of one run's output"""
    if name == "n5q":
        m = re.search(r"(\d+) ticks compared, (\d+) the same in every pixel", text)
        return bool(m) and m[1] == m[2] and int(m[1]) >= 1400, m[0] if m else text[-300:]
    if name == "sounds":
        m = re.search(r"the arcade sends \d+, the port asks \d+; (\d+) asked with the ring full", text)
        return bool(m) and m[1] == "0", m[0] if m else text[-300:]
    if name == "n5n":
        f = re.findall(r"faults: (\[.*\]) (\d+)", text)
        n = sum(map(int, re.findall(r"'frames': (\d+)", text)))
        return len(f) == 3 and all(q == ("[]", "0") for q in f) and n == 170 + 262 + 830, f"{n} frames in a row, faults {[int(q[1]) for q in f]}"
    f = re.findall(r"(\w+): (\d+) frames, .*; every frame right", text)
    return len(f) == 3, "; ".join(f"{a}: {b} frames, every one right" for a, b in f) or text[-300:]


def main(a):
    if len(a) != 3:
        print(__doc__)
        return 2
    d, rom = Path(a[1]), a[2]
    os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
    os.environ.setdefault("NF_RUNS", os.environ["JY_RUNS"])
    bad = 0
    for name, what, cmd in (
            ("n5q", "the fight beside the arcade's", ("nf8/e8arc.py", d / "n5q", rom, "n5q", "--star", "--top", 5)),
            ("sounds", "the whole round's sounds", ("jy9/jysnd.py", d / "n5q", "n5q")),
            ("n5n", "the crane's coming, the cab's death, the end", ("nf6/c5rows.py", d / "n5n", rom, "switch", "death", "clear", "--end")),
            ("e_crowd", "three deaths with everybody alive", ("nf6/c5win.py", d / "e_crowd", rom))):
        ok, say = judge(name, run(*cmd))
        bad += not ok
        print(f"{'right' if ok else 'WRONG'}  {what}: {say}", flush=True)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
