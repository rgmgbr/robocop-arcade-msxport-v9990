#!/usr/bin/env python3
"""nfpieces.py: when each of map 3's still pieces (the flights $0A, the rail $15, the clamps, the bar) comes and goes, and how
much of it is in layout A's window at that moment (sections a and b of step nf1's survey; 2026-12-19).

    nfpieces.py RUN [RUN ...]

By record and run: the tick made, the camera's place then, the box's part in the window; the ticks alive; the last tick and the
box's part in the window then ("alive at the end" when the run ends first). A piece made in view pops in: the layer that draws
it has to do the same on the same tick."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J  # noqa: E402
from nfflights import records  # noqa: E402

BOX = {1: (272, 720, 448, 880), 9: (592, 848, 752, 992), 29: (272, 592, 448, 752), 59: (656, 592, 752, 704), 68: (784, 592, 960, 752),
       79: (1040, 464, 1216, 624), 110: (1600, 432, 1792, 480), 60: (392, 560, 444, 624), 61: (612, 560, 676, 624),
       85: (872, 560, 924, 624), 86: (1092, 560, 1156, 624), 92: (1252, 417, 1260, 433)}
NAME = {9: "flight 1", 1: "flight 2", 29: "flight 3", 59: "flight 4", 68: "flight 5", 79: "flight 6", 110: "rail", 60: "clamp v1, first pair",
        61: "clamp v2, first pair", 85: "clamp v1, second pair", 86: "clamp v2, second pair", 92: "bar"}


def inwin(box, q):
    """The part of the box in the window: (width, height) in pixels."""
    w = min(box[2], q["cx"] + 256) - max(box[0], q["cx"])
    h = min(box[3], q["cy"] + 248) - max(box[1], q["cy"] + 36)
    return (w, h) if w > 0 and h > 0 else None


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    res = {r: [] for r in NAME}
    for name in argv[1:]:
        tr = J.Run(name).trace
        recs = records(name)
        last = max(tr)
        for slot, lst in recs.items():
            for t0, r, ty in lst:
                if r not in NAME:
                    continue
                t = t0
                while t in tr and slot in tr[t]["objs"] and tr[t]["objs"][slot]["type"] == ty:
                    t += 1
                t = max(t0, t - 1)
                a, b = tr.get(t0) or tr[min(tr)], tr[t]
                # the first tick it is drawn on
                res[r].append((name, t0, (a["cx"], a["cy"]), (a["x"], a["y"]), inwin(BOX[r], a), t if t < last else None, (b["cx"], b["cy"]), inwin(BOX[r], b)))
    print("piece | record | run: tick made, camera (RoboCop) -> in the window then | last tick, camera -> in the window then")
    for r, nm in NAME.items():
        seen = {}
        for name, t0, cam, me, w, t1, cam1, w1 in res[r]:
            seen.setdefault((cam, w), []).append(f"{name} {t0}")
        print(f"{nm} | {r} | made: " + "; ".join(f"camera {c}: {'OUT of the window' if w is None else f'{w[0]} x {w[1]} px in the window'} ({', '.join(v[:3])}{' ...' if len(v) > 3 else ''}: {len(v)} runs)"
                                                 for (c, w), v in seen.items()))
        ends = {}
        for name, t0, cam, me, w, t1, cam1, w1 in res[r]:
            ends.setdefault("alive at the run's end" if t1 is None else f"gone with {'nothing' if w1 is None else f'{w1[0]} x {w1[1]} px'} in the window at camera {cam1}", []).append(f"{name} {t1}")
        for k, v in ends.items():
            print(f"      {k}: {', '.join(v[:4])}{' ...' if len(v) > 4 else ''} ({len(v)} runs)")


if __name__ == "__main__":
    main(sys.argv)
