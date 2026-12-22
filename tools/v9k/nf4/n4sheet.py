#!/usr/bin/env python3
"""n4sheet.py (nf4, 2026-12-19): round 5's pictures of a run to look at, alone or beside the arcade's.

    n4sheet.py port OUT.png SCALE COLS RUN ROM N,N,...       the port's pictures N (v9_npic) of a run of tools/v9k/jy4/j4run.tcl: as the V9990 showed
                                                             them where the run kept the frame (j4.jyb), else nf3's model of that picture's list
                                                             (n4chk.py finds the two equal); the number's mark: "=" a frame, "~" the model
    n4sheet.py pair OUT.png SCALE COLS RUN ROM N[:MRUN:TICK],...    pairs "arcade | ours": the MAME moment of nf1's 22 runs whose camera, whose
                                                             RoboCop and whose objects are nearest to picture N's, or the one named
    n4sheet.py sync OUT.png SCALE COLS RUN ROM MRUN T[:TEXT],...    pairs at equal ticks: RUN was played by the keys of nf1's run MRUN (tools/v9k/nf5/r5p5.tcl,
                                                             mode sync); the machine's own frame nearest to MAME's tick T, beside MAME's picture of
                                                             the tick that this frame shows. Says what of the two differs: camera, his place
    n4sheet.py find RUN ROM WHAT                             the first and some later pictures that show WHAT (n4chk.py's names: "slab", "held 1", "$1D"...)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import n4chk  # noqa: E402

j4chk = n4chk.j4chk


class Run:
    def __init__(self, run, rom):
        self.c = n4chk.Check(run, rom)
        self.c.run()
        self.fr = {}
        p = self.c.dir / "j4.jyb"
        if p.exists():
            for fr in j4chk.frames(p):
                if fr["n"] in self.c.done and not self.c.done[fr["n"]][0].b(self.c.L["V9_HOLD"]):
                    self.fr.setdefault(fr["n"], (fr["v0"], fr["segs"]))

    def state(self, n):
        c = self.c
        p, cam, objs, blink, _ = c.done[n]
        c.arena(p)
        return {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": c.text(p),
                "late": bool((c.next.get(n) or p).b(n4chk.LATE)), "gone": c.gone(n, p), "red": c.red(p), "crate": c.crate.get(n)}

    def picture(self, n):
        """(rgb 0-255, "=" a frame of the machine or "~" the model)"""
        if n in self.fr:
            v, segs = self.fr[n]
            return (j4chk.fastp1.draw(v, segs)[0] * 255 // 31).astype(np.uint8), "="
        return self.c.d.draw(self.state(n), limit=16).rgb, "~"


def shown(run):
    """{v9_npic: the last tick that had begun before that picture did} of a run with the pilot's log"""
    import bisect
    t, n = [], []
    for ln in (Path(run) / "r5_log.txt").read_text(errors="replace").splitlines():
        f = ln.split()
        if f and f[0] == "T":
            n.append(int(f[1]))
            t.append(float(f[2]))
    return lambda at: n[bisect.bisect_right(t, at) - 1] if t and at > t[0] else 0


_arc = []


def arcade():
    """Every moment of nf1's runs that has its picture: [(run, tick, camera x, y, his x, y, state, {(type, x, y)})]"""
    if not _arc:
        import nf3com as C
        import nf3_state as ST
        for r in C.runs():
            m = ST.Moments(r)
            for t in m.run.ticks:
                q = m.run.trace.get(t)
                if q is None or t not in m.run.own:
                    continue
                _arc.append((r, t, q["cx"], q["cy"], q["x"], q["y"], q["st"], [(o["type"], o["x"], o["y"]) for o in q["objs"].values()]))
    return _arc


