#!/usr/bin/env python3
"""v9pic8.py: the V9990's picture of round 8 (256 x 212) drawn from build/v9k/r8 alone, read as the engine must read it (step oc3; rounds 4's, 5's
and 7's v9pic4.py, v9pic5.py and v9pic7.py with round 8's files).

    v9pic8.py RUN TICK [OUT.png]          a moment of oc1's captures (RUN: n8n, n8q, ...); prints what it drew
    v9pic8.py STATE.json OUT.png          a moment given by hand
    v9pic8.py --state RUN TICK            prints the moment as such a json

STATE.json: {"cam": [x, y] the arcade's camera; "objs": [[number, x, y, flags], ...] the front one first, flags bit 0 the hit flash; "behind":
  [true, ...] which of them are sprites behind layer A; "grid": [["laser" or "spike", x, y, frame], ...]; "fight": true from the tick the big robots
  are made on; "robots": [[which (0 $2A, 1 $2C), x, y, facing, body 1-8, gun 0-2 or -1, bob, flash], ...]; "blink", "text": as v9pic4.py's}

What it reads: the head (the index, the records, STKEY), the cells by their ids (rounds 1 and 2 from their folders, the others from the streams of
the pages that v9r8.json names), the patterns from their streams to their places in VRAM, the robots' other three blocks as the set-up must make
them, the scenery's names from maps8.bin, the robots' from rob8n.zx0, the palettes from the head, v9k_scenes.inc, v9k8.inc and r8low.inc, line by
line as the bands write them. Data().draw(state) -> v9pic4.Picture, the same fields."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc3com as C  # noqa: E402
import v9pic4 as P4  # noqa: E402
import v9pic7 as P7  # noqa: E402

V, BANK = C.V, C.BANK
W, H, HUD, Picture, asm_words = P4.W, P4.H, P4.HUD, P4.Picture, P4.asm_words
WALK = {"laser": "BEAM", "spike": "SPIKE"}
POWER = (281, 648)              # (step oc7) the camera's y, the first and the last one, at which layer A shows POWER and its bar in the walk: msx/v9k/v9hud8.asm


def m4_names(e):
    """Round 8's equates under rounds 4's and 7's names too: their code asks for those."""
    e = dict(e)
    for k, v in list(e.items()):
        if k.startswith("N8_"):
            e["M4_" + k[3:]] = e["N7_" + k[3:]] = v
    return e


