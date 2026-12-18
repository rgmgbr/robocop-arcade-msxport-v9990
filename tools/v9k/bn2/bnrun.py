#!/usr/bin/env python3
"""A MAME run of the bonus round (tools/v9k/bn1/bn1.lua's folder) against the same run played in the ROM by
tools/v9k/bn2/bnrun.tcl (bn2, 2026-12-18).

    bnrun.py gen RUN OUT.tcl [full] [en=N]   the run's stick and random bytes, a step an arcade frame from the shooting's
                                             set-up on (RUN: a run with the spawners' random word in "rnd", -1: not read)
    bnrun.py cmp RUN OUT                     every step's state (OUT/br_steps.bin) against the run's record of that frame
    bnrun.py pics OUT                        the pictures' timing, the sprites a line of every picture (br_pics.txt, br_sat.bin)
    bnrun.py shots RUN OUT                   the pictures captured (OUT/pNNNNN.*) against MAME's of the same frames, in 5 bits
    bnrun.py sheet RUN OUT FILE.png N...     pictures captured beside MAME's of the same frames, two pairs a row (N: the steps)
    bnrun.py frames RUN OUT A-B F            the frames captured in a row from the seconds A to B (OUT/sSSS.sss.*) against b0 + F on
    bnrun.py snd RUN OUT                     the sound effects, by step, against the run's sound commands
    bnrun.py model RUN OUT [256]             every picture's names, sprites and colours at 4 lines (OUT/br_vram.bin) against
                                             bn1's model of the arcade's frame (p1model.py, equal to MAME's pictures)

The step n of the round (msx/far9.asm bn_step, 1 on) is the arcade's frame b0 + 98 + n (b0: the round's mode on).
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2]), str(HERE.parents[1] / "bn1")]
from arc import Run  # noqa: E402

FIRST = 98
SL, REC = 20, 4 + 376 + 4 + 1 + 2 + 1
LINE = 1368 / 21.47727e6                        # a V9990 line


def setup(run):
    return next(i for i in range(run.n) if run.line(i)["s"] == "1.0")


def gen(argv):
    run, out = Run(argv[0]), argv[1]
    opt = argv[2:]
    en = next((int(o[3:]) for o in opt if o.startswith("en=")), 0)
    i0 = setup(run)
    js, rs = [], []
    for i in range(i0 + 1, run.n):
        ln = run.line(i)
        js.append(int(ln["j"], 16))
        rs.append(int(ln["rnd"]))
        if ln["B235"] == "1":
            break
    on = [bool(int(run.text(run.idx(run.b0 + FIRST + n))[3, 1]) & 0xFF) for n in range(1, 120)]
    up = next(n for n in range(2, 119) if on[n - 1] and not on[n - 2])      # 1UP comes at step `up`
    Path(out).write_text(f"set ::br_j {{{' '.join(map(str, js))}}}\nset ::br_r {{{' '.join(map(str, rs))}}}\n"
                         f"set ::br_full {int('full' in opt)}\nset ::br_en {en}\nset ::br_up {(33 - up) & 63}\n")
    print(f"{out}: {len(js)} steps after the set-up (record {i0}, b0 + {run.frame(i0) - run.b0}), "
          f"{sum(r >= 0 for r in rs)} random bytes read")


def steps(folder):
    raw = np.fromfile(Path(folder) / "br_steps.bin", np.uint8)
    return raw[:len(raw) // REC * REC].reshape(-1, REC)


def ours(r):
    """A step's state: the slots, then the variables, as the arcade's words."""
    b = r[4:]
    w = lambda o: int(b[o]) | int(b[o + 1]) << 8
    s = {}
    for k in range(16):
        o = SL * k
        s[k] = (int(b[o]), int(b[o + 1]), w(o + 3), w(o + 6), int(b[o + 8]), int(b[o + 9]), int(b[o + 10]), w(o + 11),
                w(o + 13), int(b[o + 15]), int(b[o + 16]), w(o + 17))
    v = 16 * SL
    s["st"], s["k"], s["t"], s["c4"] = f"{b[v]}.{b[v + 1]}", w(v + 2), int(b[v + 4]), int(b[v + 5])
    s["hit"], s["nh"], s["np"] = int(b[v + 9]) * 16 + int(b[v + 10]), w(v + 11), w(v + 13)
    s["pc"], s["pts"] = w(v + 17), w(v + 21)
    s["lk"], s["lfc"], s["lsz"] = int(b[v + 25]) & 1, int(b[v + 28]), int(b[v + 29])
    s["cx"], s["cy"] = w(v + 31), w(v + 34)
    s["en"], s["max"] = int(b[v + 38]), int(b[v + 39])
    s["score"] = "".join(f"{int(x):02x}" for x in b[376:380])
    return s


def compare(argv):
    run, rec = Run(argv[0]), steps(argv[1])
    i0 = setup(run)
    cam = 256 if "256" in argv[2:] else 0
    n0 = next(i for i in range(len(rec)) if rec[i, 2] | rec[i, 3] << 8)      # the first step with the shooting set up before it
    print(f"{len(rec)} steps; the shooting set up by step {n0} (the arcade's frame + {run.frame(i0) - run.b0}, step "
          f"{run.frame(i0) - run.b0 - FIRST})")
    bad, n, kinds, upto = 0, 0, Counter(), ""
    for q in range(len(rec)):
        i = i0 + q - n0
        if i < 0 or i >= run.n:
            continue
        a, ln = ours(rec[q]), run.line(i)
        dif = []

        def eq(name, mine, theirs):
            if mine != theirs:
                dif.append((name, mine, theirs))
        eq("state", a["st"], ln["s"])
        if "k" in ln and ln["s"][0] in "12":    # (the runs before bn1's log had it: without)
            eq("k", a["k"], int(ln["k"]))
        if ln["s"] not in ("0.0", "0.1", "0.2") or q > 3:
            eq("TIME", a["t"], max(0, int(ln["T"])))      # (the arcade's goes on to -1 at TIME OVER, shown as 00)
        eq("HITS", a["hit"], run.byte(i, 0xFFB4C8) * 16 + run.byte(i, 0xFFB4C9))
        eq("hits", a["nh"], int(ln["h"]))
        eq("presented", a["np"], int(ln["p"]))
        if ln["s"][0] == "2":
            eq("percent", a["pc"], int(ln["pc"], 16))
            eq("points", a["pts"], int(ln["pt"]))
        eq("energy", a["en"], int(ln["e"]))
        eq("maximum", a["max"], int(ln["m"]))
        if ln["s"][0] == "1":
            eq("cross", (a["cx"], a["cy"]), (run.var(i, 0xFFB4F0) - cam, run.var(i, 0xFFB4F4) - cam))
            eq("lock", a["lk"], run.byte(i, 0xFFB4EE) & 1)
            if i > i0:
                eq("box", (a["lfc"], a["lsz"]), (run.var(i, 0xFFB4FC), run.var(i, 0xFFB4FA)))
            for k in range(16):
                o = 0xFF8FC6 + 40 * k if k < 15 else 0xFF921E
                f, m = run.byte(i, o), a[k]
                if (f ^ m[0]) & 0x80:
                    dif.append((f"slot {k} live", m[0], f))
                elif f & 0x80 and k == 15:      # (the gun: under the crosshair, its frame)
                    eq("gun", (m[0] & 0x71, m[5]), (f & 0x71, run.obj(i, o + 12)))
                elif f & 0x80:
                    eq(f"slot {k}", (m[0] & 0x71, m[1] & 0x40) + m[2:6],
                       (f & 0x71, run.byte(i, o + 1) & 0x40, run.obj(i, o + 2) - cam, run.obj(i, o + 6) - cam,
                        run.obj(i, o + 10), run.obj(i, o + 12)))
        n += 1
        if dif:
            bad += 1
            for d in dif:
                kinds[d[0]] += 1
            if bad <= 12:
                print(f"  step {q} (+{run.frame(i) - run.b0}) {ln['s']}: {dif[:4]}")
        upto = f"+{run.frame(i) - run.b0} {ln['s']}"
    print(f"{n} steps compared up to {upto}: {bad} differ {dict(kinds)}")
    return bad


def pics(argv):
    d = Path(argv[0])
    v, rows, ends, made, tail = [], {}, {}, [], ""
    for ln in open(d / "br_pics.txt"):
        p = ln.split()
        if p[0] == "v":
            v.append((int(p[1]), int(p[2]), float(p[3])))
        elif p[0] == "r":
            rows[len(v) - 1] = float(p[1])
        elif p[0] == "e":
            ends[len(v) - 1] = float(p[1])
        elif p[0] == "p":
            t_p = float(p[1])
        elif p[0] == "q":
            made.append((len(v) - 1, t_p, float(p[1])))
        else:
            tail = ln.strip()
    t = np.array([x[2] for x in v])
    n = np.round((t - t[0]) / (262 * LINE)).astype(int)
    phase = (t - n * 262 * LINE).min()          # the VI by the earliest entry of all
    late = (t - n * 262 * LINE - phase) / LINE
    ry = np.array([x[1] for x in v])
    first = int(np.argmax(ry))
    last = len(ry) - 1 - int(np.argmax(ry[::-1]))
    gap = np.diff(n)[first:last]
    print(f"{len(v)} V9990 frames, {int(ry.sum())} with a new picture (frames {first}-{last}); frames without a VI: "
          f"{int((gap - 1).sum())}; entry up to {late[first:last + 1].max():.1f} lines after the VI")
    ln = lambda q, x: (x - n[q] * 262 * LINE - phase) / LINE
    r = np.array([ln(q, x) for q, x in rows.items() if ry[q]])
    e = np.array([ln(q, x) for q, x in ends.items() if ry[q]])
    print(f"the table and the rows written at {r.max():.1f} lines after the VI at most (the picture's line 0: 50), the palette and "
          f"the rest by {e.max():.1f}; over 50: {int((r > 50).sum())}")
    k = np.array([x[2] - x[1] for x in made]) * 1000
    w = np.array([ln(q, b) for q, a, b in made])
    s = np.array([v[q][0] for q, a, b in made])
    top = np.argsort(-w)[:6]
    print(f"a picture made in {k.mean():.2f} ms, {k.max():.2f} at most; ready {w.mean():.0f} lines after the VI (a frame: 262), at most "
          f"{', '.join(f'{w[i]:.0f} (step {s[i]})' for i in top)}; over 262: {int((w > 262).sum())}")
    miss = [(v[q][0], q) for q in range(first, last) if not ry[q]]
    st = np.array([x[0] for x in v])
    jumps = Counter(np.diff(st[first:last + 1]).tolist())
    print(f"frames without a new picture: {len(miss)} ({len(miss) / max(1, last - first):.3f}; the arcade's 57.44 in 60: 0.043); "
          f"the steps from a frame to the next: {dict(jumps)}")
    two = [int(st[q + 1]) for q in range(first, last) if st[q + 1] - st[q] > 1]
    if two:
        print("  two steps in a picture at steps", two[:20])
    print(tail)
    raw = np.fromfile(d / "br_sat.bin", np.uint8)
    raw = raw[:len(raw) // 504 * 504].reshape(-1, 504)
    worst, wl, most = 0, None, 0
    hist = Counter()
    for q in raw:
        c = np.zeros(260, int)
        m = int(q[2])
        live = 0
        for k in range(m):
            y, p, x, a = (int(b) for b in q[4 + 4 * k:8 + 4 * k])
            top = (y + 1) & 255
            live += not (y == 0xE0 and a & 0x10)
            for g in range(16):
                L = (top + g) & 255
                if L < 212:
                    c[L] += 1
        hist[int(c.max())] += 1
        most = max(most, live)
        if c.max() > worst:
            worst, wl = int(c.max()), (int(q[0]) | int(q[1]) << 8, int(c.argmax()))
    if len(raw):
        print(f"{len(raw)} sprite tables: {worst} sprites a line at most (step {wl[0]}, line {wl[1]}), {most} entries; "
              f"pictures by their fullest line: {dict(sorted(hist.items()))}")


def shots(argv, files=None):
    import json
    from collections import defaultdict
    from p1model import layout
    from arc import V
    from shot import frame
    run, d = Run(argv[0]), Path(argv[1])
    data = json.loads((Path(__file__).resolve().parents[3] / "build/v9k/bonus/v9bonus.json").read_text())
    listed = {(tuple(m["from"]), tuple(m["to"])) for m in data["merges"]}
    tot, bad, exact, used, sheet = 0, 0, 0, Counter(), []
    for f, n in files or [(f, int(f.stem[1:])) for f in sorted(d.glob("p*.v9bands"))]:
        fr = run.b0 + FIRST + n
        if fr not in run.snaps:
            print(f"step {n}: no snapshot of frame {fr}")
            continue
        pic, notes = frame(d / f.stem)
        exp = V.to5(layout(run.snap(fr))).astype(np.int64)
        ys, xs = np.nonzero((pic != exp).any(2))
        other = defaultdict(list)
        for y, x in zip(ys, xs):
            k = (tuple(exp[y, x].tolist()), tuple(pic[y, x].tolist()))
            if k in listed:
                used[k] += 1
            elif (y >= 200 or y < 8) and (0, 28, 0) in k:       # (the box goes behind other text rows here: the layout)
                used["the lock box among the text rows", ""] += 1
            else:
                other[k].append((int(x), int(y)))
        tot += 1
        exact += not len(ys)
        rest = sum(map(len, other.values()))
        bad += rest > 0
        flag = {k: v for k, v in notes.items() if k in ("bad", "vram", "off") and any(x > 0 for x in (v if isinstance(v, list) else [v]))}
        if rest or flag or "v" in argv[2:]:
            pts = [p for v in other.values() for p in v]
            box = (f" x {min(p[0] for p in pts)}-{max(p[0] for p in pts)} y {min(p[1] for p in pts)}-{max(p[1] for p in pts)}" if pts else "")
            print(f"{f.stem} step {n} (+{FIRST + n}) {run.line(run.idx(fr))['s']}: {len(ys)} pixels differ, {rest} not listed{box}"
                  f" {[(k, len(v)) for k, v in sorted(other.items(), key=lambda q: -len(q[1]))[:3]]} {flag or ''}")
    print(f"{tot} pictures: {exact} exactly MAME's, {tot - exact - bad} but for the listed colours, {bad} otherwise")
    for m, k in used.most_common():
        print(f"  {m[0]} -> {m[1]}: {k} pixels")
    return bad


def sheet(argv):
    from PIL import Image, ImageDraw
    from p1model import layout
    from arc import V
    from shot import frame
    run, d, out, ns = Run(argv[0]), Path(argv[1]), argv[2], [int(x) for x in argv[3:]]
    w, h = 2 * 257 + 8, 212 + 15
    im = Image.new("RGB", (2 * w, -(-len(ns) // 2) * h), (70, 0, 70))
    dr = ImageDraw.Draw(im)
    for i, n in enumerate(ns):
        pic, (x, y) = frame(d / f"p{n:05d}")[0], (i % 2 * w + 3, i // 2 * h + 1)
        mame = V.to5(layout(run.snap(run.b0 + FIRST + n))).astype(np.int64)
        for k, (p, name) in enumerate(((mame, "the arcade (MAME)"), (pic, "the V9990"))):
            im.paste(Image.fromarray((p * 255 // 31).astype(np.uint8)), (x + 257 * k, y))
            dr.text((x + 257 * k, y + 212), f"{name}, step {n}", fill=(255, 255, 255))
        print(f"step {n}: {int((pic != mame).any(2).sum())} pixels differ")
    im.save(out)
    return 0


def frames(argv):
    d = Path(argv[1])
    t = [float(x) for x in argv[2].split("-")]
    files = [f for f in sorted(d.glob("s*.v9bands")) if t[0] <= float(f.stem[1:]) <= t[1]]
    return shots(argv[:2] + ["v"], [(f, int(argv[3]) - FIRST + k) for k, f in enumerate(files)])


def snd(argv):
    """The requests by step. His gun's row here is $02 (its own level: mkbnsfx.py), in the arcade $0F."""
    run, d = Run(argv[0]), Path(argv[1])
    i0 = run.b0 + FIRST
    theirs = [(f - i0, c) for f, c in run.snd if f >= run.b0 + 90]
    mine = [(int(ln.split()[0]), int(ln.split()[1], 16)) for ln in open(d / "br_snd.txt")]
    mine = [(n, 0x0F if c == 0x02 else c) for n, c in mine if n]        # step 0: before the round
    print("MAME", len(theirs), theirs[:12])
    print("ours", len(mine), mine[:12])
    for code in sorted({c for _, c in theirs} | {c for _, c in mine}):
        a, b = [f for f, c in theirs if c == code], [f for f, c in mine if c == code]
        k = min(len(a), len(b))
        print(f"  {code:02X}: MAME {len(a)}, ours {len(b)}; ours - MAME by step: {dict(Counter(y - x for x, y in zip(a[:k], b[:k])))}")


