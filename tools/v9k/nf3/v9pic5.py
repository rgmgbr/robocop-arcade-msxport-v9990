#!/usr/bin/env python3
"""v9pic5.py: the V9990's picture of round 5 (256 x 212) drawn from build/v9k/game3 alone, read as the engine must read it (step nf3; round
4's v9pic4.py with round 5's files).

    v9pic5.py RUN TICK [OUT.png]          a moment of nf1's captures (RUN: n5n, n5q, ...); prints what it drew
    v9pic5.py STATE.json OUT.png          a moment given by hand
    v9pic5.py --state RUN TICK            prints the moment as such a json

STATE.json: {"cam": [x, y] the arcade's camera; "objs": [[number, x, y, flags], ...] the front one first, flags bit 0 the hit flash; "behind":
  [true, ...] which of them are sprites behind layer A; "cab": null or [x, y, flash], the crane's cab in layer A; "late": whether the
  broken flight is there yet (not given: by the camera's height); "crate": whether the roof's crate is in layer A (step nf9; then it is not
  among the objs); "blink", "text": as v9pic4.py's}

What it reads: the head (the index, the records, STKEY), the cells by their ids (rounds 1 and 2 from their folders, round 4's from its
streams, round 5's from cells3_*.zx0), the patterns, the tile maps and cab3 from their streams, the palettes from the head, v9k_scenes.inc
and n3low.inc, line by line as the bands write them. Data().draw(state) -> v9pic4.Picture, the same fields."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nf3com as C  # noqa: E402
import v9pic4 as P4  # noqa: E402

V, BANK = C.V, C.BANK
W, H, HUD, Picture, asm_words = P4.W, P4.H, P4.HUD, P4.Picture, P4.asm_words
ROOF = (11, 1568, 463)                                          # the wooden crate on the roof: its type, its place (the map's list of solids)


def m4_names(e):
    """Round 5's equates under round 4's names too: v9pic4.py's code asks for those."""
    return dict(e, **{"M4_" + k[3:]: v for k, v in e.items() if k.startswith("N3_")})


EDGE_WALL = {(23, 29): (31, 13), (66, 10): (58, 10), (66, 11): (58, 11), (66, 12): (38, 12), (66, 13): (38, 13), (66, 14): (64, 14)}
#   (hw63) layer B's cells behind the edges of flights 3 and 5, column and name row, empty in the map: where it has the same picture


