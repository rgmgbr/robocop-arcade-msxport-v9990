#!/usr/bin/env python3
"""tools/v9k/cr2/cr2_ana.py (CR2, 2026-12-12): map 1's street backlog, one line of numbers a run of tools/v9k/cr2/cr2_go.tcl.

    cr2_ana.py RUN [RUN ...]

For each run (OUT/k4f_log.txt, k4i_keys.txt, k4i_pics.txt, cr2_log.txt; K4i's tools/v9k/k4i/k4i_log.py for the holds and
the records that never came), by round (a round ends at ED_PH 4, the clear):
- cam_end: the tick and time the camera reaches its end (cam_x 1280, CAM_MAX), the street records waiting then (queued,
  "Q", and not out of their queue, "E"; their record numbers);
- ph1..ph4: the time of ED_PH 1 (its arrival counted), 2 (the fight: the arcade's ed209_spawn), 3 (gone), 4 (the clear),
  with the TIME there; ed: ED_PH 2's tick less the camera's end tick (the arcade's: MAME's, cr2_mame.py);
- after ED-209 gone (CR2W 2): those waiting at ED_PH 3 and apart;
- the pictures: the most sprites a line and those over 16 (k4i_pics.txt); the pace, pictures a second, in the street
  (32-46 s) and in the fight (ED_PH 2 to + 12 s);
- the scroll held (CR2W 3, "C" lines): the ticks held, the holds (runs of ticks one apart at most), the longest, RoboCop's x
  in the view while held (its most and the ticks at the clamp, 240 less 256 = -16 from the right edge, x 224 or more).
"""
import os
import subprocess
import sys

ENEMY = {0x01, 0x02, 0x03, 0x05, 0x1D, 0x2B}     # the characters (cr1_ana.py's); map 1's others: record 0 ($19, a prop), 12
SPN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "build", "rom", "spawn1.bin")  # ($07)

PY = os.path.expanduser("~/.venvs/msxports/bin/python")
K4I = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "k4i", "k4i_log.py")


def rd(run, name):
    p = os.path.join(run, name)
    return open(p).read().split("\n") if os.path.exists(p) else []


def pace(ts, a, b):
    w = [t for t in ts if a <= t < b]
    if len(w) < 2:
        return None
    return (len(w) - 1) / (w[-1] - w[0])


