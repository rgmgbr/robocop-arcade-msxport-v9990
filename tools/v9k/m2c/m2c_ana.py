#!/usr/bin/env python3
"""Map 2's course on the V9990 build against a MAME run (m2c, 2026-12-12).

    m2c_ana.py COURSE MAME [--records] [--sounds]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (m2c_log.txt, m2c_lines.txt, m2c_sum.txt, vq_res.txt);
MAME: a run of tools/mamewalk.lua with tools/mamewalk_map2.lua's pilot (build/v9k/mame2/m2n or m2q: timeline.txt,
v9k_sprites.txt, raw.txt, pace.txt, sound.txt).

Prints, in ticks from the round's start (the port's tick 1: the first tk_go after the lab start; MAME's: line 0's):
- the events: the pilot's ledge and lower floor, T (the boss point), T + 63 (the van made), D (its energy 0), S (its
  stop), the eight passengers, C (the clear) and flow's FL_CLEAR;
- the records: MAME's spawn (or made) tick against the port's due (sp_idx written), queued and made (en_spawn) ticks,
  the hold (made - due) and its cause (the queue it waited in, the hostage's slot H), and the records lost;
- by stretch (A cameras x 256-447, B 448-767, C the walkway and the way down (x 768, y < 512), D 768-1023, E
  1024-1279, F from T): the ticks, the live characters in the view (types 01 02 03 04 05 09 1D 2B; mean, most), and the
  port's pictures with a line over 16 sprites (the HUD's in and out) and the most on a line;
- the pace: ticks a second by 5 s window from the round's start, beside MAME's pace.txt, and the 5 s before T;
- with --sounds the effects asked (the arcade's commands) by code, MAME's against the port's.
State-derived port events (ED_PH, the van's state) are read at the next tk_go: their tick is the T line's less one.
"""
import argparse
import collections
import os
import re

CHARS = {0x01, 0x02, 0x03, 0x04, 0x05, 0x09, 0x1D, 0x2B}
KIDS = {68: (0x01, 5), 69: (0x01, 5), 70: (0x01, 1), 71: (0x01, 2), 72: (0x09, 1), 73: (0x01, 4), 74: (0x09, 1),
        75: (0x1D, 1), 76: (0x01, 4), 77: (0x01, 2)}


def stretch(t, cx, cy, tb):
    if tb is not None and t >= tb:
        return "F"
    if cy < 512:
        return "A" if cx < 448 else ("B" if cx < 768 else "C")
    return "D" if cx < 1024 else "E"


def port(d):
    T = {}
    ev = collections.defaultdict(list)
    for line in open(os.path.join(d, "m2c_log.txt")):
        f = line.split()
        if not f:
            continue
        if f[0] == "T":
            n = int(f[1])
            v = [int(x) for x in f[4:]]
            T[n] = dict(t=float(f[2]), keys=f[3], x=v[0], y=v[1], st=v[2], cx=v[6], cy=v[7], ed=v[8], vqset=v[9],
                        vqt=v[10], exj=v[11], von=v[12], vx=v[13], vhp=v[14], vnp=v[15], e=v[16], lives=v[17],
                        cyh=v[18], nw=v[19] if len(v) > 19 else 0, ne=v[20] if len(v) > 20 else 0)
        else:
            ev[f[0]].append(f[1:])
    Y = {}
    p = os.path.join(d, "m2c_lines.txt")
    if os.path.exists(p):
        for line in open(p):
            f = line.split()
            if f and f[0] == "Y":
                Y.setdefault(int(f[1]), []).append((int(f[2]), int(f[3])))
    return T, ev, Y


