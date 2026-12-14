#!/usr/bin/env python3
"""tools/v9k/m2k5/m2k5_pictime.py (m2k5, 2026-12-13): does each picture-close dump show its own picture?
    m2k5_pictime.py DUMPDIR      (python3; DUMPDIR: a lane's folder from tools/v9k/m2k5/m2k5_lanepic.tcl)
For each "spk" or "sfl" line of m2k_dumps.txt (the picture's close at tick n, time t) and its dump's .v9 (the capture's
time): the next picture's close (the next "spk" line, or "sfl_next"). A capture after the next close shows a later
picture (rg_dump9's queue was busy): "LATE". Prints a line a dump and the count of late ones."""
import sys
from pathlib import Path


def main(argv):
    dd = Path(argv[1])
    lines = [ln.split() for ln in (dd / "m2k_dumps.txt").read_text().splitlines() if ln.strip()]
    ev = []
    for w in lines:
        if w[0] in ("spk", "sfl", "sfl_next"):
            ev.append((w[0], int(w[2]), float(w[w.index("t") + 1])))
    late = 0
    for i, (k, n, t) in enumerate(ev):
        if k == "sfl_next":
            continue
        name = ("spk" if k == "spk" else "sfl") + f"{n:05d}"
        v9 = dd / f"{name}.v9"
        if not v9.exists():
            continue
        tc = float(v9.read_text().split()[1])
        nxt = [e for e in ev[i + 1:] if (e[0] == "spk" if k == "spk" else e[0] == "sfl_next")]
        tn = nxt[0][2] if nxt else None
        bad = tn is not None and tc > tn
        late += bad
        print(f"{name}: closed {t:.4f}, captured {tc:.4f}, next close {tn if tn is None else f'{tn:.4f}'}"
              f"{'  LATE' if bad else ''}")
    print(f"m2k5_pictime: {late} late")
    return 1 if late else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
