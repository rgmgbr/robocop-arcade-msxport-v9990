#!/usr/bin/env python3
"""nfcrowd.py: how many characters map 3 holds at once, and on which floors (sections c and e of step nf1's survey; 2026-12-19).

    nfcrowd.py RUN [RUN ...]

By stretch, over the runs: the most people ($01, $02, $03, $04, $09, $0F, $1D, $2B) alive at once, dying ones too, with a place
in layout A's window; the most objects of every type; the most on two floors at once (a floor: his feet's y within 24 px). Then
the moments of the hostage's frame and of RoboCop's frames a clean run does not show."""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, L, PEOPLE, STRETCH, stretch  # noqa: E402

FLOORS = (480, 496, 624, 752, 880, 992)


def floor(y):
    """The floor a place belongs to: the first one at or below it (the roof's two heights are one)."""
    for f in FLOORS:
        if y <= f + 4:
            return 480 if f == 496 else f
    return 992


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    best = collections.defaultdict(lambda: collections.defaultdict(lambda: (0, "", 0, "")))
    share = collections.defaultdict(collections.Counter)
    floors = collections.defaultdict(collections.Counter)
    two = collections.Counter()
    for name in argv[1:]:
        tr = J.Run(name).trace
        for t in sorted(tr):
            q = tr[t]
            s = stretch(q)
            people = [(i, o) for i, o in q["objs"].items() if o["type"] in PEOPLE and not (o["type"] == 4 and o["v"] != 1)]
            alive = [(i, o) for i, o in people if not o["dying"]]
            # the window: raster lines 36-247, so world y cy + 36 .. cy + 247; his feet's y - 64 .. y
            inw = [(i, o) for i, o in people if q["cx"] - 16 <= o["x"] < q["cx"] + 272 and o["y"] >= q["cy"] + 36 and o["y"] - 64 < q["cy"] + 248]
            inwa = [(i, o) for i, o in inw if not o["dying"]]
            fl = collections.Counter(floor(o["y"]) for _, o in inwa)
            what = lambda lst: ", ".join(f"{n} {J.TYPES[k]}" for k, n in collections.Counter(o["type"] for _, o in lst).most_common())  # noqa: E731
            for key, lst in (("alive", alive), ("alive and dying", people), ("alive in the window", inwa), ("alive and dying in the window", inw),
                             ("objects of every type", list(q["objs"].items()))):
                for z in (s, "*"):
                    if len(lst) > best[z][key][0]:
                        best[z][key] = (len(lst), name, t, what(lst) if key != "objects of every type" else
                                        ", ".join(f"{n} {J.TYPES.get(k, hex(k))}" for k, n in collections.Counter(o["type"] for _, o in lst).most_common()))
            share[s][len(inwa)] += 1
            floors[s][tuple(sorted(fl))] += 1
            two[s] += len(fl) > 1
    print("stretch | what | the most at once | run, tick | who")
    for z, label in STRETCH + [("*", "the whole map")]:
        for key in ("alive", "alive and dying", "alive in the window", "alive and dying in the window", "objects of every type"):
            n, run, t, who = best[z][key]
            print(f"{z} {label if key == 'alive' else ''} | {key} | {n} | {run}, {t} | {who}")
    print("\nstretch | % of the ticks with 0, 1, 2 ... people alive in the window | with people on two floors or more | the floors (feet) with somebody alive in the window, % of the ticks")
    for z, _ in STRETCH:
        n = sum(share[z].values())
        if n:
            print(f"{z} | " + " ".join(f"{100 * share[z][k] / n:.1f}" for k in range(max(share[z]) + 1)) + f" | {100 * two[z] / n:.1f} | "
                  + ", ".join(f"{'+'.join(map(str, f)) or 'none'} {100 * c / n:.1f}" for f, c in floors[z].most_common(7)))


if __name__ == "__main__":
    main(sys.argv)
