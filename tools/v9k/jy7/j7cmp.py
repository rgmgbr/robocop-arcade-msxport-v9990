#!/usr/bin/env python3
"""The running fight's pictures (tools/v9k/jy7/j7.tcl) against jy3's model, v9pic4.py (step jy7).

    j7cmp.py RUNDIR [--sheet OUT.png N] [--only K ...] [--limit] [--v]

For each picture kept (pNNNNN.*): the V9990's picture from its memory, its registers and its sprite table (the HUD's entries left
out, no 16-a-line rule, or with --limit the rule), as entries (bank x 16 + pen); the model's from the state the rules held when it
was built (the .j7 file): the objects as the arcade has them, the vehicles, arms and claws whole, and the model takes them apart
by its own rule. Every pixel is compared. Prints the pictures that differ, where, and what stands there; then the totals, the
lines over 16 (the real table's entries, hidden ones too) and who stands on them.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "jy3"))
import v9pic4 as P  # noqa: E402

H, W = 212, 256
REST = (2046, 1791)
VY = 535


def patterns(v, base):
    a = v[base:base + 0x40000].reshape(-1, 8, 32, 4).transpose(0, 2, 1, 3).reshape(-1, 8, 4)
    return np.stack([a >> 4, a & 15], -1).reshape(-1, 8, 8)


class Shot:
    """A dump: the two layers' pens, the sprites."""

    def __init__(self, prefix):
        self.v = np.frombuffer(Path(f"{prefix}.v9vram").read_bytes(), np.uint8)
        self.r = [int(x) for x in Path(f"{prefix}.v9regs").read_text().split()]
        self.pal = np.array([int(x) for x in Path(f"{prefix}.v9pal").read_text().split()]).reshape(64, 4)[:, :3] & 31
        self.st = {}
        self.obj = []
        for ln in Path(f"{prefix}.j7").read_text().splitlines():
            p = ln.split()
            if not p:
                continue
            if p[0] == "o":
                self.obj.append(p[1:])
            else:
                self.st[p[0]] = [float(x) if "." in x else int(x) for x in p[1::1]] if p[0] not in ("flow",) else p[1:]

    def layers(self):
        r, v = self.r, self.v
        ax, ay = r[19] + 8 * r[20], (r[17] + 256 * r[18]) & 511
        bx, by = r[23] + 8 * r[24], (r[21] + 256 * r[22]) & 511
        out = []
        for nt, base, x0, y0 in ((0x7C000, 0, ax, ay), (0x7E000, 0x40000, bx, by)):
            nm = v[nt:nt + 8192].reshape(64, 64, 2).astype(np.int64)
            nm = (nm[:, :, 0] + 256 * nm[:, :, 1]) & 0x1FFF
            pats = patterns(v, base)
            y, x = (np.arange(H) + y0) & 511, (np.arange(W) + x0) & 511
            n = nm[np.ix_(y >> 3, x >> 3)]
            out.append(pats[n, (y & 7)[:, None], (x & 7)[None, :]].astype(np.int64))
        return out

    def table(self):
        t = self.v[0x3FE00:0x3FE00 + 500].reshape(125, 4).astype(int)
        return [(i, (y + 1) & 255, n, x + 256 * (a & 3) - (1024 if x + 256 * (a & 3) > 1008 else 0), a) for i, (y, n, x, a) in enumerate(t)]

    def picture(self, hud, limit=None):
        """The entries of every pixel without the first hud sprites; the sprites a line, all of them."""
        A, B = self.layers()
        off = self.r[13] & 15
        ent = np.where(B > 0, B + ((off & 12) << 2), 0)
        ent = np.where(A > 0, A + ((off & 3) << 4), ent)
        front = A > 0
        taken = np.zeros((H, W), bool)
        cnt = np.zeros(H, int)
        window = (self.r[25] & 0x0E) << 14
        own = np.full((H, W), -1)
        for i, y, n, x, a in self.table():
            ys = [(y + k) & 255 for k in range(16)]
            lines = [(k, q) for k, q in enumerate(ys) if q < H]
            if a & 0x10:
                continue
            pat = window + 128 * (n & 0xF0) + 8 * (n & 0x0F)
            for k, q in lines:
                cnt[q] += 1
                if limit and cnt[q] > limit:
                    continue
                if i < hud:
                    continue
                d = self.v[pat + 128 * k:pat + 128 * k + 8]
                px = np.stack([d >> 4, d & 15], -1).reshape(16)
                for j in range(16):
                    xx = x + j
                    if 0 <= xx < W and px[j] and not taken[q, xx]:
                        taken[q, xx] = True
                        if not (a & 0x20 and front[q, xx]):
                            ent[q, xx] = ((a >> 2) & 0x30) + px[j]
                            own[q, xx] = i
        return ent, cnt, own


