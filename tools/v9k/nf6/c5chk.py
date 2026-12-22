#!/usr/bin/env python3
"""c5chk.py (nf6, 2026-12-19): the crane's pictures of a run (tools/v9k/jy4/j4run.tcl with ::j4_map {3 5}) against nf3's model.

    c5chk.py RUN ROM [--bad OUT.png] [--pics A-B] [--lines OUT.txt] [--spoil WHAT]
        as tools/v9k/nf4/n4chk.py, whose lists and frames these are, with what step nf6 draws from the boss point on: the cab (layer A: the
        model's "cab"), the chain, the ball, the operator; --spoil link, ball, depth, operator, cab, green: a fault put into the list before
        the comparison (the check must then fail)

The chain's places come from the arcade's own table ($A496 of its program) and the rules' angle and radius, not from what the engine keeps for
its drawing. Every frame of the roof is compared in every pixel, the cab's hit flash with it; the names of layer A outside the cab's own
must all be blank from the switch on (memory of the frames)."""
import collections
import struct
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
for d in ("tools/v9k", "tools/v9k/jy4", "tools/v9k/nf3", "tools/v9k/nf4"):
    sys.path.insert(0, str(K / d))
import j4chk  # noqa: E402
import n4chk  # noqa: E402

CY, AR = 431, 0x1B8A
T = struct.unpack(">65H", (K / "build/arcade/maincpu.bin").read_bytes()[0xA496:0xA496 + 130])


