#!/usr/bin/env python3
"""tools/v9k/cr3/cr3_bands.py (CR3, 2026-12-12): each part's most a line by dy from map 1's street (world y 479 = window
line 187: cam_y 256 on a one-page map, camyw = cam_y + 36) in CR1's pictures (k4m_pics.txt), parts as cr3_lines.py.

    cr3_bands.py RUN [RUN ...]
"""
import sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from cr3_lines import parse, parts  # noqa: E402

GL = 187
BANDS = [(-127, -112), (-111, -69), (-68, -48), (-47, -38), (-37, -32), (-31, -22), (-21, -16), (-15, -14), (-13, 0),
         (1, 8), (9, 13), (14, 24)]


def main(runs):
    for run in runs:
        best = defaultdict(lambda: defaultdict(int))     # band -> part -> most
        tot = defaultdict(lambda: defaultdict(int))      # band -> walkers on the window -> most total
        walk_max = defaultdict(lambda: defaultdict(int))  # band -> walkers -> most from walkers
        for ln in open(run + "/k4m_pics.txt"):
            if not ln.startswith("P "):
                continue
            t, tick, lc, objs, ys = parse(ln)
            ps = parts(objs, ys)
            per = defaultdict(lambda: [0] * 212)
            nw = 0
            for p, ty, lines, ent in ps:
                for l in lines:
                    per[p][l] += 1
                if p == "walker" and lines:
                    nw += 1
            for a, b in BANDS:
                ls = [GL + d for d in range(a, b + 1) if 0 <= GL + d < 212]
                for p, v in per.items():
                    m = max(v[l] for l in ls)
                    if m > best[(a, b)][p]:
                        best[(a, b)][p] = m
                m = max(lc[l] for l in ls)
                tot[(a, b)][nw] = max(tot[(a, b)][nw], m)
                walk_max[(a, b)][nw] = max(walk_max[(a, b)][nw], max(per["walker"][l] for l in ls))
        print(run)
        for a, b in BANDS:
            print(f"  dy {a}..{b} (lines {GL + a}-{GL + b}): parts' most " +
                  ", ".join(f"{p} {m}" for p, m in sorted(best[(a, b)].items()) if m) +
                  " | most a line by walkers on the window: " +
                  " ".join(f"{k}w:{v}(w{walk_max[(a, b)][k]})" for k, v in sorted(tot[(a, b)].items())))


if __name__ == "__main__":
    main(sys.argv[1:])
