#!/usr/bin/env python3
"""tools/v9k/m2shl/shlpieces.py (m2shl, 2026-12-17): the pieces of map 2's shutter frames from a probe file.

    shlpieces.py PROBE.txt [--frames] [--ohead NAME]

PROBE.txt: tools/v9k/m2shl/shl_lane.tcl's probe file: "V t" (the V9990's VIs), "I t" / "J t" (each outermost
interrupt's entry and return), "S name t" (the probed sites: m2brn's m2ro5 and vop1, the frame loops' heads before each
frame's wait, and shl_probe.tcl's c_* (closing: m2_rows, m2_shut, m2_go in FAR34) and o_* (opening: vo_phase, vo_copy,
vo_go in FAR30)). A shutter is a run of loop-head hits less than 0.5 s apart; a frame's work runs from the frame wait's
return (c_w, o_w) to the next loop-head hit, its load from the VI before that hit (brnload.py's). Each frame's load is
split into:
  lat    the VI to the wait's return (the VI's interrupts and the poll's latency)
  int    the interrupts' time inside the work (the outermost entries to their returns)
  dl     the window lines' own commands, CPU and register writes (D's LMMV 256 x 1 at a closing, the LMMM 256 x 1 from
         C at an opening), interrupts out
  dlw    the CPU's waits for the V9990 in them (CE polled: at a closing before the command, the engine still busy with
         the last; at an opening also after it, vo_go's own wait)
  walk   the sprites' list walked, the sprites' commands' CPU (their set-up and register writes) included
  sw     the CPU's waits for the V9990 in the sprites' commands
  n      the sprites' commands, it the list's entries walked
--ohead: the opening's loop head (default vop1, FAR30's vo_phase; m2ph1 for m2shl's twin, whose commands are not
waited for after their writes: no wait is counted there).
"""
import bisect
import sys


def load(path):
    V, I, S = [], [], []
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == "V":
            V.append(float(p[1]))
        elif p[0] == "I":
            I.append(("I", float(p[1])))
        elif p[0] == "J":
            I.append(("J", float(p[1])))
        elif p[0] == "S" and len(p) >= 3:
            S.append((p[1], float(p[2])))
    iv, t0 = [], None
    for k, t in I:
        if k == "I":
            t0 = t
        elif t0 is not None:
            iv.append((t0, t))
            t0 = None
    return V, iv, S


class Ints:
    def __init__(self, iv):
        self.iv = iv
        self.st = [a for a, b in iv]

    def within(self, a, b):
        """the interrupts' time inside [a, b]"""
        if b <= a:
            return 0.0
        k = max(bisect.bisect_right(self.st, a) - 1, 0)
        s = 0.0
        while k < len(self.iv) and self.iv[k][0] < b:
            x, y = self.iv[k]
            s += max(0.0, min(y, b) - max(x, a))
            k += 1
        return s


def blocks(S, head):
    hits = [t for n, t in S if n == head]
    runs, cur = [], []
    for t in hits:
        if cur and t - cur[-1] > 0.5:
            runs.append(cur)
            cur = []
        cur.append(t)
    if cur:
        runs.append(cur)
    return runs


def frames(V, ints, S, run, kind, post=True):
    """one dict a frame of a shutter (the hits run[j-1] .. run[j])"""
    p = "c_" if kind == "close" else "o_"
    sites = [(n, t) for n, t in S if n.startswith(p) and run[0] <= t <= run[-1]]
    out = []
    for j in range(1, len(run)):
        a, b = run[j - 1], run[j]
        ev = [(n, t) for n, t in sites if a < t < b]
        w = next((t for n, t in ev if n == p + "w"), None)
        if w is None:
            continue
        vi = bisect.bisect_right(V, b) - 1
        vw = bisect.bisect_right(V, w) - 1
        f = {"t": b, "load": (b - V[vi]) * 1e3, "late": vi - (bisect.bisect_right(V, a) - 1),
             "lat": (w - V[vw]) * 1e3, "int": ints.within(w, b) * 1e3, "dl": 0.0, "dlw": 0.0, "walk": 0.0,
             "sw": 0.0, "n": 0, "it": 0, "lines": 0}
        line_s = p + ("sh" if kind == "close" else "cp")
        line_e = p + "sl"
        # the segments: a line's command (line_s .. line_e), then its walk (line_e .. the next line_s or b)
        marks = [(n, t) for n, t in ev if n in (line_s, line_e)] + [("end", b)]
        go = None
        for k in range(len(marks) - 1):
            n, t = marks[k]
            t2 = marks[k + 1][1]
            seg = [(m, u) for m, u in ev if t <= u < t2]
            waits, cmds, its = 0.0, 0, 0
            # the CE waits: c_go -> c_ce (before a command); at an opening also o_ce -> the next site (vo_go's own
            # wait after its writes: the command's run, less ~21 writes)
            for i, (m, u) in enumerate(seg):
                if m == p + "go":
                    go = u
                elif m == p + "ce" and go is not None:
                    waits += (u - go) - ints.within(go, u)
                    cmds += 1
                    go = None
                    if kind == "open" and post:
                        nx = seg[i + 1][1] if i + 1 < len(seg) else t2
                        waits += max(0.0, (nx - u) - ints.within(u, nx) - 21 * 1.92e-6)
                elif m == p + "it":
                    its += 1
            dur = (t2 - t) - ints.within(t, t2)
            if n == line_s:
                f["lines"] += 1
                f["dl"] += (dur - waits) * 1e3
                f["dlw"] += waits * 1e3
            else:
                f["walk"] += (dur - waits) * 1e3
                f["sw"] += waits * 1e3
                f["n"] += cmds
                f["it"] += its
        out.append(f)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    V, iv, S = load(argv[1])
    ints = Ints(iv)
    show = "--frames" in argv
    ohead = argv[argv.index("--ohead") + 1] if "--ohead" in argv else "vop1"
    keys = ["load", "lat", "int", "dl", "dlw", "walk", "sw"]
    for head, kind in (("m2ro5", "close"), (ohead, "open")):
        for run in blocks(S, head):
            fr = frames(V, ints, S, run, kind, ohead == "vop1")
            if not fr:
                continue
            late = sum(1 for f in fr if f["late"] > 1)
            print(f"{kind} {run[0]:.3f} s: {len(fr)} frames, {late} late; per frame mean / max (ms):")
            print("  " + "  ".join(f"{k} {sum(f[k] for f in fr) / len(fr):.2f}/{max(f[k] for f in fr):.2f}"
                                   for k in keys)
                  + f"  n {sum(f['n'] for f in fr) / len(fr):.1f}/{max(f['n'] for f in fr)}"
                  + f"  it {sum(f['it'] for f in fr) / len(fr):.0f}/{max(f['it'] for f in fr)}")
            hv = max(fr, key=lambda f: f["load"])
            print("  heaviest " + " ".join(f"{k} {hv[k]:.2f}" for k in keys)
                  + f" n {hv['n']} it {hv['it']} lines {hv['lines']} at {hv['t']:.3f}")
            if show:
                for f in fr:
                    print("   %8.3f %s" % (f["t"], " ".join(f"{k} {f[k]:5.2f}" for k in keys))
                          + f" n {f['n']:2d} it {f['it']:3d} l {f['lines']} late {f['late']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
