#!/usr/bin/env python3
"""tools/v9k/k4f/k4f_log.py (K4f, 2026-12-02): the summary of a crowd-gate run's OUT/k4f_log.txt (tools/v9k/k4f/k4f_go.tcl).

usage: k4f_log.py OUT [T0 T1]   (T0-T1: the seconds of the pace's window; default the walk's 40-60)

Prints the holds (an enemy that waited for room: its queue and its wait in ticks), the pictures with a line over 16
(the line, its count, the objects on it: class, id, type), the objects rule (c) took out (by class), the pace (pictures
and logic ticks a second in the window) and the samples' interrupt mode and stack pointer.
"""
import os
import sys


def objects_on_line(objt: bytes, obji: bytes, sat: bytes, line: int, types: dict, nobj: int = 32) -> list:
    """The objects with a table entry on LINE: (class, id, type or None)."""
    nsat = len(sat) // 4
    firsts = []
    for c in range(min(nobj, 32)):
        first, cls = objt[2 * c], objt[2 * c + 1]
        firsts.append((first, cls, obji[2 * c] | obji[2 * c + 1] << 8))
    out = []
    for k, (first, cls, oid) in enumerate(firsts):
        end = firsts[k + 1][0] if k + 1 < len(firsts) else nsat
        n = 0
        for e in range(first, min(end, nsat)):
            y = (sat[4 * e] + 1) & 255
            if y >= 241:
                y -= 256
            elif y > 211:
                continue
            if y <= line <= y + 15:
                n += 1
        if n:
            out.append((cls, oid, types.get(oid) if cls == 1 else None, n))
    return out


def main() -> int:
    out = sys.argv[1]
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (40.0, 60.0)
    holds, overs, leaves, samples = [], [], [], []
    with open(os.path.join(out, "k4f_log.txt")) as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            if p[0] == "H":
                holds.append((float(p[1]), int(p[2]), int(p[3]), int(p[4])))
            elif p[0] == "O":
                head, objt, obji, sat = line.split("|")[:4]
                h = head.split()
                types = {}
                if len(line.split("|")) > 4:
                    for kv in line.split("|")[4].split():
                        k, v = kv.split(":")
                        types[int(k, 16)] = int(v, 16)
                nobj = int(h[5]) if len(h) > 5 else 32
                overs.append((float(h[1]), int(h[2]), int(h[3]), int(h[4]),
                              objects_on_line(bytes.fromhex(objt.strip()), bytes.fromhex(obji.strip()),
                                              bytes.fromhex(sat.strip()), int(h[3]), types, nobj)))
            elif p[0] == "L":
                leaves.append((float(p[1]), int(p[2]), int(p[3]), int(p[4])))
            elif p[0] == "S":
                samples.append((float(p[1]), int(p[2]), int(p[3]), int(p[4]), p[6], p[8], [int(x) for x in p[10:13]],
                                int(p[14]), int(p[15])))
    print(f"holds: {len(holds)}" + (f"; waits (ticks): {sorted(h[3] for h in holds)}; mean "
                                    f"{sum(h[3] for h in holds) / len(holds):.1f}, max {max(h[3] for h in holds)}"
                                    if holds else ""))
    for t, cam, q, w in holds:
        print(f"  H t {t:.2f} camera {cam} queue {q} waited {w} ticks ({w / 28.72:.2f} s)")
    print(f"pictures with a line over 16: {len(overs)}")
    for t, cam, ln, n, objs in overs[:40]:
        desc = ", ".join(f"c{c}" + (f" ${ty:02X}" if ty is not None else f" {oid:04X}") + f" x{k}" for c, oid, ty, k in objs)
        if len(objs) and sum(o[3] for o in objs) != n:
            desc += f" (HUD and others: {n - sum(o[3] for o in objs)})"
        print(f"  O t {t:.2f} camera {cam} line {ln}: {n} sprites; objects: {desc}")
    print(f"objects taken out by (c): {len(leaves)}; by class: "
          f"{ {c: sum(1 for l in leaves if (l[3] & 63) == c) for c in sorted(set(l[3] & 63 for l in leaves))} }")
    chars = [l for l in leaves if (l[3] & 63) == 1]
    print(f"characters left out: {len(chars)}")
    if samples:
        win = [s for s in samples if t0 <= s[0] <= t1]
        if len(win) > 1:
            dt = win[-1][0] - win[0][0]
            print(f"pace {t0:.0f}-{t1:.0f} s: {(win[-1][2] - win[0][2]) / dt:.2f} pictures and "
                  f"{(win[-1][3] - win[0][3]) / dt:.2f} ticks a second")
        last = samples[-1]
        print(f"last sample t {last[0]}: camera {last[1]}, pictures {last[2]}, ticks {last[3]}, IM {last[4]}, "
              f"SP {last[5]}; gate holds {last[6][0]}, ticks waited {last[6][1]}, longest {last[6][2]}; "
              f"sprite-lines over 16 {last[7]}, most on a line {last[8]}")
        ims = sorted(set(s[4] for s in samples if s[0] >= 12))
        sps = [int(s[5], 16) for s in samples if s[0] >= 12]
        print(f"from 12 s: IM {ims}, SP {min(sps):04X}-{max(sps):04X}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
