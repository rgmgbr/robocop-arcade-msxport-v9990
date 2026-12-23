#!/usr/bin/env python3
"""v9pic7.py: the V9990's picture of round 7 (256 x 212) drawn from build/v9k/r7 alone, read as the engine must read it (step om3; rounds 4's
and 5's v9pic4.py and v9pic5.py with round 7's files).

    v9pic7.py RUN TICK [OUT.png]          a moment of om1's captures (RUN: n7n, n7q, ...); prints what it drew
    v9pic7.py STATE.json OUT.png          a moment given by hand
    v9pic7.py --state RUN TICK            prints the moment as such a json

STATE.json: {"cam": [x, y] the arcade's camera; "objs": [[number, x, y, flags], ...] the front one first, flags bit 0 the hit flash; "behind":
  [true, ...] which of them are sprites behind layer A; "boss": null or [x, y, facing, frame, flash], the boss in layer A; "place": whether the
  layers show the boss's place (not given: from camera x 1536 on); "blink", "text": as v9pic4.py's}

What it reads: the head (the index, the records, STKEY), the cells by their ids (rounds 1 and 2 from their folders, round 4's from its streams
0 to 3, round 7's from cells7_*.zx0), the patterns from their streams to their places in VRAM, the tile maps and the scenery's names from
maps7.bin, the boss's from boss7n.zx0, the palettes from the head, v9k_scenes.inc, v9k7.inc and r7low.inc, line by line as the bands write
them. Data().draw(state) -> v9pic4.Picture, the same fields."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import om3com as C  # noqa: E402
import v9pic4 as P4  # noqa: E402

V, BANK = C.V, C.BANK
W, H, HUD, Picture, asm_words = P4.W, P4.H, P4.HUD, P4.Picture, P4.asm_words


def m4_names(e):
    """Round 7's equates under round 4's names too: v9pic4.py's code asks for those."""
    return dict(e, **{"M4_" + k[3:]: v for k, v in e.items() if k.startswith("N7_")})


