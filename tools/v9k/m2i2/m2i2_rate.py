#!/usr/bin/env python3
"""tools/v9k/m2i2/m2i2_rate.py (m2i2, 2026-12-13): map 2's picture rate by 5 s window of a course.

    m2i2_rate.py COURSE [COURSE2] [--label A] [--label2 B] [--win 5]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (k4i_pics.txt: "t tick most line" at each picture's sat_close
end; m2c_log.txt: "B t T ..." the round's start, "T n T ..." each tick of round 2, "F n 1" FL_CLEAR).

For each window of WIN seconds from the round's start (B's t) to FL_CLEAR's tick: the pictures closed in it, pictures a
second, the logic's ticks a second (T lines), and a picture's frames (from the last picture's sat_close end to its own,
in frames of 1/59.94 s: m2k4_sw.py's rule, from the third picture on: the round's set-up holds the first two) as
median, p90 and most. Then the course's totals (FL_CLEAR's tick bounds
the course: the 12 s after it are left out), and with COURSE2 the change by window.
"""
import argparse
import statistics

FR = 1 / 59.94


def load(course):
    pics = []
    for ln in open(f"{course}/k4i_pics.txt"):
        w = ln.split()
        if len(w) >= 2:
            pics.append((float(w[0]), int(w[1])))
    t0, ticks, clear = None, [], None
    for ln in open(f"{course}/m2c_log.txt"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "B" and t0 is None:
            t0 = float(w[2])
        elif w[0] == "T" and len(w) > 2:
            ticks.append((int(w[1]), float(w[2])))
        elif w[0] == "F" and len(w) > 2 and w[2] == "1" and clear is None:
            clear = int(w[1])
    tend = dict(ticks).get(clear, ticks[-1][1]) if clear else ticks[-1][1]
    return t0, tend, pics, ticks, clear


def windows(course, win):
    t0, tend, pics, ticks, clear = load(course)
    dur = [(pics[i][0], (pics[i][0] - pics[i - 1][0]) / FR) for i in range(2, len(pics)) if pics[i][0] <= tend]
    out = []
    k = 0
    while t0 + k * win < tend:
        a, b = t0 + k * win, min(t0 + (k + 1) * win, tend)
        ds = sorted(d for t, d in dur if a < t <= b)
        nt = sum(1 for n, t in ticks if a < t <= b)
        span = b - a
        row = {"w": k, "a": a - t0, "b": b - t0, "pics": len(ds), "pps": len(ds) / span if span else 0.0,
               "tps": nt / span if span else 0.0}
        if ds:
            row.update(med=statistics.median(ds), p90=ds[min(len(ds) - 1, int(len(ds) * 0.9))], most=ds[-1])
        out.append(row)
        k += 1
    alld = sorted(d for t, d in dur)
    tot = {"pics": sum(1 for p in pics if t0 < p[0] <= tend), "secs": tend - t0, "clear": clear,
           "med": statistics.median(alld), "p90": alld[int(len(alld) * 0.9)], "most": alld[-1],
           "ticks": sum(1 for n, t in ticks if t0 < t <= tend)}
    return out, tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("course2", nargs="?")
    ap.add_argument("--label", default="A")
    ap.add_argument("--label2", default="B")
    ap.add_argument("--win", type=float, default=5.0)
    a = ap.parse_args()
    rows, tot = windows(a.course, a.win)
    rows2, tot2 = windows(a.course2, a.win) if a.course2 else (None, None)
    for lab, t in ((a.label, tot), (a.label2, tot2)):
        if t:
            print(f"m2i2_rate {lab}: {t['pics']} pictures in {t['secs']:.1f} s to FL_CLEAR (tick {t['clear']}): "
                  f"{t['pics'] / t['secs']:.2f} pictures a second, {t['ticks'] / t['secs']:.2f} ticks a second; "
                  f"a picture's frames median {t['med']:.2f}, p90 {t['p90']:.2f}, most {t['most']:.2f}")
    print(f"| window (s) | {a.label} pictures/s | {a.label} ticks/s | {a.label} frames med/p90/most |"
          + (f" {a.label2} pictures/s | {a.label2} ticks/s | {a.label2} frames med/p90/most | pictures/s change |"
             if rows2 else ""))
    print("|---|---|---|---|" + ("---|---|---|---|" if rows2 else ""))
    for i, r in enumerate(rows):
        s = (f"| {r['a']:.0f}-{r['b']:.0f} | {r['pps']:.2f} | {r['tps']:.2f} | "
             f"{r.get('med', 0):.2f} / {r.get('p90', 0):.2f} / {r.get('most', 0):.2f} |")
        if rows2:
            if i < len(rows2):
                q = rows2[i]
                s += (f" {q['pps']:.2f} | {q['tps']:.2f} | {q.get('med', 0):.2f} / {q.get('p90', 0):.2f} / "
                      f"{q.get('most', 0):.2f} | {q['pps'] - r['pps']:+.2f} |")
            else:
                s += " - | - | - | - |"
        print(s)
    worst = sorted(rows, key=lambda r: r["pps"])[:3]
    print(f"m2i2_rate {a.label}: the slowest windows " + ", ".join(f"{r['a']:.0f}-{r['b']:.0f} s "
                                                             f"({r['pps']:.2f} pictures/s)" for r in worst))


if __name__ == "__main__":
    main()