def mame(d):
    spawn, made, snd, cam = {}, [], [], {}
    marks = {}
    for line in open(os.path.join(d, "timeline.txt")):
        if line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 5:
            continue
        t, kind, what = int(f[0]), f[3], f[4]
        if kind == "spawn":
            m = re.match(r"record (\d+) \(\$[0-9A-F]+\) \$([0-9A-F]+) v(\d+) at \((-?\d+), (-?\d+)\)", what)
            if m:
                spawn[int(m.group(1))] = (t, int(m.group(2), 16), int(m.group(3)))
        elif kind == "made":
            made.append((t, what))
        elif kind == "sound":
            snd.append((t, what))
        elif kind == "state" and "the boss point" in what and "0 to 1" in what:
            marks.setdefault("T", t)
        elif kind == "hit" and what.startswith("$0C") and "to 0 " in what:
            marks.setdefault("D", t)
    van = [t for t, w in made if w.startswith("$0C") and "van_spawn" in w]
    riders = [t for t, w in made if "van_spawn+$40" in w or "van_spawn+$66" in w]
    pas = [t for t, w in made if "van_unload_one" in w]
    if van:
        marks["T+63"] = van[0]
    for i, t in enumerate(riders):
        spawn[68 + i] = (t, 0x01, 5)
    for i, t in enumerate(pas):
        spawn[70 + i] = (t, KIDS[70 + i][0], KIDS[70 + i][1])
    if "D" in marks:
        s = [t for t, w in snd if t >= marks["D"] and w.startswith("$19 ")]
        if s:
            marks["S"] = s[0]
    if pas:
        c = [t for t, w in snd if t >= pas[-1] and w.startswith("$C0 ")]
        if c:
            marks["C"] = c[0]
    for line in open(os.path.join(d, "v9k_sprites.txt")):
        f = line.split()
        if len(f) >= 3 and f[0] == "T":
            cam[int(f[1])] = (int(f[2]), int(f[3]))
    win = {}
    for line in open(os.path.join(d, "raw.txt")):
        if not line.startswith("T "):
            continue
        parts = line.split(" | ")
        t = int(parts[0][2:])
        if t not in cam:
            continue
        cx, cy = cam[t]
        n = ne = 0
        for p in parts[1:]:
            if not p.startswith("O "):
                continue
            for item in p[2:].split():
                b = bytes.fromhex(item.split(":")[1].strip())
                if b[0] not in CHARS or b[0x16]:
                    continue
                ne += 1
                x, y = int.from_bytes(b[2:4], "big"), int.from_bytes(b[6:8], "big")
                if cx - 16 <= x < cx + 272 and cy <= y < cy + 272:
                    n += 1
        win[t] = (n, ne)
    pace = [line.rstrip() for line in open(os.path.join(d, "pace.txt")) if not line.startswith("#")]
    sounds = collections.Counter()
    first = {}
    for line in open(os.path.join(d, "sound.txt")):
        f = line.split()
        if len(f) >= 4 and not line.startswith("#") and int(f[2]) >= 1:
            c = int(f[3], 16)
            sounds[c] += 1
            first.setdefault(c, int(f[2]))
    return spawn, marks, cam, win, pace, (sounds, first)