def shots_off(s, d):
    """His shots, then the enemies' bullets, that gave way on a line past 16 (m7_shy): their places in the list of objects. Hidden entries among theirs, no
    entry where the shot's piece would be; as many of these as of those, or none is taken for hidden (the pixels then tell)."""
    if "xs" not in s.st or not hasattr(s, "v"):                 # (no dump read: tools/v9k/jy7/j7side.py)
        return set()
    w3, sp = d.o.get("M4_W3", 0), d.o.get("M4_SPARK", 0)
    n = set(range(985, 990)) | set(range(1050, 1066)) | set(range(w3, w3 + 96)) | set(range(1002, 1050)) | set(range(sp, sp + 4))
    mine = [i for i, e in enumerate(s.obj) if len(e) == 4 and e[0].isdigit() and int(e[0]) in n]
    if not mine:
        return set()
    boom = range(d.o["M4_EXPL"], d.o["M4_EXPL"] + 36)
    pre = 0                                                     # what stands between the explosions and his shots: HELP's cells
    for e in s.obj[:mine[0]]:
        if len(e) == 4 and e[0].isdigit() and int(e[0]) not in boom:
            pre += sum(-16 < int(e[1]) + w[3] < 256 and -16 < int(e[2]) + w[4] < 212 for w in d.rec(d.number(int(e[0]))))
    t = s.table()[s.st["hud"][0] + sum(s.st["xs"][3::4]) + pre:]
    gone = []
    for i in mine:
        num, x, y, _ = s.obj[i]
        want = [(int(x) + w[3], int(y) + w[4]) for w in d.rec(d.number(int(num)))]
        want = [(x, y) for x, y in want if -16 < x < 256 and -16 < y < 212]
        if want and not any((e[3], e[1] - (256 if e[1] > 239 else 0)) in want for e in t[:len(mine)] if not e[4] & 0x10):
            gone.append(i)
    off = sum(1 for e in t[:len(mine)] if e[4] & 0x10 and e[1] == 0xE1)
    return set(gone) if len(gone) == off else set()


