#!/usr/bin/env python3
"""tools/v9k/m2dor/dor_ana.py (m2dor, 2026-12-18): map 2's doorway thugs ($01 whose first action is FFh) on the port, from
tools/v9k/m2dor/dor_probe.tcl's dor_probe.txt and tools/v9k/m2apt/apt_probe.tcl's apt_probe.txt, beside MAME's for the
same record (a trace.txt of tools/mamewalk.lua: build/v9k/mame2/m2n or m2q).

Usage: dor_ana.py [--mame TRACE] [--labels FILE] COURSE_DIR...

For each doorway record: due (its read: the probe's tick n, the arcade's camera x and the port's cam_y), made (n, the
camera), its door (x, y) and where the door was on the view then (x - camera x; y - cam_y - 36: the window's line of its
feet, 0-211 on the window), the first picture that shows it (n, its x and window line then), the pictures that show it,
and its end (n, the writer of en_on's 0 by label, its place on the view). MAME's: its spawn tick, the tick it first is
drawn (out of its door), its x - the camera's x and y - the camera's y - 36 then, and its end."""
import argparse
import bisect
import re
import sys
from pathlib import Path

DOOR = (2, 10, 11, 12, 24, 25, 28, 29, 38, 39, 40, 41)


def mame(trace):
    """record -> dict(spawn, out, outx, outy, gone, place)"""
    if not trace:
        return {}
    slot_rec, life = {}, {}
    for ln in Path(trace).open():
        if not ln.startswith('T '):
            continue
        parts = ln.rstrip('\n').split(' | ')
        t = int(parts[0].split()[1])
        cam = parts[1].split()
        cx, cy = int(cam[1]), int(cam[2])
        objs, ev = {}, ''
        for sec in parts[2:]:
            if sec.startswith('O '):
                for o in sec[2:].split(';'):
                    f = o.split()
                    if len(f) >= 14:
                        objs[int(f[0])] = f
            elif sec.startswith('E '):
                ev = sec[2:]
        for m in re.finditer(r'\+(\d+):([0-9a-f]+)\.(\d+)@(-?\d+),(-?\d+)/rec(\d+)', ev):
            slot_rec[int(m.group(1))] = int(m.group(6))
        for s, r in list(slot_rec.items()):
            f = objs.get(s)
            if f is None:
                if r in life and life[r].get('gone') is None:
                    life[r]['gone'] = t
                del slot_rec[s]
                continue
            if r not in DOOR:
                continue
            x, y, act, drawn = int(f[3]), int(f[4]), f[5], f[13]
            d = life.setdefault(r, dict(spawn=t, door=(x, y), spcam=(cx, cy), out=None, gone=None))
            if d['out'] is None and drawn == '1':
                d.update(out=t, outx=x - cx, outy=y - cy - 36, outcam=(cx, cy))
            d['last'] = (t, x - cx, y - cy - 36)
    return life


def labels(p):
    L = []
    if p:
        for ln in Path(p).read_text().splitlines():
            m = re.match(r'(\w+):\s+equ \$([0-9a-fA-F]+)', ln)
            if m:
                L.append((int(m.group(2), 16), m.group(1)))
    L.sort()
    return L


def lab(L, pc):
    if not L:
        return f"{pc:04X}"
    i = bisect.bisect_right([a for a, _ in L], pc) - 1
    if i < 0:
        return f"{pc:04X}"
    a, n = L[i]
    return f"{n}+{pc - a}" if pc != a else n


def course(d, M, L):
    d = Path(d)
    R, C = {}, {}
    ap = d / 'apt_probe.txt'
    if ap.exists():
        for ln in ap.read_text().splitlines():
            f = ln.split()
            if f and f[0] == 'R':
                R.setdefault(int(f[3]), (int(f[1]), int(f[4]) + 256))
    made, S, V, G, Z = {}, {}, {}, {}, {}
    for ln in (d / 'dor_probe.txt').read_text().splitlines():
        f = ln.split()
        if not f:
            continue
        k = f[0]
        if k == 'M':
            r = int(f[4])
            made.setdefault(r, dict(n=int(f[1]), slot=int(f[5]), x=int(f[7]), y=int(f[8]), tk=int(f[10]),
                                    cx=int(f[11]), cy=int(f[12])))
        elif k == 'S':
            r = int(f[2])
            if f[4] != '-':
                S.setdefault(r, []).append((int(f[1]), int(f[4]), int(f[8]), int(f[9]), int(f[10]), int(f[11])))
            else:
                S.setdefault(r, []).append((int(f[1]), None, None, None, int(f[10]), int(f[11])))
        elif k == 'V':
            V.setdefault(int(f[4]), []).append(int(f[1]))
        elif k == 'G':
            G.setdefault(int(f[2]), (int(f[1]), int(f[3], 16)))
        elif k == 'Z':
            Z.setdefault(int(f[2]), (int(f[1]), int(f[3]), int(f[4]), int(f[5])))
    out = []
    for r in DOOR:
        mm = M.get(r)
        ms = ""
        if mm:
            ms = (f"MAME spawn {mm['spawn']} out {mm['out']} at view x {mm.get('outx')} line {mm.get('outy')}"
                  f" gone {mm['gone']}")
        if r not in made:
            due = R.get(r)
            ds = f"due {due[0]} cam {due[1]}" if due else "not due"
            out.append(f"rec {r:2d}: {ds}; never made | {ms}")
            continue
        m = made[r]
        due = R.get(r)
        ds = f"due {due[0]:4d} cam {due[1]:4d}" if due else "due    -         "
        dx = m['x'] - m['cx']
        dl = m['y'] - m['cy'] - 36
        inview = 0 <= dx < 256 and 0 <= dl < 212 + 48
        s = (f"rec {r:2d}: {ds} made {m['n']:4d} (+{m['n'] - due[0] if due else 0:3d}) cam ({m['cx']},{m['cy']}) door "
             f"({m['x']},{m['y']}) on view ({dx},{dl}) {'in' if inview else 'OUT'}")
        v = V.get(r)
        z = Z.get(r)
        if v:
            n1 = v[0]
            st = [e for e in S.get(r, []) if e[0] <= n1 and e[1] is not None]
            if st:
                e = st[-1]
                s += f"; seen from {n1} at ({e[2] - e[4]},{e[3] - e[5] - 36})"
            else:
                s += f"; seen from {n1}"
            if z:
                s += f", {z[1]} pictures"
        else:
            s += "; NEVER SEEN"
        g = G.get(r)
        st = [e for e in S.get(r, []) if e[1] is not None]
        if g:
            last = st[-1] if st else None
            ls = f" at ({last[2] - last[4]},{last[3] - last[5] - 36}) act {last[1]}" if last else ""
            s += f"; ends {g[0]} by {lab(L, g[1])}{ls}"
        elif z:
            s += f"; tracked to {z[0]}"
        out.append(s + " | " + ms)
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--mame')
    ap.add_argument('--labels')
    ap.add_argument('dirs', nargs='+')
    a = ap.parse_args(argv[1:])
    M = mame(a.mame)
    L = labels(a.labels)
    for d in a.dirs:
        print(f"== {d}")
        for ln in course(d, M, L):
            print(ln)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
