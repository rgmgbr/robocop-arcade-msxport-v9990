#!/usr/bin/env python3
"""tools/v9k/m2shl/shlstep.py (m2shl, 2026-12-17): two runs' shutter frames matched by the step they show, not by time.

    shlstep.py BASE_PICS AFTER_PICS [--bhead NAME] [--ahead NAME]   (~/.venvs/msxports python)

The brief's rule: each shutter frame shows main's picture for the same step; where main was late, the frame shows its
step on time. Each run's probe.txt (tools/v9k/m2shl/shl_lane.tcl's) gives the shutters: the closings by m2ro5's hits
(m2_rows' frame loop head, before each frame's wait), the openings by the opening's loop heads (--bhead / --ahead, a
comma list: vop1, FAR30's vo_phase, for main's build, map 1's openings too; m2ph1,vop1 for the after's: m2shl's twin on
map 2, FAR30's on map 1); a shutter is a run of hits less than 0.5 s apart, the n-th of a kind paired with the n-th. A dump (tools/v9k/m2dth/dth_lane.tcl's dense series, taken at a V9990 VI's exit) inside a shutter shows the
steps whose frame work ended before it: its step count is the hits before its time, less the first (the shutter's
start). Each after dump inside a shutter is compared (tools/v9k/m2dth2/dthcmp.py's true-raster render) with the base's
dumps of the same shutter (the n-th of its kind in each run) and the same step count:
  equal     one of them shows the same picture
  late      none does, and the base was late there: no base dump with that count, or every one of them taken while
            the base's CPU was inside a frame's work (its wait's return, c_w or o_w, after the last loop-head hit: the
            frame overran the VI, so the VRAM held part of the next step), or less than 0.5 ms after that hit (its last
            commands still running)
  DIFFER    none does and the base was on time: a real difference (listed with its pixels and rows)
One line a shutter, then the totals; exit 1 if any DIFFER."""
import bisect
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools" / "v9k" / "m2dth2"))
import dthcmp as C  # noqa: E402


def probe(d):
    V, S = [], {}
    for ln in open(d / "probe.txt"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "V":
            V.append(float(w[1]))
        elif w[0] == "S" and len(w) > 2:
            S.setdefault(w[1], []).append(float(w[2]))
    return V, S


def runs(hits):
    out, cur = [], []
    for t in hits:
        if cur and t - cur[-1] > 0.5:
            out.append(cur)
            cur = []
        cur.append(t)
    if cur:
        out.append(cur)
    return out


class Run:
    def __init__(self, d, ohead):
        self.d = d
        self.V, S = probe(d)
        oh = sorted(t for h in ohead.split(",") for t in S.get(h, []))
        self.sh = [("close", r) for r in runs(S.get("m2ro5", []))] + [("open", r) for r in runs(oh)]
        self.w = {"close": S.get("c_w", []), "open": sorted(S.get("o_w", []) + S.get("vop1w", []))}
        self.sh.sort(key=lambda x: x[1][0])
        self.ser = C.series(d)
        self.sw = C.switches(d)
        self.dumps = []                     # (time, name, names of its series, index there)
        for tag, names in self.ser.items():
            for k, n in enumerate(names):
                self.dumps.append((C.dtime(d, n), n, names, k))
        self.dumps.sort()

    def where(self, t):
        """(kind, n-th shutter of that kind, steps shown, late) for a dump at t inside a shutter, else None"""
        nk = {"close": 0, "open": 0}
        for kind, r in self.sh:
            i = nk[kind]
            nk[kind] += 1
            if r[0] < t <= r[-1] + 0.02:
                j = bisect.bisect_left(r, t)
                s = j - 1
                ws = self.w[kind]
                k = bisect.bisect_left(ws, t) - 1
                lw = ws[k] if k >= 0 else -1.0
                late = t < r[-1] and (lw > r[j - 1] or t - r[j - 1] < 0.0005)
                return kind, i, max(s, 0), late
        return None


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    bh = argv[argv.index("--bhead") + 1] if "--bhead" in argv else "vop1"
    ah = argv[argv.index("--ahead") + 1] if "--ahead" in argv else "m2ph1,vop1"
    B, A = Run(Path(argv[1]), bh), Run(Path(argv[2]), ah)
    bkey = {}
    for t, n, names, k in B.dumps:
        w = B.where(t)
        if w:
            bkey.setdefault(w[:3], []).append((n, names, k, w[3]))
    cache = {}

    def pic(R, names, k):
        key = (str(R.d), names[k])
        if key not in cache:
            cache[key] = C.render(R.d, names, k, R.sw)[0]
        return cache[key]

    per, bad = {}, 0
    for t, n, names, k in A.dumps:
        w = A.where(t)
        if not w:
            continue
        kind, i, s, alate = w
        st = per.setdefault((kind, i), {"equal": 0, "late": 0, "DIFFER": 0, "alate": 0, "list": [], "t": t})
        if alate:
            st["alate"] += 1
        cand = bkey.get((kind, i, s), [])
        pa = pic(A, names, k)
        best = None
        for bn, bnames, bk, blate in cand:
            pb = pic(B, bnames, bk)
            if pa.shape == pb.shape:
                dif = np.any(pa != pb, axis=-1) if pa.ndim == 3 else (pa != pb)
                px = int(dif.sum())
            else:
                dif, px = None, -1
            if px == 0:
                best = None
                st["equal"] += 1
                break
            if best is None or (px >= 0 and px < best[0]):
                rows = sorted(set(np.nonzero(dif)[0].tolist())) if dif is not None else []
                best = (px, bn, rows, blate)
        else:
            if not cand or all(c[3] for c in cand):
                st["late"] += 1
            else:
                st["DIFFER"] += 1
                bad += 1
                st["list"].append((n, s, best))
    tot = {"equal": 0, "late": 0, "DIFFER": 0}
    for (kind, i), st in sorted(per.items(), key=lambda x: x[1]["t"]):
        print(f"{kind} {i} (after's first dump {st['t']:.3f} s): equal {st['equal']}, base late {st['late']}, "
              f"DIFFER {st['DIFFER']}" + (f" (after mid-frame at {st['alate']} dumps)" if st["alate"] else ""))
        for n, s, best in st["list"][:12]:
            if best:
                px, bn, rows, blate = best
                rr = []
                for r in rows:
                    if rr and r == rr[-1][1] + 1:
                        rr[-1][1] = r
                    else:
                        rr.append([r, r])
                print(f"   {n} step {s}: nearest base {bn} {px} px, rows "
                      + " ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in rr[:8]))
            else:
                print(f"   {n} step {s}: no base dump")
        for k in tot:
            tot[k] += st[k]
    print(f"total: equal {tot['equal']}, base late {tot['late']}, DIFFER {tot['DIFFER']}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
