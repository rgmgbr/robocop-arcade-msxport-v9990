#!/usr/bin/env python3
"""tools/v9k/m2dor/dor_tab.py (m2dor, 2026-12-18): a course's doorway list before and after a change, beside MAME's, as one
Markdown table from tools/v9k/m2dor/dor_ana.py's lines on two runs of the course.

Usage: dor_tab.py COURSE MAME_TRACE LABELS_A RUN_A LABELS_B RUN_B   (RUN_x: the course's folder of each run)
Each row: the record, its due tick, made on A / B, where its door was on the view at A's making (x - the camera x, the
feet's window line; "in" or "OUT"), the first picture that shows it on A and on B (tick at x,line, the pictures that
show it) or "never", and MAME's out of its door (tick at x,line)."""
import re
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent / "dor_ana.py"


def run(mame, labels, d):
    out = subprocess.run([sys.executable, "-I", str(TOOL), "--mame", mame, "--labels", labels, d],
                         capture_output=True, text=True, check=True).stdout
    recs = {}
    for ln in out.splitlines():
        m = re.match(r"rec\s+(\d+): (.*)", ln)
        if not m:
            continue
        r, s = int(m.group(1)), m.group(2)
        e = {}
        mm = re.search(r"made\s+(\d+)", s)
        e["made"] = mm.group(1) if mm else "-"
        mm = re.search(r"due\s+(\d+)", s)
        e["due"] = mm.group(1) if mm else "-"
        mm = re.search(r"on view \((-?\d+),(-?\d+)\) (in|OUT)", s)
        e["door"] = f"{mm.group(1)},{mm.group(2)} {mm.group(3)}" if mm else "-"
        if "NEVER SEEN" in s:
            e["seen"] = "never"
        else:
            mm = re.search(r"seen from (\d+) at \((-?\d+),(-?\d+)\)(?:, (\d+) pictures)?", s)
            if mm:
                e["seen"] = f"{mm.group(1)} at {mm.group(2)},{mm.group(3)}" + (f" ({mm.group(4)})" if mm.group(4) else "")
            else:
                e["seen"] = "not made" if "never made" in s else "-"
        mm = re.search(r"MAME spawn (\d+) out (\d+) at view x (-?\d+) line (-?\d+)", s)
        e["mame"] = f"{mm.group(2)} at {mm.group(3)},{mm.group(4)}" if mm else "-"
        recs[r] = e
    return recs


def main(course, mame, la, da, lb, db):
    a_all, b_all = run(mame, la, da), run(mame, lb, db)
    print(f"| {course} rec | due | made A / B | door on view at A's making | seen A | seen B | MAME out |")
    print("|---|---|---|---|---|---|---|")
    for r in sorted(set(a_all) | set(b_all)):
        a, b = a_all.get(r, {}), b_all.get(r, {})
        print(f"| {r} | {a.get('due', '-')} | {a.get('made', '-')} / {b.get('made', '-')} | {a.get('door', '-')} | "
              f"{a.get('seen', '-')} | {b.get('seen', '-')} | {a.get('mame', '-')} |")


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    main(*sys.argv[1:7])