def state(s, d):
    """The moment as v9pic4.py takes it: the objects drawn, the vehicles and their parts whole from the rules' bytes."""
    o = d.o
    cx, cy = s.st["cam"]
    mine = set()
    for k, c in (("VEH", 4), ("RIDER", 2), ("ARM", 2), ("CLAW", 4), ("CLAWF", 4), ("TIP", 2), ("VCOV", 46)):
        mine |= set(range(o[f"M4_{k}"], o[f"M4_{k}"] + c))
    g = [s.st["g0"], s.st["g1"]]
    veh, arm, claw = [None, None], [None, None], [[], []]
    for f in (0, 1):
        q = g[f]
        if q[0] not in (1, 2):
            continue
        x = q[2] + 256 * q[3]
        fr = (q[12] - 1) & 1
        veh[f] = [o["M4_VEH"] + 2 * f + fr, x, VY, 1 if q[21] else 0]
        ay = q[29] + 256 * q[30]
        if q[27] & 1:
            arm[f] = [o["M4_ARM"] + f, x + (48 if f else -48), ay, 0]
        for k in (1, 0):
            b = 34 + 7 * k
            if q[b] & 1:
                dx = q[b + 2] + 256 * q[b + 3]
                dx -= 65536 if dx > 32767 else 0
                dx += 1 if q[1] + q[b + 1] > 255 else 0          # the two fractions' carry (jy9: the arcade's claws have an x of their own)
                claw[f].append([o["M4_CLAW"] + 2 * f + k, x + dx, ay + 16, 0])
    fd = s.st.get("m7_fd")
    if fd:                                                      # a flash with no room for its sprites is not shown (m7_fld)
        for f in (0, 1):
            if veh[f] and s.st[f"m7_md{f}"][0] in (1, 2):
                veh[f][3] = 1 if veh[f][3] and fd[f] == 1 else 0
    for f in (0, 1):                                            # a hit's second tick: its arm and its claws in green too (m7_grc, jy9)
        if veh[f] and veh[f][3] and g[f][21] == 1:
            for q in ([arm[f]] if arm[f] else []) + claw[f]:
                q[3] = 1
    mv = s.st["m7_mv"][0]
    ar = s.st["ar"][0]
    objs, owners = [], []

    def add(q, w):
        objs.append(q)
        owners.append(w)
    lst = []
    xs = s.st.get("xs")                                         # the explosions listed and then found without room (m7_xpl), front one first
    q = s.st.get("ex")
    drop = [(q[8 * k + 2] + 256 * q[8 * k + 3], q[8 * k + 4] + 256 * q[8 * k + 5]) for k in range(8) if xs[4 * k] in (2, 3) and xs[4 * k + 3]] if xs and q else []
    obj = list(s.obj)                                           # one that grew too wide for its lines: its fourth frame drawn over it as the list
    if ["L2"] in [list(e) for e in obj]:                        # was whole (jy9), in its place
        n = [list(e) for e in obj].index(["L2"])
        for i in range(n, len(obj)):
            e = obj[i]
            if len(e) == 4 and e[0].isdigit() and int(e[0]) - o["M4_EXPL"] == 18:
                k = next(k for k in range(n) if len(obj[k]) == 4 and obj[k][0].isdigit() and 6 <= int(obj[k][0]) - o["M4_EXPL"] < 18 and obj[k][1:3] == e[1:3])
                obj[k], obj[i] = e, ("END",)
    shy = shots_off(s, d)
    for i, e in enumerate(obj):
        if e[0] in ("R1", "TIP", "L3", "L2", "END"):
            if e[0] not in lst:                                 # (a flash taken back lays the crew and the tip again: m7_unf)
                lst.append(e[0])
            continue
        if i in shy:
            continue
        num, x, y, gr = e
        num = int(num) if num.lstrip("-").isdigit() else num
        if isinstance(num, int) and num in mine:
            continue
        if isinstance(num, int) and 0 <= num - o["M4_EXPL"] < 36 and (int(x) + cx, int(y) + cy) in drop:
            drop.remove((int(x) + cx, int(y) + cy))
            continue
        lst.append([num, int(x) + cx, int(y) + cy, 1 if int(gr) else 0])
    for e in lst:
        if e in ("R1", "TIP"):                                  # the left one before the right one's riders, the right one after them
            if mv == (1 if e == "R1" else 0) and veh[mv]:
                add(veh[mv], f"v{mv}")
        elif e == "L3":
            for f in (1, 0):
                if veh[f] and f != mv:
                    add(veh[f], f"v{f}")
        elif e == "L2":
            for f in (1, 0):
                if arm[f]:
                    add(arm[f], f"a{f}")
            for f in (1, 0):
                for q in claw[f]:
                    add(q, f"c{f}")
        elif e == "END":
            pass
        else:
            add(e, "o")
    st = {"cam": [cx, cy - 36], "objs": objs, "owners": owners, "blink": 1}
    if ar and mv < 2:
        st["moving"] = mv
    elif ar:
        st["moving"] = 0                                        # (nobody: the scenery alone)
    return st, veh, arm, claw


