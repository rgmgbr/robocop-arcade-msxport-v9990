#!/usr/bin/env python3
"""c5cmp.py (nf6, 2026-12-19): the port's crane fight (the "C" lines of tools/v9k/nf6/c5lab.tcl) against MAME's trace of the run whose keys it
was played with (step nf1's, $JY_RUNS), tick by tick from the crane's making: the cab, the ball, the operator, RoboCop, the energies, the sounds.

    c5cmp.py LOG RUN [--off N] [--at K1 K2] [--to K]
"""
import collections
import os
import sys
from pathlib import Path
os.environ.setdefault("JY_RUNS", str(Path.home() / "msxports-work/v9k/nf1_runs/mame"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy1"))
import jycom  # noqa: E402

C = ("n edph cqt age on x vx st hp fl bon ang spd r bx by opon optype opx opy opact opframe opdead rx ry rst aim energy bhp barp dt knock kfrom "
     "cool bcool a2a b2a nex nproj score").split()


SAME = {"51": "0F", "52": "10", "53": "0A", "63": "0A", "60": "07"}         # (the port's own numbers of the enemies' shots and of his: msx/sound.asm)


def port(log):
    ls, snd = {}, collections.defaultdict(list)
    for ln in open(log):
        p = ln.split()
        if not p:
            continue
        if p[0] == "C" and len(p) == len(C) + 1:
            d = {k: (v if k == "score" else int(v)) for k, v in zip(C, p[1:])}
            ls[d["n"]] = d
        elif p[0] == "S" and len(p) >= 3:       # (a sound of tick n: the state after it is line n + 1's)
            snd[int(p[1]) + 1].append(SAME.get(p[2], p[2]))
    return ls, snd


def mame(run):
    jycom.STAGE = 3
    r = jycom.Run(run)
    snd = collections.defaultdict(list)
    for ln in open(jycom.RUNS / run / "timeline.txt"):
        p = ln.rstrip("\n").split("\t")
        if len(p) >= 5 and p[3] == "sound":
            snd[int(p[0])].append(p[4])
    return r.trace, snd


def objs(q):
    o = q["objs"]
    cab = next((v for v in o.values() if v["type"] == 0x16), None)
    ball = next((v for v in o.values() if v["type"] == 0x14), None)
    return cab, ball


def opt(a, name, n, d):
    return [int(v) for v in a[a.index(name) + 1:a.index(name) + 1 + n]] if name in a else d


def main(a):
    ls, snd = port(a[1])
    tr, msnd = mame(a[2])
    n0 = next(n for n in sorted(ls) if ls[n]["on"])
    t0 = next(t for t in sorted(tr) if objs(tr[t])[0]) + opt(a, "--off", 1, [0])[0]
    top = min(max(ls) - n0, max(tr) - t0, opt(a, "--to", 1, [99999])[0])
    at = opt(a, "--at", 2, None)
    bad, cnt = collections.OrderedDict(), collections.Counter()
    slot = None
    for k in range(top + 1):
        p, q = ls.get(n0 + k), tr.get(t0 + k)
        if p is None or q is None:
            continue
        cab, ball = objs(q)
        o = q["objs"]
        if slot is None:
            slot = next((i for i, v in o.items() if v["type"] == 1 and v["v"] == 5), None)
        op = o.get(slot)
        pc = p["on"] in (1, 2)
        rows = [("cab on", pc, cab is not None), ("ball on", bool(p["bon"]), ball is not None), ("his x", p["rx"], q["x"]), ("his y", p["ry"], q["y"]),
                ("his state", p["rst"], q["st"]), ("his energy", p["energy"], q["en"]), ("shots", p["nproj"], len(q["projs"])),
                ("his aim", p["aim"], q["aim"])]
        if cab and pc:
            rows += [("cab x", p["x"], cab["x"]), ("cab energy", p["hp"] if not cab["dying"] else 0, cab["energy"] if not cab["dying"] else 0),
                     ("cab dying", p["on"] == 2, bool(cab["dying"]))]
        if ball and p["bon"]:
            rows += [("ball x", p["bx"], ball["x"]), ("ball y", p["by"], ball["y"])]
        if op is not None:
            rows += [("op type", p["optype"] if p["opon"] else -1, op["type"]), ("op x", p["opx"], op["x"]), ("op y", p["opy"], op["y"]),
                     ("op frame", p["opframe"], op["frame"]), ("op act", p["opact"], int(str(op["act"]), 16))]
        elif p["opon"]:
            rows += [("op on", 1, 0)]
        rows += [("sounds", sorted(snd.get(n0 + k, [])), sorted(x.split()[0].replace("$", "") for x in msnd.get(t0 + k, [])))]
        if at and at[0] <= k <= at[1]:
            print(k, n0 + k, t0 + k, " ".join(f"{n}={v}{'' if v == w else '/' + str(w)}" for n, v, w in rows))
        for n, v, w in rows:
            cnt[n] += 1
            if v != w:
                bad.setdefault(n, []).append((k, v, w))
    print(f"{a[2]}: the crane made at the port's {n0}, MAME's {t0}; {top + 1} ticks")
    for n in cnt:
        b = bad.get(n, [])
        print(f"  {n:11s} {cnt[n] - len(b):5d} of {cnt[n]:5d} equal", "; ".join(f"{k}: {v}/{w}" for k, v, w in b[:6]))


if __name__ == "__main__":
    main(sys.argv)