class Data(P7.Data):
    HI15 = True
    _whole = _bare = False                                    # (hud() with what layer A shows of it; draw() without the HUD)

    def __init__(self, g8=None):
        g = self.dir = Path(g8 or C.G8)
        self.e, self.o = C.equates(g / "v9k.inc"), m4_names(C.equates(g / "v9k8.inc"))
        self.h = (g / "v9h.bin").read_bytes()
        e, o = self.e, self.o
        self.ent = struct.unpack_from(f"<{BANK // 2}H", self.h, e["V9_ENTAB_B"] * BANK)
        self.stk = struct.unpack_from(f"<{e['V9_NKEY']}H", self.h, e["V9_STK_B"] * BANK)
        js = self.js = json.loads((g / "v9r8.json").read_text())
        self.store = {k: v for k, v in C.C4.stores().items() if k < C.OWN4}
        for p in map(int, js["cells"]["other_pages"]):         # the pages of rounds 4 and 7 that the set-up unpacks, then round 8's own
            folder, name = (C.G4, f"cells4_{p}.zx0") if p < 5 else (C.G3, f"cells3_{p - 5}.zx0") if p < 7 else (C.G7, f"cells7_{p - 7}.zx0")
            self.page(folder / name, C.OWN4 + C.PAGE_CELLS * p)
        for p in js["cells"]["pages"]:
            self.page(g / p["file"], p["first"])
        inc = self.inc = (g / "v9k8.inc").read_text()
        w = lambda label, text=inc: [int(v) for v in asm_words(text, label)]                                            # noqa: E731
        self.w = w
        # VRAM: each layer's half as patterns by number
        self.vram = {"A": np.zeros((8192, 8, 8), np.uint8), "B": np.zeros((8192, 8, 8), np.uint8)}
        un = lambda f: C.zx0.unpack((g / f"{f}.zx0").read_bytes())                                                      # noqa: E731
        self.put("B", 0, self.patterns(un("scen8_0")))
        self.put("A", 0, self.patterns(un("walk8_0")))
        right = self.patterns(b"".join(un(f"rob8_{i}") for i in range(3)))
        assert len(right) == o["N8_RBLK"]
        g_of = np.array(w("n8_rgreen"), np.uint8)
        left = right[:, :, ::-1]
        for b, ps in enumerate((right, left, g_of[right], g_of[left])):
            n = np.array([self.robot_name(b, k + 1) for k in range(len(ps))])
            assert not self.vram["A"][n].any() and (n >> 6).max() < 96 and not ((n >> 6 >= 14) & (n >> 6 < 39)).any(), (b, "stands on another's rows")
            self.vram["A"][n] = ps
        self.maps = (g / "maps8.bin").read_bytes()
        assert not any(self.maps[:64])
        self.names = self.rows()
        self.grid = {}
        for kind, nm in WALK.items():
            h = o[f"N8_{nm}H"]
            self.grid[kind] = (np.array(w(f"n8_{nm.lower()}")).reshape(-1, h, 2), o[f"N8_{nm}DX"], o[f"N8_{nm}DY"])
        n = np.frombuffer(un("rob8n"), "<u2").astype(np.int64)
        c, a = o["N8_RCOLS"], o["N8_R1AT"] // 2
        self.pics = [n[:a].reshape(-1, o["N8_R0ROWS"], c), n[a:].reshape(-1, o["N8_R1ROWS"], c)]
        assert (self.pics[0][0].size, self.pics[1][0].size) == (o["N8_R0B"] // 2, o["N8_R1B"] // 2) and len(self.pics[0]) == 8 and len(self.pics[1]) == 30
        self.bob = w("n8_rbob")
        self.gmap = np.array([w(f"N8_GMAP{b}") for b in range(4)])
        self.gmap_last = np.array(w("N8_GMAP1L"))
        self.tmap = np.array(w("N8_TMAP"))
        t = asm_words((g / "v9k_scenes.inc").read_text(), "scn_tab")
        rec = [t[79 * i:79 * i + 79] for i in range(len(t) // 79)]                                  # dw x, db y, 16, 16, 24, 21: 79 numbers
        self.scenes = [(int(r[0]), int(r[1]), np.array([0, 0, 0] + [int(v) for v in r[34:79]]).reshape(16, 3)) for r in rec]
        at = o["N8_SC_MID"] - 1                                 # (of the record's items: its first is a word)
        self.under = [np.array([int(v) for v in r[at:at + 6]]).reshape(2, 3) for r in rec]
        at = o["N8_SC_B1"] - 1
        self.four = [np.array([int(v) for v in r[at:at + 3 * o["N8_SC_B1N"]]]).reshape(-1, 3) for r in rec]
        self.b1at, self.sc = w("n8_sc_b1at"), C.equates(g / "v9k_scenes.inc")
        self.pal = np.frombuffer(self.h[e["V9_PAL"]:e["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
        self._cells, self._sw = {}, {}
        self.e1, self.h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
        at = self.e1["V9_BLOCKS"]
        self.blocks = [tuple(self.h1[at + 1 + 4 * k:at + 5 + 4 * k]) for k in range(self.h1[at])]
        assert self.blocks[4:7] == [(0, 16, 128, 0), (0, 18, 144, 0), (0, 20, 160, 0)]
        self.head_blocks = list(self.blocks)                   # HI's digits a column to the left, as on round 7 (step om4c), but not under STAGE CLEAR
        self.blocks[4:7] = [(0, 15, 120, 0), (0, 17, 136, 0), (0, 19, 152, 0)]
        low = (g / "r8low.inc").read_text()
        e8 = C.equates(g / "r8low.inc")
        self.red_run, self.low_pb = e8["R8LOW_RED"], w("r8low_pb", low)
        self.low_runs = [self.parse(bytes(w(lb, low)), 0)[0] for lb in asm_words(low, "r8low_run")]
        self.low_nib = np.array(w("r8low_nib", low)).reshape(-1, 4, 16)
        hud = (g / "r8hud.inc").read_text()
        self.hud_e = m4_names(C.equates(g / "r8hud.inc"))
        self.icon = np.array(w("n8_wpi3", hud), np.uint8).tobytes()
        self.icon_col = w("n8_wp3c", hud)
        self.icon2 = np.array([int(v[:-1], 16) for v in asm_words((C.G2 / "m2i3w.inc").read_text(), "m3_wpi")], np.uint8).tobytes()     # map 2's, as round 4's code has it

    def put(self, half, at, p):
        assert not self.vram[half][at:at + len(p)].any(), (half, at, "stands on another's patterns")
        self.vram[half][at:at + len(p)] = p

    def robot_name(self, block, n):
        """A robots' name from its block and its small number (0: the empty pattern)."""
        o = self.o
        if n == 0:
            return 0
        v = o["N8_RB0"] + o["N8_RBLK"] * block + n
        return v + o["N8_RSKIP"] if v >= o["N8_RSPLIT"] else v

    def rows(self):
        """The scenery's names by world row (0-127: y 256 on) and column (0-63: x 256 on), from the map's rows of tiles."""
        o = self.o
        m = np.frombuffer(self.maps, np.uint8, 64 * 32, o["N8M_SMAP"]).astype(np.int64).reshape(64, 32)
        t = np.frombuffer(self.maps, "<u2", 4 * o["N8_STILES"], o["N8M_STILE"]).reshape(-1, 4).astype(np.int64)
        assert o["N8M_STILE"] + 8 * o["N8_STILES"] == len(self.maps)
        q, out = t[m], np.zeros((o["N8_SROWS"], 64), np.int64)
        out[0::2, 0::2], out[0::2, 1::2], out[1::2, 0::2], out[1::2, 1::2] = (q[:, :, k] for k in range(4))
        return out

    # --- the state's parts
    def fight(self, state):
        """Whether layer A holds the robots (bank 3 theirs) and the bottom group is the fight's: the engine's rule by the camera's y."""
        return bool(state.get("fight", state.get("robots"))) and state["cam"][1] < self.o["N8_FIGHT_CY"]

    def power(self, state):
        """Whether layer A shows the bottom group's part 0 (bank 2: POWER and its bar), so that no sprite does: by the camera's y in the walk."""
        return not self.fight(state) and POWER[0] <= state["cam"][1] <= POWER[1]

    def whole_hud(self, state):
        """hud() with what layer A shows of it, in the table's order."""
        self._whole = True
        try:
            return self.hud(state)
        finally:
            self._whole = False

    def of_layer(self, h):
        """POWER's part: the first five blocks' first part, bank 2."""
        return h[1] == 196 and 64 <= h[0] <= 128 and h[2].any() and (h[2][h[2] > 0] >> 4 == 2).all()

    def table_a(self, state):
        """Layer A's name table (64 x 64) in the walk: the beams and the spikes of the state."""
        n = np.zeros((64, 64), np.int64)
        for kind, x, y, f in state.get("grid", ()):
            names, dx, dy = self.grid[kind]
            c, r = x + dx - C.WX0, y + dy
            assert c % 8 == r % 8 == 0, (kind, x, y, "off the grid of names")
            at = np.ix_([(r // 8 + k) & 63 for k in range(names.shape[1])], [(c // 8 + k) & 63 for k in (0, 1)])
            assert not n[at].any(), (kind, x, y, "two of them in one place")
            n[at] = names[f]
        return n

    def table_r(self, state):
        """Layer A's name table in the fight: both robots."""
        o, n = self.o, np.zeros((64, 64), np.int64)
        for which, x, y, face, body, gun, bob, hit in state.get("robots", ()):
            k = body - 1 if which == 0 else 3 * (body - 1) + gun if bob == self.bob[body] else 24 + 3 * (bob // 3 - 1) + gun
            q = self.pics[which][k]
            q = q[:, ::-1] if face else q
            c, r = x + (o["N8_RDXL"] if face else o["N8_RDX"]) - C.WX0, y + o[f"N8_R{which}DY"] - 1                      # (the layer's own dots: a line less)
            assert c % 8 == r % 8 == 0, (which, x, y, "off the grid of names")
            ok = [j for j in range(q.shape[1]) if 0 <= c // 8 + j < 64]
            at = np.ix_([(r // 8 + i) & 63 for i in range(q.shape[0])], [c // 8 + j for j in ok])
            assert not n[at].any(), (which, x, y, "the two robots in one place")
            n[at] = np.array([[self.robot_name(face + 2 * hit, int(v)) for v in row] for row in q[:, ok]])
        return n

    def layers(self, state):
        """The two layers' entries on the picture: A with its bank (0 transparent), B in bank 0 (0 the backdrop's black)."""
        cx, cy = state["cam"]
        x, y = np.arange(W) + cx - C.WX0, np.arange(H) + cy + 36
        back = self.shown("B", self.names, y - C.WY0, x)
        if self.fight(state):
            a = self.shown("A", self.table_r(state), (y - 36 + self.o["N8_RSCRY"]) % 512, x)
            return [np.where(a > 0, 48 + a, 0), back]
        a = self.shown("A", self.table_a(state), y % 512, x)
        if self.power(state):
            assert not a.any(), "a beam or a spike on the window while layer A has POWER"
            for hx, hy, q in () if self._bare else self.whole_hud(state):
                if self.of_layer((hx, hy, q)):
                    a[hy:hy + 16, hx:hx + 16] = q
            return [a, back]
        return [np.where(a > 0, 16 + a, 0), back]

    def draw(self, state, limit=None, hud=True):
        self._bare = not hud
        try:
            p = super().draw(state, limit, hud)
        finally:
            self._bare = False
        if self.power(state):
            p.who[p.front & (p.who == -1)] = HUD
        return p

    def scene(self, cam):
        """The scene's number by the camera's y."""
        return sum(cam[1] < self.o[k] for k in ("N8_SCNCY", "N8_SCNCY2"))

    def late(self, cam):
        """Bank 1's colours change once, with scene 1."""
        return self.scene(cam) > 0

    def low_index(self, state):
        if self.fight(state):
            return 1
        red = any(r == 29 and w >> 12 == 2 for r, c, w in state.get("text", ()))
        return self.red_run if red else 0

    def stretch(self, cx):
        return self._low                                       # (hud() and colours() set it: no stretch goes by the camera's x here)

    def at_place(self, state):
        return False

    def sprites(self, state):
        """As round 7's, a turret and a dome robot by the lines they stand on, a solid by the fight."""
        cy, o, fight = state["cam"][1], self.o, self.fight(state)
        if self.power(state):                                  # (layer A has nothing else: everybody behind it)
            state = dict(state, behind=[True] * len(state["objs"]))
        objs = []
        for n, x, y, fl in state["objs"]:
            if not isinstance(n, str) and o["N8_TURRET"] <= n < o["N8_TURRET"] + 7:
                (place, bank, flash, ox, oy), = self.rec(self.number(n))                                                 # (one piece)
                sy = y + oy - cy - 36
                if sy < o["N8_TUR_Y0"] or sy + 15 > o["N8_TUR_Y1"]:
                    n += o["N8_TURTOP"] - o["N8_TURRET"]
            elif not isinstance(n, str) and o["N8_ROBOT"] <= n < o["N8_ROBOT"] + 9:
                n += (o["N8_ROBTOP"] - o["N8_ROBOT"]) * (y - cy - 36 < o["N8_ROB_Y0"])
            elif fight and not isinstance(n, str) and o["N8_SOL"] <= n < o["N8_SOL"] + 16:
                n += o["N8_SOLF"] - o["N8_SOL"]
            objs.append([n, x, y, fl])
        return super().sprites(dict(state, objs=objs))

    def hud(self, state):
        """Round 7's; the top group's part 1 (the weapon's icon's two blues) in bank 1's entries."""
        self._low = self.low_index(state)
        out, to = [], np.arange(64)
        to[1:16] = -1
        to[14], to[15] = 16 + self.o["N8_ICP14"], 16 + self.o["N8_ICP15"]
        for x, y, q in super().hud(state):
            q = to[q]
            assert (q >= 0).all(), "a pen of the top group's part 1 with no entry"
            if self._whole or not (self.power(state) and self.of_layer((x, y, q))):
                out.append((x, y, q))
        return out

    def colours(self, state, hud=True):
        """The 64 colours (5 bits) of each line as the bands leave them; hud False: the play's alone."""
        self._low = self.low_index(state)
        n, fight = self.scene(state["cam"]), self.fight(state)
        sw, banks = self.swram(n, fight), self.pal.copy()
        for b, e, cols in self.parse(sw, 0)[0]:                                # the blank's runs, with the scene's bytes and bank 3's in them
            banks[b, e:e + len(cols)] = cols
        assert (banks[0, 1:] == self.scenes[n][2][1:]).all() and (banks[0, 14:] == self.under[n]).all(), "bank 0 is not the scene's"
        mid = self.parse(sw, self.e["V9_SW_MID"] - self.e["V9_SW_BLANK"])[0]
        if not hud:
            for b, e, cols in mid:                                             # (what MID puts back)
                banks[b, e:e + len(cols)] = cols
        elif self.weapon3(state):
            e = self.hud_e["N8_WPENT"]
            banks[e >> 4, e & 15] = self.icon_col[:3]
        banks[:, 0] = 0
        out = np.repeat(banks.reshape(1, 64, 3), H, 0)

        def band(line, runs):
            k = line + 1
            for b, e, cols in runs:
                for c in cols:
                    out[k:, 16 * b + e] = c
                    e, k = e + 1, k + 1
        if hud:
            band(self.o["N8_BL_MID"], mid)
            band(self.e["V9_BL_LOW"], self.low_runs[self._low])
        return out

    def swram(self, n, fight=False):
        """The bands' runs as they stand in the engine's RAM (SWRAM: the head's bytes from V9_SW_BLANK to V9_ROBO) once scene n has come: the copies of
        msx/v9k/v9ovf.asm's scn_apply, then bank 1's four; in the fight bank 3's two runs with the robots' colours."""
        if (n, fight) not in self._sw:
            e, o, c = self.e, self.o, [bytes(int(v) for v in q) for q in self.scenes[n][2]]
            r = bytearray(self.h[e["V9_SW_BLANK"]:e["V9_ROBO"]])

            def put(at, raw):
                r[at:at + len(raw)] = raw
            put(e["V9_SW_DIRD"] - e["V9_SW_BLANK"], c[1] + c[2])
            put(self.sc["SC_BLK_OFF"], b"".join(c[3:16]))
            put(self.sc["SC_MID_OFF"], c[14] + c[15])
            s, d = e["V9_LT_S1"], e["V9_LT_D1"]
            put(d, r[s:s + 3])
            put(d + 5, r[s + 9:s + 15])
            put(o["N8_SC_MIDAT"], bytes(int(v) for q in self.under[n] for v in q))
            for at, q in zip(self.b1at, self.four[n]):
                put(at, bytes(int(v) for v in q))
            b3 = bytes(self.w("n8_b3robots" if fight else "n8_b3walk"))
            put(o["N8_B3AT0"], b3[:3 * o["N8_B3N0"]])
            put(o["N8_B3AT1"], b3[3 * o["N8_B3N0"]:])
            self._sw[n, fight] = bytes(r)
        return self._sw[n, fight]


def main(argv):
    from PIL import Image
    if len(argv) < 3:
        print(__doc__)
        return 2
    import oc3_state as ST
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
