#!/usr/bin/env python3
"""j7late.py RUN/late.txt ROMPREFIX [MAP]: the bottom band's interrupts that came late, in lines of the V9990, and what they interrupted (step jy7).

The V9990's frame is 262 lines of 1368 clocks of 21.477270 MHz: the interrupt's time within the frame has a least value, when nothing
holds it; what is more than that is the delay. Prints how many came later than a quarter of a line, half a line and a line, with the code
interrupted; and the same for the band's last write, with those that the display could show (not in the border).
"""
import bisect
import re
import sys
from collections import Counter

LINE = 1368 / 21477270.0


def labels(path, lo, hi):
    out = []
    try:
        for ln in open(path):
            m = re.match(r"(\w+):\s+equ\s+\$?([0-9a-fA-F]+)", ln)
            if m and lo <= int(m[2], 16) < hi:
                out.append((int(m[2], 16), m[1]))
    except FileNotFoundError:
        pass
    return sorted(out)


def main(argv):
    rows = [ln.split() for ln in open(argv[1])]
    pre, only = argv[2], argv[3] if len(argv) > 3 else None
    rows = [(float(r[0]), int(r[1]), int(r[2]), int(r[3]), float(r[5]), int(r[6])) for r in rows if len(r) == 7 and only in (None, r[4])]
    per = 262 * LINE

    def delays(ts):
        off = [t % per for t in ts]
        top = Counter(round(x / LINE * 4) for x in off).most_common(1)[0][0] * LINE / 4
        d = [((x - top + per / 2) % per) - per / 2 for x in off]
        base = sorted(d)[len(d) // 50]
        return [(x - base) / LINE for x in d]
    late, ends = delays([r[0] for r in rows]), delays([r[4] for r in rows])
    main_, far = labels(pre + ".labels", 0x4000, 0x8000), {}
    banks = {}
    for ln in open(pre + ".labels"):
        m = re.match(r"(FAR\w*)_BANK:\s+equ\s+\$?([0-9a-fA-F]+)", ln)
        if m:
            banks[int(m[2], 16)] = m[1]
    p0 = labels(pre + ".far31.labels", 0, 0x4000) + labels(pre + ".far35.labels", 0, 0x4000) + labels(pre + ".far38.labels", 0, 0x4000) + labels(pre + ".far39.labels", 0, 0x4000)
    p0.sort()

    def name(pc, a):
        if pc < 0x4000:
            t, w = p0, "p0"
        elif pc < 0x8000:
            t, w = main_, "fix"
        elif 0xA000 <= pc < 0xC000:
            w = banks.get(a, f"b{a}")
            t = far.setdefault(a, labels(f"{pre}.far{w[3:]}.labels", 0xA000, 0xC000)) if w.startswith("FAR") else []
        else:
            t, w = [], "ram" if pc >= 0xC000 else "p2"
        i = bisect.bisect_right([x for x, _ in t], pc) - 1
        return f"{w}:{t[i][1]}+{pc - t[i][0]}" if i >= 0 else f"{w}:{pc:04X}"
    print(f"{len(rows)} bands; later than the least by 0.25 line: {sum(x > .25 for x in late)}, 0.5: {sum(x > .5 for x in late)}, 1: {sum(x > 1 for x in late)}; the worst {max(late):.2f}")
    print(f"the last write later than the least by 0.25 line: {sum(x > .25 for x in ends)}, 0.5: {sum(x > .5 for x in ends)}, 0.9: {sum(x > .9 for x in ends)}; "
          f"the worst {max(ends):.2f}; not in the border: {sum(1 - r[5] for r in rows)}")
    for x, e, r in sorted(zip(late, ends, rows), reverse=True)[:12]:
        print(f"  {x:5.2f} lines (its last write {e:5.2f}) at {r[0]:.4f}: {name(r[1], r[2])}")
    for x, e, r in sorted(zip(ends, late, rows), reverse=True)[:8]:
        print(f"  the last write {x:5.2f} (its start {e:5.2f}) at {r[0]:.4f}: {name(r[1], r[2])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
