#!/usr/bin/env python3
"""jytimes.py: the key ticks and the pace of map 4's runs (section g of step jy1's survey, 2026-12-18).

    jytimes.py RUN [RUN ...]

From timeline.txt (tools/walkline.py), pace.txt and trace.txt: the tick of every spawn record and the life of its object
(until it was killed or gone), the marks from the boss point to the round's end, the ticks a second by 5 s windows that
fall under the arcade's 28.72, and the lag passes by stretch (a tick that took one frame more than two)."""
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jycom as J  # noqa: E402
import jylines as L  # noqa: E402

MARKS = [(r"camera's locks \$FF8FA9 .. to 0[DF]", "the camera stops for the boss"), (r"the boss point \$FFB3D1 0 to 1", "the boss point"),
         (r"\$C2 the music's level", "the street's tune fades"), (r"sound\t\$03 ", "the fade's end"), (r"tune: the boss", "the boss's tune"),
         (r"made\t\$22 v1", "the vehicles are made"), (r"ENEMY bar", "the ENEMY bar"), (r"\$4D a voice", "a voice ($4D)"),
         (r"killed\t\$22 v1", "the right vehicle's energy 0"), (r"killed\t\$22 v2", "the left vehicle's energy 0"),
         (r"gone\t\$22 v1", "the right vehicle gone"), (r"gone\t\$22 v2", "the left vehicle gone"),
         (r"sound\t\$01 stop", "the sound stopped"), (r"\$4C the voice", "the clear's voice"), (r"\$3B jingle", "STAGE CLEAR's jingle"),
         (r"made\t\$29", "the last man ($29) comes"), (r"sound\t\$31", "the tune $31"), (r"state\this state \S+ 5|his state \d to 5", "the arrest (his state 5)"),
         (r"the end state", "the end's state")]


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    recs = collections.defaultdict(dict)
    marks = collections.defaultdict(dict)
    for name in argv[1:]:
        slot = {}
        for ln in open(J.RUNS / name / "timeline.txt"):
            if ln[0] == "#" or ln.count("\t") < 4:
                continue
            t, fr, sec, kind, what = ln.rstrip("\n").split("\t")
            t = int(t)
            m = re.match(r"record (\d+) \(\$\w+\) (\$\w+) v(\d+) at \((-?\d+), (-?\d+)\) trigger \((-?\d+), (-?\d+)\) slot (\d+)", what)
            if kind == "spawn" and m:
                recs[int(m[1])][name] = [t, None, None]
                recs[int(m[1])]["what"] = (m[2], m[3], (int(m[4]), int(m[5])), (int(m[6]), int(m[7])))
                slot[int(m[8])] = int(m[1])
            m = re.match(r"(\$\w+) v\d+ slot (\d+)", what)
            if kind in ("killed", "gone") and m and int(m[2]) in slot:
                r = recs[slot[int(m[2])]][name]
                if kind == "killed" and r[1] is None:
                    r[1] = t
                elif kind == "gone" and r[2] is None:
                    r[2] = t
                    del slot[int(m[2])]
            for pat, label in MARKS:
                if t > 5 and re.search(pat, ln):
                    marks[label].setdefault(name, []).append((t, float(sec)))
    names = argv[1:]
    print("record | what | place | trigger | " + " | ".join(f"{n}: made / killed / gone" for n in names))
    for r in sorted(recs):
        w = recs[r]["what"]
        print(f"{r} | {w[0]} v{w[1]} | {w[2]} | {w[3]} | " + " | ".join(
            "-" if n not in recs[r] else " / ".join("-" if v is None else str(v) for v in recs[r][n]) for n in names))
    print("\nthe marks: tick (seconds from line 0)")
    for _, label in MARKS:
        if label in marks:
            print(f"{label} | " + " | ".join(f"{n} " + ", ".join(f"{t} ({s:.2f})" for t, s in marks[label].get(n, [])[:8]) for n in names if n in marks[label]))
    for n in names:
        tr = J.Run(n).trace
        ts = sorted(tr)
        lag = collections.Counter()
        where = collections.Counter()
        for a, b in zip(ts, ts[1:]):
            d = tr[b]["lag"] - tr[a]["lag"]
            if d > 0:
                lag[L.stretch(tr[b])] += d
                where[tr[b]["cx"] // 32 * 32, tr[b]["cy"]] += d
        tot = collections.Counter(L.stretch(tr[t]) for t in ts)
        print(f"\n{n}: {ts[-1]} ticks, {tr[ts[-1]]['time']:.2f} s; the lag passes by stretch: "
              + ", ".join(f"{s} {lag[s]} in {tot[s]} ticks ({100 * lag[s] / tot[s]:.1f} %)" for s, _ in L.STRETCH if tot[s]))
        print("   the most by the camera's place: " + ", ".join(f"({x}, {y}) {v}" for (x, y), v in where.most_common(8)))
        slow = [ln.split() for ln in open(J.RUNS / n / "pace.txt") if ln[0] != "#"]
        print("   the 5 s windows under 28.5 ticks a second: " + (", ".join(f"{p[0]} s {p[2]}" for p in slow if float(p[2]) < 28.5) or "none"))


if __name__ == "__main__":
    main(sys.argv)
