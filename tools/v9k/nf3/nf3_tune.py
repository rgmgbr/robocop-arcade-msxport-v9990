#!/usr/bin/env python3
"""nf3_tune.py: palette bank 0 of round 5 made better: what the eye sees beside each colour's own distance is the STEP between two pixels that
touch (the light and shade of a barrel, of the flights' curtain, of the tanks), and the step goes when two colours fall on one entry.

    Tune(view, S, num, boxes).run(P, a, kicks) -> (P, a, cost)

The cost of a picture, over every camera of the runs (nf3_bank0.py's weights):
    each pixel's colour: the rule's (v9conv.py: the hue weighted, the lightness guarded), S.w x S.D;
    LAM x each pair of pixels that touch, across and down: the square of the difference between the arcade's step and ours (CIELAB, weighed by
    STEP_W). With r = the arcade's colour less ours, a pair costs |r1 - r2| ** 2: a whole part that is a little off costs nothing here.
Both are squares, so an entry's best colour is found over all 32,768 at once, and an item's best entry by its neighbours' sums.
The patterns of layer B and its 16 x 16 tiles are part of the cost (PEN each over the limit): a tile's hash is a sum over its items, so that
a move's count is known at once.

The zones' rule stays: an item takes only an entry that holds one colour over the scenes that see it, and the HUD's top group's two entries are
never for what shows on its lines (free: each scene has its own colours in them, under those lines; else they hold one over the map)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import jy3_bank0 as B4  # noqa: E402

J, V = C.J, C.V
LAM = 0.5                                       # a step's weight against a pixel's colour (two steps a pixel)
STEP_W = (1.0, 0.3, 0.3)                        # L, a, b in a step: in details of a dot or two the eye sees the lightness, hardly the hue
PEN = 0.05                                      # a pattern or a tile over the limit, against the cost of the whole (a picture's mean is about 40)
_all = None


def all_lab():
    global _all
    if _all is None:
        _all = V.lab(V.shown(B4.ALL5)) * np.sqrt(STEP_W)
    return _all


def pairs(view, scene_of, comp, n, ns, r0, r1):
    """(scenes, items, items): how often two items touch, by scene, over the cameras."""
    out = np.zeros((ns, n, n))
    for s in range(ns):
        w = np.zeros(comp.shape, np.float32)
        for (cx, cy), k in view.cams.items():
            if scene_of(cx, cy) == s:
                w[cy + r0:cy + r1, cx:cx + 256] += float(k) ** 0.5
        for A, B, wa, wb in ((comp[:, :-1], comp[:, 1:], w[:, :-1], w[:, 1:]), (comp[:-1], comp[1:], w[:-1], w[1:])):
            q = np.minimum(wa, wb)
            m = (A >= 0) & (B >= 0) & (A != B) & (q > 0)
            t = np.bincount(A[m] * n + B[m], q[m].astype(np.float64), n * n).reshape(n, n)
            out[s] += t + t.T
    return out


class Tune:
    def __init__(self, S, N, tiles, limits, hud, lam=LAM, seed=0, free=False):
        """S: the search with its items; N: pairs(); tiles: [(rows of item numbers, -1 nothing), ...] with their limits."""
        self.S, self.N, self.lam, self.hud, self.free = S, N, lam, hud, free
        self.n, self.ns = len(S.items), S.ns
        self.lab = all_lab()
        self.U = V.lab(np.array([i["rgb"] for i in S.items], np.float64)) * np.sqrt(STEP_W)
        self.rng = np.random.default_rng(seed)
        self.zone, self.top, self.w = S.zone, S.top, S.w
        self.back = np.array([i["layer"] == "back" for i in S.items])
        self.deg = N.sum(2)
        self.here = np.array([[a <= s <= b for a, b in self.zone] for s in range(self.ns)])
        self.unit = float(S.w.sum())
        self.Z, self.limits = [], limits
        for T in tiles:
            z = np.random.default_rng(99).integers(1, 2 ** 63, T.shape[1], dtype=np.uint64) * 2 + 1
            q = np.zeros((len(T), self.n), np.uint64)
            for k in range(T.shape[1]):
                m = T[:, k] >= 0
                np.add.at(q, (np.nonzero(m)[0], T[m, k]), z[k])
            self.Z.append(q)
        self.pen = PEN * self.unit
        by = {}
        for i, it in enumerate(S.items):
            by.setdefault((it["layer"], it["rgb"]), []).append(i)
        self.groups = [np.array(g) for g in by.values() if len(g) > 1]

    # --- the state: P (entries 1-15: 15 x scenes, colour numbers), a (an item's entry, 0 the backdrop's black)
    def set(self, P, a):
        self.P = np.concatenate([np.zeros((1, self.ns), np.int64), P])
        self.a = np.asarray(a).copy()
        self.sync()

    def sync(self):
        self.L = self.lab[self.P]                                      # (16, scenes, 3)
        self.r = (self.U[None] - self.L[self.a].transpose(1, 0, 2)) * self.here[..., None]
        self.h = [(Z * self.a.astype(np.uint64)).sum(1, dtype=np.uint64) for Z in self.Z]

    def counts(self, h=None):
        return [len(np.unique(x)) for x in (self.h if h is None else h)]

    def over(self, h=None):
        return sum(max(0, n - m) for n, m in zip(self.counts(h), self.limits)) * self.pen

    def whole(self):
        """Which entries hold one colour over each interval of scenes."""
        return {(s, e): (self.P[:, s:e + 1] == self.P[:, s:s + 1]).all(1) for s, e in self.S.ints}

    def parts(self):
        """(the colours' cost, the steps' cost) of the state, whole pictures' sums."""
        i = np.arange(self.n)
        d = self.S.D[self.S.ci[i], self.P[self.a, self.zone[:, 0]]]
        bad = (self.a == 0) & ~self.back
        one = float((self.w * np.where(bad, 2e4, d)).sum())
        two = 0.0
        for s in range(self.ns):
            r = self.r[s]
            two += float((self.deg[s] * (r * r).sum(1)).sum() - (r * (self.N[s] @ r)).sum())
        return one, two

    def cost(self):
        one, two = self.parts()
        w = self.whole()
        torn = sum(1 for i in range(self.n) if not w[tuple(self.zone[i])][self.a[i]] or self.top[i] and self.a[i] > 15 - self.hud)
        return one + self.lam * two + self.over() + 1e12 * torn

    def allowed(self, i, w):
        ok = w[tuple(self.zone[i])].copy()
        ok[0] = self.back[i]
        if self.top[i] and self.hud:
            ok[16 - self.hud:] = False
        return ok

    def assign(self):
        """Every item to its best entry, the others as they are; returns how many moved."""
        w, moved = self.whole(), 0
        ov = self.over()
        for i in self.rng.permutation(self.n):
            c = self.w[i] * self.S.D[self.S.ci[i], self.P[:, self.zone[i][0]]]
            for s in range(self.zone[i][0], self.zone[i][1] + 1):
                if self.deg[s, i]:
                    q = self.N[s][i] @ self.r[s]
                    d = self.U[i] - self.L[:, s]
                    c = c + self.lam * (self.deg[s, i] * (d * d).sum(1) - 2 * d @ q)
            ok = self.allowed(i, w)
            c = np.where(ok, c, np.inf)
            cur = int(self.a[i])
            best = (c[cur] + ov, cur, None, ov) if ok[cur] else (np.inf, cur, None, ov)
            for e in np.argsort(c):
                e = int(e)
                if c[e] >= best[0] - 1e-9:
                    break
                if e == cur:
                    continue
                h = [x + Z[:, i] * np.uint64((e - cur) % 2 ** 64) for x, Z in zip(self.h, self.Z)] if len(self.Z) else []
                o = self.over(h)
                if c[e] + o < best[0] - 1e-9:
                    best = (c[e] + o, e, h, o)
            if best[2] is not None:
                e = best[1]
                self.a[i], self.h, ov = e, best[2], best[3]
                for s in range(self.zone[i][0], self.zone[i][1] + 1):
                    self.r[s, i] = self.U[i] - self.L[e, s]
                moved += 1
        return moved

    def gather(self):
        """A colour's items, all of them together, to their best common entry: they touch each other at the zones' edges, so that one alone does
        not move. Returns how many colours moved."""
        done, w = 0, self.whole()
        v = self.cost()
        for k in self.rng.permutation(len(self.groups)):
            g = self.groups[k]
            ok = np.array([self.allowed(i, w) for i in g]).all(0)
            c = np.where(ok, 0.0, np.inf)
            u = self.U[g[0]]
            for i in g:
                c = c + self.w[i] * self.S.D[self.S.ci[i], self.P[:, self.zone[i][0]]]
            for s in range(self.ns):
                N = self.N[s][g].copy()
                N[:, g] = 0
                dg = float(N.sum())
                if dg:
                    q = (N @ self.r[s]).sum(0)
                    d = u - self.L[:, s]
                    c = c + self.lam * (dg * (d * d).sum(1) - 2 * d @ q)
            now = {int(x) for x in self.a[g]}
            for e in np.argsort(c)[:3]:
                e = int(e)
                if not np.isfinite(c[e]) or now == {e}:
                    continue
                keep = self.a.copy(), self.r, self.h
                self.a[g] = e
                self.r = self.r.copy()
                for i in g:
                    for s in range(self.zone[i][0], self.zone[i][1] + 1):
                        self.r[s, i] = self.U[i] - self.L[e, s]
                self.h = [(Z * self.a.astype(np.uint64)).sum(1, dtype=np.uint64) for Z in self.Z]
                t = self.cost()
                if t < v - 1e-9:
                    v, done, now = t, done + 1, {e}
                else:
                    self.a, self.r, self.h = keep
        return done

    def recolour(self):
        """Every entry's best colour, scenes that share an item together, the items as they stand."""
        lab2 = (self.lab ** 2).sum(1)
        for e in self.rng.permutation(15) + 1:
            on = np.nonzero(self.a == e)[0]
            if not len(on):
                continue
            if e > 15 - self.hud and not self.free:
                spans = [(0, self.ns - 1)]
            else:
                spans, zs = [], sorted((int(x), int(y)) for x, y in self.zone[on])
                for x, y in zs:
                    if spans and x <= spans[-1][1]:
                        spans[-1] = (spans[-1][0], max(y, spans[-1][1]))
                    else:
                        spans.append((x, y))
            off = self.a != e
            for x, y in spans:
                I = on[(self.zone[on, 0] >= x) & (self.zone[on, 1] <= y)]
                u = np.bincount(self.S.ci[I], self.w[I], len(self.S.D))
                k = np.nonzero(u)[0]
                c = u[k] @ self.S.D[k]
                A, B = 0.0, np.zeros(3)
                for s in range(x, y + 1):
                    Nn = self.N[s][I] * off
                    dg = Nn.sum(1)
                    A += float(dg.sum())
                    B += dg @ self.U[I] - (Nn @ self.r[s]).sum(0)
                c = c + self.lam * (A * lab2 - 2 * self.lab @ B)
                j = int(c.argmin())
                if c[j] < c[self.P[e, x]] - 1e-9 or not (self.P[e, x:y + 1] == self.P[e, x]).all():
                    self.P[e, x:y + 1] = j
                    self.L[e, x:y + 1] = self.lab[j]
                    for s in range(x, y + 1):
                        at = I[self.here[s, I]]
                        self.r[s, at] = self.U[at] - self.L[e, s]

    def settle(self, turns=12):
        v = np.inf
        for _ in range(turns):
            m = self.assign() + self.gather()
            self.recolour()
            u = self.cost()
            if u > v * (1 - 1e-6) or not m:
                v = min(u, v)
                break
            v = u
        return v

    def line(self, e):
        """An entry as the search has it: [(first scene, last scene, colour)]."""
        out = []
        for s in range(self.ns):
            c = int(self.P[e, s])
            if out and out[-1][2] == c:
                out[-1] = (out[-1][0], s, c)
            else:
                out.append((s, s, c))
        return out

    def kick(self):
        """One to three entries emptied, and filled again with the best that the colours' own cost has for them (jy3_bank0.py's fill)."""
        self.S.hud = self.hud
        out = self.rng.permutation(15)[:int(self.rng.integers(1, 4))] + 1
        H = lambda e: e > 15 - self.hud                                                                       # noqa: E731
        base = self.S.none.copy()
        for e in range(1, 16):
            if e not in out:
                base = np.minimum(base, self.S.column(self.line(e), H(e))[0])
        for e in out:
            i = int(self.rng.choice(self.n, p=base / base.sum()))
            new = self.S.fill(np.where(self.top, 0.0, base) if H(e) and self.free else base, H(e) and not self.free)
            if self.rng.random() < 0.5 and not H(e):                    # (or with the colour of one that fares badly)
                x, y = self.zone[i]
                c = self.S.items[i]["c5"]
                self.P[e, x:y + 1] = c[0] * 1024 + c[1] * 32 + c[2]
                new = self.line(e)
            for x, y, c in new:
                self.P[e, x:y + 1] = c
            base = np.minimum(base, self.S.column(new, H(e))[0])
        self.sync()

    def run(self, P, a, kicks=100, log=False, seconds=None):
        import time
        t0 = time.time()
        self.set(P, a)
        self.settle()
        best = (self.cost(), self.P.copy(), self.a.copy())
        for q in range(kicks):
            if seconds and time.time() - t0 > seconds:
                break
            self.P, self.a = best[1].copy(), best[2].copy()
            self.sync()
            self.kick()
            self.settle(6)
            v = self.cost()
            if v < best[0] - 1e-6:
                best = (v, self.P.copy(), self.a.copy())
                if log:
                    one, two = self.parts()
                    print(f"    kick {q} ({time.time() - t0:.0f} s): {v / self.unit:.3f} = {one / self.unit:.2f} + {self.lam} x {two / self.unit:.2f}; patterns, tiles {self.counts()}", flush=True)
        self.P, self.a = best[1].copy(), best[2].copy()
        self.sync()
        return self.P[1:], self.a, best[0]
