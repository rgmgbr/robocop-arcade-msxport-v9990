#!/usr/bin/env python3
"""tools/v9k/cr1/cr1_ana.py (CR1, 2026-12-12): map 1's crowd, the port against the arcade, from tools/v9k/cr1/cr1_go.tcl's
runs and tools/mamewalk.lua's trace on the same keys.

    cr1_ana.py window RUN MAMEDIR [MAXTICK]   the enemies on the window per tick, port and arcade, by stretch
    cr1_ana.py holds RUN [RUN ...]            each refusal's line and its prediction's parts against the pictures after it

window: the port's enemies are the objects of each picture (OUT/k4m_pics.txt: OBJI's types) of the types below, the
arcade's the trace's objects (the O field) of those types with their x on the 256 columns the camera shows (cam .. cam +
255, the trace's cam being the port's cam_x + 256), compared tick by tick (the port's tick k is MAME's tick k) over the
round's first pass, until the two cameras part by more than 8 pixels; stretches by the camera as K4h's.
holds: a refusal's line is the first of its span whose final count reaches 17 less the queue's margin; its parts there
(the head's room, the last picture's counts, less its enemies' entries, the live enemies' rooms, the motorcycle ahead)
and the most the pictures after it showed on that line until its queue's next entry: the surplus is the prediction less
the head's room less that most.
"""
import re
import sys
from collections import defaultdict

ENEMY = {0x01, 0x02, 0x1D, 0x2B, 0x05, 0x03}
ORDER = ("before", "cross", "after", "fight")
MARGIN = {0: 6}                         # test ROM 39's (CR1's builds: 3, --margin-w 3)
MARGIN_O = 3


def stretch(cam):                       # MAME's camera (the port's cam_x + 256)
    if cam >= 1536:
        return "fight"
    c = cam - 256
    return "before" if c < 560 else "cross" if c < 1000 else "after"


def counts(h):
    s, out = 0, []
    for i in range(0, len(h), 2):
        s = (s + int(h[i:i + 2], 16)) & 255
        out.append(s if s < 128 else s - 256)
    return out


def pics(run):
    out = []
    for ln in open(run + "/k4m_pics.txt"):
        f = ln.rstrip("\n").split(" | ")
        h = f[0].split()
        out.append((float(h[1]), int(h[2]), bytes.fromhex(f[1]), [int(v) for v in f[4].split(",") if v]))
    return out


def window(run, mdir, maxt=10 ** 9):
    pcam = {}
    for ln in open(run + "/k4i_keys.txt"):
        p = ln.split()
        if len(p) == 3:
            pcam[int(p[0])] = int(p[2]) + 256
    port = {}
    last = 0
    for t, tick, lc, ty in pics(run):
        c = pcam.get(tick)
        if c is not None and c < last - 200:
            break
        if c is not None:
            last = c
        port[tick] = sum(1 for v in ty if v in ENEMY)
    arc, mcam = {}, {}
    for ln in open(mdir + "/trace.txt"):
        if not ln.startswith("T "):
            continue
        tick = int(ln.split()[1])
        if tick > maxt:
            break
        m = re.search(r"\| cam (\d+) ", ln)
        cam = int(m.group(1)) if m else 0
        mcam[tick] = cam
        o = ln.split(" | O ")[1].split(" | ")[0]
        n = 0
        for e in o.split(";"):
            v = e.split()
            if len(v) < 5:
                continue
            typ, x = int(v[1], 16), int(v[3])
            if typ in ENEMY and 0 <= x - cam < 256:
                n += 1
        arc[tick] = n
    part = next((t for t in sorted(mcam) if t in pcam and abs(mcam[t] - pcam[t]) > 8), None)
    st = {k: [0, 0, 0, 0] for k in ORDER}   # ticks, port sum, arcade sum, ticks with fewer
    for tick in sorted(port):
        if tick not in arc or (part is not None and tick >= part) or tick > maxt:
            continue
        k = stretch(mcam[tick])
        st[k][0] += 1
        st[k][1] += port[tick]
        st[k][2] += arc[tick]
        st[k][3] += port[tick] < arc[tick]
    print(f"{run.rstrip('/').split('/')[-1]} vs {mdir.rstrip('/').split('/')[-1]}: the cameras part at tick {part}")
    for k in ORDER:
        n, ps, a, f = st[k]
        if n:
            print(f"  {k}: {n} ticks; on the window the arcade {a / n:.2f} enemies, the port {ps / n:.2f}; "
                  f"ticks with fewer {100 * f / n:.0f} %")
    n = sum(v[0] for v in st.values())
    if n:
        print(f"  all: {n} ticks; the arcade {sum(v[2] for v in st.values()) / n:.2f}, the port "
              f"{sum(v[1] for v in st.values()) / n:.2f}; fewer {100 * sum(v[3] for v in st.values()) / n:.0f} %")