class Check(n4chk.Check):
    def crane(self, p):
        """The chain's links, the last one in front, then the ball; the operator."""
        L, v, out = self.L, self.L["tc_slot"] + 64, []
        if p.b(L["ED_PH"]) < 2:
            return out
        o = self.o
        if p.b(v + 20):
            a, r, px, py = p.b(v + 22), p.b(v + 25), p.w(v + 26), p.w(v + 28)
            d = a if a < 64 else 128 - a
            at = []
            for i in range(r // 8 - 1):
                dx, dy = 8 * i * T[64 - d], 8 * i * T[d]
                at.append((px + (dx >> 8 if a < 64 else -dx >> 8) - 11, py + (dy >> 8) - 11))
            if self.spoil == "link" and at:
                at[0] = (at[0][0] + 1, at[0][1])
            for x, y in at[::-1]:
                out.append([o["N3_LINK"], x, y, 0])
            self.seen[f"{len(at)} links"] += 1
            if self.spoil != "ball":
                out.append([o["N3_BALL"], p.w(v + 30), p.w(v + 32), 0])
        if self.spoil != "operator":
            if p.b(v + 260):
                self.man(p, v + 260, out, crane=True)
        return out

    def man(self, p, a, out, flash=None, crane=False):
        if not crane and not self.put:
            self.put = True
            out += self.crane(p)
        super().man(p, a, out, flash)

    def arena(self, p):
        """The roof's picture from the first one of the crane's phase on (the engine's own byte, M4_AR, is not asked)."""
        self.d.arena = p.b(self.L["ED_PH"]) >= 2
        return self.d.arena

    def solids(self, p):
        q = super().solids(p)
        self.nsol = len(q)
        return q

    def objects(self, p):
        self.put = False
        self.arena(p)
        sp, self.spoil = self.spoil, None if self.spoil in ("place", "order", "depth") else self.spoil
        out = super().objects(p)
        if not self.put:
            at = len(out) - self.nsol
            c = self.crane(p)
            out[at:at] = c
        self.spoil = sp
        hit = [i for i, q in enumerate(out) if q[0] in (self.o["N3_LINK"], self.o["N3_BALL"])]
        if sp == "depth" and hit:
            out[hit[-1]][3] ^= 2
        if sp == "order" and len(hit) > 1:
            out[hit[-1]], out[hit[-2]] = out[hit[-2]], out[hit[-1]]
        if sp == "place" and hit:
            out[hit[-1]][1] += 1
        return out

    def cab(self, p):
        L, v = self.L, self.L["tc_slot"] + 64
        if p.b(v) not in (1, 2):
            return None
        g = int(bool(p.b(v + 14)) and p.b(L["r_state"]) != 6 and not p.b(L["flow"]) and not p.b(L["V9_HOLD"]))
        self.seen["cab green" if g else "cab"] += 1
        return [p.w(v + 2) + (self.spoil == "cab"), CY, g ^ (self.spoil == "green")]

    def frames(self, limit=16):
        path = self.dir / "j4.jyb"
        self.nhudf, self.hudbad, self.nam = 0, [], collections.Counter()
        res, kept = [], (None, None)
        for fr in j4chk.frames(path):
            n = fr["n"]
            if n not in self.done:
                continue
            p, cam, objs, blink, left = self.done[n]
            if p.b(self.L["V9_HOLD"]) or p.b(self.L["ED_PH"]) < 1:
                continue
            roof = self.arena(p)
            a, cnt = j4chk.fastp1.draw(fr["v0"], fr["segs"])
            b = a if fr["v1"] is fr["v0"] else j4chk.fastp1.draw(fr["v1"], fr["segs"])[0]
            st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": self.text(p),
                  "late": bool((self.next.get(n) or p).b(n4chk.LATE)), "gone": self.gone(n, p), "cab": self.cab(p) if roof else None, "crate": self.crate.get(n)}
            self.crate_names(fr, n, cam[0])
            hud = self.d.hud(st)
            self.nhudf += 1
            q = int((self.layer(fr, len(hud)) != self.glyphs(hud)).sum()) if not self.letters[n] else 0
            if q and fr["segs"][0][1][8] & 0x80:
                self.hudbad.append((n, q))
            if roof:
                self.names(fr, n)
            if kept[0] != n:
                kept = (n, self.d.draw(st, limit=limit))
            m = kept[1]
            want = (m.rgb.astype(int) + 4) * 31 // 255
            d, t = (a != want).any(2), (a != b).any(2)
            for x, y in self.letters[n]:
                d[y:y + 16, x:x + 16] = False
            res.append((n, int(d.sum()), int(t.sum()), d, a, want, m, fr, cam))
        return res

    def names(self, fr, n):
        """Layer A's 64 x 64 names: the cab's at its two places, nothing anywhere else."""
        v = np.frombuffer(bytes(fr["v0"][0x7C000:0x7E000]), "<u2").reshape(64, 64)
        w = np.zeros((64, 64), np.int64)
        c, r = (1855 + self.o["N3_CAB_DX"] - 1536) // 8, ((CY + self.o["N3_CAB_DY"]) & 511) // 8
        for k in (0, 1):
            w[(r + 32 * k) % 64:(r + 32 * k) % 64 + self.o["N3_CAB_H"], c:c + self.o["N3_CAB_W"]] = self.d.cab[k]
        if self.crate.get(n - 1):                               # (step nf9: the roof's crate left the layer with this picture: its names go with the next one)
            r, c = (self.rk["N3_RK_Y0"] // 8 + 32) & 63, self.rk["N3_RK_X0"] // 8 & 63
            w[r:r + 4, c:c + 5] = v[r:r + 4, c:c + 5]
        q = int((v != w).sum())
        self.nam["equal" if not q else "wrong"] += 1
        if q:
            self.nam[f"first wrong {n}: {q} names"] += len(self.nam) < 3


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None                                           # noqa: E731
    c = Check(argv[1], argv[2], opt("--spoil"))
    span = opt("--pics")
    c.run(tuple(int(v) for v in span.split("-")) if span else None)
    over = [(n, cam, m) for n, cam, m, cnt, k in c.lines if m > 16]
    print(f"{len(c.done)} pictures; entries at most {max(k for *_, k in c.lines)}; a line over 16 in {len(over)}: the most "
          f"{max(m for _, _, m, _, _ in c.lines)}, {over[:5]}")
    print("  looked at: " + ", ".join(f"{k} {v}" for k, v in sorted(c.seen.items())))
    for k, v in c.err.items():
        print(f"  WRONG: {k}: {v}; first {c.first[k][:3]}"[:1400])
    if opt("--lines"):
        print(f"  {c.lines_table(opt('--lines'))} pictures in {opt('--lines')}")
    r = c.frames() if (c.dir / "j4.jyb").exists() else []
    bad, tear = [(q[0], q[1]) for q in r if q[1]], [(q[0], q[2]) for q in r if q[2]]
    print(f"{len(r)} frames from the boss point on, {len(r) - len(bad)} equal in every pixel; differ ({len(bad)}): {bad[:30]}; torn: {tear[:20]}; "
          f"the HUD's sprites in {c.nhudf if r else 0} frames, {len(c.hudbad) if r else 0} wrong: {c.hudbad[:20] if r else []}; "
          f"layer A's names {dict(c.nam) if r else ''}; the roof's crate's {dict(c.rknames)}")
    if opt("--bad") and bad:
        ims, names = [], []
        for n, k, t, d, a, want, m, fr, cam in [q for q in r if q[1]][:12]:
            ims += [a, want, np.where(d[..., None], np.array([31, 0, 31]), a // 3)]
            names += [f"{n} cam {cam} {k} px", "the model", "where"]
        j4chk.fastp1.sheet(ims, names, 3, opt("--bad"))
    return 1 if c.err or bad or tear or (r and (c.hudbad or c.nam["wrong"] or c.rknames["wrong"])) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