def port_marks(T, ev):
    m = {}
    prev = None
    for n in sorted(T):
        r = T[n]
        if prev:
            if prev["ed"] == 0 and r["ed"] == 1 and "T" not in m:
                m["T"] = n - 1
            if prev["ed"] == 1 and r["ed"] == 2 and "T+63" not in m:
                m["T+63"] = n - 1
            if "T+63" in m and prev["vhp"] > 0 and r["vhp"] == 0 and r["von"] in (1, 2) and "D" not in m:
                m["D"] = n - 1
            if "T+63" in m and prev["von"] != 3 and r["von"] == 3 and "S" not in m:
                m["S"] = n - 1
            if prev["ed"] == 2 and r["ed"] == 3 and "C" not in m:
                m["C"] = n - 1
        prev = r
    for f in ev.get("F", []):
        if f[1] == "1":
            m.setdefault("FL_CLEAR", int(f[0]))
        if f[1] == "2":
            m.setdefault("FL_OVER", int(f[0]))
    for f in ev.get("P", []):
        if f[1] in ("ledge", "lower"):
            m.setdefault(f[1], int(f[0]))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("mame")
    ap.add_argument("--records", action="store_true")
    ap.add_argument("--sounds", action="store_true")
    a = ap.parse_args()
    T, ev, Y = port(a.course)
    spawn, mm, cam, win, pace, (msnd, mfirst) = mame(a.mame)
    pm = port_marks(T, ev)
    last = max(T) if T else 0
    print(f"# {a.course} against {a.mame}: the port's ticks 1-{last} ({T[last]['t'] - T[1]['t']:.1f} s)")
    print("## events (ticks from the round's start)")
    print("| event | MAME | port | port - MAME |")
    print("|---|---|---|---|")
    pas_m = [spawn[r][0] for r in range(70, 78) if r in spawn]
    made = {}
    for f in ev.get("N", []):
        made.setdefault(int(f[1]), []).append((int(f[0]), int(f[2])))
    pas_p = [made[r][0][0] for r in range(70, 78) if r in made]
    for k in ("ledge", "lower", "T", "T+63", "D", "S", "C", "FL_CLEAR", "FL_OVER"):
        mv = mm.get(k, {"ledge": 542, "lower": 685}.get(k) if "m2n" in a.mame else None)
        pv = pm.get(k)
        dd = (pv - mv) if (pv is not None and mv is not None) else "-"
        print(f"| {k} | {mv if mv is not None else '-'} | {pv if pv is not None else '-'} | {dd} |")
    for i in range(8):
        mv = pas_m[i] if i < len(pas_m) else None
        pv = pas_p[i] if i < len(pas_p) else None
        dd = (pv - mv) if (pv is not None and mv is not None) else "-"
        print(f"| passenger {i + 1} (record {70 + i}) | {mv if mv is not None else '-'} | {pv if pv is not None else '-'} | {dd} |")
    # the records
    due = {}
    for f in ev.get("R", []):
        due.setdefault(int(f[1]), (int(f[0]), int(f[2], 16), int(f[3])))
    q = {}
    for f in ev.get("Q", []):
        q.setdefault(int(f[1]), (int(f[0]), int(f[2]), int(f[3])))
    gone = {}
    for f in ev.get("G", []):
        gone.setdefault(int(f[1]), int(f[0]))
    hon = [(int(f[0]), int(f[1])) for f in ev.get("H", [])]

    def h_busy(t0, t1):
        on = 0
        for t, v in hon:
            if t > t1:
                break
            if t <= t0:
                on = v
            elif v:
                return True
        return bool(on)
    rows = []
    for r in range(78):
        ms = spawn.get(r)
        du = due.get(r)
        mk = made.get(r, [None])[0]
        qq = q.get(r)
        typ = (du[1] if du else (ms[1] if ms else KIDS.get(r, (0, 0))[0]))
        cause = []
        if qq:
            cause.append(f"queue {qq[1]} with {qq[2]} ahead")
        if du and mk and mk[0] > du[0] and h_busy(du[0], mk[0]):
            cause.append("slot H busy")
        if r in gone:
            cause.append(f"gone at {gone[r]}")
        rows.append((r, typ, ms[0] if ms else None, du[0] if du else None, mk[0] if mk else None,
                     (mk[0] - du[0]) if (mk and du) else None, "; ".join(cause)))
    n_both = sum(1 for x in rows if x[2] is not None and x[4] is not None)
    n_mame = sum(1 for x in rows if x[2] is not None)
    n_port = sum(1 for x in rows if x[4] is not None)
    lost = [x[0] for x in rows if x[2] is not None and x[4] is None and x[1] in CHARS]
    print("## records")
    print(f"MAME took or made {n_mame} of 78; the port made {n_port} (en_spawn), {n_both} in both; characters MAME has "
          f"and the port never made: {lost if lost else 'none'}")
    holds = [x for x in rows if x[5] is not None and x[5] > 0]
    print(f"records held (made after due): {len(holds)}; the longest: "
          + ", ".join(f"{x[0]} (${x[1]:02X}) {x[5]}" for x in sorted(holds, key=lambda x: -x[5])[:8]))
    dl = [x[4] - x[2] for x in rows if x[2] is not None and x[4] is not None]
    if dl:
        dl.sort()
        print(f"made - MAME: median {dl[len(dl) // 2]}, min {dl[0]}, max {dl[-1]}")
    if a.records:
        print("| record | type | MAME | due | made | hold | cause |")
        print("|---|---|---|---|---|---|---|")
        for x in rows:
            print("| " + " | ".join("-" if v is None else (f"${v:02X}" if i == 1 else str(v)) for i, v in enumerate(x)) + " |")
    # by stretch
    tb_p = pm.get("T")
    tb_m = mm.get("T")
    sp = collections.defaultdict(list)
    for n, r in T.items():
        sp[stretch(n, r["cx"], r["cy"], tb_p)].append(n)
    smm = collections.defaultdict(list)
    for t, (cx, cy) in cam.items():
        if t >= 1:
            smm[stretch(t, cx, cy, tb_m)].append(t)
    print("## by stretch")
    print("| stretch | ticks MAME / port | in view, mean MAME / port | most MAME / port | port pictures over 16 (HUD in / out) | port most (in / out) | camera holds (cya_held ticks) |")
    print("|---|---|---|---|---|---|---|")
    for s in "ABCDEF":
        tm, tp = smm.get(s, []), sp.get(s, [])
        wm = [win[t][0] for t in tm if t in win]
        wp = [T[n]["nw"] for n in tp]
        ys = [y for n in tp for y in Y.get(n, [])]
        o1 = sum(1 for y in ys if y[0] > 16)
        o2 = sum(1 for y in ys if y[1] > 16)
        m1 = max((y[0] for y in ys), default=0)
        m2 = max((y[1] for y in ys), default=0)
        ch = sum(1 for n in tp if T[n]["cyh"])
        mean = lambda v: f"{sum(v) / len(v):.1f}" if v else "-"
        pct = lambda k: f"{100.0 * k / len(ys):.1f} %" if ys else "-"
        print(f"| {s} | {len(tm)} / {len(tp)} | {mean(wm)} / {mean(wp)} | {max(wm, default=0)} / {max(wp, default=0)} | "
              f"{pct(o1)} / {pct(o2)} of {len(ys)} | {m1} / {m2} | {ch} |")
    # the pace
    print("## pace (ticks a second by 5 s window from the round's start)")
    t0 = T[1]["t"]
    w = collections.Counter(int((r["t"] - t0) // 5) for r in T.values())
    print("| seconds | port ticks/s |")
    print("|---|---|")
    for k in sorted(w):
        if (k + 1) * 5 <= T[last]["t"] - t0:
            print(f"| {5 * k}-{5 * k + 5} | {w[k] / 5:.2f} |")
    if tb_p:
        tt = T[tb_p + 1]["t"]
        k5 = sum(1 for r in T.values() if tt - 5 <= r["t"] < tt)
        print(f"the port's 5 s before T: {k5 / 5:.2f} ticks a second (MAME m2n 20.29); the whole course "
              f"{(last - 1) / (T[last]['t'] - t0):.2f}")
    print("MAME's pace.txt:")
    for line in pace:
        print("    " + line)
    if a.sounds:
        ps = collections.Counter()
        pf = {}
        for f in ev.get("S", []):
            if int(f[0]) >= last:
                continue                # (after the play's last tick: the round's end flow, then the attract)
            c = int(f[1], 16)
            ps[c] += 1
            pf.setdefault(c, int(f[0]))
        mlast = max(cam) if cam else 0
        print(f"## effects asked before the port's last tick {last} (code: MAME count first / port count first; MAME's "
              f"run ends at tick {mlast})")
        for c in sorted(set(ps) | set(msnd)):
            print(f"${c:02X}: {msnd.get(c, 0)} {mfirst.get(c, '-')} / {ps.get(c, 0)} {pf.get(c, '-')}")
        print("port's mus_q writes: " + " ".join(f"{f[0]}:{f[1]}" for f in ev.get("M", []) if int(f[0]) < last))


if __name__ == "__main__":
    main()
