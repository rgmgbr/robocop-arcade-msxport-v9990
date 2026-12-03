#!/usr/bin/env python3
"""tools/v9k/k4i/k4i_log.py (K4i, 2026-12-03): a crowd-gate run's holds by cause and by stretch, the counterfactual's
verdicts, the enemies that never came and the pace, from tools/v9k/k4i/k4i_go.tcl's OUT/k4f_log.txt (and OUT/cf/k4i_cf.txt).

    k4i_log.py OUT [--pace T0 T1 [T0 T1 ...]] [--list]

- A hold: its queue's refusals ("R" lines) from one with wait 0 to the enemy's coming ("H"). Each refusal's cause, from
  the gate's own counts (GWORK, the head's lines): "need" when the counts without the death rooms and the motorcycle's
  room (S2 less FEET) already pass 16 on a line (the head shown in its first frame with everything as it is now),
  "pred" when only the death rooms or the motorcycle's room make them pass 16, "margin" when no line passes 16 and the
  margin (6 for the street's queue, 3 for the others) refused it, "ed" ED-209's room kept ahead (paths s and c).
  A hold's cause is its strongest refusal's (need > pred > ed > margin).
- The counterfactual (OUT/cf): the hold's head let in at its first refusal, the same keys: "over" when a picture then
  passed 16 within the window (the limit needed the hold), "room" when none did.
- Stretches as K4h's tools/v9k/k4h/k4h_holds.py: ED-209's fight while ED_PH is 1-3, else by the camera (camxw) where
  the enemy came: before the cross street (below 560), the cross street (560-999), after it (1000 on).
- Never came: a record taken into a queue ("Q") with no coming ("E") before its round ended: at a stage's end (ED_PH 4),
  at a game over or a restart (the camera back to its start), or still queued at the run's end (listed apart).
"""
import os
import sys

ORDER = ("before", "cross", "after", "fight")
RANK = {"margin": 0, "ed": 1, "pred": 2, "need": 3}


def stretch(cam, ph):
    if ph in (1, 2, 3):
        return "fight"
    return "before" if cam < 560 else "cross" if cam < 1000 else "after"


def cause(q, path, top, n, s2, s3, feet):
    if path in ("s", "c") or s3 == "-":
        return "ed"
    if s2 == "-":
        s2 = s3
    s2 = bytes.fromhex(s2)
    s3 = bytes.fromhex(s3)
    if len(s2) != n or len(s3) != n:
        s2 = s3 = (s3 + bytes(n))[:n]
    fa = [0] * n
    for f in feet.split(","):
        if ":" not in f:
            continue
        ln, d = (int(x) for x in f.split(":"))
        for y in range(ln, ln + 16):
            if top <= y < top + n:
                fa[y - top] += d
    base = max((s2[i] - fa[i]) for i in range(n)) if n else 0
    full = max(s3) if n else 0
    if base >= 17:
        return "need"
    if full >= 17:
        return "pred"
    return "margin"


