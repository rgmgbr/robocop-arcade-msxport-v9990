#!/usr/bin/env python3
"""tools/v9k/m2r3/m2r3_cov.py (m2r3, 2026-12-13): the verdict of a cov.txt (tools/v9k/m2r/m2r_pl.tcl's m2r_cov_on, with
m2r2's and m2r3's sites): per course, each site's runs and first time against map 1's clear (fl_go's first run).

    m2r3_cov.py COV.txt [--expect-off NAME,...]

A course is map 1's to its clear: a site that runs before fl_go's first time (or in a course where fl_go never runs)
breaks map 1's zero cost, except the clear's own entries (xfg_v0, fl_go). The positive control: each site's runs in
the courses that reach map 2 (fl_go run); the sites named in --expect-off are allowed 0 there (never reached by those
courses). Prints a line per course and the verdict ("zero cost: PASS" or the sites that broke it; "control: ...")."""
import sys


def parse(path):
    out = []
    for ln in open(path):
        t = ln.split()
        if len(t) < 3 or t[0] != "course":
            continue
        n, machine, rest = t[1], t[2], t[3:]
        sites = {}
        for i in range(0, len(rest) - 2, 3):
            name, runs, first = rest[i], int(rest[i + 1]), rest[i + 2]
            sites[name] = (runs, None if first == "-" else float(first))
        out.append((n, machine, sites))
    return out


def main(argv):
    path = argv[0]
    off = set()
    if "--expect-off" in argv:
        off = set(argv[argv.index("--expect-off") + 1].split(","))
    bad, ran = [], {}
    names = []
    for n, machine, sites in parse(path):
        names = names or list(sites)
        go = sites.get("fl_go", (0, None))[1]
        early = [(k, r, f) for k, (r, f) in sites.items()
                 if r and k not in ("xfg_v0", "fl_go") and (go is None or f < go)]
        kind = "map 1 only" if go is None else f"clear at {go:.4f}"
        print(f"course {n} {machine}: {kind}; sites run {sum(1 for r, _ in sites.values() if r)} of {len(sites)}"
              + (f"; BEFORE THE CLEAR: {early}" if early else ""))
        bad += [(n, k) for k, _, _ in early]
        if go is not None:
            for k, (r, _) in sites.items():
                ran[k] = ran.get(k, 0) + r
    print("zero cost:", "PASS" if not bad else f"FAIL {bad}")
    never = [k for k in names if ran.get(k, 0) == 0 and k not in off]
    print("control (courses past the clear):", "every site ran" if not never else f"never ran: {never}",
          f"(allowed 0: {sorted(off)})" if off else "")
    return 1 if bad or never else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