def main(argv):
    b = open(SPN, "rb").read()
    chars = {i for i in range(len(b) // 17) if b[17 * i] in ENEMY}
    for run in argv[1:]:
        name = os.path.basename(run.rstrip("/"))
        S, Q, E = [], [], []
        for ln in rd(run, "k4f_log.txt"):
            p = ln.split()
            if not p:
                continue
            if p[0] == "S" and len(p) > 4:
                S.append((float(p[1]), int(p[4])))
            elif p[0] in ("Q", "E") and len(p) >= 6:
                (Q if p[0] == "Q" else E).append((float(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5]) & 127))
        keys = []
        for ln in rd(run, "k4i_keys.txt"):
            p = ln.split()
            if len(p) == 3:
                keys.append((int(p[0]), int(p[2])))
        PH, C, D = [], [], []
        for ln in rd(run, "cr2_log.txt"):
            p = ln.split()
            if p and p[0] == "D":
                D.append((float(p[1]), int(p[2])))
            if p and p[0] == "PH":
                PH.append((float(p[1]), int(p[2]), int(p[4]), p[5] + ":" + p[6], int(p[7]), int(p[8])))
            elif p and p[0] == "C":
                C.append((float(p[1]), int(p[2]), int(p[4]), int(p[5])))
        pics = []
        for ln in rd(run, "k4i_pics.txt"):
            p = ln.split()
            if len(p) >= 4:
                pics.append((float(p[0]), int(p[2]), int(p[3])))

        def t_of(tick):                                 # the time of a tick (the samples' ticks, linear between)
            best = None
            for t, k in S:
                if k <= tick:
                    best = (t, k)
                elif best:
                    return best[0] + (t - best[0]) * (tick - best[1]) / max(1, k - best[1])
            return best[0] if best else 0.0
        done = os.path.exists(os.path.join(run, "v9r_res.txt"))
        most = max((m for _, m, _ in pics), default=0)
        over = sum(1 for _, m, _ in pics if m > 16)
        print(f"### {name} {'done' if done else 'NOT DONE'}: pictures {len(pics)}, most a line {most}, over 16 {over}")
        # rounds: split at each ED_PH 4 (the clear); the camera's end: the first tick at cam_x >= 1280 after the round's start
        starts, last = [0], None
        for k, c in keys:                               # a new round: the camera back by more than 200 px (the clear's
            if last is not None and c < last - 200:     # restart, a game over)
                starts.append(k)
            last = c
        ends = {}
        for t, tick, ph, *_ in PH:                      # (the round's clear: ED_PH 4)
            if ph == 4:
                ends[max(k for k in starts if k <= tick)] = tick
        ts = [t for t, _, _ in pics]
        for r, k0 in enumerate(starts):
            k1 = starts[r + 1] if r + 1 < len(starts) else 10 ** 9
            ce = next((k for k, c in keys if k > k0 and c >= 1280), None)
            if ce is None:
                continue
            waiting = []
            for t, tick, cam, s, rec in Q:
                if s == 0 and k0 <= tick <= ce and not any(e[3] == 0 and e[4] == rec and tick <= e[1] <= ce for e in E):
                    waiting.append(rec)
            ph = {}
            for t, tick, v, tm, q0, ap in PH:
                if k0 < tick <= k1 and v not in ph:
                    ph[v] = (t, tick, tm, q0, ap)
            line = f"  round {r + 1}: camera's end tick {ce} ({t_of(ce):.1f} s), street records waiting {len(waiting)} {waiting}"
            for v in (1, 2, 3, 4):
                if v in ph:
                    t, tick, tm, q0, ap = ph[v]
                    line += f"; ph{v} {t:.1f} s (TIME {tm}, queue {q0}, apart {ap})"
            if 2 in ph:
                line += f"; ED-209 {ph[2][1] - ce} ticks after the camera's end"
                f0 = ph[2][0]
                pf = pace(ts, f0, f0 + 12)
                line += f"; fight pace {pf:.2f}" if pf else ""
            if r == 0:
                ps = pace(ts, 32, 46)
                line += f"; street pace (32-46 s) {ps:.2f}" if ps else ""
            dth = next((d for d in D if k0 < d[1] <= k1), None)    # ED-209's death (its energy 0): entries from it on
            if dth:
                late = sorted(e[4] for e in E if dth[1] <= e[1] < k1)
                line += f"; ED-209's death {dth[0]:.1f} s, entries from it on {len(late)} {late}"
            elif 3 in ph:
                late = sorted(e[4] for e in E if ph[3][1] <= e[1] < k1)
                line += f"; entries from ED_PH 3 on {len(late)} {late}"
            came = {e[4] for e in E if k0 <= e[1] < k1}
            nev = sorted(chars - came)
            how = "cleared" if k0 in ends else ("the run's end" if k1 == 10 ** 9 else "a game over or restart")
            line += f"; round over by {how}; never came {len(nev)} {nev}"
            print(line)
        if C:
            ticks = sorted(set(k for _, k, _, _ in C))
            runs, cur = [], [ticks[0]]
            for k in ticks[1:]:
                if k - cur[-1] <= 1:
                    cur.append(k)
                else:
                    runs.append(cur)
                    cur = [k]
            runs.append(cur)
            lens = sorted((len(x) for x in runs), reverse=True)
            edge = sum(1 for _, _, rv, _ in C if rv >= 224)
            print(f"  scroll held: {len(ticks)} ticks in {len(runs)} holds, longest {lens[0]} ({t_of(runs[0][0]):.1f} s on), "
                  f"5 longest {lens[:5]}; RoboCop in the view at x {min(rv for _, _, rv, _ in C)}-"
                  f"{max(rv for _, _, rv, _ in C)}, at 224 or more in {edge} of {len(C)} held ticks")
        out = subprocess.run([PY, "-I", K4I, run], capture_output=True, text=True).stdout
        for ln in out.split("\n"):
            if "holds/ticks" in ln or "never came" in ln or "still queued" in ln:
                print("  " + ln.strip()[:240])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
