#!/usr/bin/env python3
"""tools/v9k/cr4/cr4_win.py (CR4, 2026-12-12): map 1's crowd on the window, a run of tools/v9k/cr2/cr2_go.tcl's courses
with pictures logged (OUT/k4m_pics.txt, OUT/k4i_keys.txt), by stretch of the camera c = camxw = cam_x + 256 (the
round's first pass only): "before", c under 560 (cam_x under 304, the street's first part, msx/v9k/v9gate.asm G_CR4X's
stretch); "cross", c 560 to 1000; "after", c 1000 on. (CR5's correction: "before" here is not tools/v9k/cr1/cr1_ana.py's
"before the cross street", cam_x under 560, camxw under 816; CR4's 2.68 enemies "before" is this file's c under 560,
cr1_ana.py's 2.13 against the arcade's 3.76 is camxw under 816.)

    cr4_win.py RUN [RUN ...]

For each stretch: the pictures, the mean count of enemies on the window (cr1_ana.py's ENEMY types) and the share of the
pictures with 0, 1, 2, 3 and 4 or more street walkers ($2B, $01, $1D) at once; the opening (the round's first 30 ticks,
its first group as the arcade's) apart from the stretch before the cross street.
"""
import sys

ENEMY = {0x01, 0x02, 0x03, 0x05, 0x1D, 0x2B}
WALK = {0x01, 0x1D, 0x2B}
OPEN = 30


def run1(run):
    cam = {}
    for ln in open(run + "/k4i_keys.txt"):
        p = ln.split()
        if len(p) == 3:
            cam[int(p[0])] = int(p[2]) + 256
    st = {}
    last, t0 = 0, None
    for ln in open(run + "/k4m_pics.txt"):
        f = ln.rstrip("\n").split(" | ")
        h = f[0].split()
        tick = int(h[2])
        ty = [int(v) for v in f[4].split(",") if v]
        c = cam.get(tick)
        if c is not None and c < last - 200:
            break                                   # the round's first pass only
        if c is None:
            continue
        last = c
        if t0 is None:
            t0 = tick
        k = "opening" if tick - t0 < OPEN else "before" if c < 560 else "cross" if c < 1000 else "after"
        s = st.setdefault(k, [0, 0, [0] * 5])
        s[0] += 1
        s[1] += sum(1 for v in ty if v in ENEMY)
        s[2][min(4, sum(1 for v in ty if v in WALK))] += 1
    print(run.rstrip("/").split("/")[-2] + "/" + run.rstrip("/").split("/")[-1])
    for k in ("opening", "before", "cross", "after"):
        if k in st:
            n, e, w = st[k]
            print(f"  {k:8s} {n:5d} pictures, mean {e / n:.2f}; walkers 0-4+: " + " ".join(f"{100 * v / n:4.1f}%" for v in w))


if __name__ == "__main__":
    for r in sys.argv[1:]:
        run1(r)
