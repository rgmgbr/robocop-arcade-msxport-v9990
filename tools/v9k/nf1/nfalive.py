#!/usr/bin/env python3
"""nfalive.py: who is alive when map 3's crane comes, and what becomes of them in its fight (what step nf1's survey left open at first;
2026-12-19).

    nfalive.py RUN [RUN ...]

From the tick that makes the cab $16: everyone alive then, with the tick and the place they are seen last and where that is against the view
(the camera stands at (1536, 256)); how far each walked in between; the throwers' grenades after that tick; the cab's death and the last ticks of the round, with who
is still there."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nfcom import J, PEOPLE  # noqa: E402


def side(x, cx):
    return f"{cx - x} px left of the view" if x < cx else f"{x - cx - 255} px right of it" if x > cx + 255 else "in view"


def main(names):
    if not names:
        sys.exit(__doc__)
    for name in names:
        tr = J.Run(name).trace
        ticks = sorted(tr)
        t0 = next((t for t in ticks if any(o["type"] == 0x16 for o in tr[t]["objs"].values())), None)
        if t0 is None:
            print(f"{name}: no crane")
            continue
        boss = next(t for t in ticks if tr[t]["cx"] >= 1536)
        own = lambda o: o["type"] == 1 and o["v"] == 5          # noqa: E731  (the operator)
        who = {s: o for s, o in tr[t0]["objs"].items() if o["type"] in PEOPLE and not o["dying"] and not own(o)}
        print(f"{name}: the camera at x 1536 at tick {boss}, the crane at {t0}; alive then: {len(who)}")
        for s, o in sorted(who.items()):
            xs, t = [], t0
            while t in tr and s in tr[t]["objs"] and tr[t]["objs"][s]["type"] == o["type"] and not tr[t]["objs"][s]["dying"]:
                xs.append((tr[t]["objs"][s]["x"], tr[t]["objs"][s]["y"], tr[t]["cx"]))
                t += 1
            x, y, cx = xs[-1]
            end = "alive at the run's end" if t > ticks[-1] else "gone" if s not in tr[t]["objs"] or tr[t]["objs"][s]["type"] != o["type"] else "dying"
            print(f"   slot {s}: {J.TYPES[o['type']]} v{o['v']} at ({o['x']}, {o['y']}): x {min(p[0] for p in xs)} to {max(p[0] for p in xs)}; {end} at tick {t - 1} (+ {t - 1 - t0}), at ({x}, {y}), {side(x, cx)}")
        dead = next((t for t in ticks if t > t0 and any(o["type"] == 0x16 and o["dying"] for o in tr[t]["objs"].values())), None)
        last = next((t for t in ticks if t > t0 and not any(o["type"] == 0x16 for o in tr[t]["objs"].values())), None)
        for lab, t in (("the cab's death", dead), ("the cab gone", last), ("the last tick", ticks[-1])):
            if t:
                print(f"   {lab}, tick {t}: alive {', '.join(sorted(J.TYPES[o['type']] for o in tr[t]['objs'].values() if o['type'] in PEOPLE and not o['dying'] and not own(o))) or 'nobody'}")


if __name__ == "__main__":
    main(sys.argv[1:])
