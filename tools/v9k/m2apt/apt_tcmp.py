#!/usr/bin/env python3
"""tools/v9k/m2apt/apt_tcmp.py (m2apt, 2026-12-18): m2van_tcmp.py's tick-by-tick comparison of two runs of a course
(m2c_log.txt's T lines without their time field), once with every field and once without camxw (the renderer's camera:
the last picture's, which moves with the pictures' timing, not with the logic): the first tick that differs each way, the
fields that differ there, and the records made at another tick (N lines).
Usage: apt_tcmp.py BASE_RUN AFTER_RUN COURSE...   (each RUN/COURSE/m2c_log.txt)"""
import os
import sys

NAMES = "keys x y st aim close camx camxw camy edph vqset vqt exj von vx vhp vnp energy lives cyh nw ne".split()


def load(d):
    T, N = {}, {}
    for ln in open(os.path.join(d, "m2c_log.txt")):
        f = ln.split()
        if not f:
            continue
        if f[0] == "T":
            T[int(f[1])] = f[3:]
        elif f[0] == "N":
            N.setdefault(int(f[2]), int(f[1]))
    return T, N


def main(a, b, ks):
    for k in ks:
        Ta, Na = load(os.path.join(a, k))
        Tb, Nb = load(os.path.join(b, k))
        common = sorted(set(Ta) & set(Tb))
        cw = NAMES.index("camxw")
        out = [f"{k}: ticks A {len(Ta)} B {len(Tb)}"]
        for lab, skip in (("all fields", None), ("without camxw", cw)):
            def key(v):
                return v if skip is None else v[:skip] + v[skip + 1:]
            first = next((t for t in common if key(Ta[t]) != key(Tb[t])), None)
            if first is None:
                out.append(f"  {lab}: equal on all {len(common)} common ticks")
            else:
                fd = [f"{NAMES[i] if i < len(NAMES) else i}: {x} -> {y}" for i, (x, y) in enumerate(zip(Ta[first], Tb[first])) if x != y]
                out.append(f"  {lab}: equal to tick {first - 1}; at {first} " + ", ".join(fd))
        dn = sorted(r for r in set(Na) | set(Nb) if Na.get(r) != Nb.get(r))
        out.append(f"  records made at another tick: {len(dn)}: " + " ".join(f"{r}:{Na.get(r)}->{Nb.get(r)}" for r in dn))
        print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