KNOWN = ("1UP before its first blink (bnrun.tcl sets its phase: not the ROM's)",
         "TIME OVER's first picture: its text's whites in the place of the burst's two lightest colours")


def model(argv):
    import p1model as P
    run, d = Run(argv[0]), Path(argv[1])
    cam = 256 if "256" in argv[2:] else 0
    D = P.Data(Path(__file__).resolve().parents[3] / "build/v9k/bonus")
    size = 8 + 512 + 3456 + 256 + 3 * 257
    raw = np.fromfile(d / "br_vram.bin", np.uint8)
    raw = raw[:len(raw) // size * size].reshape(-1, size)
    nb = np.frombuffer((d / "br_nb.bin").read_bytes(), "<u2").reshape(27, 64)[:, :32]
    print(f"layer B's names: {int((nb != D.namesB + P.BASE_B).sum())} differ")
    crc = Counter(bytes(r[4:8]) for r in raw)
    print(f"{len(raw)} pictures; the patterns' memory: {len(crc)} state{'s' * (len(crc) > 1)}")
    kinds, first, bad, seen = Counter(), {}, 0, 0

    def note(kind, what):
        kinds[kind] += 1
        first.setdefault(kind, what)
    visible = lambda q: any((q[0] + 1 + g) & 255 < 212 for g in range(16)) and (q[2] < 256 or q[2] > 1008)
    for r in raw:
        n = int(r[0]) | int(r[1]) << 8
        i = run.idx(run.b0 + FIRST + n)
        if i < 1 or i >= run.n:
            continue
        st = P.state_of(run, i, cam)
        A, _, spr = P.draw(D, st)
        seen += 1
        k0 = sum(c for k, c in kinds.items() if k not in KNOWN)
        names = np.frombuffer(r[520:3976].tobytes(), "<u2").reshape(27, 64)[:, :32].astype(np.int64)
        want = A + np.where(A >= 0, P.BASE_A, 0)
        if (names != want).any():
            q = np.argwhere(names != want)
            if n < 16 and all(y in (0, 1) and x < 12 for y, x in q):
                note(KNOWN[0], n)
            else:
                note("names", (n, len(q), q[0].tolist(), int(names[tuple(q[0])]), int(want[tuple(q[0])])))
        sat = r[8:508].reshape(-1, 4).astype(int)
        mine = [(int(y), int(p), int(x) | (int(a) & 3) << 8, int(a) & 0xFC) for y, p, x, a in sat if not a & 0x10]
        theirs = [(int(y), int(p), int(x), int(a)) for y, p, x, a in spr]
        mine, theirs = [q for q in mine if visible(q)], [q for q in theirs if visible(q)]
        if sorted(mine) != sorted(theirs):
            note("sprites", (n, st["cross"], [q for q in mine if q not in theirs][:3], [q for q in theirs if q not in mine][:3]))
        elif mine != theirs:                    # (another order shows only where two sprites meet, not both in one pen)
            at, seq = {}, []
            for k, q in enumerate(theirs):
                at.setdefault(q, []).append(k)
            seq = [at[q].pop(0) for q in mine]
            pens = lambda q: {(q[3] >> 6) * 16 + int(v) for v in np.unique(D.spr(q[1])) if v}
            near = lambda p, q: (abs((p[0] + 1 & 255) - (q[0] + 1 & 255)) < 16 and abs(p[2] - q[2]) < 16
                                 and len(pens(p) | pens(q)) > 1)
            if any(seq[a] > seq[b] and near(mine[a], mine[b]) for a in range(len(seq)) for b in range(a + 1, len(seq))):
                note("sprites' order where they meet", n)
        pal, bb = P.palettes(D, st)
        at = 3976
        for line in (0, 130, 165, 205):
            if line:
                at += 1
            mp = r[at:at + 256].reshape(64, 4)[:, :3].astype(int) & 31
            r13 = int(r[2]) if not line else int(r[at - 1])
            at += 256
            dif = [p for p in range(64) if p % 16 and tuple(mp[p]) != tuple(int(v) for v in pal[line][p])]
            if dif:
                over = run.line(i)["s"] == "2.0" and run.line(i - 1)["s"] == "1.0" and dif == [6, 7]
                note(KNOWN[1] if over else f"colours at line {line}",
                     (n, dif, [tuple(int(v) for v in mp[p]) for p in dif[:2]], [tuple(int(v) for v in pal[line][p]) for p in dif[:2]]))
            if (r13 >> 2 & 3) != bb[line]:
                note(f"layer B's bank at line {line}", (n, r13))
            if (r13 ^ D.eq["V9B_R13L"]) & 0xF3:
                note(f"R#13 but for layer B's bank at line {line}", (n, r13))
        bad += sum(c for k, c in kinds.items() if k not in KNOWN) > k0
    print(f"{seen} pictures compared: {bad} differ" + (", but for:" if kinds and not bad else ""))
    for k, c in kinds.most_common():
        print(f"  {k}: {c}, first {first[k]}")
    return bad


if __name__ == "__main__":
    cmd = {"model": model, "gen": gen, "cmp": compare, "pics": pics, "shots": shots, "frames": frames, "snd": snd, "sheet": sheet}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not cmd:
        raise SystemExit(__doc__)
    raise SystemExit(1 if cmd(sys.argv[2:]) else 0)
