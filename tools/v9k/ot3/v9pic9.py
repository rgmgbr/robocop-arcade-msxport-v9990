#!/usr/bin/env python3
"""v9pic9.py: the V9990's picture of round 9 (256 x 212) drawn from build/v9k/r9 and round 8's head alone, read as the engine must read them (step ot3;
rounds 4's, 5's, 7's and 8's v9pic4.py to v9pic8.py with round 9's files).

    v9pic9.py RUN TICK [OUT.png]          a moment of ot1's captures (RUN: n9n, n9q, ...); prints what it drew
    v9pic9.py STATE.json OUT.png          a moment given by hand
    v9pic9.py --state RUN TICK            prints the moment as such a json

STATE.json: as v9pic8.py's, with the lifts' cages in "grid" where layer A has them (["cage", x, y, 1]: the shaft), in "objs" (N9_CAGE) where they are sprites; and "place": "shaft", "row", "fight" or "end" (ot3_state.py), "men": whether bank 3 is the two men's, "box": whether the talk's
  box stands, "talk": its letters [[row, column, the arcade's word], ...]; "robots": [[1, x, y, facing, body 1-8, gun 0-2, bob, flash]]

What it reads: V9H8 (build/v9k/r8/v9h.bin) and V9H9 (build/v9k/r9/v9h.bin) as seven banks behind one another, by the reader's sums for map 7: ENTAB, the index,
the records, STKEY, the maps; the cells by their ids (rounds 1 and 2 from their folders, the others from the streams of the pages that v9r9.json names); the
patterns from their streams to their places in VRAM (round 8's walk8_0 and rob8_0 to rob8_2 among them), the mirrored block as the set-up must make it; each
layer's 64 x 64 names as they stand in VRAM at that moment, looked at through the scrolls; the palettes from the head, v9k_scenes.inc, v9k9.inc and r9low.inc,
line by line as the bands write them. Data().draw(state) -> v9pic4.Picture, the same fields."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ot3com as C  # noqa: E402
import v9pic4 as P4  # noqa: E402
import v9pic8 as P8  # noqa: E402

V, BANK = C.V, C.BANK
W, H, HUD, Picture, asm_words = P4.W, P4.H, P4.HUD, P4.Picture, P4.asm_words
OWN = 5                         # V9H9's first bank among the seven


def names9(e):
    """Round 9's equates under the earlier rounds' names too: their code asks for those."""
    e = dict(e)
    for k, v in list(e.items()):
        if k.startswith("N9_") or k.startswith("N9M_"):
            a, b = k.split("_", 1)
            e[a.replace("9", "8") + "_" + b] = v
            if a == "N9":
                e["M4_" + b] = e["N7_" + b] = v
    return e


class Data(P8.Data):
    def __init__(self, g9=None):
        g = self.dir = Path(g9 or C.G9)
        self.e, self.o = C.equates(g / "v9k.inc"), names9(C.equates(g / "v9k9.inc"))
        own = (g / "v9h.bin").read_bytes()
        self.h = (C.G8 / "v9h.bin").read_bytes().ljust(OWN * BANK, b"\0") + own
        assert len(own) == 2 * BANK and len(self.h) == 7 * BANK
        e, o = self.e, self.o
        self.stk = struct.unpack_from(f"<{e['V9_NKEY']}H", self.h, self.site(e["V9_STK_B"], 0))
        js = self.js = json.loads((g / "v9r9.json").read_text())
        self.store = {k: v for k, v in C.C4.stores().items() if k < C.OWN4}
        for p in map(int, js["cells"]["other_pages"]):         # the pages of rounds 7 and 8 that the set-up unpacks, then round 9's own
            folder, name = ((C.G4, f"cells4_{p}.zx0") if p < 5 else (C.G3, f"cells3_{p - 5}.zx0") if p < 7 else (C.G7, f"cells7_{p - 7}.zx0") if p < 9
                            else (C.G8, f"cells8_{p - 9}.zx0"))
            self.page(folder / name, C.OWN4 + C.PAGE_CELLS * p)
        for p in js["cells"]["pages"]:
            self.page(g / p["file"], p["first"])
        inc = self.inc = (g / "v9k9.inc").read_text()
        w = self.w = lambda label, text=inc: [int(v) for v in asm_words(text, label)]                                   # noqa: E731
        # VRAM: each layer's half as patterns by number
        self.vram = {"A": np.zeros((8192, 8, 8), np.uint8), "B": np.zeros((8192, 8, 8), np.uint8)}
        un = lambda f, folder=g: self.patterns(C.zx0.unpack((folder / f"{f}.zx0").read_bytes()))                        # noqa: E731
        first = un("scen9_0")
        scen = np.concatenate([first] + [un(s["file"][:-4]) for s in js["patterns"]["scen9"]["streams"][1:]])
        assert o["N9_SPATS"] <= len(scen) <= 640
        self.put("B", 0, scen)
        self.put("A", 0, un("walk8_0", C.G8))
        self.put("A", o["N9_AROW"], first[:o["N9_AROWN"]])
        self.put("A", o["N9_TALK"], un("talk9_0"))
        self.put("A", o["N9_CAGEP"], un("cage9_0"))
        right = np.concatenate([un(f"rob8_{i}", C.G8) for i in range(3)])
        pod = un("pod9_0")
        assert len(right) == o["N9_RBLK"] and len(pod) == o["N9_PODS"]
        for face in (0, 1):
            for at, ps in ((1, right), (o["N9_PODN"] + 1, pod)):
                n = np.array([self.robot_name(face, at + k) for k in range(len(ps))])
                rows = n >> 6
                assert not self.vram["A"][n].any() and rows.max() < 96 and not ((rows >= 14) & (rows < 39)).any(), (face, at, "stands on another's rows")
                self.vram["A"][n] = ps[:, :, ::-1] if face else ps
        # the scenery's names: tiles from the maps
        b0 = OWN * BANK
        t = np.frombuffer(self.h, "<u2", 4 * o["N9_TILES"], b0 + o["N9M_TILE"]).reshape(-1, 4).astype(np.int64)

        def block(label, rows):
            m = np.frombuffer(self.h, np.uint8, 16 * rows, b0 + o[label]).reshape(rows, 16)
            q, out = t[m], np.zeros((2 * rows, 32), np.int64)
            out[0::2, 0::2], out[0::2, 1::2], out[1::2, 0::2], out[1::2, 1::2] = (q[:, :, k] for k in range(4))
            return out
        self.shaft, row, self.city, self.pic = block("N9M_SMAP", o["N9_SROWS"] // 2), block("N9M_RMAP", 28), block("N9M_CMAP", 10), block("N9M_PMAP", 14)
        self.row = [self.shaft[4:32], row[:28], row[28:]]                                          # (x 256, 512, 768 on, y 288-511)
        self.city33 = np.array(w("n9_city33"))
        self.grid = {}
        for kind, nm in P8.WALK.items():
            h = o[f"N9_{nm}H"]
            self.grid[kind] = (np.array(w(f"n9_{nm.lower()}")).reshape(-1, h, 2), o[f"N9_{nm}DX"], o[f"N9_{nm}DY"])
        self.cage = np.array(w("n9_cage")).reshape(4, o["N9_CAGEH"], o["N9_CAGEW"])
        assert 2 * self.cage[0].size == o["N9_CAGEB"]
        n = np.frombuffer(C.zx0.unpack((g / "rob9n.zx0").read_bytes()), "<u2").astype(np.int64)
        self.pics = n.reshape(-1, o["N9_R1ROWS"], o["N9_RCOLS"])
        assert self.pics[0].size == o["N9_R1B"] // 2 and len(self.pics) == 30
        self.bob = w("n9_rbob")
        g0 = np.array([w(f"N9_GMAP{b}") for b in range(4)])
        self.gmaps = [g0, np.stack([g0[0], w("N9_GMAP1L"), g0[2], w("N9_GMAP3L")])]
        self.tmap = np.array(w("N9_TMAP"))
        t = asm_words((g / "v9k_scenes.inc").read_text(), "scn_tab")
        rec = [t[79 * i:79 * i + 79] for i in range(len(t) // 79)]                                  # dw x, db y, 16, 16, 24, 21: 79 numbers
        self.scenes = [(int(r[0]), int(r[1]), np.array([0, 0, 0] + [int(v) for v in r[34:79]]).reshape(16, 3)) for r in rec]
        at = self.site(e["V9_STK_B"], 0) + o["N9_SCN"]                                              # (the bytes that the engine reads are those in V9H9)
        raw = [self.h[at + 80 * i:at + 80 * i + 80] for i in range(len(rec))]
        assert all(list(b[2:]) == [int(v) for v in r[1:]] and b[0] + 256 * b[1] == int(r[0]) for b, r in zip(raw, rec)), "the scenes in V9H9 are not v9k_scenes.inc's"
        at = o["N9_SC_MID"] - 1                                 # (of the record's items: its first is a word)
        self.under = [np.array([int(v) for v in r[at:at + 6]]).reshape(2, 3) for r in rec]
        at = o["N9_SC_B1"] - 1
        self.four = [np.array([int(v) for v in r[at:at + 3 * o["N9_SC_B1N"]]]).reshape(-1, 3) for r in rec]
        self.b1at, self.sc = w("n9_sc_b1at"), C.equates(g / "v9k_scenes.inc")
        self.pal = np.frombuffer(self.h[b0 + e["V9_PAL"]:b0 + e["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
        self._cells, self._sw, self._b3 = {}, {}, "walk"
        self.e1, self.h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
        at = self.e1["V9_BLOCKS"]
        self.blocks = [tuple(self.h1[at + 1 + 4 * k:at + 5 + 4 * k]) for k in range(self.h1[at])]
        assert self.blocks[4:7] == [(0, 16, 128, 0), (0, 18, 144, 0), (0, 20, 160, 0)]
        self.head_blocks = list(self.blocks)                   # HI's digits a column to the left, as on rounds 7 and 8
        self.blocks[4:7] = [(0, 15, 120, 0), (0, 17, 136, 0), (0, 19, 152, 0)]
        low = (g / "r9low.inc").read_text()
        self.red_run, self.low_pb = C.equates(g / "r9low.inc")["R9LOW_RED"], w("r9low_pb", low)
        self.low_runs = [self.parse(bytes(w(lb, low)), 0)[0] for lb in asm_words(low, "r9low_run")]
        self.low_nib = np.array(w("r9low_nib", low)).reshape(-1, 4, 16)
        hud = (g / "r9hud.inc").read_text()
        self.hud_e = names9(C.equates(g / "r9hud.inc"))
        self.icon = np.array(w("n9_wpi3", hud), np.uint8).tobytes()
        self.icon_col = w("n9_wp3c", hud)
        self.icon2 = np.array([int(v[:-1], 16) for v in asm_words((C.G2 / "m2i3w.inc").read_text(), "m3_wpi")], np.uint8).tobytes()     # map 2's, as round 4's code has it

    # --- the head's seven banks
    @staticmethod
    def site(base, off):
        """Where a reader of map 7 finds an offset of 16 bits: base is the site's value, relative to V9H9."""
        assert 0 <= off < 1 << 16
        return ((OWN + base + (off >> 13)) & 255) * BANK + (off & BANK - 1)

    def word(self, at):
        return struct.unpack_from("<H", self.h, at)[0]

    def known(self, n):
        return self.word(self.site(self.e["V9_ENTAB_B"], 2 * n)) != 0xFFFF

    def number(self, n):
        """A record's number from an ENTAB number or "ROBO+n", "BODY+n" (those two tables are V9H8's)."""
        if isinstance(n, str):
            t, i = n.split("+")
            r = self.word(self.e[f"V9_{t}"] + 2 * int(i))
        else:
            r = self.word(self.site(self.e["V9_ENTAB_B"], 2 * n))
        assert r != 0xFFFF, f"no record at {n}"
        return r

    def rec(self, r):
        """A record's pieces [(place in the store, bank, flash, ox, oy)], the front one first."""
        at = self.site(self.e["V9_INDEX_B"], 3 * r)
        at = self.h[at] * BANK + self.word(at + 1) - 0x8000
        out = []
        for i in range(self.h[at]):
            w, ox, oy = struct.unpack_from("<Hbb", self.h, at + 1 + 4 * i)
            out.append((w & 0xFFF, {0: 2, 0x1000: 3, 0x4000: 1, 0x5000: 0}[w & 0x5000], bool(w & 0x2000), ox, oy))
        return out

    # --- the state's parts
    def fight(self, state):
        """Whether the bottom group is the fight's (ENEMY beside POWER): from the lock on, to the round's end."""
        return state["place"] in ("fight", "end")

    def power(self, state):
        """Whether layer A shows POWER and its bar: never on this round, the lifts' cages have it over the whole shaft."""
        return False

    def table_a(self, state):
        """Layer A's names in the shaft: round 8's beams and spikes, and the lifts' cages whose box of names is on the window, 5 x 11 names each."""
        g, o = state.get("grid") or (), self.o
        n = super().table_a(dict(state, grid=[q for q in g if q[0] != "cage"]))
        for _, x, y, _ in (q for q in g if q[0] == "cage"):
            assert (x - 272) % 8 == y % 2 == 0, (x, y, "a cage off the grid of names")
            r, c = (y >> 3) - 10, (x - 272) >> 3
            if -8 * o["N9_CAGEH"] < 8 * r - state["cam"][1] - 36 < H:
                at = np.ix_([(r + k) & 63 for k in range(o["N9_CAGEH"])], [c + k for k in range(o["N9_CAGEW"])])
                assert not n[at].any(), (x, y, "a cage where another thing of layer A's stands")
                n[at] = self.cage[(y & 7) >> 1]
        return n

    def table_front(self, state):
        """Layer A's names on the top row: the front, y 288 on from row 36 on; x 256-511 give way to x 768-1023 in the fight. The talk's box and its letters over it.
        state["hands"]: that many rows of x 256-511 are written so far (layer B still the shaft's ring: at the camera's x 256 to 323)."""
        n = np.zeros((64, 64), np.int64)
        left = self.row[2 if state["place"] == "end" else 0]
        n[36:63, :32], n[36:63, 32:] = left[:27], self.row[1][:27]
        n[36:63] += self.o["N9_AROW"]
        if "hands" in state:
            n[36 + state["hands"]:, :32] = 0
        if state.get("box"):
            o = self.o
            r0, c0 = o["N9_BOXROW"], o["N9_BOXCOL"]
            n[r0:r0 + o["N9_BOXH"], c0:c0 + o["N9_BOXW"]] = o["N9_TALK"]
            code = {32: o["N9_TALK"], **{v: o["N9_TALK"] + 1 + k for k, v in enumerate(self.w("n9_tcode"))}}
            for r, c, w in state.get("talk") or ():
                r += 32 + o["N9_TROW"]
                assert r0 <= r < r0 + o["N9_BOXH"] and c0 <= c < c0 + o["N9_BOXW"], ("a letter outside of the box", r, c)
                n[r, c] = code[w & 0xFFF]
        return n

    def table_r(self, state):
        """Layer A's names in the fight: the robot."""
        o, n = self.o, np.zeros((64, 64), np.int64)
        for _, x, y, face, body, gun, bob, _ in state.get("robots", ()):
            k = 3 * (body - 1) + gun if bob == self.bob[body] else 24 + 3 * (bob // 3 - 1) + gun
            q = self.pics[k][:, ::-1] if face else self.pics[k]
            c, r = x + (o["N9_RDXL"] if face else o["N9_RDX"]) + o["N9_AXFIGHT"] - C.LOCK_CX, y + o["N9_R1DY"] - C.ROW_CY - 36 + o["N9_AYFIGHT"]
            assert c % 8 == r % 8 == 0, (x, y, "off the grid of names")
            cols = [(c // 8 + j) & 63 for j in range(q.shape[1])]
            n[np.ix_([r // 8 + i for i in range(q.shape[0])], cols)] = [[self.robot_name(face, int(v)) for v in line] for line in q]
            assert all(not 16 <= j < 32 for j in cols), "the box comes round to the window's other side"
        return n

    def table_b(self, state):
        """Layer B's names: the ring of the shaft's rows in columns 0-31, the city and the fight's picture in columns 32-63; from the fight on the city's 33rd column in column 0."""
        o, n = self.o, np.zeros((64, 64), np.int64)
        top = (state["cam"][1] + 36 - C.WY0) >> 3
        for r in range(max(0, top - 18), min(o["N9_SROWS"], top + 46)):                             # (the 64 rows round the window)
            n[(r + o["N9_SROW0"]) & 63, :32] = self.shaft[r]
        a, b = o["N9_CITYROW"], o["N9_PICROW"]
        n[a:a + 20, 32:], n[b:b + 28, 32:] = self.city, self.pic
        if state["place"] in ("fight", "end"):
            n[a:a + 20, 0] = self.city33
        return n

    def scrolls(self, state):
        """((layer A's x, y), (layer B's x, y)): the place in the layer of the window's first dot."""
        cx, cy = state["cam"]
        o, place = self.o, state["place"]
        assert cx == 256 or cy == C.ROW_CY, ("the camera's x moves on the top row alone", cx, cy)
        if place == "fight":
            assert cx == o["N9_LOCKCX"]
            return (o["N9_AXFIGHT"], o["N9_AYFIGHT"]), (o["N9_BXFIGHT"], o["N9_BYFIGHT"])
        a = (cx - 256, cy + 36)
        return a, (256 + ((cx - 256) >> 2) - o["N9_BXSUB"], cy + 36) if place == "end" or state.get("city", cx >= o["N9_CITYCX"]) else a

    def layers(self, state):
        """The two layers' entries on the picture: A with its bank (0 transparent), B in bank 0 (0 the backdrop's black)."""
        place = state["place"]
        (ax, ay), (bx, by) = self.scrolls(state)
        ys, xs = np.arange(H), np.arange(W)
        back = self.shown("B", self.table_b(state), (ys + by) % 512, (xs + bx) % 512)
        if place in ("row", "end"):
            return [self.shown("A", self.table_front(state), (ys + ay) % 512, (xs + ax) % 512), back]
        if place == "fight":
            a = self.shown("A", self.table_r(state), (ys + ay) % 512, (xs + ax) % 512)
            return [np.where(a > 0, 48 + a, 0), back]
        a = self.shown("A", self.table_a(state), (ys + ay) % 512, (xs + ax) % 512)
        return [np.where(a > 0, 16 + a, 0), back]

    def owner3(self, state):
        """Whose bank 3 is: "walk", "men", "robot", "hit"."""
        if state.get("men"):
            return "men"
        if state["place"] != "fight":
            return "walk"
        return "hit" if any(r[7] for r in state.get("robots", ())) else "robot"

    def draw(self, state, limit=None, hud=True):
        self.gmap = self.gmaps[self.late(state["cam"])]
        self.gmap_last = self.gmap[1]
        if state["place"] != "shaft":                          # (up there nobody stands behind layer A)
            state = dict(state, behind=[False] * len(state["objs"]))
        return super().draw(state, limit, hud)

    def scene(self, cam):
        """The scene's number by the camera."""
        o = self.o
        return int(cam[1] < o["N9_SCNCY"]) + int(cam[0] >= o["N9_SCNCX"]) + int(cam[0] >= o["N9_SCNCX2"])

    def late(self, cam):
        """The hit flash's maps of the men's colours: from scene 2 on."""
        return int(self.scene(cam) >= 2)

    def colours(self, state, hud=True):
        self._b3 = self.owner3(state)
        return super().colours(state, hud)

    def swram(self, n, fight=False):
        """The bands' runs as they stand in the engine's RAM once scene n has come (v9pic8.py), bank 3's two runs with its owner's colours."""
        k = (n, self._b3)
        if k not in self._sw:
            e, o, c = self.e, self.o, [bytes(int(v) for v in q) for q in self.scenes[n][2]]
            b0 = OWN * BANK
            r = bytearray(self.h[b0 + e["V9_SW_BLANK"]:b0 + e["V9_ROBO"]])

            def put(at, raw):
                r[at:at + len(raw)] = raw
            put(e["V9_SW_DIRD"] - e["V9_SW_BLANK"], c[1] + c[2])
            put(self.sc["SC_BLK_OFF"], b"".join(c[3:16]))
            put(self.sc["SC_MID_OFF"], c[14] + c[15])
            s, d = e["V9_LT_S1"], e["V9_LT_D1"]
            put(d, r[s:s + 3])
            put(d + 5, r[s + 9:s + 15])
            put(o["N9_SC_MIDAT"], bytes(int(v) for q in self.under[n] for v in q))
            for at, q in zip(self.b1at, self.four[n]):
                put(at, bytes(int(v) for v in q))
            b3 = bytes(self.w(f"n9_b3{self._b3}"))
            put(o["N9_B3AT0"], b3[:3 * o["N9_B3N0"]])
            put(o["N9_B3AT1"], b3[3 * o["N9_B3N0"]:])
            self._sw[k] = bytes(r)
        return self._sw[k]


def main(argv):
    from PIL import Image
    if len(argv) < 3:
        print(__doc__)
        return 2
    import ot3_state as ST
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
    print(f"camera {st['cam']}, {st['place']}, {len(st['objs'])} objects, {len(p.sprites)} sprites, at most {int(p.count.max())} a line")
    if out:
        Image.fromarray(p.rgb).save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
