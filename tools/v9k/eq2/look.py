#!/usr/bin/env python3
"""What a player's eyes would stop at in a whole game (eq2v, 2026-12-21): reads the frames that tools/v9k/eq2/eyes.tcl kept (tools/v9k/eq2/film.py draws them).

    look.py --see RUN... [--like RUN...]   goes through each run once: RUN/look.npz (a line a frame), RUN/look.json (what was met), and a table by round
    look.py --table RUN...          the table again, from look.json
    look.py --sheet RUN KIND OUT.png [N] [ROUND]    the N (12) biggest of a kind: the picture before, the picture, the picture after, the place framed
    look.py --groups RUN... [KIND...]               the events by what they have in common (the figure's cell, the step, the entries, the place), the most dots first
    look.py --one RUN KIND OUT.png [N] [ROUND]      the biggest one of each group, N (12) groups
    look.py --story RUN [T0 T1]                     what is not play, told in rows: the frames that a picture stood or that went the same way (less: dots went black;
                                                    more: black dots came; small: 64 dots at the most, a letter or a cursor; other), "ODD" where a picture of 1 to 3 frames is like neither the one before nor the one after
    look.py --passage RUN OUT.png T0 T1 [COLS]      every different picture between two times, with the frames it stood

What is met, each with its time, its place on the screen and its size (dots; lines of the picture 0-211):
  flash     dots that differ from the picture before and from the one after while those two agree, the scroll of each layer taken out, 40 or more in one patch,
            in a picture that stood for 4 frames at the most
  hole      the same where a figure's dots are gone in that picture alone
  back      a layer's scroll, or a figure's cells, that go back for one picture against their way
  slip      a register of the picture changed amid its lines (a tear), dots changed by what the memory got while they were drawn, or a palette byte amid a line's dots
  disp      the display switched on or off (R#8 bit 7) amid the lines of a picture that is not black: openMSX waits for the next frame, the real chip need not
  held      a picture that stood for more than 4 frames in the play while the game's ticks went on
  cut       dots of figures that the 16-a-line rule left out
  miss      pieces with no slot, objects with no picture (msx/v9k/v9ram.inc v9_miss)
  cell      a sprite's cell, in the play and off the HUD's lines, seen in one picture alone in the whole run ("made": it is in no store of the converter's, so the
            program made it as it ran: a mask, a remap, a blob; or it is spoiled)
  slot      a sprite whose pattern is not what the program holds it for (msx/v9k/v9ram.inc SLOTKEY): its dots are not the ones that the same key has in most pictures of
            the round ("other": they are another key's)
  tile      a cell of the scenery that changed while it was seen, and went back within 4 pictures
  band      a line whose palette is not the one it has in this round
  passing   lines whose palette is, for one to three frames, not the one of the frame before nor of the one after, which agree: the dots, however few, that another
            colour touched (a line's palette written late or early; a hit's or a muzzle's flash that is made in the palette comes too)
  colour    a colour that this round shows for a moment only
  repaint   dots that change their colour from one picture to the next as the palette of their line changed, the scroll taken out (120 or more; how far: the
            greatest step of a channel, of 31); in the passages of a round too ("passage")
  last      the last frame before the display goes off is not the frame before it (120 dots or more): what was taken away while the page still showed (a closing's
            last rows and a text's last letter are natural); with the lines, from that frame's first one, at which R#9 went to 0 (the bands' interrupts) and the display off
  dark      the display off, or a screen of one colour, in the play
  map       the scenery that is not the map's at the camera's place: names (rounds 1 and 2) or dots (rounds 4 and 5) of the two layers, held against the converter's
            data in every picture of the play (tools/v9k/eq1/soak.py's models; not the last fights' own layers)
  alien     (--like RUN...) a cell of the scenery that these other runs never show in the same round and layer
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from film import FRAME, H, W, Film, png  # noqa: E402

KINDS = "flash hole back slip disp last held cut miss cell slot tile band passing colour repaint dark map alien".split()
MIX = np.random.default_rng(7).integers(1, 1 << 62, 64, dtype=np.uint64) | np.uint64(1)
PATCH = 40


def shift(a, dx, dy, fill):
    """the picture a as the next one's camera sees it: out[y, x] = a[y + dy, x + dx]"""
    out = np.full_like(a, fill)
    if abs(dx) >= W or abs(dy) >= H:
        return out
    ys, xs = slice(max(0, -dy), min(H, H - dy)), slice(max(0, -dx), min(W, W - dx))
    out[ys, xs] = a[ys.start + dy:ys.stop + dy, xs.start + dx:xs.stop + dx]
    return out


def wrap(d):
    return (d + 256) % 512 - 256


