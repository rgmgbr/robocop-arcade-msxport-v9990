#!/usr/bin/env python3
"""tools/v9k/cr5/cr5_ana.py (CR5, 2026-12-12): map 1's field gunman (record 48) and RoboCop's losses at the street's end.

    cr5_ana.py RUN [RUN ...]            the port's runs (tools/v9k/cr5/cr5_kr.tcl)
    cr5_ana.py --mame MAMEDIR [T0 T1]   MAME's walk (make walk: timeline.txt, trace.txt), its losses from its camera's end

For each run: tools/v9k/cr2/cr2_ana.py's lines (ED-209's phases, the round's end, entries from its death, never came),
then, by round (a round starts at the camera's first move back by 200 px or more: a new round or a game over):
- the field records (queue 2) from the cross street's end on: queued and come in (k4f_log.txt Q, E), the wait; at record
  48's entry the five field slots (cr5_fo.txt: on/type/variant@x,y, dead, energy), named by the records' places;
- RoboCop's losses (cr5_hits.txt: robo_loss with his state under 5 and r_invul 0), from the camera's end (camxw 1536)
  until ED-209's arrival (ED_PH 1) or the round's end: the hits, their sum, the most in any 0.2 s (machine time) and its
  hits; each death (cr5_ev.txt S 6) and the hits in the 0.2 s and 1 s before it, by caller (the return address: msx/
  bullets.asm's ebu is an enemy bullet, IX's byte its kind; msx/enemies.asm's et_t1 a touch, the enemy run its type);
- TIME at 0:00 (cr5_ev.txt Z) and the deaths and stage ends (S).
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SPN = os.path.join(K, "build", "rom", "spawn1.bin")
PY = os.path.expanduser("~/.venvs/msxports/bin/python")
CR2 = os.path.join(HERE, "..", "cr2", "cr2_ana.py")


def rd(run, name):
    p = os.path.join(run, name)
    return [ln.split() for ln in open(p)] if os.path.exists(p) else []


def labels(path):
    d = {}
    if os.path.exists(path):
        for ln in open(path):
            m = re.match(r"^(\S+):\s+equ \$([0-9a-fA-F]+)", ln)
            if m:
                d[m.group(1)] = int(m.group(2), 16)
    return d


def near(lab, a):
    best = None
    for n, v in lab.items():
        if isinstance(v, int) and v <= a and (best is None or v > best[1]) and not n.isupper():
            best = (n, v)
    return f"{best[0]}+{a - best[1]:X}" if best and a - best[1] < 0x400 else f"{a:04X}"


def field_names():
    b = open(SPN, "rb").read()
    out = {}
    for i in range(len(b) // 17):
        r = b[17 * i:17 * i + 17]
        if r[0] == 0x02:
            out[r[6] | r[7] << 8] = i
    return out


def window(hits, dt=0.2):
    best, bi = 0, (0, 0)
    j = 0
    for i in range(len(hits)):
        while hits[i][0] - hits[j][0] > dt:
            j += 1
        s = sum(h[3] for h in hits[j:i + 1])
        if s > best:
            best, bi = s, (j, i + 1)
    return best, hits[bi[0]:bi[1]]


def port(run, lab):
    name = os.path.basename(run.rstrip("/"))
    out = subprocess.run([PY, "-I", CR2, run], capture_output=True, text=True).stdout
    print(out.rstrip())
    fn = field_names()
    keys = [(int(p[0]), int(p[2])) for p in rd(run, "k4i_keys.txt") if len(p) == 3]
    starts, last = [0], None
    for k, c in keys:
        if last is not None and c < last - 200:
            starts.append(k)
        last = c
    QE = [(p[0], float(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])) for p in rd(run, "k4f_log.txt")
          if p and p[0] in ("Q", "E") and len(p) >= 6]
    PH = [(float(p[1]), int(p[2]), int(p[4]), p[5] + ":" + p[6]) for p in rd(run, "cr2_log.txt") if p and p[0] == "PH"]
    FO = [ln for ln in open(os.path.join(run, "cr5_fo.txt"))] if os.path.exists(os.path.join(run, "cr5_fo.txt")) else []
    EV = rd(run, "cr5_ev.txt")
    H = []
    for p in rd(run, "cr5_hits.txt"):
        if p and p[0] == "L" and len(p) >= 15:
            t, tick, cam, loss, en = float(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])
            ret, ix, ixb = int(p[6], 16), int(p[7], 16), int(p[8], 16)
            ty, var, ex, rx, st, inv = int(p[9], 16), int(p[10]), int(p[11]), int(p[12]), int(p[13]), int(p[14])
            bank = int(p[15]) if len(p) > 15 else -1
            if st < 5 and inv == 0:
                H.append((t, tick, cam, loss, en, ret, ixb, ty, var, ex, rx, bank))

    farlab = {}

    def flab(bank):                     # a far bank's labels: PRE.far{N}.labels for FAR{N}_BANK (FAR_BANK: PRE.far.labels)
        if bank not in farlab:
            farlab[bank] = {}
            for n, v in lab.items():
                m = re.match(r"^FAR(\d*)_BANK$", n)
                if m and v == bank and lab.get("__pre"):
                    farlab[bank] = labels(f"{lab['__pre']}.far{m.group(1)}.labels")
        return farlab[bank]

    def who(h):
        if h[5] < 0x8000 or h[5] >= 0xC000:
            c = near(lab, h[5])
        else:
            fl = {n: v for n, v in flab(h[11]).items() if 0x8000 <= v < 0xC000}
            c = near(fl, h[5]) if fl else f"bank{h[11]}:{h[5]:04X}"
        if c.startswith("grh_") or c.startswith("gr_hit"):
            return "grenade"
        if c.startswith("ebu"):
            return f"bullet kind {h[6]}"
        if c.startswith("et_t1") or c.startswith("et_t"):
            return f"touch ${h[7]:02X} v{h[8]}"
        return f"{c} (enemy ${h[7]:02X})"

    for r, k0 in enumerate(starts):
        k1 = starts[r + 1] if r + 1 < len(starts) else 10 ** 9
        ce = next((k for k, c in keys if k0 < k < k1 and c >= 1280), None)
        if ce is None:
            continue
        ph1 = next((x for x in PH if k0 < x[1] < k1 and x[2] == 1), None)
        ph4 = next((x for x in PH if k0 < x[1] < k1 and x[2] == 4), None)
        print(f"  round {r + 1}: camera's end tick {ce}" + (f", ED_PH 1 at {ph1[0]:.1f} s (tick {ph1[1]}, TIME {ph1[3]})"
                                                             if ph1 else ", ED-209 never came") +
              (f", cleared at {ph4[0]:.1f} s" if ph4 else ""))
        fq = {}
        for kind, t, tick, cam, q, rec in QE:
            if q >= 2 and k0 <= tick < k1 and rec >= 36:
                fq.setdefault(rec, {})[kind] = (t, tick, cam)
        for rec in sorted(fq):
            e = fq[rec]
            q, en = e.get("Q"), e.get("E")
            s = f"    field record {rec}: queued " + (f"{q[0]:.1f} s (camxw {q[2]})" if q else "-")
            s += (f", came {en[0]:.1f} s (tick {en[1]}, camxw {en[2]}), waited {en[1] - q[1]} ticks"
                  if en and q else ", never came")
            print(s)
            if rec == 48 and en:
                f = next((ln for ln in FO if ln.startswith("F ") and abs(float(ln.split()[1]) - en[0]) < 0.01), None)
                if f:
                    sl = []
                    for m in re.finditer(r"(\d):(\d+)/([0-9a-f]+)/(\d+)@(\d+),(\d+) d(\d+) h(\d+)", f):
                        if int(m.group(2)):
                            x = int(m.group(5))
                            sl.append(f"slot {m.group(1)} ${m.group(3)} v{m.group(4)} x {x} (record "
                                      f"{fn.get(x, '?')}) {'dead' if int(m.group(7)) else 'alive'} energy {m.group(8)}")
                    print("      field slots just before: " + ("; ".join(sl) if sl else "none"))
        tend = ph1[0] if ph1 else (next((float(p[1]) for p in EV if p[0] == "S" and int(p[2]) > k0 and int(p[2]) < k1 and int(p[4]) == 6), None))
        hs = [h for h in H if k0 <= h[1] < k1 and h[1] >= ce]
        hs_end = [h for h in hs if tend is None or h[0] <= tend + 0.001]
        if hs_end:
            w, wh = window(hs_end)
            print(f"    losses from the camera's end to {'ED_PH 1' if ph1 else 'the first death or the run end'}: "
                  f"{len(hs_end)} hits, {sum(h[3] for h in hs_end)} points; most in 0.2 s {w}: "
                  + ", ".join(f"{who(h)} -{h[3]}" for h in wh))
        for p in EV:
            if p[0] == "S" and k0 < int(p[2]) < k1 and int(p[4]) == 6:
                td = float(p[1])
                b2 = [h for h in H if td - 0.2 <= h[0] <= td + 0.001]
                b10 = [h for h in H if td - 1.0 <= h[0] <= td + 0.001]
                kinds = {}
                for h in b10:
                    kinds[who(h)] = kinds.get(who(h), 0) + h[3]
                print(f"    death at {td:.2f} s (camxw {p[3]}): 0.2 s before {len(b2)} hits {sum(h[3] for h in b2)} points "
                      f"({', '.join(f'{who(h)} -{h[3]} en {h[4]}' for h in b2)}); 1 s before {len(b10)} hits "
                      f"{sum(h[3] for h in b10)} points {kinds}")
        z = [float(p[1]) for p in EV if p[0] == "Z" and k0 <= int(p[2]) < k1 and int(p[3]) < 2000]
        if z:
            print(f"    TIME 0:00 at {z[0]:.1f} s")
    st = [p for p in EV if p[0] == "S"]
    print(f"  states: {', '.join(p[4] + '@' + p[1] for p in st) if st else 'none'}")


def mame(mdir, t0=None, t1=None):
    cam_end, ed, R, P = None, None, {}, {}
    for ln in open(os.path.join(mdir, "trace.txt")):
        if not ln.startswith("T "):
            continue
        f = ln.split(" | ")
        h = f[0].split()
        tick, t = int(h[1]), float(h[5])
        cam = int(f[1].split()[1])
        if cam_end is None and cam >= 1536:
            cam_end = (tick, t)
        r = f[2].split()
        R[tick] = (int(r[1]), int(r[2]), t)
        if ed is None and any(q.split()[1:2] == ["2c"] for q in f[4].strip()[1:].split(";")):
            ed = (tick, t)
        P[tick] = [(int(q.split()[1], 16), int(q.split()[3]), int(q.split()[4])) for q in f[5].strip()[1:].split(";") if q.strip()]
    loss = []
    for ln in open(os.path.join(mdir, "timeline.txt")):
        p = ln.rstrip("\n").split("\t")
        if len(p) >= 5 and p[3] == "loss":
            tick = int(p[0])
            n = int(re.search(r"-(\d+)", p[4]).group(1))
            loss.append((R.get(tick, (0, 0, 0))[2], tick, 0, n))
    a = cam_end[1] if t0 is None else float(t0)
    b = 1e9 if t1 is None else float(t1)
    sel = [x for x in loss if a <= x[0] <= b]
    print(f"### MAME {os.path.basename(mdir.rstrip('/'))}: camera's end tick {cam_end[0]} ({cam_end[1]:.1f} s); losses in "
          f"[{a:.1f}, {b:.1f}] s: {len(sel)} hits, {sum(x[3] for x in sel)} points")

    def src(tick):
        rx, ry, _ = R.get(tick, (0, 0, 0))
        for k in (tick, tick - 1, tick - 2):
            for ty, x, y in P.get(k, []):
                if abs(x - rx) <= 24 and ry - 90 <= y <= ry + 8:
                    return f"projectile type {ty}"
        return "no projectile near (a touch)"
    if ed:
        print(f"  ED-209 ($2C) from tick {ed[0]} ({ed[1]:.1f} s), {ed[0] - cam_end[0]} ticks after the camera's end")
    parts = [("camera's end to ED-209", [x for x in sel if not ed or x[0] < ed[1]]),
             ("ED-209 on", [x for x in sel if ed and x[0] >= ed[1]])]
    for nm, ps in parts:
        if ps:
            w, wh = window(ps)
            print(f"  {nm}: {len(ps)} hits, {sum(x[3] for x in ps)} points, most in 0.2 s {w}: "
                  + ", ".join(f"-{x[3]} ({src(x[1])})" for x in wh))
    if sel:
        w, wh = window(sel)
        print(f"  most in 0.2 s: {w}: " + ", ".join(f"-{x[3]} ({src(x[1])})" for x in wh))
        w1, wh1 = window(sel, 1.0)
        print(f"  most in 1 s: {w1} ({len(wh1)} hits)")
        kinds = {}
        for x in sel:
            kinds[src(x[1])] = kinds.get(src(x[1]), 0) + x[3]
        print(f"  by source: {kinds}")


def main(argv):
    if len(argv) > 2 and argv[1] == "--mame":
        mame(argv[2], *(argv[3:5]))
        return 0
    for run in argv[1:]:
        pre = None
        for ln in open(os.path.join(run, "..", "pre.txt")) if os.path.exists(os.path.join(run, "..", "pre.txt")) else []:
            pre = ln.strip()
        pre = os.environ.get("CR5_PRE", pre or "")
        lab = labels(pre + ".labels")
        lab["__pre"] = pre
        port(run, lab)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
