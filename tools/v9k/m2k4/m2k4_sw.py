#!/usr/bin/env python3
"""Map 2's pictures around its stretch switches (m2k4, 2026-12-13).

    m2k4_sw.py COURSE PROBE [--label NAME]

COURSE: a course folder of tools/v9k/m2c/m2c_pilot.tcl (k4i_pics.txt: "t tick most line" at each picture's sat_close
end); PROBE: tools/v9k/m2k3/m2k3_probe.tcl's (or tools/v9k/m2k4/m2k4_probe.tcl's) log: "S st t" a new stretch, "W hl t"
LOW's run switched (the blank that shows the switch picture), "B blk t" (m2k4) a block built ahead.

A picture's time is from the last picture's sat_close end to its own (its build, which the last picture is shown for), in
frames of 1/59.94 s. For each switch: the five pictures before the switch picture, the switch picture (the last to end
before W), and the five after; the blocks built ahead in each; then the course's pictures' median, p90 and most, and a
verdict: the switch picture takes no more frames than the most of its ten neighbours.
"""
import argparse
import statistics

FR = 1 / 59.94


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("probe")
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    pics = [float(l.split()[0]) for l in open(f"{a.course}/k4i_pics.txt") if l.strip()]
    ev = [l.split() for l in open(a.probe) if l.strip()]
    sw = [(int(e[1]), None) for e in ev if e[0] == "S"]
    ws = [float(e[2]) for e in ev if e[0] == "W" and e[1] in ("0E29", "0E6B")]   # M2_LOW0, M2_LOW1 (not v9_mapset's)
    bs = [float(e[2]) for e in ev if e[0] == "B"]
    dur = [None] + [(pics[i] - pics[i - 1]) / FR for i in range(1, len(pics))]
    allf = sorted(d for d in dur[1:] if d is not None and pics[0] + 10 < pics[dur.index(d)] if True)
    allf = sorted(dur[i] for i in range(2, len(pics)))
    print(f"m2k4_sw {a.label}: {len(pics)} pictures, {len(ws)} switches; a picture's frames over the course: "
          f"median {statistics.median(allf):.2f}, p90 {allf[int(len(allf) * 0.9)]:.2f}, most {allf[-1]:.2f}")
    worst = 0.0
    ok = True
    for k, w in enumerate(ws):
        i = max(j for j in range(len(pics)) if pics[j] < w)
        row = []
        for j in range(i - 5, i + 6):
            if j < 1 or j >= len(pics):
                continue
            nb = sum(1 for b in bs if pics[j - 1] < b <= pics[j])
            mark = "*" if j == i else ""
            row.append(f"{mark}{dur[j]:.1f}" + (f"(b{nb})" if nb else ""))
        nbr = [dur[j] for j in range(i - 5, i + 6) if j != i and 1 <= j < len(pics)]
        st = sw[k][0] if k < len(sw) else "?"
        good = dur[i] is not None and dur[i] <= max(nbr) + 0.05
        ok &= good
        worst = max(worst, dur[i])
        print(f"  switch {k + 1} (stretch {st}) at {w:.3f} s: frames by picture, * the switch's: {' '.join(row)}; "
              f"its {dur[i]:.2f} against the neighbours' most {max(nbr):.2f}: {'OK' if good else 'HELD'}")
    print(f"m2k4_sw {a.label}: verdict {'no picture held at a switch' if ok else 'A SWITCH PICTURE IS HELD'}"
          f" (the switch pictures' most {worst:.2f} frames)")


if __name__ == "__main__":
    main()