def patches(m, least=PATCH):
    """the patches of a mask, by 4 x 4 blocks that touch: [(dots, x0, y0, x1, y1)]"""
    n = int(m.sum())
    if n < least:
        return []
    b = m.reshape(H // 4, 4, W // 4, 4).sum((1, 3))
    todo = {(int(y), int(x)) for y, x in zip(*np.nonzero(b))}
    out = []
    while todo:
        st = [todo.pop()]
        got = []
        while st:
            y, x = st.pop()
            got.append((y, x))
            for yy in (y - 1, y, y + 1):
                for xx in (x - 1, x, x + 1):
                    if (yy, xx) in todo:
                        todo.discard((yy, xx))
                        st.append((yy, xx))
        k = sum(int(b[y, x]) for y, x in got)
        if k >= least:
            ys, xs = [y for y, _ in got], [x for _, x in got]
            y0, x0, y1, x1 = min(ys) * 4, min(xs) * 4, max(ys) * 4 + 4, max(xs) * 4 + 4
            c = m[y0:y1, x0:x1]
            r, q = np.nonzero(c.any(1))[0], np.nonzero(c.any(0))[0]
            out.append((k, x0 + int(q[0]), y0 + int(r[0]), x0 + int(q[-1]) + 1, y0 + int(r[-1]) + 1))
    return sorted(out, reverse=True)


def thick(m):
    """a mask without what is thinner than three dots"""
    e = m.copy()
    e[1:] &= m[:-1]
    e[:-1] &= m[1:]
    e[:, 1:] &= m[:, :-1]
    e[:, :-1] &= m[:, 1:]
    return e


class Pic:
    """a picture: its first frame, how many frames it stood"""
    __slots__ = ("fr", "n", "cells", "play", "who", "plane")


def word(b, o):
    return b[o] | b[o + 1] << 8


def place(s):
    m, r = s["map"], s["round"]
    if m == 255 or r == 3 and m not in (1, 2, 3, 4):
        return "bonus"
    return {0: "front", 1: "1", 2: "2", 3: "bonus", 4: "4", 5: "5"}.get(r, f"r{r}")


def stored():
    """the converter's cells of all rounds, in their four flips: a set of hashes as Eye.enter makes them"""
    b = HERE.parents[2] / "build" / "v9k"
    raw = b"".join((b / g / f"v9c{i}.bin").read_bytes() for g, l in (("game", (1, 2, 3, 4)), ("game2", (5, 6, 7))) for i in l)
    raw += (b / "game4" / "cells4.bin").read_bytes() + (b / "game3" / "cells3.bin").read_bytes()
    c = np.frombuffer(raw, np.uint8, len(raw) // 128 * 128).reshape(-1, 16, 8)
    swap = (c >> 4 | (c & 15) << 4)[:, :, ::-1]
    out = set()
    for q in (c, c[:, ::-1], swap, swap[:, ::-1]):
        v = np.ascontiguousarray(q).view("<u8")[:, :, 0]
        out |= set((v * MIX[:16]).sum(1, dtype=np.uint64).tolist())
    return out


class Maps:
    """what the scenery must be at the camera's place"""

    def __init__(self):
        sys.path[:0] = [str(HERE.parent / "eq1")]
        import soak
        self.soak = soak
        self.nop = {}
        self.pats = {}

    class Dump:
        pass

    def wrong(self, fr, ch):
        """None: not held against anything; else [(layer, how many, box or None, words)]"""
        at, s = place(fr.s), fr.s
        r = [int(v) for v in fr.regs]
        if at in "12":
            if at == "2" and s["camx"] >= 1024 and (r[17:19] != r[21:23] or r[19:21] != r[23:25]):
                return None                     # (the van's place: soak.py picture)
            d = self.Dump()
            d.vram, d.regs = ch.vram.tobytes(), r
            q = self.soak.MODELS.get("r" + at)
            v = list(fr.v[:512])
            w = q[0].tiles(d, v, q[2], q[1])[2] if at == "1" else self.soak.layer2(d, q, v)
            out = []
            if w:
                out.append(("AB"[w[0][0] == "B"], len(w), None, ", ".join(f"{a} column {b} row {c}: {g:04X} for {x:04X}" for a, b, c, g, x in w[:3])))
            if at == "1":                       # (its patterns too: they stay for the whole round)
                e = q[1]
                for nm, b, n, y in (("A", e["V9_FA_B"], e["V9_FA_N"], 0), ("B", e["V9_BA_B"], e["V9_BA_N"], 2048)):
                    k = int((ch.vram[y:y + n // 128] != np.frombuffer(q[2], np.uint8, n, b * 8192).reshape(-1, 128)).any(1).sum())
                    if k:
                        out.append((nm, k, None, "lines of its patterns"))
            return out
        if fr.pa is None:
            return None
        ax, ay, bx, by = fr.scroll
        cx, cy = s["camx"] + 256, s["camy"]
        if at == "4":
            if fr.v[512]:
                return None                     # (the last fight: layer A holds a vehicle)
            data = self.soak.MODELS.get("r4")
            cx += wrap(ax - cx)
            cy += wrap(ay - (cy + 36))
            best = None
            for nop in [self.nop.get(at, ())] + [(), (0,), (1,), (0, 1)]:
                a, b = data.layers((cx, cy), nop)
                e = fr.pa != a, fr.pb != b
                n = int(e[0].sum()) + int(e[1].sum())
                if best is None or n < best[0]:
                    best = n, e
                    self.nop[at] = nop
                if not n:
                    break
            e = best[1]
        else:
            r5lay, data = self.soak.MODELS.get("r5")
            late, cab = bool(fr.v[513]), bool(fr.v[512])
            roof = late and s["camy"] == 256 and (ax, ay) != (bx, by)
            cx += wrap(bx - cx)
            cy += wrap(by - (cy + 36))
            if roof:
                a = data.layers((cx, cy), late=True, crate=True)
                ea = None if cab or (ax - bx) & 511 or (ay - by) & 511 != 256 or not fr.pa.any() else fr.pa != a[0] & 15
                e = ea, fr.pb != data.layers((cx, cy), late=late)[1]
            else:
                a = data.layers((cx, cy), late=late)
                e = None if cab else fr.pa != a[0], fr.pb != a[1]
        out = []
        for nm, m in zip("AB", e):
            if m is not None and m.any():
                y, x = np.nonzero(m)
                out.append((nm, int(m.sum()), (x.min(), y.min(), x.max() + 1, y.max() + 1), ""))
        return out


class Eye:
    maps = None
    store = None

    def __init__(self, run, like=()):
        self.run = Path(run)
        self.known = defaultdict(set)
        for r in like:
            z = np.load(Path(r) / "cells.npz")
            for k in z.files:
                self.known[k] |= set(z[k].tolist())
        self.like = bool(like)
        self.held = Counter()
        self.shown_cells = defaultdict(set)
        self.ev = []
        self.rows = []
        self.hist = defaultdict(Counter)
        self.first_cell = {}
        self.colours = defaultdict(lambda: defaultdict(lambda: [0, 0, 0.0, 0.0]))
        self.bands = defaultdict(dict)
        self.tiles = {}
        self.keyed = defaultdict(dict)
        self.seconds = Counter()

    def met(self, kind, fr, size, box=None, **more):
        self.ev.append(dict(kind=kind, t=round(fr.t, 4), n=fr.n, at=place(fr.s), size=int(size), box=[int(v) for v in box] if box else None, cam=[fr.s["camx"], fr.s["camy"]],
                            tick=fr.s["tick"], **more))

    def go(self):
        ch = None
        film = Film(self.run / "ey.bin")
        p1 = p2 = None                      # the two pictures before
        cur = None
        shown = since = None
        miss = None
        tab = []
        sw = None                           # a switching of the display that waits for the next picture
        r8 = None
        f1 = f2 = None                      # the two frames before
        five = []                           # (the last five)
        for fr in film.frames():
            ch = film.chip
            if f1 is not None and f1.on and not fr.on and f2.on:
                self.last(f2, f1)
            f2, f1 = f1, fr
            five = five[-4:] + [fr]
            self.passing(five)
            if sw is not None:
                k = int((fr.rgb[sw[1]:] != 0).sum()) if not sw[2] else 0
                k = max(k, sw[3])
                if k:
                    self.met("disp", sw[0], k, (0, sw[1], W, H), to="on" if sw[2] == 0 else "off")
                sw = None
            for t, k, x, y in fr.ev:
                if k == 2 and x == 8:
                    if r8 is not None and (r8 ^ y) & 0x80:
                        ln = int((t - fr.t) / (FRAME / 262))
                        if 0 <= ln < H:
                            off = r8 & 0x80
                            sw = fr, ln, off, int((fr.rgb[ln:] != 0).sum()) if off else 0
                    r8 = y
            s = fr.s
            at = place(s)
            play = s["flow"] == 0 and s["hold"] == 0 and at in "1245" and s["rstate"] != 6
            self.seconds[at, play] += FRAME
            # a picture that stands
            v = word(fr.v, 6) if at in "1245" else None
            if v is None or v != shown or not play:
                if shown is not None and since and v is not None and play:
                    k = fr.n - since[0]
                    self.hist[at][k] += 1
                    if k > 4 and since[1] == at:
                        self.met("held", since[2], k, ticks=s["tick"] - since[2].s["tick"], moved=bool(fr.fresh))
                shown, since = v, (fr.n, at, fr) if play else None
            # pieces left out
            w = word(fr.v, 11) if at in "1245" else None
            if w is not None and miss is not None and miss[1] == at and w != miss[0] and play:
                self.met("miss", fr, (w - miss[0]) & 0xFFFF)
            miss = (w, at) if w is not None else None
            if fr.fresh and fr.drop and play:
                k = sum(d[2] for d in fr.drop)
                ys = [d[0] for d in fr.drop]
                xs = [int(fr.table[d[1], 2]) + 256 * (int(fr.table[d[1], 3]) & 3) for d in fr.drop]
                xs = [x - 1024 if x > 1008 else x for x in xs]
                self.met("cut", fr, k, (max(0, min(xs)), min(ys), min(W, max(xs) + 16), max(ys) + 1), lines=len(set(ys)))
            if fr.mid and fr.on:
                regs = sorted({i for c in fr.mid for i in range(6, 29) if c[1][i] != fr.regs[i]})
                if regs and not (at == "bonus" and regs == [13]):
                    self.met("slip", fr, H - fr.mid[0][0], (0, fr.mid[0][0], W, H), regs=regs)
            if fr.amid[0] and fr.on:
                self.met("slip", fr, fr.amid[0], (0, 0, W, H), lines=fr.amid[1], amid=True)
            if fr.palbad and fr.on:
                self.met("slip", fr, len(fr.palbad), (0, fr.palbad[0][0], W, fr.palbad[-1][0] + 1), pal=True)
            if play and (not fr.on or (fr.fresh and (fr.rgb == fr.rgb[0, 0]).all())):
                self.met("dark", fr, 1)
            tab.append((fr.n, fr.t, s["map"], s["round"], s["flow"], s["hold"], s["tick"], s["camx"], s["camy"], s["rx"], s["ry"], s["rstate"], -1 if v is None else v, -1 if w is None else w,
                        fr.on, fr.fresh, *fr.scroll, sum(d[2] for d in fr.drop), fr.amid[0], len(fr.mid), play))
            if fr.fresh or cur is None:
                q = Pic()
                q.fr, q.n, q.play = fr, 1, play
                self.enter(q, ch, cur)
                if play and fr.on:
                    self.scenery(fr, ch)
                if fr.on and at != "front" and cur is not None and cur.fr.on and place(cur.fr.s) == at:
                    self.repaint(cur.fr, fr, not (play and cur.play))
                if cur is not None and p1 is not None:
                    self.three(p1, cur, q)
                    if p2 is not None:
                        self.back(p2, p1, cur, q)
                p2, p1, cur = p1, cur, q
            else:
                cur.n += 1
                cur.play = cur.play and play
        self.close()
        np.savez_compressed(self.run / "look.npz", tab=np.array(tab, np.float64))
        np.savez_compressed(self.run / "cells.npz", **{k: np.array(sorted(v), np.uint64) for k, v in self.shown_cells.items()})
        out = dict(held=dict(self.held), ev=self.ev, seconds=[[a, b, v] for (a, b), v in self.seconds.items()], hist={k: dict(v) for k, v in self.hist.items()})
        (self.run / "look.json").write_text(json.dumps(out, default=lambda v: v.item()))
        return self

    def passing(self, q):
        """Q the last frames: lines that had another palette in the one, two or three before the last, and the same one on both sides"""
        for k in (1, 2, 3):
            if len(q) < k + 2 or not all(f.on for f in q[-k - 2:]):
                return
            a, c, mid = q[-k - 2], q[-1], q[-k - 1:-1]
            w = (a.pals == c.pals).all(1)
            for f in mid:
                w &= (f.pals != a.pals).any(1)
            if not w.any():
                continue
            best = 0, None, None
            for f in mid:
                m = (np.take_along_axis(f.pals, f.idx.astype(np.int64), 1) != np.take_along_axis(a.pals, f.idx.astype(np.int64), 1)) & w[:, None]
                if m.sum() > best[0]:
                    best = int(m.sum()), f, m
            if best[0]:
                y, x = np.nonzero(best[2])
                self.met("passing", best[1], best[0], (x.min(), y.min(), x.max() + 1, y.max() + 1), frames=k, lines=int(w.sum()),
                         entries=sorted({int(e) for e in np.unique(best[1].idx[best[2]])})[:20])

    def last(self, a, b):
        """B the last frame shown before the display went off, A the one before it"""
        m = a.rgb != b.rgb
        n = int(m.sum())
        if n < 120:
            return
        y, x = np.nonzero(m)
        at = {}
        for f in (a, b):
            for t, k, r, v in f.ev:
                if k == 2 and (r == 9 and not v or r == 8 and not v & 0x80):
                    at.setdefault(f"R#{r}", round((t - b.t) / (FRAME / 262), 1))
        self.met("last", b, n, (x.min(), y.min(), x.max() + 1, y.max() + 1), off=at)

    def repaint(self, a, b, passage=False):
        """the palette of a line changed between two pictures: the dots that have another colour for it, the scroll taken out (a figure's: those that kept their entry)"""
        d = a.pals != b.pals
        if not d.any():
            return
        d = np.take_along_axis(d, b.idx.astype(np.int64), 1)
        m = np.zeros((H, W), bool)
        old = np.zeros((H, W), int)
        for src, k in ((1, 2), (2, 0), (3, None)):
            dx, dy = (wrap(int(b.scroll[k + i]) - int(a.scroll[k + i])) for i in (0, 1)) if k is not None else (0, 0)
            was = shift(a.rgb, dx, dy, 0)
            q = d & (b.src == src) & (shift(a.src, dx, dy, 0) == src) & (was != b.rgb)
            if src == 3:
                q &= a.idx == b.idx
            m |= q
            old[q] = was[q]
        if b.end is not None:                       # (dots that the memory took away or changed while the picture was drawn: a text gone from the table right before its
            m &= b.end == b.idx                     # colours change is not shown in them)
        n = int(m.sum())
        if n < 120:
            return
        old, new = old[m], b.rgb[m].astype(int)
        far = np.max([np.abs((old >> s & 31) - (new >> s & 31)) for s in (10, 5, 0)], 0)
        y, x = np.nonzero(m)
        ent = sorted({int(e) for e in np.unique(b.idx[m])})
        self.met("repaint", b, n, (x.min(), y.min(), x.max() + 1, y.max() + 1), far=int(far.max()), much=int((far >= 6).sum()), entries=ent[:20], prev=round(a.t, 4),
                 fig=int((m & (b.src == 3)).sum()), **(dict(passage=True) if passage else {}))

    def scenery(self, fr, ch):
        if Eye.maps is None:
            Eye.maps = Maps()
        w = Eye.maps.wrong(fr, ch)
        if w is not None:
            self.held[place(fr.s)] += 1
            for nm, n, box, words in w:
                self.met("map", fr, n, box, layer=nm, what=words)

    # --- a new picture: its cells, its colours, its bands
    def enter(self, q, ch, old):
        fr = q.fr
        s, at = fr.s, place(fr.s)
        if fr.on:
            u, c = np.unique(fr.rgb, return_counts=True)
            d = self.colours[at, q.play]
            for a, b in zip(u.tolist(), c.tolist()):
                e = d[a]
                if not e[0]:
                    e[2] = fr.t
                e[0] += 1
                e[1] = max(e[1], b)
                e[3] = fr.t
        # the figures' cells
        tb = fr.table
        ids = np.unique(fr.sid)
        ids = ids[ids >= 0]
        v = ch.vram.reshape(4096, 16, 8).view("<u8")[:, :, 0]
        pat0 = ((int(fr.regs[25]) & 14) << 14) // 128
        q.cells, q.who = {}, {}
        if len(ids):
            num = tb[ids, 1].astype(int)
            rows = pat0 + (num & 0xF0)[:, None] + np.arange(16)[None, :]
            k = (v[rows, (num & 15)[:, None]] * MIX[:16]).sum(1, dtype=np.uint64)
            if Eye.store is None:
                Eye.store = stored()
            if fr.keys is not None and q.play:
                for i, key, h in zip(ids.tolist(), fr.keys[tb[ids, 1]].tolist(), k.tolist()):
                    if key < 0xFF00:
                        e = self.keyed[at, key].get(h)
                        if e is None:
                            x = int(tb[i, 2]) + 256 * (int(tb[i, 3]) & 3)
                            self.keyed[at, key][h] = [1, fr.t, fr.n, x - 1024 if x > 1008 else x, int(tb[i, 0]) + 1, int((fr.sid == i).sum()), int(tb[i, 1]), fr.t]
                        else:
                            e[0] += 1
                            e[7] = fr.t
            for i, h in zip(ids.tolist(), k.tolist()):
                made = h not in Eye.store
                x = int(tb[i, 2]) + 256 * (int(tb[i, 3]) & 3)
                x = x - 1024 if x > 1008 else x
                y = int(tb[i, 0]) + 1
                h ^= int(tb[i, 3]) >> 6
                q.cells.setdefault(h, []).append((x, y if y < 240 else y - 256, i))
                q.who[i] = h
                e = self.first_cell.get((at, h))
                if e is None:
                    self.first_cell[at, h] = [1, fr.t, fr.n, x, y, int((fr.sid == i).sum()), q.play, fr, made]
                else:
                    e[0] += 1
                    e[7] = None
        # the scenery's cells: what each place of the two planes holds, where it is seen
        q.plane = []
        if fr.on:
            nm = ch.names()
            vv = ch.vram.view("<u4")
            for k in (0, 1):
                sx, sy = fr.scroll[2 * k], fr.scroll[2 * k + 1]
                cols = ((sx >> 3) + np.arange(33 if sx & 7 else 32)) & 63
                rws = ((sy >> 3) + np.arange(28 if sy & 7 else 27)) & 63
                num = nm[k][rws][:, cols]
                ln = (num >> 5)[:, :, None] * 8 + np.arange(8) + 2048 * k
                h = (vv[ln, (num & 31)[:, :, None]].astype(np.uint64) * MIX[16:24]).sum(2, dtype=np.uint64)
                p = np.zeros((64, 64), np.uint64)
                p[np.ix_(rws, cols)] = h | np.uint64(1)
                q.plane.append(p)
                nm_ = f"{at}{'AB'[k]}"
                if self.like and at in ("1", "2", "4", "5", "bonus"):
                    new = np.unique(p[p != 0])
                    new = new[~np.isin(new, self.known_of(nm_))]
                    if len(new):
                        m = np.isin(p, new)
                        rr, cc = np.nonzero(m)
                        xs, ys = (cc * 8 - sx + 8) % 512 - 8, (rr * 8 - sy + 8) % 512 - 8
                        self.met("alien", fr, int(m.sum()), (max(0, xs.min()), max(0, ys.min()), min(W, xs.max() + 8), min(H, ys.max() + 8)), layer="AB"[k])
                self.shown_cells[nm_].update(np.unique(p[p != 0]).tolist())
        # the palette by lines
        if q.play:
            for y in range(0, H):
                key = fr.pals[y].tobytes()
                d = self.bands[at, y]
                e = d.get(key)
                if e is None:
                    d[key] = [1, fr.t]
                else:
                    e[0] += 1

    def known_of(self, k):
        if not isinstance(self.known[k], np.ndarray):
            self.known[k] = np.array(sorted(self.known[k]), np.uint64)
        return self.known[k]

    # --- three pictures in a row: what is in the middle one alone
    def three(self, a, b, c):
        fa, fb, fc = a.fr, b.fr, c.fr
        if b.n > 4 or not (fa.on and fb.on and fc.on) or place(fa.s) != place(fc.s):
            return
        self.tile(a, b, c)
        m = None
        ways = {(0, 0, 0, 0)}
        for k in (0, 2):
            ways.add((wrap(fb.scroll[k] - fa.scroll[k]), wrap(fb.scroll[k + 1] - fa.scroll[k + 1]), wrap(fb.scroll[k] - fc.scroll[k]), wrap(fb.scroll[k + 1] - fc.scroll[k + 1])))
        gone = None
        for ax, ay, cx, cy in ways:
            if max(abs(v) for v in (ax, ay, cx, cy)) > 48:
                return
            pa, pc = shift(fa.rgb, ax, ay, 0xFFFF), shift(fc.rgb, cx, cy, 0xFFFE)
            d = (pa == pc) & (fb.rgb != pa)
            m = d if m is None else m & d
            if (ax, ay) == (wrap(fb.scroll[0] - fa.scroll[0]), wrap(fb.scroll[1] - fa.scroll[1])):
                way = ax, ay
                gone = (shift(fa.src, ax, ay, 0) == 3) & (shift(fc.src, cx, cy, 0) == 3) & (fb.src != 3)
        if m.sum() < PATCH:
            return
        t = thick(m)
        for k, x0, y0, x1, y1 in patches(m):
            core = int(t[y0:y1, x0:x1].sum())
            g = int((m & gone)[y0:y1, x0:x1].sum()) if gone is not None else 0
            sp = int((m & (fb.src == 3))[y0:y1, x0:x1].sum())
            # the cell that has most of it: in the middle picture, or, of a hole, in the one before
            hole = g * 2 > k
            z = (shift(fa.sid, *way, -1) if hole else fb.sid)[y0:y1, x0:x1][m[y0:y1, x0:x1]]
            z = z[z >= 0]
            i = int(np.bincount(z).argmax()) if len(z) else -1
            h = (a if hole else b).who.get(i)
            self.met("hole" if hole else "flash", fb, k, (x0, y0, x1, y1), core=core, stood=b.n, spr=sp, gone=g, play=b.play, prev=round(fa.t, 4), next=round(fc.t, 4),
                     who="-" if h is None else f"{h & 0xFFFFFFFF:08x}", made=h is not None and h not in Eye.store)

    def tile(self, a, b, c):
        for k in (0, 1):
            x, y, z = (p.plane[k] for p in (a, b, c))
            both = (x != 0) & (y != 0)
            ch = both & (x != y)
            n = int(ch.sum())
            if not n:
                continue
            back = ch & (z == x)
            nb = int(back.sum())
            fr = b.fr
            sx, sy = b.fr.scroll[2 * k], b.fr.scroll[2 * k + 1]
            r, q = np.nonzero(back if nb else ch)
            xs = (q * 8 - sx + 8) % 512 - 8
            ys = (r * 8 - sy + 8) % 512 - 8
            box = (max(0, xs.min()), max(0, ys.min()), min(W, xs.max() + 8), min(H, ys.max() + 8))
            self.ev.append(dict(kind="tile" if nb else "change", t=round(fr.t, 4), n=fr.n, at=place(fr.s), size=nb or n, box=[int(v) for v in box], cam=[fr.s["camx"], fr.s["camy"]],
                                tick=fr.s["tick"], layer="AB"[k], stood=b.n, play=b.play, prev=round(a.fr.t, 4), next=round(c.fr.t, 4)))

    # --- four pictures: what goes back for one of them
    def back(self, z, a, b, c):
        if not (z.play and a.play and b.play and c.play):
            return
        f = [p.fr for p in (z, a, b, c)]
        for k, nm in ((0, "A x"), (1, "A y"), (2, "B x"), (3, "B y")):
            d = [wrap(f[i + 1].scroll[k] - f[i].scroll[k]) for i in range(3)]
            if d[0] * d[2] > 0 and d[0] * d[1] < 0 or (d[0] == 0 and d[1] and d[1] == -d[2]):
                self.met("back", f[2], abs(d[1]), None, what="scroll " + nm, steps=d)
        # the same cells in three pictures: the way they go in the world (layer A's)
        n = Counter()
        who = defaultdict(list)
        for h, l in b.cells.items():
            if len(l) != 1 or len(a.cells.get(h, ())) != 1 or len(c.cells.get(h, ())) != 1:
                continue
            p = [q.cells[h][0] for q in (a, b, c)]
            if p[1][1] < 24 or p[1][1] > 188:                      # (the HUD's lines)
                continue
            w = [(p[i][0] + f[i + 1].scroll[0], p[i][1] + f[i + 1].scroll[1]) for i in range(3)]
            d1 = (wrap(w[1][0] - w[0][0]), wrap(w[1][1] - w[0][1]))
            d2 = (wrap(w[2][0] - w[1][0]), wrap(w[2][1] - w[1][1]))
            if max(map(abs, d1 + d2)) > 40:
                continue
            for i in (0, 1):
                if d1[i] * d2[i] < 0 and min(abs(d1[i]), abs(d2[i])) >= 2:
                    n[i, d1[i], d2[i]] += 1
                    who[i, d1[i], d2[i]].append(p[1])
        for (i, u, v), k in n.items():
            if k >= 2:
                xs, ys = [p[0] for p in who[i, u, v]], [p[1] for p in who[i, u, v]]
                self.met("back", f[2], k, (max(0, min(xs)), max(0, min(ys)), min(W, max(xs) + 16), min(H, max(ys) + 16)), what="figure " + "xy"[i], steps=[u, v],
                         stood=[a.n, b.n, c.n], prev=round(f[1].t, 4), next=round(f[3].t, 4))

    def close(self):
        for (at, h), e in self.first_cell.items():
            if e[0] == 1 and e[6] and e[5] >= 12 and 24 < e[4] < 188:
                self.met("cell", e[7], e[5], (max(0, e[3]), max(0, e[4]), min(W, e[3] + 16), min(H, e[4] + 16)), made=e[8])
        most = defaultdict(set)
        for (at, key), d in self.keyed.items():
            most[at].add(max(d, key=lambda h: d[h][0]))
        for (at, key), d in self.keyed.items():
            top = max(d, key=lambda h: d[h][0])
            for h, e in d.items():
                if h != top:
                    y = e[4] if e[4] < 240 else e[4] - 256
                    self.ev.append(dict(kind="slot", t=round(e[1], 4), n=e[2], at=at, size=e[5], box=[max(0, e[3]), max(0, y), min(W, e[3] + 16), min(H, y + 16)], cam=None, tick=0,
                                        key=key, pattern=e[6], pics=e[0], of=d[top][0], last=round(e[7], 4), other=h in most[at]))
        for (at, play), d in self.colours.items():
            if not play:
                continue
            tot = max(e[0] for e in d.values())
            for c, (n, big, t0, t1) in d.items():
                if n <= max(3, tot // 500):
                    self.ev.append(dict(kind="colour", t=round(t0, 4), n=0, at=at, size=big, box=None, cam=None, tick=0, rgb=f"{c >> 10:02d}.{c >> 5 & 31:02d}.{c & 31:02d}", pics=n, last=round(t1, 4)))
        got = defaultdict(list)
        for (at, y), d in self.bands.items():
            tot = sum(e[0] for e in d.values())
            for key, (n, t) in d.items():
                if n <= max(3, tot // 500):
                    got[at, t].append((y, n))
        for (at, t), l in got.items():
            ys = [y for y, _ in l]
            self.ev.append(dict(kind="band", t=round(t, 4), n=0, at=at, size=len(ys), box=[0, min(ys), W, max(ys) + 1], cam=None, tick=0, pics=max(n for _, n in l)))
        self.ev.sort(key=lambda e: e["t"])


def table(runs):
    rounds = ["1", "2", "bonus", "4", "5", "front"]
    sec, cnt, tops, hist, held = Counter(), Counter(), defaultdict(int), defaultdict(Counter), Counter()
    for r in runs:
        d = json.loads((Path(r) / "look.json").read_text())
        for a, b, v in d["seconds"]:
            sec[a, b] += v
        held.update(d.get("held", {}))
        for k, h in d["hist"].items():
            for n, c in h.items():
                hist[k][int(n)] += c
        for e in d["ev"]:
            cnt[e["kind"], e["at"]] += 1
            tops[e["kind"], e["at"]] = max(tops[e["kind"], e["at"]], e["size"])
    print(f"{'':8}" + "".join(f"{'round ' + r if r in '1245' else r:>16}" for r in rounds))
    print(f"{'held up':8}" + "".join(f"{held[r]:16}" for r in rounds) + "  (pictures whose scenery was held against the map)")
    print(f"{'seconds':8}" + "".join(f"{sec[r, True]:7.0f} + {sec[r, False]:<6.0f}" for r in rounds) + "  (in the play + out of it)")
    for k in KINDS + ["change"]:
        print(f"{k:8}" + "".join(f"{cnt[k, r]:8} ({tops[k, r]})".rjust(16) for r in rounds))
    for r in rounds:
        if hist[r]:
            n = sum(hist[r].values())
            f = sum(a * b for a, b in hist[r].items())
            print(f"round {r}: {n} pictures in the play, {60 / 1.0013 * n / max(1, f):.1f} a second; frames they stood: " + ", ".join(f"{a}: {b}" for a, b in sorted(hist[r].items())))


def boxed(p, box, col=0x7C1F):
    p = p.copy()
    if box:
        x0, y0, x1, y1 = box
        x0, y0, x1, y1 = max(0, x0 - 2), max(0, y0 - 2), min(W - 1, x1 + 1), min(H - 1, y1 + 1)
        p[y0, x0:x1 + 1] = p[y1, x0:x1 + 1] = col
        p[y0:y1 + 1, x0] = p[y0:y1 + 1, x1] = col
    return p


def pictures(run, times):
    """{time: picture} of the frames that begin at these times"""
    out, want = {}, sorted(set(times))
    if not want:
        return out
    for fr in Film(Path(run) / "ey.bin").frames(want[0] - 0.005, want[-1] + 0.005, amid=False):
        while want and want[0] < fr.t - 0.008:
            want.pop(0)
        while want and abs(fr.t - want[0]) < 0.008:
            out[want.pop(0)] = fr.rgb
    return out


def group(e):
    k = e["kind"]
    if k in ("flash", "hole"):
        what = e.get("who", "-")
        if what == "-" or e["spr"] * 2 < e["size"] and k == "flash":
            what = "scenery " + where(e)
    elif k == "back":
        what = f"{e['what']} {e['steps']}"
    elif k == "slip":
        what = "amid" if e.get("amid") else "palette" if e.get("pal") else f"R{e['regs']} line {e['box'][1]}"
    elif k == "repaint":
        what = f"{e['entries'][:8]} by {e['far']}"
    elif k in ("tile", "change", "alien"):
        what = f"{e['layer']} {where(e)}"
    elif k == "map":
        what = f"{e['layer']} {e['what'][:20]}"
    elif k == "held":
        what = f"{e['size']} frames"
    elif k == "passing":
        what = f"{e['frames']} frames, {e['entries'][:8]}"
    elif k == "colour":
        what = e["rgb"]
    elif k == "cell":
        what = "made" if e.get("made") else "stored"
    elif k == "disp":
        what = f"{e['to']} at line {e['box'][1]}"
    elif k == "slot":
        what = f"key {e['key']:04X}: {'another key' if e['other'] else 'no key'}'s dots"
    else:
        what = ""
    return e["at"], k, what


def where(e):
    """a place of the world, in steps of 32 dots"""
    if not e.get("box") or not e.get("cam"):
        return "?"
    return f"({(e['cam'][0] + (e['box'][0] + e['box'][2]) // 2) // 32 * 32}, {(e['cam'][1] + (e['box'][1] + e['box'][3]) // 2) // 32 * 32})"


def groups(runs, kinds=None):
    g = defaultdict(list)
    for r in runs:
        for e in json.loads((Path(r) / "look.json").read_text())["ev"]:
            if kinds and e["kind"] not in kinds:
                continue
            g[group(e)].append((e["size"], e["t"], Path(r).name, e.get("core", 0), e.get("play")))
    last = None
    for (at, k, what), l in sorted(g.items(), key=lambda x: (x[0][0], KINDS.index(x[0][1]) if x[0][1] in KINDS else 99, -max(v[0] for v in x[1]))):
        if last != (at, k):
            last = at, k
            print(f"--- round {at}: {k}")
        b = max(l)
        print(f"  {what:34s} x{len(l):<5d} most {b[0]:6d} (core {b[3]}) at {b[1]:.3f} {b[2]}{'' if b[4] is None or b[4] else ' out of the play'}; from {min(v[1] for v in l):.2f} to {max(v[1] for v in l):.2f}")


def ones(run, kind, out, n=12, at=None):
    """the biggest event of each group"""
    d = json.loads((Path(run) / "look.json").read_text())
    best = {}
    for e in d["ev"]:
        if e["kind"] == kind and (at is None or e["at"] == at):
            g = group(e)
            if g not in best or e["size"] > best[g]["size"]:
                best[g] = e
    keep = {id(e) for e in best.values()}
    sheet(run, kind, out, n, at, ev=[e for e in d["ev"] if id(e) in keep])


def sheet(run, kind, out, n=12, at=None, pick=None, ev=None):
    if ev is None:
        d = json.loads((Path(run) / "look.json").read_text())
        ev = [e for e in d["ev"] if e["kind"] == kind and (at is None or e["at"] == at)]
    if pick:
        ev = [e for e in ev if pick(e)]
    ev = sorted(ev, key=lambda e: -e["size"])[:n]
    ev.sort(key=lambda e: e["t"])
    ts = [t for e in ev for t in (e.get("prev", round(e["t"] - 2 * FRAME, 4)), e["t"], e.get("next", round(e["t"] + 2 * FRAME, 4)))]
    p = pictures(run, ts)
    pics, names = [], []
    for e in ev:
        for i, t in enumerate((e.get("prev", round(e["t"] - 2 * FRAME, 4)), e["t"], e.get("next", round(e["t"] + 2 * FRAME, 4)))):
            q = p.get(t)
            pics.append(boxed(q, e["box"]) if q is not None and i == 1 else q if q is not None else np.zeros((H, W), np.uint16))
            names.append(f"{t:.3f} r{e['at']} {e['size']} {e.get('who', '')} {e.get('what', '')}{e.get('steps', '')}" if i == 1 else f"{t:.3f}")
    if pics:
        png(pics, out, 3, 2, names)
    print(f"{out}: {len(ev)} of {kind}")


def story(run, t0=0.0, t1=1e9):
    rows, last, q = [], None, None

    def close(q, now):
        # (was it a picture of its own for a moment: far from the one before and from the one after?)
        if q and q["n"] <= 3 and q["was"] is not None and now is not None:
            a, b = int((q["was"] != q["pic"]).sum()), int((q["pic"] != now).sum())
            c = int((q["was"] != now).sum())
            if min(a, b) > 2500 and q["word"] not in ("black",) and (a > 3 * c or b > 3 * c or min(a, b) > 20000):
                q["odd"] = True
    for fr in Film(Path(run) / "ey.bin").frames(t0, t1, amid=False):
        s = fr.s
        play = s["flow"] == 0 and s["hold"] == 0 and place(s) in "1245" and s["rstate"] != 6
        p = fr.rgb
        if last is None:
            w, n = "first", 0
        else:
            d = p != last
            n = int(d.sum())
            w = "same" if not n else "small" if n <= 64 else "less" if not p[d].any() else "more" if not last[d].any() else "other"
        if not p.any():
            w = "black"
        if w == "same" and q:
            q["n"] += 1
            q["t1"] = fr.t
        elif w == "black" and q and q["word"] == "black":
            q["n"] += 1
            q["t1"] = fr.t
        else:
            close(q, p)
            q = dict(word=w, t=fr.t, t1=fr.t, n=1, px=n, was=last, pic=p, play=play, at=place(s), fl=(s["flow"], s["hold"]), odd=False)
            rows.append(q)
        last = p
    # rows of the same word in a row are one line
    out = []
    for r in rows:
        if r["play"]:
            if not out or not out[-1]["play"]:
                out.append(dict(r, k=1, a=r["n"], b=r["n"]))
            else:
                o = out[-1]
                o["t1"], o["k"] = r["t1"], o["k"] + 1
            continue
        o = out[-1] if out else None
        if o and not o["play"] and o["word"] == r["word"] and not r["odd"] and not o["odd"] and r["n"] < 12 and o["b"] < 12:
            o["t1"], o["k"], o["px"], o["a"], o["b"] = r["t1"], o["k"] + 1, max(o["px"], r["px"]), min(o["a"], r["n"]), max(o["b"], r["n"])
        else:
            out.append(dict(r, k=1, a=r["n"], b=r["n"]))
    for o in out:
        if o["play"]:
            print(f"{o['t']:9.3f} {o['t1']:9.3f}  PLAY round {o['at']}: {o['k']} pictures")
        else:
            print(f"{o['t']:9.3f} {o['t1']:9.3f}  {o['at']:5s} f{o['fl'][0]}h{o['fl'][1]} {o['word']:6s} {o['k']:4d} pictures of {o['a']}{'' if o['a'] == o['b'] else '-' + str(o['b'])} frames, most {o['px']} dots{'  ODD' if o['odd'] else ''}")


def passage(run, out, t0, t1, cols=8):
    pics, names, n, last = [], [], 0, None
    for fr in Film(Path(run) / "ey.bin").frames(t0, t1):
        if fr.fresh or not pics:
            if names:
                names[-1] += f" x{n}"
            pics.append(fr.rgb)
            names.append(f"{fr.t:.3f}")
            n = 1
        else:
            n += 1
    if names:
        names[-1] += f" x{n}"
    png(pics, out, cols, 1, names)
    print(f"{out}: {len(pics)} pictures")


def main(argv):
    if len(argv) >= 2 and argv[0] == "--see":
        like = []
        if "--like" in argv:
            k = argv.index("--like")
            argv, like = argv[:k], argv[k + 1:]
        for r in argv[1:]:
            Eye(r, like).go()
            print(r)
            table([r])
        return 0
    if len(argv) >= 2 and argv[0] == "--table":
        table(argv[1:])
        return 0
    if len(argv) >= 4 and argv[0] == "--sheet":
        sheet(argv[1], argv[2], argv[3], int(argv[4]) if len(argv) > 4 else 12, argv[5] if len(argv) > 5 else None)
        return 0
    if len(argv) >= 2 and argv[0] == "--groups":
        kinds = [a for a in argv[1:] if a in KINDS or a == "change"]
        groups([a for a in argv[1:] if a not in kinds], kinds)
        return 0
    if len(argv) >= 4 and argv[0] == "--one":
        ones(argv[1], argv[2], argv[3], int(argv[4]) if len(argv) > 4 else 12, argv[5] if len(argv) > 5 else None)
        return 0
    if len(argv) >= 2 and argv[0] == "--story":
        story(argv[1], *(float(v) for v in argv[2:4]))
        return 0
    if len(argv) >= 5 and argv[0] == "--passage":
        passage(argv[1], argv[2], float(argv[3]), float(argv[4]), int(argv[5]) if len(argv) > 5 else 8)
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
