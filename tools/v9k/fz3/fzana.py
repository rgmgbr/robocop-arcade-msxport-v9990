#!/usr/bin/env python3
"""FZ3: the drift runs' logs (tools/v9k/fz3/fz3.tcl) beyond FZ2's tools/v9k/fz2/gdana.py: the special lines, the
keys, the front's events after the record (BEST PLAYERS' typing counted by screen), the effects queued in the entry,
the samples against the time (and the longest gap between two), the longest still stretch (vbl_count + logic ticks)
and the longest stretch with the interrupts off (where: the ticks, vbl_count and the PCs).

    fzana.py LOG...
"""
import collections
import sys

SPEC = ("FM4", "BTOVER", "OVER", "ENTRY-END", "KEY-SKIP", "DUMP", "ERR", "SAMPLES", "END", "FREEZE", "GATE",
        "FIRST-POKE", "PRESS-START", "PCS")
NAMED = ("x_bt_over", "x_bt_entry", "x_front", "fr_title", "fr_story", "fr_film", "bp_screen")

for path in sys.argv[1:]:
    F, spec, ev, keys, sq = [], [], [], [], []
    with open(path) as fh:
        for ln in fh:
            if ln.startswith("E "):
                if " fr_isr " in ln:
                    continue
                p = ln.split()
                ev.append((float(p[1]), p[2]))
            elif ln.startswith("F "):
                p = ln.split()
                F.append((float(p[1]), dict(zip(p[2::2], p[3::2]))))
            elif ln.startswith("KEY "):
                p = ln.split()
                keys.append((float(p[1]), p[2]))
            elif ln.startswith("SQ "):
                p = ln.split()
                sq.append((float(p[1]), p[2]))
            elif ln.startswith(SPEC):
                spec.append(ln.strip()[:220])
    print(path)
    for s in spec:
        print("  " + s)
    named = [(t, n) for t, n in ev if n in NAMED]
    print("  events", " ".join("%s@%.2f" % (n, t) for t, n in named))
    te = [t for t, n in ev if n == "x_bt_entry"]
    if te:
        t0 = te[0]
        print("  keys from the entry", " ".join("%s@%.2f" % (k, t - t0) for t, k in keys if k != "-"))
        print("  effects queued in the entry's first 15 s", " ".join("%s@%.2f" % (v, t - t0) for t, v in sq if t0 <= t <= t0 + 15))
    screens = [(t, n) for t, n in ev if n in ("fr_title", "fr_story", "fr_film", "bp_screen")]
    for i, (t, n) in enumerate(screens):
        if n == "bp_screen":
            t1 = screens[i + 1][0] if i + 1 < len(screens) else 1e9
            print("  bp_screen@%.2f: bp_type %d" % (t, sum(1 for u, m in ev if m == "bp_type" and t <= u < t1)))
    ts = [t for t, d in F]
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    print("  samples %d, %.3f-%.3f s, expected %d, the longest gap %.4f s" % (len(F), ts[0], ts[-1], int(ts[-1] / 0.0166833), max(gaps)))
    v = [int(d.get("vbl", "-1")) + int(d.get("nt", "0")) for t, d in F]
    best, cur, bi = 0, 0, 0
    for i in range(1, len(v)):
        cur = cur + 1 if v[i] == v[i - 1] else 0
        if cur > best:
            best, bi = cur, i
    print("  the longest still stretch %d samples, %.2f-%.2f s" % (best, F[bi - best][0], F[bi][0]))
    best, cur, bi = 0, 0, 0
    for i, (t, d) in enumerate(F):
        cur = cur + 1 if d["iff"] == "0" else 0
        if cur > best:
            best, bi = cur, i
    if best:
        a, b = F[bi - best + 1], F[bi]
        pcs = collections.Counter(d["pc"] for t, d in F[bi - best + 1:bi + 1]).most_common(4)
        print("  the longest iff-0 stretch %d samples, %.2f-%.2f s, nt %s-%s, vbl %s-%s, pcs %s" % (
            best, a[0], b[0], a[1].get("nt"), b[1].get("nt"), a[1].get("vbl"), b[1].get("vbl"), pcs))
    sps = [int(d["sp"], 16) for t, d in F]
    print("  iff", dict(collections.Counter(d["iff"] for t, d in F)), "sp %04X-%04X" % (min(sps), max(sps)),
          "outside C000h-F380h", sum(1 for s in sps if not 0xC000 <= s <= 0xF380))
