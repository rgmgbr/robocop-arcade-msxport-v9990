#!/usr/bin/env python3
"""prof.py FILE.prof ROM [N] [--in LABEL]: tools/v9k/jy4/prof.tcl's samples by routine (the label before each place), the N first (40);
by bank; --in LABEL: the places inside one routine. ROM: the ROM's prefix (its labels)."""
import bisect
import collections
import re
import sys
from pathlib import Path


def load(prefix):
    """bank or page -> sorted [(address, name)]"""
    def read(p):
        out = {}
        for ln in open(p):
            m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
            if m:
                out[m[1]] = int(m[2], 16)
        return out
    main = read(prefix + ".labels")
    tabs = {"p1": [(a, n) for n, a in main.items() if 0x4000 <= a < 0x8000], "ram": [(a, n) for n, a in main.items() if a >= 0xC000]}
    for f in sorted(Path(prefix).parent.glob(Path(prefix).name + ".far*.labels")):
        n = re.search(r"\.far(\d*)\.labels$", f.name)[1]
        bank = main.get(f"FAR{n}_BANK")
        lab = read(f)
        if bank is not None:
            tabs[str(bank)] = [(a, k) for k, a in lab.items() if 0xA000 <= a < 0xC000 and not k.startswith("X")]
        if n == "31":
            tabs["p0"] = [(a, k) for k, a in lab.items() if a < 0x3000 and not k.startswith("X")]
        if n == "35":
            tabs["p0x"] = [(a, k) for k, a in lab.items() if 0x100 <= a < 0x3000 and re.match(r"m4|r4|h4", k)]
    tabs["p0"] = sorted(tabs.get("p0", []) + tabs.get("p0x", []))
    return {k: sorted(v) for k, v in tabs.items()}


def main(argv):
    tabs = load(argv[2])
    n = int(argv[3]) if len(argv) > 3 and argv[3].isdigit() else 40
    inside = argv[argv.index("--in") + 1] if "--in" in argv else None
    c, b, tot, sub = collections.Counter(), collections.Counter(), 0, collections.Counter()
    for ln in open(argv[1]):
        pc, bank, k = ln.split()
        pc, k = int(pc, 16), int(k)
        tot += k
        b[bank] += k
        t = tabs.get(bank)
        i = bisect.bisect_right(t, (pc, "~")) - 1 if t else -1
        name = t[i][1] if i >= 0 else f"{pc:04X}"
        c[(bank, name)] += k
        if name == inside:
            sub[f"{pc:04X}"] += k
    print(f"{tot} samples; by bank:", " ".join(f"{k} {100 * v / tot:.1f}%" for k, v in b.most_common(14)))
    for (bank, name), k in c.most_common(n):
        print(f"{100 * k / tot:5.1f}%  {bank:>4} {name}")
    if inside:
        print(inside, " ".join(f"{a} {k}" for a, k in sorted(sub.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
