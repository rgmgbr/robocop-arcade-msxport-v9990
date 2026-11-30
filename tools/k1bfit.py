#!/usr/bin/env python3
"""The V9990 build's time a tick, from v1.0.0's R800 profile (K1b, 2026-11-30).

Reads a run of tools/gate/spd.tcl's sampler (OUT/TAG_prof.txt, OUT/TAG_st.txt) with tools/spdprof.py's split
(--split TSV: tools/renderlint.py --tsv's routine classes) and gives, per run, over its ticks [K0, K1) less its first
(the map's set-up):
  - the logic's ms a tick and the interrupt and sound's, the latter at a two-VBL tick (its share of the tick's time
    times 33.37 ms: v1.0.0's long ticks hold more VBLs, the V9990 build's ticks two);
  - kept = logic + interrupt and sound (at 33.37 ms) + R, the V9990 renderer's estimate (R = 5 and 7 ms, K1's 5-7):
    the median, p90, p99, the worst tick and the worst mean over 8 ticks in a row (a tick's split carries about
    +-2 ms of sampling noise at 0.5 ms a sample);
  - the logic against the objects live (least squares: logic = a + b x enemies + c x bullets; enemies = the sprite
    and field slots on, bullets = eb_tab's entries on, TAG_st.txt at the tick's start).

usage: k1bfit.py OUT STEM SPLIT_TSV TAG[:K0:K1] [TAG[:K0:K1] ...]
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spdprof  # noqa: E402

TICK = 1000.0 * 2 * 1368 * 262 / 21477270     # two 60 Hz frames (ms): the edition's tick (33.37)


def q(v, f):
    v = sorted(v)
    return v[min(len(v) - 1, int(f * len(v)))]


def solve3(rows):
    """Least squares y = a + b x1 + c x2 by the normal equations (Gauss-Jordan)."""
    s = [[0.0] * 4 for _ in range(3)]
    for x1, x2, y in rows:
        v = (1.0, x1, x2)
        for i in range(3):
            for j in range(3):
                s[i][j] += v[i] * v[j]
            s[i][3] += v[i] * y
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(s[r][i]))
        s[i], s[p] = s[p], s[i]
        if abs(s[i][i]) < 1e-9:
            return None
        for r in range(3):
            if r != i:
                f = s[r][i] / s[i][i]
                s[r] = [a - f * b for a, b in zip(s[r], s[i])]
    return [s[i][3] / s[i][i] for i in range(3)]


def run(out: Path, stem: str, cls: dict, spec: str, name, top) -> None:
    tag, *rng = spec.split(":")
    st, _, prof = spdprof.load(out, tag)
    k0, k1 = (int(rng[0]), int(rng[1])) if rng else (1, max(st))
    k0 = max(k0, 2)                                   # the map's set-up tick out
    cnt: dict[int, Counter] = {}
    for pc, sh_a, t, cebit, mark, k in prof:
        if k0 <= k < k1:
            area, r = name(pc, sh_a)
            cnt.setdefault(k, Counter())[spdprof.group(area, r, mark, top, cls)] += 1
    lines = {int(x.split()[0]): x for x in (out / f"{tag}_st.txt").read_text().splitlines()
             if x.split() and x.split()[0].isdigit()}
    ks = sorted(k for k in cnt if k + 1 in st and k in lines)
    logic, isnd, en, eb = {}, {}, {}, {}
    for k in ks:
        c = cnt[k]
        n = sum(c.values())
        d = 1000.0 * (st[k + 1] - st[k])
        logic[k] = d * c["logic"] / n
        isnd[k] = TICK * c["int+sound"] / n
        sec = lines[k].split("|")
        en[k] = sum(1 for s in sec[1:3] for w in s.split() if w.split("/")[0] not in ("0", "00"))
        eb[k] = sum(1 for x in sec[3].split() if x not in ("0", "00")) if len(sec) > 3 else 0

    def stats(v: dict) -> str:
        vals = [v[k] for k in ks]
        w = max(ks, key=lambda k: v[k])
        w8 = max(sum(v[x] for x in ks[i:i + 8]) / 8 for i in range(len(ks) - 7))
        return f"{q(vals, .5):.1f} | {q(vals, .9):.1f} | {q(vals, .99):.1f} | {v[w]:.1f} (tick {w}) | {w8:.1f}"
    print(f"## {tag}: ticks {k0}-{k1}, {len(ks)} ticks")
    print("| ms a tick | median | p90 | p99 | worst | worst 8 in a row |")
    print("|---|---|---|---|---|---|")
    print(f"| logic | {stats(logic)} |")
    print(f"| int+sound at {TICK:.2f} ms | {stats(isnd)} |")
    for r in (5.0, 7.0):
        kept = {k: logic[k] + isnd[k] + r for k in ks}
        over = sum(1 for k in ks if kept[k] > TICK)
        print(f"| kept, R = {r:g} | {stats(kept)} | ({over} ticks over {TICK:.1f}, {100.0 * over / len(ks):.2f} %)")
    f = solve3([(en[k], eb[k], logic[k]) for k in ks])
    print(f"| enemies live | {q([en[k] for k in ks], .5)} | {q([en[k] for k in ks], .9)} | "
          f"{q([en[k] for k in ks], .99)} | {max(en.values())} | |")
    print(f"| bullets live | {q([eb[k] for k in ks], .5)} | {q([eb[k] for k in ks], .9)} | "
          f"{q([eb[k] for k in ks], .99)} | {max(eb.values())} | |")
    if f:
        print(f"\nfit: logic = {f[0]:.2f} + {f[1]:.2f} x enemies + {f[2]:.2f} x bullets (ms)\n")


def main() -> int:
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    out, stem, tsv = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    cls = {}
    for x in Path(tsv).read_text().splitlines():
        f = x.split("\t")
        if len(f) == 3:
            cls.setdefault(f[0], f[2])
    top = spdprof.tops_all()
    name = spdprof.namer(Path(stem), top)
    for spec in sys.argv[4:]:
        run(out, stem, cls, spec, name, top)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