def talk(root=Path(__file__).resolve().parents[3]):
    """The arrest's talk (tools/msxtalk.py's talk.inc): the glyphs (8 x 8, 1 where the pen writes), the lines' glyph numbers, their x."""
    t = next(root.glob("build/**/talk.inc")).read_text()

    def block(name):
        out = []
        for ln in t[t.index(f"{name}:") + len(name) + 1:].splitlines():
            q = ln.split(";")[0].strip()
            if not q:
                continue
            if not q.startswith("db"):
                break
            out += [int(x.strip().rstrip("h"), 16) if x.strip().endswith("h") else int(x) for x in q[2:].split(",")]
        return out
    eq = {a: int(b) for a, b in re.findall(r"^(TK_\w+):?\s+equ\s+(\d+)", t, re.M)}
    g = np.array(block("tk_glyph"), np.uint8).reshape(eq["TK_CELLS"], 8, 4)
    g = np.stack([g >> 4, g & 15], -1).reshape(-1, 8, 8) == 15
    return g, (block("tk_line1"), block("tk_line2")), (eq["TK_X1"], eq["TK_X2"])


TALK = None


def box(m, ar):
    """The talk's box over the model's picture m: (AR_BOX, AR_LN, AR_NC, AR_CU); black entry 2, the text entry 11 on its 10th row."""
    global TALK
    TALK = TALK or talk()
    g, lines, xs = TALK
    m[0:108, 16:240] = 2
    if ar[1]:
        cells = lines[ar[1] - 1][:ar[2]] + ([1] if ar[3] & 1 else [])
        for k, c in enumerate(cells):
            x = xs[ar[1] - 1] + 8 * k
            m[44:52, x:x + 8][g[c]] = 11


def main(argv):
    run = Path(argv[1])
    only = {int(x) for x in argv[argv.index("--only") + 1:]} if "--only" in argv else None
    verb = "--v" in argv
    lim = 16 if "--limit" in argv else None
    d = P.Data()
    files = sorted(run.glob("p*.j7"))
    bad, tot = [], 0
    over, worst = Counter(), []
    seen = Counter()
    for f in files:
        k = int(f.stem[1:])
        if only and k not in only:
            continue
        s = Shot(str(f)[:-3])
        st, veh, arm, claw = state(s, d)
        hud = s.st["hud"][0]
        ent, cnt, own = s.picture(hud, lim)
        try:
            p = d.draw(st, hud=False)
        except Exception as e:                                  # noqa: BLE001
            print(k, "the model:", repr(e)[:200])
            bad.append(k)
            continue
        m = np.array(p.ent).reshape(H, W).copy()
        if s.st["ar_blk"][41]:
            box(m, s.st["ar_blk"][41:45])
        diff = ent != m
        tot += 1
        seen[(s.st["ar"][0], s.st["m7_mv"][0], s.st["m7_md0"][0], s.st["m7_md1"][0])] += 1
        mx = int(cnt.max())
        over[mx] += 1
        if mx > 16:
            worst.append((mx, int((cnt > 16).sum()), k))
        if diff.any():
            ys, xs = np.nonzero(diff)
            bad.append(k)
            if verb or len(bad) < 30:
                who = Counter(st["owners"][w - 1] if 0 < w <= len(st["owners"]) else str(w) for w in np.array(p.who).reshape(H, W)[diff])
                print(f"p{k:05d} t {s.st['t'][0]} {int(diff.sum())} px, x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}; whose (model) {dict(who.most_common(4))}; "
                      f"entries {Counter(zip(ent[diff].tolist(), m[diff].tolist())).most_common(3)}; mv {s.st['m7_mv'][0]} md {s.st['m7_md0'][0]}{s.st['m7_md1'][0]} w {s.st['m7_w']}")
    print(f"{tot} pictures, {len(bad)} differ; by (arena, layer A, modes): {dict(seen)}")
    print("the most sprites on a line -> pictures:", dict(sorted(over.items())))
    if worst:
        print("over 16:", len(worst), "pictures; the worst:", sorted(worst, reverse=True)[:8])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