def nearest(c, n):
    """The arcade's moment nearest to the port's picture n."""
    p, cam, objs, blink, _ = c.done[n]
    L, E = c.L, c.en
    sl = L["SL_LEN"]
    mine = [(p.b(a + E["type"]), p.w(a + E["x"]), p.w(a + E["y"])) for a in [L["sl_blk"] + sl * i for i in range(2)] + [L["XS_B2"] + sl * i for i in range(9)]
            + [4 + sl * i for i in range(6)] + [L["XS_B5"] + sl * i for i in range(L.get("XS_N5", 0))] if p.b(a) and not p.b(a + E["hid"])]
    mine += [(0x12 if k < 3 else 0x13, p.w(L["fo_blk"] + sl * k + E["x"]), p.w(L["fo_blk"] + sl * k + E["y"])) for k in range(5)
             if p.b(L["LF_RAM"] + k) and not p.b(L["fo_blk"] + sl * k + E["hid"])]
    x, y, st = p.w(L["rx"]), p.w(L["ry"]), p.b(L["r_state"])
    best = (1e9, None)
    for r, t, cx, cy, ax, ay, ast, ob in arcade():
        d = 4 * (abs(cx - cam[0]) + abs(cy - cam[1]))
        if d >= best[0]:
            continue
        d += 2 * (abs(ax - x) + abs(ay - y)) + (40 if ast != st else 0)
        for q in mine:
            if cam[0] - 16 < q[1] < cam[0] + 272 and cam[1] < q[2] < cam[1] + 280:
                d += min([40] + [abs(o[1] - q[1]) + abs(o[2] - q[2]) for o in ob if o[0] == q[0]])
            if d >= best[0]:
                break
        if d < best[0]:
            best = (d, (r, t))
    return best


def sheet(ims, names, cols, k, out):
    from PIL import Image, ImageDraw
    h, w = max(i.shape[0] for i in ims), max(i.shape[1] for i in ims)
    rows = -(-len(ims) // cols)
    im = Image.new("RGB", (cols * (w * k + 8), rows * (h * k + 18)), (70, 0, 70))
    dr = ImageDraw.Draw(im)
    for i, (p, n) in enumerate(zip(ims, names)):
        x, y = i % cols * (w * k + 8) + 4, i // cols * (h * k + 18) + 2
        im.paste(Image.fromarray(np.repeat(np.repeat(p, k, 0), k, 1)), (x, y))
        dr.text((x, y + h * k + 2), n, fill=(255, 255, 255))
    im.save(out)


def main(argv):
    if len(argv) < 5:
        print(__doc__)
        return 2
    if argv[1] == "find":
        c = n4chk.Check(argv[2], argv[3])
        seen, at = dict(c.seen), []
        c.who5, c.letters, c.done, c.lines = {}, {}, {}, []
        keep = c.objects

        def objects(p):
            before = c.seen[argv[4]]
            out = keep(p)
            if c.seen[argv[4]] > before:
                at.append(p.n)
            return out
        c.objects = objects
        c.run()
        del seen
        print(len(at), "pictures:", at[:10], "...", at[10::max(1, len(at) // 20)])
        return 0
    out, k, cols = argv[2], int(argv[3]), int(argv[4])
    r = Run(argv[5], argv[6])
    ims, names = [], []
    if argv[1] == "sync":
        import nf3_pair
        tick = shown(argv[5])
        of = {n: tick(r.c.done[n][0].t0) + 1 for n in r.fr}             # (MAME's tick: the port's n is its n + 1)
        for w in argv[8].split(","):
            w = w.split(":")
            n = min(of, key=lambda k: abs(of[k] - int(w[0])))
            p, cam = r.c.done[n][:2]
            a = nf3_pair.two(argv[7], of[n], data=r.c.d if not nf3_pair._d else None)[0]
            q = nf3_pair._m[argv[7]][0].run.trace[of[n]]
            me = (cam[0], cam[1], p.w(r.c.L["rx"]), p.w(r.c.L["ry"]))
            off = "" if me == (q["cx"], q["cy"], q["x"], q["y"]) else f" ours {me} for {(q['cx'], q['cy'], q['x'], q['y'])}"
            ims.append(np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), r.picture(n)[0]], 1))
            names.append(f"arcade | ours   {argv[7]} tick {of[n]}  {w[1] if len(w) > 1 else ''}{off}")
            print(names[-1], f"(picture {n})")
        sheet(ims, names, cols, k, out)
        return 0
    for w in argv[7].split(","):
        w = w.split(":")
        n = int(w[0])
        if n not in r.c.done:
            print("no picture", n)
            continue
        im, mark = r.picture(n)
        cam = r.c.done[n][1]
        nm = f"{n}{mark} cam {cam[0]},{cam[1]}"
        if argv[1] == "pair":
            import nf3_pair
            d, at = (0, (w[1], int(w[2]))) if len(w) == 3 else nearest(r.c, n)
            a = nf3_pair.two(at[0], at[1], data=r.c.d if not nf3_pair._d else None)[0]
            im = np.concatenate([a, np.full((a.shape[0], 4, 3), 255, np.uint8), im], 1)
            nm = f"arcade {at[0]} {at[1]} | " + nm + (f" ({d})" if d else "")
            print(nm)
        ims.append(im)
        names.append(nm)
    sheet(ims, names, cols, k, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
