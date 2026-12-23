#!/usr/bin/env python3
"""othits.py: how map 7's objects are hit, punched and touched: the arcade's numbers by type, the port's record of its map 7
beside them (msx/far6.asm ty_m7: the dome robot alone), and what MAME's runs show; then the boxes of $25, $27 and $28 by frame,
and every hit $25 and $27 took with the shot's place against them (sections c and j of step ot1's survey; 2026-12-23).

    othits.py RUN [RUN ...]

oc1's ochits.py with round 9's types."""
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import otcom as O  # noqa: E402

J = O.J
H8 = O.oc1("ochits")
H8.TYPES = (0x01, 0x02, 0x11, 0x17, 0x18, 0x1C, 0x1D, 0x1E, 0x1F, 0x25, 0x26, 0x27, 0x28)


def records():
    m = re.search(r"\nty_m7:(.*?)(?=\nty_|\n\n\w)", (J.REPO / "msx" / "far6.asm").read_text(), re.S)
    return sorted({int(a, 16) for a in re.findall(r"^\s+db 0([0-9A-F]{2})h, \d", m[1], re.M)}) if m else []


H8.records = records


def frames(p, table, t):
    """{frame: boxes} until the list ends"""
    out = {}
    for f in range(1, 12):
        try:
            b = H8.H.boxes(p, table, t, f)
        except struct.error:
            b = None
        if b is None:
            break
        out[f] = b
    return out


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    H8.main(argv)
    p = J.prog()
    print("the hit boxes ($D334) and the touch boxes ($CCD0) by frame (dx mirrored by the facing, dy, half width, half height):")
    for t in (0x25, 0x26, 0x27, 0x28):
        for table, what in ((0xD334, "hit"), (0xCCD0, "touch")):
            by = defaultdict(list)
            for f, b in frames(p, table, t).items():
                by[tuple(b)].append(f)
            print(f"  ${t:02X} {what}: " + "; ".join(f"frames {v}: {list(k)}" for k, v in by.items()))
    for name in argv[1:]:
        run = J.Run(name)
        T = sorted(run.trace)
        rows, prev = [], {}
        shots = {}
        for ln in open(run.dir / "trace.txt"):
            if ln.startswith("T "):
                m = re.search(r"\| H (.*?) \| C", ln)
                shots[int(ln.split()[1])] = [tuple(map(int, e.split()[1:3])) for e in (m[1].split(";") if m else []) if len(e.split()) > 2]
        for t in T:
            tr = run.trace[t]
            cur = {}
            for s, o in tr["objs"].items():
                if o["type"] in (0x25, 0x27):
                    cur[s] = o
                    a = prev.get(s)
                    if a and o["energy"] < a["energy"]:
                        near = sorted(((abs(x - o["x"]) + abs(y - o["y"] + 60), x - o["x"], y - o["y"]) for x, y in shots.get(t - 1, []) if abs(x - o["x"]) < 80))[:1]
                        rows.append((t, o["type"], a["energy"], o["energy"], near[0][1:] if near else None, tr["wp"], tr["aim"], o["frame"], int(o["act"], 16)))
            prev = cur
        by = Counter((r[1], r[2] - r[3], r[5]) for r in rows)
        aims = Counter((r[1], r[6]) for r in rows)
        print(f"{name}: hits of $25 and $27 (type, loss, weapon: times): {dict(by)}; his aim then (type, aim: times): {dict(aims)}")
        print("   (tick, type, energy before, after, the shot before it dx dy, weapon, aim, frame, action):", rows[:6], "..." if len(rows) > 6 else "")


if __name__ == "__main__":
    main(sys.argv)