class Data(P4.Data):
    def __init__(self, g3=None):
        g = self.dir = Path(g3 or C.G3)
        self.e, self.o = C.equates(g / "v9k.inc"), m4_names(C.equates(g / "v9k3.inc"))
        self.h = (g / "v9h.bin").read_bytes()
        e = self.e
        self.ent = struct.unpack_from(f"<{BANK // 2}H", self.h, e["V9_ENTAB_B"] * BANK)
        self.stk = struct.unpack_from(f"<{e['V9_NKEY']}H", self.h, e["V9_STK_B"] * BANK)
        js = self.js = json.loads((g / "v9game3.json").read_text())
        self.store = C.C4.stores()
        for p in range(4):                                     # round 4's streams 0 to 3, then round 5's
            self.page(C.G4 / f"cells4_{p}.zx0", C.OWN4 + C.PAGE_CELLS * p)
        for p in js["cells"]["pages"]:
            self.page(g / p["file"], p["first"])
        self.pats, self.names = {}, {}
        inc = self.inc = (g / "v9k3.inc").read_text()
        for nm in ("front3", "back3"):
            self.pats[nm] = self.patterns(b"".join(C.zx0.unpack((g / s["file"]).read_bytes()) for s in js["patterns"][nm]["streams"]))
            self.names[nm] = self.ring(nm)
        self.names["early"] = self.ring("front3", False)
        self.cab = np.frombuffer(C.zx0.unpack((g / "cab3.zx0").read_bytes()), "<u2").reshape(2, self.o["N3_CAB_H"], self.o["N3_CAB_W"]).astype(np.int64)
        self.gmap = np.array([[int(v) for v in asm_words(inc, f"N3_GMAP{b}")] for b in range(4)])
        self.tmap = np.array([int(v) for v in asm_words(inc, "N3_TMAP")])
        w = asm_words((g / "v9k_scenes.inc").read_text(), "scn_tab")
        self.scenes = [(int(w[79 * i]), int(w[79 * i + 1]), np.array([0, 0, 0] + [int(v) for v in w[79 * i + 34:79 * i + 79]]).reshape(16, 3)) for i in range(len(w) // 79)]
        at = self.o["N3_SC_MID"] - 1                              # (of the record's items: its first is a word)
        self.under = [np.array([int(v) for v in w[79 * i + at:79 * i + at + 6]]).reshape(2, 3) for i in range(len(w) // 79)]      # 14, 15 under the top group
        self.pal = np.frombuffer(self.h[e["V9_PAL"]:e["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
        self._cells = {}
        self.e1, self.h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
        at = self.e1["V9_BLOCKS"]
        self.blocks = [tuple(self.h1[at + 1 + 4 * k:at + 5 + 4 * k]) for k in range(self.h1[at])]
        low = (g / "n3low.inc").read_text()
        self.red_run = C.equates(g / "n3low.inc")["N3LOW_RED"]
        self.low_from = [int(v) for v in asm_words(low, "n3low_from")]
        self.low_pb = [int(v) for v in asm_words(low, "n3low_pb")]
        self.low_runs = [self.parse(bytes(int(v) for v in asm_words(low, lb)), 0)[0] for lb in asm_words(low, "n3low_run")]
        self.low_nib = np.array([int(v) for v in asm_words(low, "n3low_nib")]).reshape(-1, 4, 16)
        hud = (g / "n3hud.inc").read_text()
        self.hud_e = m4_names(C.equates(g / "n3hud.inc"))
        self.icon = np.array([int(v) for v in asm_words(hud, "n3_wpi3")], np.uint8).tobytes()
        self.icon_col = [int(v) for v in asm_words(hud, "n3_wp3c")]
        self.icon2 = np.array([int(v[:-1], 16) for v in asm_words((C.G2 / "m2i3w.inc").read_text(), "m3_wpi")], np.uint8).tobytes()     # map 2's, as round 4's code has it

    def page(self, path, first):
        raw = C.zx0.unpack(Path(path).read_bytes())
        for k in range(len(raw) // 128):
            self.store[first + k] = raw[128 * k:128 * k + 128]

    def ring(self, nm, late=True):
        """The names by name row (0-63) and column of the map (0-191), from the tile map's stream; late False: without the broken flight."""
        m = np.frombuffer(C.zx0.unpack((self.dir / f"{nm}map.zx0").read_bytes()), np.uint8).astype(np.int64).reshape(C.TCOLS, 32)
        if not late:
            m = m.copy()
            c, nc, r, nr = (self.o["N3_LATE_" + k] for k in ("C", "CN", "R", "RN"))
            assert (m[c:c + nc, r:r + nr] == np.array([int(v) for v in asm_words(self.inc, "n3_late")]).reshape(nc, nr)).all(), "n3_late is not the map's"
            m[c:c + nc, r:r + nr] = 0
        t = np.frombuffer(C.zx0.unpack((self.dir / f"{nm}tile.zx0").read_bytes()), "<u2").reshape(-1, 4).astype(np.int64)
        q, out = t[m], np.zeros((64, C.COLS), np.int64)
        out[0::2, 0::2], out[1::2, 0::2], out[0::2, 1::2], out[1::2, 1::2] = (q[:, :, k].T for k in range(4))
        return out

    def layers(self, cam, nop=(), cab=None, late=None, crate=False, gone=()):
        """The two layers' entries on the picture (A: bank x 16 + entry, 0 transparent; B bank 0), the cab or the roof's crate in A when it is there."""
        late = cam[1] <= self.o["N3_LATE_Y"] if late is None else late
        cx, cy = cam
        y, x = (np.arange(H) + cy + 36) % 512, np.arange(W) + cx - C.WX0
        out = []
        for nm in ("front3", "back3"):
            n = self.names["early" if not late and nm == "front3" else nm][np.ix_(y >> 3, x >> 3)]
            out.append(self.pats[nm][n, (y & 7)[:, None], (x & 7)[None, :]].astype(np.int64))
        if gone:                                                # (hw63: the edge of a flight that the arcade has not made yet: its column, y 592-751)
            out[0][np.ix_((y >= 80) & (y < 240), np.isin(x >> 3, gone))] = 0
            for (c, r), (k, n) in EDGE_WALL.items():            # (the wall behind it, as msx/v9k/v9r5.asm m5_col puts it into layer B)
                q = np.ix_(y >> 3 == r, x >> 3 == c)
                out[1][q] = self.pats["back3"][self.names["back3"][n, k]].astype(np.int64)[np.ix_(y[y >> 3 == r] & 7, x[x >> 3 == c] & 7)]
        if cab:
            assert not out[0].any(), "a flight in the window with the cab"
            a = np.zeros((H, W), np.int64)
            names = self.cab[1 if cab[2] else 0]
            p = self.pats["front3"][names].transpose(0, 2, 1, 3).reshape(8 * names.shape[0], 8 * names.shape[1]).astype(np.int64)
            p = np.where(p > 0, p + 32 * bool(cab[2]), 0)
            sx, sy = cab[0] + self.o["N3_CAB_DX"] - cx, cab[1] + self.o["N3_CAB_DY"] - cy - 36
            a0, a1, b0, b1 = max(0, sy), min(H, sy + p.shape[0]), max(0, sx), min(W, sx + p.shape[1])
            if a0 < a1 and b0 < b1:
                a[a0:a1, b0:b1] = p[a0 - sy:a1 - sy, b0 - sx:b1 - sx]
            out[0] = a
        if crate:                                              # (its sprites' own pixels, bank 3)
            assert not out[0].any() and not cab, "a flight or the cab in the window with the crate"
            for place, bank, flash, ox, oy in self.rec(self.number(self.o["N3_SOL"] + ROOF[0])):
                sx, sy, q = ROOF[1] + ox - cx, ROOF[2] + oy - cy - 36, self.cell(place).astype(np.int64)
                a0, a1, b0, b1 = max(0, sy), min(H, sy + 16), max(0, sx), min(W, sx + 16)
                if a0 < a1 and b0 < b1:
                    out[0][a0:a1, b0:b1] = np.where(q > 0, 16 * bank + q, 0)[a0 - sy:a1 - sy, b0 - sx:b1 - sx]
        return out

    def scene(self, cam):
        """The scene's number by the camera's place."""
        cx, cy = cam
        return [i for i, (kx, ky, b) in enumerate(self.scenes) if cx >= kx and (cy + 36 - 292) // 4 < ky][-1]

    def low_index(self, state):
        s = self.stretch(state["cam"][0])
        red = s == 0 and any(r == 29 and w >> 12 == 2 for r, c, w in state.get("text", ()))
        return self.red_run if red else s

    def sprites(self, state):
        cx, cy = state["cam"]
        out = []
        behind = state.get("behind") or [False] * len(state["objs"])
        for i, (n, x, y, fl) in enumerate(state["objs"]):
            for place, bank, flash, ox, oy in self.rec(self.number(n)):
                if flash and not state.get("blink", 1):
                    continue
                sx, sy = x + ox - cx, y + oy - cy - 36
                if -16 < sx < W and -16 < sy < H:
                    out.append((sx, sy, place, bank, bool(fl & 1), i, bool(behind[i])))
        return out

    def hud(self, state):
        """Round 4's, and weapon 2's icon, which a crate of round 5 gives ($306E $306C over $306F $306D)."""
        out = super().hud(state)
        if any(r == 4 and w == 0x306E for r, c, w in state.get("text", ())):
            x, y = self.blocks[self.hud_e["N3_WPBLK"]][2:]
            q = C.unpack(self.icon2).astype(np.int64)
            out.append((x, y, np.where(q > 0, 32 + np.array(P4.T0)[q], 0)))
        return out

    def his(self, n):
        """Whether a record is RoboCop himself (held by the clamps too): what N3_TMAP is for."""
        return isinstance(n, str) or self.o["N3_ROBO3"] <= n < self.o["N3_ROBO3"] + 110 or self.o["N3_HELD"] <= n < self.o["N3_HELD"] + 9

    def draw(self, state, limit=None, hud=True):
        """limit: at most so many sprites a line, the later ones of the list lost; hud False: its sprites counted, not drawn."""
        p = Picture()
        front, back = self.layers(state["cam"], cab=state.get("cab"), late=state.get("late"), crate=state.get("crate"),
                                  gone=state.get("gone") or ())
        ent = np.where(front > 0, front, back)
        who = np.where(front > 0, -1, np.where(back > 0, -2, 0))
        p.state, p.front = state, front > 0
        p.sprites, p.hud = self.sprites(state), self.hud(state)
        count, mapped = np.zeros(H, np.int64), np.zeros((H, W), bool)
        for x, y, q in p.hud:
            count[y:y + 16] += 1
        shown = []
        for s in p.sprites:
            a, b = max(0, s[1]), min(H, s[1] + 16)
            ln = np.zeros(16, bool)
            ln[a - s[1]:b - s[1]] = True if limit is None else count[a:b] < limit
            count[a:b] += 1
            shown.append(ln)
        p.count = count
        for (x, y, place, bank, green, i, behind), ln in list(zip(p.sprites, shown))[::-1]:
            q = self.cell(place).astype(np.int64)
            up = bank == 2 and not green and y < self.o["N3_TMAP_Y"] and self.his(state["objs"][i][0])
            if green:
                q, bank = self.gmap[bank][q], 2
            elif up:
                q, bank = self.tmap[q], 1
            a0, a1, b0, b1 = max(0, y), min(H, y + 16), max(0, x), min(W, x + 16)
            q = np.where(ln[:, None], q, 0)[a0 - y:a1 - y, b0 - x:b1 - x]
            m = q > 0
            if behind:
                m &= front[a0:a1, b0:b1] == 0
            ent[a0:a1, b0:b1][m] = 16 * bank + q[m]
            who[a0:a1, b0:b1][m] = i + 1
            mapped[a0:a1, b0:b1][m] = up
        for x, y, q in p.hud[::-1] if hud else ():
            m = q > 0
            ent[y:y + 16, x:x + 16][m] = q[m]
            who[y:y + 16, x:x + 16][m] = HUD
        p.ent, p.who, p.mapped = ent, who, mapped
        p.banks, p.play = self.colours(state), self.colours(state, False)
        p.rgb = V.shown(p.banks[np.arange(H)[:, None], ent]).astype(np.uint8)
        return p

    def colours(self, state, hud=True):
        """The 64 colours (5 bits) of each line as the bands leave them; hud False: the play's alone."""
        banks = self.pal.copy()
        if hud:
            for b, e, cols in self.run("V9_SW_BLANK", "V9_SW_MID"):
                banks[b, e:e + len(cols)] = cols
        n = self.scene(state["cam"])
        banks[0] = self.scenes[n][2]
        if not hud:
            banks[0, 14:16] = self.under[n]                            # (the scenes as the blank writes them hold the top group's two)
        mid = self.run("V9_SW_MID", "V9_SW_LOW")
        assert mid[0][:2] == (0, 14) and self.o["N3_SC_MIDAT"] == self.e["V9_SW_MID"] - self.e["V9_SW_BLANK"] + 3
        mid[0] = (0, 14, self.under[n])                                # (the engine's copy at the scene's change)
        if hud and self.weapon3(state):
            e = self.hud_e["N3_WPENT"]
            banks[e >> 4, e & 15] = self.icon_col[:3]
        banks[:, 0] = 0
        out = np.repeat(banks.reshape(1, 64, 3), H, 0)

        def band(line, runs):
            k = line + 1
            for b, e, cols in runs:
                for i, c in enumerate(cols):
                    out[k if hud else 0:, 16 * b + e + i] = c
                    k += 1
        band(self.o["N3_BL_MID"], mid)
        car = range(self.e["V9_CAR_BASE"], self.e["V9_CAR_BASE"] + 4)
        if any(o[0] in car for o in state["objs"]):
            for b, e, cols in self.run("V9_SW_CAR", "V9_SW_LT"):
                for i, c in enumerate(cols):
                    out[self.e["V9_BL_CAR"] + 1:, 16 * b + e + i] = c
        if hud:
            band(self.e["V9_BL_LOW"], self.low_runs[self.low_index(state)])
        return out


def main(argv):
    from PIL import Image
    import nf3_state as ST
    if len(argv) >= 4 and argv[1] == "--state":
        print(json.dumps(ST.Moments(argv[2]).state(int(argv[3]))))
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    d = Data()
    if argv[1].endswith(".json"):
        st, out = json.loads(Path(argv[1]).read_text()), argv[2]
    else:
        st, out = ST.Moments(argv[1]).state(int(argv[2])), argv[3] if len(argv) > 3 else None
    p = d.draw(st)
    print(f"camera {st['cam']}, {len(st['objs'])} objects, {len(p.sprites)} sprites, at most {int(p.count.max())} a line")
    if out:
        Image.fromarray(p.rgb).save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