class Data(P4.Data):
    HI15 = True

    def __init__(self, g7=None):
        g = self.dir = Path(g7 or C.G7)
        self.e, self.o = C.equates(g / "v9k.inc"), m4_names(C.equates(g / "v9k7.inc"))
        self.h = (g / "v9h.bin").read_bytes()
        e = self.e
        self.ent = struct.unpack_from(f"<{BANK // 2}H", self.h, e["V9_ENTAB_B"] * BANK)
        self.stk = struct.unpack_from(f"<{e['V9_NKEY']}H", self.h, e["V9_STK_B"] * BANK)
        js = self.js = json.loads((g / "v9r7.json").read_text())
        self.store = C.C4.stores()
        for p in range(4):                                     # round 4's streams 0 to 3, then round 7's
            self.page(C.G4 / f"cells4_{p}.zx0", C.OWN4 + C.PAGE_CELLS * p)
        for p in js["cells"]["pages"]:
            self.page(g / p["file"], p["first"])
        inc = self.inc = (g / "v9k7.inc").read_text()
        w = lambda label, text=inc: [int(v) for v in asm_words(text, label)]                                            # noqa: E731
        # VRAM: each layer's half as patterns by number
        o = self.o
        self.vram = {"A": np.zeros((8192, 8, 8), np.uint8), "B": np.zeros((8192, 8, 8), np.uint8)}
        for f, half, at in (("front7_0", "A", 0), ("back7_0", "B", 0), ("place7_0", "B", o["N7B_FIRST"]), ("boss7_0", "A", o["N7_BPAT0"]), ("boss7_1", "A", o["N7_BPAT1"]), ("boss7_2", "A", None)):
            p = self.patterns(C.zx0.unpack((g / f"{f}.zx0").read_bytes()))
            at = end if at is None else at                                                                              # noqa: F821
            assert not self.vram[half][at:at + len(p)].any(), (f, "stands on another's patterns")
            self.vram[half][at:at + len(p)] = p
            end = at + len(p)                                                                                           # noqa: F841
        self.maps = (g / "maps7.bin").read_bytes()
        assert not any(self.maps[:64])
        self.names = {"A": self.walk(o["N7M_FMAP"], "<u2", 96, o["N7M_FTILE"], o["N7_FTILES"], o["N7_FROW0"]),
                      "B": self.walk(o["N7M_BMAP"], np.uint8, 36, o["N7M_BTILE"], o["N7_BTILES"], o["N7_BROW0"])}
        self.place = np.frombuffer(self.maps, "<u2", 27 * 32, o["N7M_PLACE"]).reshape(27, 32).astype(np.int64)
        n = np.frombuffer(C.zx0.unpack((g / "boss7n.zx0").read_bytes()), "<u2").astype(np.int64)
        self.boss = n.reshape(16, o["N7_BH"], o["N7_BW"])
        self.bdx, self.bdy = w("n7_bdx"), w("n7_bdy")
        self.brun = [self.parse(bytes(w(k)), 0)[0] for k in ("n7_bplain", "n7_bgreen")]
        self.green, self._sw, self.sc = bytes(w("n7_bgreen")), {}, C.equates(g / "v9k_scenes.inc")
        self.lt0 = self.brun[0][0][1]                                          # (the run's first entry: entry k from line V9_BL_LT + 1 + k - lt0 on)
        self.gmap = np.array([w(f"N7_GMAP{b}") for b in range(4)])
        self.gmap_last = np.array(w("N7_GMAP1L"))
        self.tmap = np.array(w("N7_TMAP"))
        self.cov = []
        for k in (0, 1):
            q = asm_words(inc, f"n7_cov{k}")
            q = [int(v) if not v.startswith("N7_COVER+") else int(v[9:]) for v in q]
            self.cov.append([tuple(q[1 + 3 * i:4 + 3 * i]) for i in range(q[0])])
        t = asm_words((g / "v9k_scenes.inc").read_text(), "scn_tab")
        rec = [t[79 * i:79 * i + 79] for i in range(len(t) // 79)]                                  # dw key, db 0, 16, 16, 45: 79 numbers
        self.scenes = [(int(r[0]), np.array([0, 0, 0] + [int(v) for v in r[34:79]]).reshape(16, 3)) for r in rec]
        at = o["N7_SC_MID"] - 1                                 # (of the record's items: its first is a word)
        self.under = [np.array([int(v) for v in r[at:at + 6]]).reshape(2, 3) for r in rec]                                # 14, 15 under the top group
        at = o["N7_SC_B1"] - 1
        self.four = [np.array([int(v) for v in r[at:at + 3 * o["N7_SC_B1N"]]]).reshape(-1, 3) for r in rec]
        self.b1at = w("n7_sc_b1at")
        self.pal = np.frombuffer(self.h[e["V9_PAL"]:e["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
        self._cells = {}
        self.e1, self.h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
        at = self.e1["V9_BLOCKS"]
        self.blocks = [tuple(self.h1[at + 1 + 4 * k:at + 5 + 4 * k]) for k in range(self.h1[at])]
        assert self.blocks[4:7] == [(0, 16, 128, 0), (0, 18, 144, 0), (0, 20, 160, 0)]
        self.head_blocks = list(self.blocks)                   # HI's digits: a column to the left on this round (step om4c), but not under STAGE CLEAR
        self.blocks[4:7] = [(0, 15, 120, 0), (0, 17, 136, 0), (0, 19, 152, 0)]
        low = (g / "r7low.inc").read_text()
        self.low_from, self.low_pb = w("r7low_from", low), w("r7low_pb", low)
        self.low_runs = [self.parse(bytes(w(lb, low)), 0)[0] for lb in asm_words(low, "r7low_run")]
        self.low_nib = np.array(w("r7low_nib", low)).reshape(-1, 4, 16)
        hud = (g / "r7hud.inc").read_text()
        self.hud_e = m4_names(C.equates(g / "r7hud.inc"))
        self.icon = np.array(w("n7_wpi3", hud), np.uint8).tobytes()
        self.icon_col = w("n7_wp3c", hud)
        self.icon2 = np.array([int(v[:-1], 16) for v in asm_words((C.G2 / "m2i3w.inc").read_text(), "m3_wpi")], np.uint8).tobytes()     # map 2's, as round 4's code has it

    def page(self, path, first):
        raw = C.zx0.unpack(Path(path).read_bytes())
        for k in range(len(raw) // 128):
            self.store[first + k] = raw[128 * k:128 * k + 128]

    def walk(self, at, typ, cols, tiles, n, row0):
        """A layer's names by name row (0-63) and column of its world: from its tile map."""
        m = np.frombuffer(self.maps, typ, 16 * cols, at).astype(np.int64).reshape(cols, 16)
        t = np.frombuffer(self.maps, "<u2", 4 * n, tiles).reshape(-1, 4).astype(np.int64)
        q, out = t[m], np.zeros((64, 2 * cols), np.int64)
        out[row0:row0 + 32:2, 0::2], out[row0 + 1:row0 + 33:2, 0::2], out[row0:row0 + 32:2, 1::2], out[row0 + 1:row0 + 33:2, 1::2] = (q[:, :, k].T for k in range(4))
        return out

    def at_place(self, state):
        return state.get("place", state["cam"][0] >= C.CX1)

    def shown(self, half, names, y, x):
        """The entries of a layer's half: names (a grid), the dots' rows and columns in it."""
        n = names[np.ix_(y >> 3, x >> 3)]
        return self.vram[half][n, (y & 7)[:, None], (x & 7)[None, :]].astype(np.int64)

    def layers(self, state):
        """The two layers' entries on the picture, bank 0 (A: 0 transparent, B: 0 the backdrop's black)."""
        cx, cy = state["cam"]
        if not self.at_place(state):
            y = (np.arange(H) + cy + 36) % 512
            return [self.shown("A", self.names["A"], y, np.arange(W) + cx - C.WX0), self.shown("B", self.names["B"], y, np.arange(W) + C.back_x(cx) - C.WX0)]
        a = np.zeros((H, W), np.int64)
        if state.get("boss"):
            x, y, face, f, _ = state["boss"]
            k = 8 * face + f - 1
            names = self.boss[k]
            p = self.vram["A"][names].transpose(0, 2, 1, 3).reshape(8 * names.shape[0], 8 * names.shape[1]).astype(np.int64)
            sx, sy = x + self.bdx[k] - cx, y + self.bdy[k] - cy - 36
            a0, a1, b0, b1 = max(0, sy), min(H, sy + p.shape[0]), max(0, sx), min(W, sx + p.shape[1])
            if a0 < a1 and b0 < b1:
                a[a0:a1, b0:b1] = p[a0 - sy:a1 - sy, b0 - sx:b1 - sx]
        return [a, self.shown("B", self.place, np.arange(H) + self.o["N7B_SCRY"], np.arange(W))]

    def scene(self, cam):
        return [i for i, (k, b) in enumerate(self.scenes) if cam[0] >= k][-1]

    def late(self, cam):
        """Bank 1 has its last colours there: the hit flash goes through their map (N7_GMAP1L)."""
        return self.scene(cam) == len(self.scenes) - 1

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
        """Round 4's, and weapon 2's icon ($306E $306C over $306F $306D). state["clear"]: STAGE CLEAR's way, with the head's blocks."""
        if state.get("clear") and self.HI15:
            own, self.blocks, self.HI15 = self.blocks, self.head_blocks, False
            try:
                return self.hud(state)
            finally:
                self.blocks, self.HI15 = own, True
        out = super().hud(state)
        if any(r == 4 and w == 0x306E for r, c, w in state.get("text", ())):
            x, y = self.blocks[self.hud_e["N7_WPBLK"]][2:]
            q = C.unpack(self.icon2).astype(np.int64)
            out.append((x, y, np.where(q > 0, 32 + np.array(P4.T0)[q], 0)))
        return out

    def his(self, n):
        """Whether a record is RoboCop himself: what N7_TMAP is for."""
        return isinstance(n, str) or self.o["N7_ROBO3"] <= n < self.o["N7_ROBO3"] + 110

    def draw(self, state, limit=None, hud=True):
        """limit: at most so many sprites a line, the later ones of the list lost; hud False: its sprites counted, not drawn."""
        p = Picture()
        front, back = self.layers(state)
        ent = np.where(front > 0, front, back)
        who = np.where(front > 0, -1, np.where(back > 0, -2, 0))
        p.state, p.front = state, front > 0
        p.sprites, p.hud = self.sprites(state), self.hud(state)
        last = self.late(state["cam"])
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
            up = bank == 2 and not green and y < self.o["N7_TMAP_Y"] and self.his(state["objs"][i][0])
            if green:
                q, bank = (self.gmap_last if bank == 1 and last else self.gmap[bank])[q], 2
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
        banks, n = self.pal.copy(), self.scene(state["cam"])
        sw, at = self.swram(n), self.e["V9_SW_BLANK"]
        if hud:                                                                # the blank's runs, with the scene's bytes in them
            for b, e, cols in self.parse(sw, 0)[0]:
                banks[b, e:e + len(cols)] = cols
        else:
            banks[1, self.free1()] = self.four[n]
        banks[0] = self.scenes[n][1]
        if not hud:
            banks[0, 14:16] = self.under[n]                                    # (the scenes as the blank writes them hold the top group's two)
        mid = self.parse(sw, self.e["V9_SW_MID"] - at)[0]
        assert mid[0][:2] == (0, 14)
        if hud and self.weapon3(state):
            e = self.hud_e["N7_WPENT"]
            banks[e >> 4, e & 15] = self.icon_col[:3]
        banks[:, 0] = 0
        out = np.repeat(banks.reshape(1, 64, 3), H, 0)

        def band(line, runs, always=False):
            k = line + 1
            for b, e, cols in runs:
                for i, c in enumerate(cols):
                    out[k if hud or always else 0:, 16 * b + e + i] = c
                    k += 1
        band(self.o["N7_BL_MID"], mid)
        if self.at_place(state):                                               # the boss's entries, the traffic light's band
            lt = self.e["V9_SW_LT"] - at
            if state.get("boss") and state["boss"][4]:                         # (a hit: the green run's bytes in the other's place)
                sw = sw[:lt] + self.green + sw[lt + len(self.green):]
            band(self.e["V9_BL_LT"], self.parse(sw, lt)[0], True)
        if hud:
            band(self.e["V9_BL_LOW"], self.low_runs[self.stretch(state["cam"][0])])
        return out

    def swram(self, n):
        """The bands' runs as they stand in the engine's RAM (SWRAM: the head's bytes from V9_SW_BLANK to V9_ROBO) once scene n has come: the copies of
        msx/v9k/v9ovf.asm's scn_apply, those to the traffic light's old runs too, then round 7's own two."""
        if n not in self._sw:
            e, c = self.e, [bytes(int(v) for v in q) for q in self.scenes[n][1]]
            r = bytearray(self.h[e["V9_SW_BLANK"]:e["V9_ROBO"]])

            def put(at, raw):
                r[at:at + len(raw)] = raw
            put(e["V9_SW_DIRD"] - e["V9_SW_BLANK"], c[1] + c[2])
            put(self.sc["SC_BLK_OFF"], b"".join(c[3:16]))
            put(self.sc["SC_MID_OFF"], c[14] + c[15])
            s, d = e["V9_LT_S1"], e["V9_LT_D1"]
            put(d, r[s:s + 3])
            put(d + 5, r[s + 9:s + 15])
            put(self.o["N7_SC_MIDAT"], bytes(int(v) for q in self.under[n] for v in q))
            for at, q in zip(self.b1at, self.four[n]):
                put(at, bytes(int(v) for v in q))
            self._sw[n] = bytes(r)
        return self._sw[n]

    def free1(self):
        """Bank 1's entries that the scenes hold, from their places in the blank's runs."""
        if not hasattr(self, "_free1"):
            at, where = self.e["V9_SW_BLANK"] + 1, {}
            for b, e, cols in self.run("V9_SW_BLANK", "V9_SW_MID"):
                where.update({at - self.e["V9_SW_BLANK"] + 2 + 3 * i: (b, e + i) for i in range(len(cols))})
                at += 2 + 3 * len(cols)
            assert all(where[q][0] == 1 for q in self.b1at)
            self._free1 = [where[q][1] for q in self.b1at]
        return self._free1


def main(argv):
    from PIL import Image
    if len(argv) < 3:
        print(__doc__)
        return 2
    import om3_state as ST
    d = Data()
    ST.from_data(d)
    if len(argv) >= 4 and argv[1] == "--state":
        print(json.dumps(ST.Moments(argv[2]).state(int(argv[3])), default=str))
        return 0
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
