#!/usr/bin/env python3
"""tools/v9k/m2pf3/p3_tab.py (m2pf3, 2026-12-13): m2pf's tables for one lane run of tools/v9k/m2pf3/lane_m2.tcl.

    p3_tab.py RUNDIR STEM [--courses CLR:01,CLS:02]

RUNDIR: the lane's folder (COURSE/m2c_log.txt, prof/m2pf_NN.txt); STEM: the build's prefix (its labels). For each course
(its prof file's number): the round's 5 s windows from m2c_log.txt's B line to FL_CLEAR (its F line's tick) and the van's
windows (T = ED_PH 1 to the arrival ED_PH 2, the fight's first 5 s from ED_PH 2, the passengers' second 5 s from von 3's
first tick + 5 s), by tools/v9k/m2pf/m2pf_prof.py, into RUNDIR/t/<course>_w5.txt and van_<course>.txt. Prints a line a
window: pictures and ticks a second."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PROF = ROOT / "tools/v9k/m2pf/m2pf_prof.py"


def times(log):
    b = None
    tt = {}
    ed = {}
    von3 = None
    fcl = None
    for ln in open(log):
        w = ln.split()
        if not w:
            continue
        if w[0] == "B" and b is None:
            b = float(w[2])
        elif w[0] == "T":
            n, t = int(w[1]), float(w[2])
            tt[n] = t
            e = int(w[12])
            if e not in ed:
                ed[e] = t
            if int(w[16]) == 3 and von3 is None:
                von3 = t
        elif w[0] == "F" and w[2] == "1" and fcl is None:
            fcl = int(w[1])
    end = tt.get(fcl, max(tt.values()))
    return b, ed, von3, end


def run(stem, prof, args, out):
    r = subprocess.run([sys.executable, "-I", str(PROF), stem, str(prof)] + args, capture_output=True, text=True)
    out.write_text(r.stdout)
    if r.returncode:
        sys.stderr.write(r.stderr)
    return r.stdout


def main(argv):
    rd = Path(argv[1])
    stem = argv[2]
    cs = "CLR:01,CLS:02"
    if "--courses" in argv:
        cs = argv[argv.index("--courses") + 1]
    (rd / "t").mkdir(exist_ok=True)
    for c in cs.split(","):
        name, nn = c.split(":")
        prof = rd / "prof" / f"m2pf_{nn}.txt"
        b, ed, von3, end = times(rd / name / "m2c_log.txt")
        o = run(stem, prof, ["--auto5", f"{b:.4f}", f"{end:.4f}", "--top", "0"], rd / "t" / f"{name.lower()}_w5.txt")
        print(f"{name} B {b:.4f} T {ed.get(1, 0):.4f} van {ed.get(2, 0):.4f} von3 {von3} end {end:.4f}")
        for ln in o.splitlines():
            if ln.startswith("==="):
                print("  " + ln)
        if 1 in ed and 2 in ed:
            w = [ed[1], ed[2], ed[2], ed[2] + 5]
            if von3:
                w += [von3 + 5, von3 + 10]
            o = run(stem, prof, ["--win"] + [f"{x:.4f}" for x in w] + ["--top", "6"], rd / "t" / f"van_{name.lower()}.txt")
            for ln in o.splitlines():
                if ln.startswith("===") or re.match(r"^  \w+\s+[\d.]+ ms", ln):
                    print("  V " + ln)


if __name__ == "__main__":
    main(sys.argv)
