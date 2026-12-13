#!/usr/bin/env python3
"""tools/v9k/m2i2/m2i2_objchk.py (m2i2, 2026-12-13): map 2's objects of step m2i2 on a course against MAME's run.

    m2i2_objchk.py COURSE DUMPS MAME [--inc build/v9k/game2/m2i.inc]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (m2c_log.txt); DUMPS: its dump folder with m2i_pics.txt
(tools/v9k/m2i/m2i_obj.tcl: the slots' objects os_one drew, the taker's among them) and m2i2_e.txt
(tools/v9k/m2i2/m2i2_obj.tcl: each record FAR33 drew through ent_rec); MAME: a run folder (trace.txt, v9k_sprites.txt).

By object, each instance (MAME: its slot's type at its place; the port: the records at the same world place, the
solids and bars to the pixel, the taker within 24 px), its ticks shown in MAME and in the port's pictures (a picture of
round tick n shows the logic after tick n: MAME's n), the first and last of each, and where both show, the place's
difference and the pose (the taker: en_frame is not logged, so his flash only; the bars: the frame; the ITEM marker:
its step). The kinds: the taker $03 and his hostage $04 in the same picture, the HELP bubble, the solids by type, the
ITEM marker, the bars $11, the flying drum ($E, $F), weapon 2's shot. Verdict lines start "m2i2_objchk".
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def consts(inc):
    c = {}
    for ln in Path(inc).read_text().splitlines():
        m = re.match(r"^(M2_\w+):\s*equ\s+(\d+)", ln)
        if m:
            c[m.group(1)] = int(m.group(2))
    return c


def mame(run):
    objs, sol, shots = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    cam = {}
    for ln in open(Path(run) / "trace.txt"):
        if not ln.startswith("T "):
            continue
        segs = ln.rstrip("\n").split(" | ")
        t = int(segs[0].split()[1])
        for s in segs[1:]:
            if s.startswith("cam "):
                w = s.split()
                cam[t] = (int(w[1]), int(w[2]))
            elif s.startswith("O "):
                for o in s[2:].split(";"):
                    w = o.split()
                    if len(w) > 18:
                        objs[t].append({"slot": int(w[0]), "type": int(w[1], 16), "x": int(w[3]), "y": int(w[4]),
                                        "frame": int(w[7]), "drawn": w[13] == "1", "flash": int(w[18], 16),
                                        "st": int(w[15], 16)})
            elif s.startswith("C "):
                for o in s[2:].split(";"):
                    w = o.split()
                    if len(w) >= 8:
                        sol[t].append({"slot": int(w[0]), "flags": int(w[1], 16), "type": int(w[2], 16),
                                       "x": int(w[3]), "y": int(w[4]), "mark": int(w[6]), "cd": int(w[7])})
            elif s.startswith("H "):
                for o in s[2:].split(";"):
                    w = o.split()
                    if len(w) >= 3:
                        shots[t].append((int(w[1]), int(w[2]), w[3] if len(w) > 3 else ""))
    codes = collections.defaultdict(set)
    for ln in open(Path(run) / "v9k_sprites.txt"):
        if not ln.startswith("T "):
            continue
        w = ln.split()
        codes[int(w[1])] = {int(e.split(":")[2], 16) for e in w[4:] if e.count(":") == 2}
    return objs, sol, shots, codes, cam


def port(course, dumps, c):
    pics = []
    for ln in open(Path(dumps) / "m2i_pics.txt"):
        w = ln.split()
        if not w or w[0] != "pic":
            continue
        n = int(w[3])
        objs = []
        for o in w[w.index("objs") + 1:]:
            p = o.split(":")
            objs.append({"type": int(p[0], 16), "flash": int(p[1]), "g": int(p[5]), "x": int(p[6]), "y": int(p[7])})
        pics.append((int(w[1]), n, objs))
    ev = collections.defaultdict(list)
    kw = []
    for ln in open(Path(dumps) / "m2i2_e.txt"):
        w = ln.split()
        if w and w[0] == "E":
            n, p, hl, x, y = int(w[2]), int(w[4]), int(w[6]), int(w[8]), int(w[10])
            ev[p].append((n, kind_of(hl, c), x, y))
        elif w and w[0] == "K":
            kw.append(ln.strip())
    cam = {}
    for ln in open(Path(course) / "m2c_log.txt"):
        if ln.startswith("T "):
            w = ln.split()
            cam[int(w[1])] = (int(w[10]), int(w[11]))
    return pics, ev, kw, cam


def vis(x, y, cam):
    """The anchor within the screen, 16 pixels around it (the same rule for MAME and the port, each with its camera)."""
    if cam is None:
        return False
    sx, sy = x - cam[0], y - cam[1]
    return -16 <= sx < 272 and 8 <= sy < 264


def kind_of(hl, c):
    if c["M2_SOL"] <= hl < c["M2_SOL"] + 16:
        return ("sol", hl - c["M2_SOL"])
    if hl == c["M2_HELP"]:
        return ("help", 0)
    if c["M2_MARK"] <= hl < c["M2_MARK"] + 5:
        return ("mark", hl - c["M2_MARK"])
    if c["M2_W2"] <= hl < c["M2_W2"] + 16:
        return ("w2", hl - c["M2_W2"])
    if c["M2_T11"] <= hl < c["M2_T11"] + 42 and (hl - c["M2_T11"]) % 6 == 0:
        return ("bar", (hl - c["M2_T11"]) // 6 + 1)
    if c["M2_EXPL"] <= hl < c["M2_EXPL"] + 36:
        return ("boom", hl - c["M2_EXPL"])
    return ("?", hl)


def runs(ts):
    r = []
    for t in sorted(set(ts)):
        if r and t <= r[-1][1] + 2:
            r[-1][1] = t
        else:
            r.append([t, t])
    return r


def fmt(rs, k=6):
    s = ", ".join(f"{a}-{b}" if a != b else f"{a}" for a, b in rs[:k])
    return s + (f" (+{len(rs) - k})" if len(rs) > k else "")


def help_codes():
    sys.path.insert(0, str(ROOT / "tools"))
    sys.path.insert(0, str(ROOT / "tools" / "v9k"))
    import mkv9game as MK
    prog = (ROOT / "build" / "arcade" / "maincpu.bin").read_bytes()
    return {code for code, *_ in MK.mxc06_cells(MK.enemy_ents(prog, 0x3A3BA, False, 4), 0, 0)}


def solid_codes():
    prog = (ROOT / "build" / "arcade" / "maincpu.bin").read_bytes()
    out = {}
    for st in range(16):
        at = struct.unpack_from(">I", prog, 0x1B16A + 4 * st)[0]
        cs, i = set(), 0
        while i < 8 and struct.unpack_from(">H", prog, at + 4 + 4 * i)[0] != 0xFFFF:
            cs.add(struct.unpack_from(">H", prog, at + 4 + 4 * i)[0] & 0x1FFF)
            i += 1
        out[st] = cs
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("dumps")
    ap.add_argument("mame")
    ap.add_argument("--inc", default=str(ROOT / "build" / "v9k" / "game2" / "m2i.inc"))
    ap.add_argument("--last", type=int, default=1200)
    a = ap.parse_args()
    c = consts(a.inc)
    mo, ms, mh, mc, mcam = mame(a.mame)
    pics, ev, kw, pcam = port(a.course, a.dumps, c)
    last = a.last
    pn = {p: n for p, n, _ in pics}
    pev = collections.defaultdict(list)                 # round tick -> [(kind, x, y)]
    for p, es in ev.items():
        for n, k, x, y in es:
            pev[n].append((k, x, y))
    ptick = sorted(set(n for _, n, _ in pics))
    print(f"m2i2_objchk: {len(pics)} pictures, ticks {ptick[0]}-{ptick[-1]}; {sum(len(v) for v in ev.values())} FAR33 "
          f"records; tk_fl writes {len(kw)}")
    # --- the taker and his hostage
    mt = [t for t in sorted(mo) if t <= last and any(o["type"] == 3 and o["drawn"] for o in mo[t])]
    pt = [n for p, n, objs in pics if n <= last and any(o["type"] == 3 for o in objs)]
    both = [n for p, n, objs in pics if n <= last and any(o["type"] == 3 for o in objs) and any(o["type"] == 4 for o in objs)]
    dx = []
    for p, n, objs in pics:
        for o in objs:
            if o["type"] == 3 and n - 1 in mo:
                m = [q for q in mo[n - 1] if q["type"] == 3]
                if m:
                    dx.append(abs(o["x"] - m[0]["x"]) + abs(o["y"] - m[0]["y"]))
    nohost = [n for p, n, objs in pics if n <= last and any(o["type"] == 3 for o in objs) and
              not any(o["type"] == 4 for o in objs)]
    far = []
    for p, n, objs in pics:
        for o in objs:
            if o["type"] == 3 and n - 1 in mo:
                m = [q for q in mo[n - 1] if q["type"] == 3]
                if m and abs(o["x"] - m[0]["x"]) + abs(o["y"] - m[0]["y"]) > 8:
                    far.append(n)
    mfl = [t for t in mt if any(o["type"] == 3 and o["flash"] for o in mo[t])]
    pfl = [n for p, n, objs in pics if any(o["type"] == 3 and o["g"] for o in objs)]
    print(f"m2i2_objchk taker $03: MAME ticks {fmt(runs(mt))}; port {fmt(runs(pt))}; with his hostage in the picture "
          f"{len(both)} of {len(pt)}; place against MAME's tick n-1 (|dx|+|dy|) median "
          f"{sorted(dx)[len(dx) // 2] if dx else '-'} most {max(dx) if dx else '-'}")
    print(f"m2i2_objchk taker: pictures without his hostage at ticks {fmt(runs(nohost), 8)}; more than 8 pixels from "
          f"MAME's place at ticks {fmt(runs(far), 8)}")
    print(f"m2i2_objchk taker's flash: MAME +$2B at {mfl}; port's green pictures at ticks {sorted(set(pfl))}")
    # --- the HELP bubble
    hc = help_codes()
    mb = [t for t in sorted(mc) if t <= last and mc[t] & hc and len(mc[t] & hc) >= 3]
    pb = sorted(n for n, es in pev.items() if n <= last and any(k == ("help", 0) for k, x, y in es))
    print(f"m2i2_objchk HELP bubble: MAME ticks {fmt(runs(mb))}; port {fmt(runs(pb))}")
    # --- the solids by instance (MAME's C slots by type and place), the ITEM marker, the flying drum
    sc = solid_codes()
    inst = collections.defaultdict(list)
    for t in sorted(ms):
        if t > last:
            continue
        for s in ms[t]:
            shown = bool(mc.get(t, set()) & sc[s["type"]]) if s["type"] in sc else False
            inst[(s["type"], s["x"], s["y"])].append((t, shown, s["mark"], s["flags"]))
    pso = collections.defaultdict(list)
    for n, es in pev.items():
        for k, x, y in es:
            if k[0] == "sol":
                pso[(k[1], x, y)].append(n)
    print("| solid (type, x, y) | MAME in list | MAME shown | port drawn | port first-last |")
    print("|---|---|---|---|---|")
    keys = sorted(set(inst) | {k for k in pso if k[0] not in (0x0E, 0x0F)}, key=lambda k: (inst[k][0][0] if inst.get(k) else 9999))
    for k in keys:
        if k[0] in (0x0E, 0x0F):
            continue
        m = inst.get(k, [])
        ms_ = [t for t, sh, _, _ in m if sh]
        pp = sorted(pso.get(k, []))
        print(f"| {k[0]:X} ({k[1]}, {k[2]}) | {fmt(runs([t for t, *_ in m]), 3)} | {fmt(runs(ms_), 4)} | "
              f"{fmt(runs(pp), 4)} | {pp[0] if pp else '-'}-{pp[-1] if pp else '-'} |")
    pset = set(ptick)
    for k in keys:
        if k[0] in (0x0E, 0x0F):
            continue
        mv = {t for t, *_ in inst.get(k, []) if vis(k[1], k[2], mcam.get(t))}
        pv = {n for n in pso.get(k, []) if vis(k[1], k[2], pcam.get(n))}
        mo_ = sorted(t for t in mv - pv if t in pset)
        po_ = sorted(pv - mv)
        print(f"m2i2_objchk solid {k[0]:X} ({k[1]}, {k[2]}) near the screen: MAME {fmt(runs(sorted(mv)), 3)}, port "
              f"{fmt(runs(sorted(pv)), 3)}; MAME only {fmt(runs(mo_), 4)}; port only {fmt(runs(po_), 4)}")
    md = [t for t in sorted(ms) if t <= last and any(s["type"] in (0x0E, 0x0F) for s in ms[t])]
    pd = sorted(n for n, es in pev.items() if n <= last and any(k[0] == "sol" and k[1] in (0x0E, 0x0F) for k, x, y in es))
    mdv = [t for t in md if any(s["type"] in (0x0E, 0x0F) and vis(s["x"], s["y"], mcam.get(t)) for s in ms[t])]
    pdv = sorted(n for n, es in pev.items() if n <= last and any(k[0] == "sol" and k[1] in (0x0E, 0x0F) and
                                                                 vis(x, y, pcam.get(n)) for k, x, y in es))
    print(f"m2i2_objchk flying drum ($E/$F): MAME ticks {fmt(runs(md))}; port {fmt(runs(pd))}; near the screen MAME "
          f"{fmt(runs(mdv))}, port {fmt(runs(pdv))}")
    dd = []
    for n, es in pev.items():
        for k, x, y in es:
            if k[0] == "sol" and k[1] in (0x0E, 0x0F):
                m = [(s["x"], s["y"]) for s in ms.get(n, []) if s["type"] in (0x0E, 0x0F)]
                if m:
                    dd.append((n, x - m[0][0], y - m[0][1]))
    print(f"m2i2_objchk flying drum's place against MAME's same tick (n, dx, dy): {sorted(dd)[:24]}")
    mk = [t for t in sorted(mc) if t <= last and 0x165 in mc[t]]
    pk = sorted(n for n, es in pev.items() if n <= last and any(k[0] == "mark" for k, x, y in es))
    mks = collections.Counter()
    for t in mk:
        for s in ms.get(t, []):
            if s["flags"] & 2:
                mks[s["mark"]] += 1
    pks = collections.Counter(k[1] for n, es in pev.items() if n <= last for k, x, y in es if k[0] == "mark")
    print(f"m2i2_objchk ITEM marker: MAME ticks {fmt(runs(mk), 8)} (steps {dict(sorted(mks.items()))}); port "
          f"{fmt(runs(pk), 8)} (steps {dict(sorted(pks.items()))})")
    mkt = {}
    for t in mk:
        for s_ in ms.get(t, []):
            if s_["flags"] & 2:
                mkt[t] = s_["mark"]
    pkt = {n: k[1] for n, es in pev.items() for k, x, y in es if k[0] == "mark"}
    same = sum(1 for n in pkt if n in mkt and mkt[n] == pkt[n])
    print(f"m2i2_objchk ITEM marker's step at the same tick: {same} of {len([n for n in pkt if n in mkt])} equal; "
          f"MAME {[(t, mkt[t]) for t in sorted(mkt)][:20]}; port {[(n, pkt[n]) for n in sorted(pkt)][:20]}")
    # --- the bars
    mbar = collections.defaultdict(list)
    for t in sorted(mo):
        if t <= last:
            for o in mo[t]:
                if o["type"] == 0x11 and o["drawn"]:
                    mbar[(o["x"], o["y"])].append((t, o["frame"]))
    pbar = collections.defaultdict(list)
    for n, es in pev.items():
        for k, x, y in es:
            if k[0] == "bar":
                pbar[(x, y)].append((n, k[1]))
    for key in sorted(set(mbar) | set(pbar)):
        m, p = sorted(mbar.get(key, [])), sorted(pbar.get(key, []))
        mf = [t for t, f in m if f > 1]
        pf = [n for n, f in p if f > 1]
        mlast = [f for t, f in m][-1:] if m else []
        print(f"m2i2_objchk bar $11 at {key}: MAME ticks {fmt(runs([t for t, f in m]), 3)}, dropping from "
              f"{mf[0] if mf else '-'}, last frame {mlast}; port {fmt(runs([n for n, f in p]), 3)}, dropping from "
              f"{pf[0] if pf else '-'}, frames {sorted(set(f for n, f in p))}")
    # --- weapon 2's shot
    pw = sorted(n for n, es in pev.items() if any(k[0] == "w2" for k, x, y in es))
    print(f"m2i2_objchk weapon 2's shot: port's ticks {fmt(runs(pw), 8)}, directions "
          f"{sorted(set(k[1] for n, es in pev.items() for k, x, y in es if k[0] == 'w2'))}")
    mw = sorted(t for t in mh if t <= last and mh[t])
    wd = []
    for n, es in pev.items():
        for k, x, y in es:
            if k[0] == "w2" and mh.get(n):
                wd.append(min(abs(x - mx) + abs(y - my) for mx, my, _ in mh[n]))
    print(f"m2i2_objchk shots in MAME's list: ticks {fmt(runs(mw), 8)}; the port's weapon 2 shot against MAME's "
          f"nearest at the same tick (|dx|+|dy|): median {sorted(wd)[len(wd) // 2] if wd else '-'}, most "
          f"{max(wd) if wd else '-'}, of {len(wd)}")
    print("m2i2_objchk tk_fl writes: " + "; ".join(kw[:12]))


if __name__ == "__main__":
    main()
