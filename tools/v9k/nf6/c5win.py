#!/usr/bin/env python3
"""c5win.py (nf6, 2026-12-19): every frame of the windows at his deaths at the crane: only the fight's own picture and black.

    c5win.py RUN ROM [NAME ...] [--sheet OUT.png]
    c5win.py RUN ROM --over NAME [--sheet OUT.png]      his last life: the closing, black, GAME OVER and the way out

RUN: a run of tools/v9k/nf6/c5deaths.tcl (j4.bin, bn_log.txt, NAME.jyb); ROM: its prefix. tools/v9k/nf4/n4win.py with the crane: the cab in layer
A, the chain, the ball, the operator (tools/v9k/nf6/c5chk.py)."""
import sys
from pathlib import Path

K = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(K / "tools/v9k" / d) for d in ("jy8", "nf4", "nf6")]
import j8win as W  # noqa: E402
import n4chk  # noqa: E402
import c5chk as C  # noqa: E402


class Model:
    def __init__(self, run, rom, span=None):
        self.c = C.Check(run, rom)
        self.c.run(span)
        self.kept = {}

    def __call__(self, n):
        if n not in self.kept:
            c = self.c
            if n not in c.done:
                return None
            p, cam, objs, blink, left = c.done[n]
            roof = c.arena(p)
            st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
                  "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "cab": c.cab(p) if roof else None, "crate": c.crate.get(n)}
            if hasattr(c, "red"):
                st["red"] = c.red(p)
            self.kept = {n: (c.d.draw(st, limit=16).rgb.astype(int) + 4) * 31 // 255}
        return self.kept[n]


def over(run, name, ev, model):
    """His last life: the picture that stands, its rows going, black, then what comes over the black (a line; the faults; frames for a sheet)."""
    fr = list(W.J.frames(Path(run) / f"{name}.jyb"))
    t30 = [t for t, e, _ in ev if e == "sound30"][0]
    first = max(i for i, x in enumerate(fr) if x["t"] < t30)
    faults, seen, kept, b0 = [], [], [], None
    ref = lit = None
    for i, x in enumerate(fr):
        pics = W.looks(x)
        if i <= first:
            ms = [m for m in (model(x["n"]), model(x["n"] + 1)) if m is not None]       # (the recorder's number can be a frame late)
            if not any((pics[0 if i < first else -1] == m).all() for m in ms):
                faults.append(("before: not the model's", i, x["n"]))
            if i == first:
                ref = pics[-1]
                lit = ref.any(2)
                kept.append((ref, f"{name} {i} the last picture"))
            continue
        now = pics[-1].any(2)
        if b0 is None:
            for p in pics:
                if ((p != ref).any(2) & p.any(2)).any():
                    faults.append(("closing: neither the picture's nor black", i))
            if (now & ~lit).any():
                faults.append(("closing: come back", i))
            lit = now
            if not now.any():
                b0 = i
                kept.append((pics[-1], f"{name} {i} black"))
            elif i == first + 31:
                kept.append((pics[-1], f"{name} {i} closing"))
            continue
        key = hash(pics[-1].tobytes())
        if not seen or seen[-1][0] != key:
            seen.append([key, i, 0])
            if len(kept) < 12:
                kept.append((pics[-1], f"{name} {i} (+{i - b0} after black)"))
        seen[-1][2] += 1
    return (f"{name}: {len(fr)} frames, {first + 1} before, closing {b0 - first - 1}; after black, each picture's first frame and frames: "
            + " ".join(f"+{i - b0}:{n}" for _, i, n in seen[:14]) + (f" and {len(seen) - 14} more" if len(seen) > 14 else "")), faults, kept


def main(argv):
    """c5win.py RUN ROM --over NAME [--sheet OUT.png]: the last life's frames."""
    if "--over" not in argv:
        return W.main(argv)
    name = argv[argv.index("--over") + 1]
    line, faults, kept = over(argv[1], name, W.events(argv[1])[name], Model(argv[1], argv[2]))
    print(line + (f"\n  WRONG {len(faults)}: {faults[:6]}" if faults else "; every frame right"))
    if "--sheet" in argv:
        W.F.sheet([p for p, _ in kept], [t for _, t in kept], 4, argv[argv.index("--sheet") + 1])
    return bool(faults)


if __name__ == "__main__":
    W.Model = Model
    sys.exit(main(sys.argv))