def main(argv):
    out = argv[1]
    pace = []
    if "--pace" in argv:
        k = argv.index("--pace") + 1
        while k + 1 < len(argv) and not argv[k].startswith("--"):
            pace.append((float(argv[k]), float(argv[k + 1])))
            k += 2
    S, H, R, Q, E = [], [], [], [], []
    for line in open(os.path.join(out, "k4f_log.txt")):
        p = line.split()
        if not p:
            continue
        if p[0] == "S" and "ed" in p:
            i = p.index("q")
            S.append((float(p[1]), int(p[2]), int(p[3]), int(p[4]), [int(x) for x in p[i + 1:i + 4]],
                      int(p[p.index("ed") + 1])))
        elif p[0] == "H":
            H.append((float(p[1]), int(p[2]), int(p[3]), int(p[4])))
        elif p[0] == "R":
            h, s2, s3, feet = (x.strip() for x in line.split("|"))
            h = h.split()
            if any(x != "-" and (len(x) % 2 or any(c not in "0123456789abcdef" for c in x)) for x in (s2, s3)):
                continue                              # (a line cut by a write in the replay: rare)
            R.append((float(h[1]), int(h[2]), int(h[3]), int(h[4]), int(h[5]), int(h[6]), h[7], int(h[8]), int(h[9]),
                      s2, s3, feet))
        elif p[0] in ("Q", "E"):
            (Q if p[0] == "Q" else E).append((float(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])))

    def ph_at(t):
        ph = 0
        for s in S:
            if s[0] > t:
                break
            ph = s[5]
        return ph

    # the holds and their causes
    holds, cur = [], {}
    for t, tick, cam, q, ty, w, path, top, n, s2, s3, feet in R:
        c = cause(q, path, top, n, s2, s3, feet)
        if w == 0 or q not in cur:
            cur[q] = {"t": t, "q": q, "ty": ty, "cam": cam, "rows": 0, "cause": c, "ticks": {}}
            holds.append(cur[q])
        h = cur[q]
        h["rows"] += 1
        h["ticks"][c] = h["ticks"].get(c, 0) + 1
        if RANK[c] > RANK[h["cause"]]:
            h["cause"] = c
    cf = {}
    cfp = os.path.join(out, "cf", "k4i_cf.txt")
    if os.path.exists(cfp):
        for line in open(cfp):
            p = line.split()
            if p and p[0] == "CF":
                cf[round(float(p[1]), 4)] = (p[5], int(p[6]), int(p[7]), int(p[8]), p[9])
    by = {}
    tick_by = {}
    for h in holds:
        v = cf.get(round(h["t"], 4))
        h["cf"] = None if v is None else ("over" if v[3] > 0 else "room") if v[0] == "1" else "miss"
        h["cfmost"] = None if v is None else v[2]
        key = (h["cause"], h["cf"])
        by.setdefault(key, [0, 0])
        by[key][0] += 1
        by[key][1] += h["rows"]
        for c, k in h["ticks"].items():
            tick_by[c] = tick_by.get(c, 0) + k
    print(f"{os.path.basename(out.rstrip('/'))}: {len(holds)} holds, {sum(h['rows'] for h in holds)} refused ticks")
    print("  by cause and counterfactual (holds / refused ticks): " + "; ".join(
        f"{c} {cfv or '-'} {n}/{k}" for (c, cfv), (n, k) in sorted(by.items(), key=lambda x: (-RANK[x[0][0]], str(x[0][1])))))
    print("  refused ticks by cause: " + ", ".join(f"{c} {k}" for c, k in sorted(tick_by.items(), key=lambda x: -RANK[x[0]])))
    if "--list" in argv:
        for h in holds:
            print(f"    hold t {h['t']:.2f} cam {h['cam']} q {h['q']} type ${h['ty']:02X} {h['rows']} ticks {h['cause']} "
                  f"{h['ticks']} cf {h['cf']} most {h['cfmost']}")
    # the stretches (K4h's), by the H lines
    tot = {k: [0, 0] for k in ORDER}
    for t, cam, q, w in H:
        k = stretch(cam, ph_at(t))
        tot[k][0] += 1
        tot[k][1] += w
    print("  holds/ticks by stretch: " + ", ".join(f"{k} {n}/{w}" for k, (n, w) in tot.items())
          + f"; total {sum(n for n, _ in tot.values())}/{sum(w for _, w in tot.values())}")
    # never came: Q without E in its round
    qmap = lambda s: 0 if s == 0 else 1 if s == 1 else 2
    ev = sorted([(t, "Q", tick, cam, qmap(s), r) for t, tick, cam, s, r in Q] +
                [(t, "E", tick, cam, qmap(s), r) for t, tick, cam, s, r in E])
    pend = []
    ends = []
    lastcam = 0
    for t, kind, tick, cam, q, r in ev:
        if cam < lastcam - 200:                       # a new round (a stage's end, a game over or a restart)
            ends.append((t, [(q2, r2, cam2) for _, q2, r2, cam2 in pend]))
            pend = []
        lastcam = cam
        if kind == "Q":
            pend.append((t, q, r & 127, cam))
        else:
            for k, (t2, q2, r2, cam2) in enumerate(pend):
                if q2 == q and r2 == (r & 127):
                    del pend[k]
                    break
    never = sum(len(x) for _, x in ends)
    print(f"  never came (queued when their round ended): {never}" + "".join(
        f"; t {t:.1f}: {len(x)} (queues {[q for q, _, _ in x]}, cameras {[c for _, _, c in x]})" for t, x in ends if x))
    print(f"  still queued at the run's end: {len(pend)} (queues {[q for _, q, _, _ in pend]})")
    # ED-209's phases
    last = None
    for s in S:
        if s[5] != last:
            print(f"    t {s[0]:.1f} camera {s[1]}: ED_PH {s[5]}, queued {s[4]}")
            last = s[5]
    for t0, t1 in pace:
        win = [s for s in S if t0 <= s[0] <= t1]
        if len(win) > 1:
            dt = win[-1][0] - win[0][0]
            print(f"  pace {t0:.0f}-{t1:.0f} s: {(win[-1][2] - win[0][2]) / dt:.2f} pictures, "
                  f"{(win[-1][3] - win[0][3]) / dt:.2f} ticks a second")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