def holds(run):
    pl = pics(run)
    ents = defaultdict(list)
    for ln in open(run + "/k4f_log.txt"):
        p = ln.split()
        if p and p[0] == "E":
            ents[int(p[4])].append(int(p[2]))
    rows = []
    for ln in open(run + "/cr1_parts.txt"):
        f = ln.rstrip("\n").split(" | ")
        h = f[0].split()
        tick, q, ty, top, n, v = int(h[2]), int(h[4]), int(h[5]), int(h[6]), int(h[7]), h[8]
        if v != "n":
            continue
        nf = 7 if len(f) > 7 else 6     # (CR1's builds: a snapshot after g_robo)
        s = [counts(x) for x in f[1:nf]]
        land = f[nf] if len(f) > nf else ""
        if nf == 7:                     # RoboCop's part counted with the picture's
            s = [s[0], s[1], s[3], s[4], s[5]]
        lim = 17 - MARGIN.get(q, MARGIN_O)
        i = next((i for i in range(n) if s[4][i] >= lim), None)
        if i is None:
            continue
        line = top + i
        head = s[0][i]
        lines, sub, live, ahead = s[1][i] - s[0][i], s[2][i] - s[1][i], s[3][i] - s[2][i], s[4][i] - s[3][i]
        slot_q = q if q < 2 else None
        nxt = min([e for qq, es in ents.items() if (qq == q or (q == 2 and qq >= 2)) for e in es if e > tick],
                  default=1 << 30)
        shown = [lc[line] for t, tk, lc, ty_ in pl if tick < tk <= nxt and 0 <= line < 212]
        most = max(shown) if shown else None
        rows.append((tick, q, ty, line, s[4][i], head, lines, sub, live, ahead, land, most, nxt))
    by = defaultdict(list)
    for r in rows:
        by[r[1]].append(r)
    print(f"{run.rstrip('/').split('/')[-1]}: refusals {len(rows)}")
    for q in sorted(by):
        rs = by[q]
        sur = [r[4] - r[5] - r[11] for r in rs if r[11] is not None]
        print(f"  queue {q}: {len(rs)} refusals; mean on the refusing line: final {sum(r[4] for r in rs) / len(rs):.1f} = "
              f"head {sum(r[5] for r in rs) / len(rs):.1f} + picture {sum(r[6] for r in rs) / len(rs):.1f} "
              f"{sum(r[7] for r in rs) / len(rs):+.1f} (its enemies) + live rooms {sum(r[8] for r in rs) / len(rs):.1f} "
              f"+ bike ahead {sum(r[9] for r in rs) / len(rs):.1f}; with landings {sum(1 for r in rs if r[10])}; "
              f"shown after (most) {sum(r[11] for r in rs if r[11] is not None) / max(1, len(sur)):.1f}; "
              f"surplus mean {sum(sur) / max(1, len(sur)):.1f}, min {min(sur, default=0)}, max {max(sur, default=0)}")
        hist = defaultdict(int)
        for r in rs:
            hist[r[3] // 8 * 8] += 1
        print("    lines (8-line bins: refusals): " + " ".join(f"{k}:{v}" for k, v in sorted(hist.items())))
    return rows


if __name__ == "__main__":
    if "--margin-w" in sys.argv:
        i = sys.argv.index("--margin-w")
        MARGIN[0] = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    if sys.argv[1] == "window":
        window(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9)
    else:
        for r in sys.argv[2:]:
            holds(r)
