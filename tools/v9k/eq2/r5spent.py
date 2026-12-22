#!/usr/bin/env python3
"""r5spent.py (eq2r, 2026-12-22): his shots on round 5's armoured things (the slabs $12, the clamps $13) laid side by side, the arcade's and the port's:
how many are spent on them in a tick (the sound $1D by tick), and when the things end.

    r5spent.py RUN:WALK... [--at TICK]

RUN: a course of tools/v9k/eq2/r5look.tcl (r5_log.txt); WALK: the arcade's run whose keys it plays (NF_RUNS/WALK/trace.txt; default ~/msxports-work/v9k/eq2r_runs/mame,
then nf1_runs/mame). The arcade's obj_step3 ($4A40) ends at the first shot of weapons 0 to 2 that meets a type of its table $4B74 (11 12 13 17 18 1A 20 21): one
a tick and thing, the others fly on. A line for every tick in which the port asks for more $1D than the arcade does in that tick and the two behind it at once,
and for every slab or clamp that ends in one game alone (3 ticks and 14 dots of play). --at TICK: seven ticks about it, his shots and the things near him, both games.
Exit 1 when a tick has more than one shot spent where the arcade has one."""
import os
import re
import sys
from pathlib import Path

W = Path.home() / "msxports-work/v9k"
RUNS = [Path(p) for p in (os.environ.get("NF_RUNS"), W / "eq2r_runs/mame", W / "nf1_runs/mame") if p]
KINDS = ("12", "13")


def arcade(walk):
    out = {}
    for ln in open(next(r / walk / "trace.txt" for r in RUNS if (r / walk / "trace.txt").exists()), errors="ignore"):
        if not ln.startswith("T "):
            continue
        t = int(ln.split()[1])
        r = re.search(r"\| R (-?\d+) (-?\d+) st (\S+).*? wp (\S+) am (\S+) sh (\S+)", ln)
        o, h, s = (re.search(r"\| %s ([^|]*)" % c, ln) for c in "OHS")
        o = [w.split() for w in o[1].split(";")] if o else []
        out[t] = {"he": (int(r[1]), int(r[2])), "wp": r[4], "left": r[5], "1D": sum(c.upper() == "1D" for c in s[1].split()) if s else 0,
                  "things": [(q[1], int(q[3]), int(q[4])) for q in o if len(q) > 9 and q[1] in KINDS and int(q[9]) > 0],
                  "shots": [(q[1], q[2], "*" if int(q[3][:2], 16) & 1 else "") for q in (w.split() for w in h[1].split(";")) if len(q) > 3] if h else []}
    return out


def port(run):
    out = {}
    for ln in open(Path(run) / "r5_log.txt", errors="ignore"):
        f = ln.split()
        if len(f) < 3 or f[0] not in ("T", "O", "H", "S"):
            continue
        q = out.setdefault(int(f[1]), {"he": (0, 0), "wp": "", "left": "", "1D": 0, "things": [], "shots": []})
        if f[0] == "T":
            q["he"], q["wp"], q["left"] = (int(f[5]), int(f[6])), f[16], f[17]
        elif f[0] == "O" and "%02x" % int(f[3]) in KINDS:
            q["things"].append(("%02x" % int(f[3]), int(f[5]), int(f[6])))
        elif f[0] == "H":
            q["shots"].append((f[4], f[5], ""))
        elif f[0] == "S" and f[2].upper() == "1D":
            q["1D"] += 1
    return out


def ends(d, last):
    out = []
    for t in sorted(d):
        if t + 1 in d and t < last:
            for k, x, y in d[t]["things"]:
                if not any(q[0] == k and abs(q[1] - x) < 12 and abs(q[2] - y) < 14 for q in d[t + 1]["things"]):
                    out.append((t + 1, k, x, y))
    return out


def main(argv):
    at = int(argv[argv.index("--at") + 1]) if "--at" in argv else None
    bad = more = n = same = 0
    for arg in [a for a in argv[1:] if ":" in a]:
        run, walk = arg.split(":")
        a, p = arcade(walk), port(run)
        if at is not None:
            for t in range(at - 3, at + 4):
                for who, d in (("arcade", a), ("port  ", p)):
                    q = d.get(t)
                    if q:
                        near = [o for o in q["things"] if abs(o[1] - q["he"][0]) < 130 and abs(o[2] - q["he"][1]) < 130]
                        print(f"{t} {who} he {q['he']} weapon {q['wp']} left {q['left']} shots {' '.join(x + ',' + y + s for x, y, s in q['shots'])} | $1D {q['1D']} | {near}")
            continue
        last = min(max(a), max(p)) - 1
        for t in sorted(p):
            if p[t]["1D"] > 1:
                more += 1
                m = max((a[u]["1D"] for u in range(t, t + 3) if u in a), default=0)
                if m < p[t]["1D"]:
                    bad += 1
                    print(f"{walk} {t}: weapon {p[t]['wp']}: {p[t]['1D']} shots spent at once, the arcade {m} a tick; he at {p[t]['he']}")
        ea, ep = ends(a, last), ends(p, last)
        n += len(ea)
        for e in ea:
            q = next((k for k in ep if k[1] == e[1] and abs(k[0] - e[0]) <= 3 and abs(k[2] - e[2]) < 14), None)
            if q:
                ep.remove(q)
                same += 1
            else:
                print(f"{walk} {e[0]}: a ${e[1]} at {e[2]},{e[3]} ends in the arcade alone")
        for e in ep:
            print(f"{walk} {e[0]}: a ${e[1]} at {e[2]},{e[3]} ends in the port alone")
    if at is None:
        print(f"{more} ticks with more than one $1D in the port, {bad} of them more than the arcade's; {n} slabs and clamps end in the arcade, {same} in the port too")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
