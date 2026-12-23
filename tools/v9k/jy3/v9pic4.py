#!/usr/bin/env python3
"""v9pic4.py: the V9990's picture of map 4 (256 x 212) drawn from build/v9k/game4 alone, read as the engine reads it (step jy3).

    v9pic4.py RUN TICK [OUT.png]          a moment of jy1's captures (RUN: j4n, j4q, ...); prints what it drew
    v9pic4.py STATE.json OUT.png          a moment given by hand
    v9pic4.py --state RUN TICK            prints the moment as such a json

STATE.json: {"cam": [x, y], the arcade's camera (camxw, camyw - 36);
  "objs": [[number, x, y, flags], ...] the front one first: an ENTAB number (v9k4.inc, ETYPE's rule), or "ROBO+n", "BODY+n" for
          the head's two tables; the object's place in the world; flags: 1 green (the hit flash), 2 behind layer A;
  "blink": 0 or 1, whether the flashing pieces (bit 13) are shown; "text": [[row, column, word], ...] the arcade's characters (the
          HUD's rows 2-5, 29 and 30 are drawn, in front of all, with map 1's glyphs; without "text" no HUD);
  "nop": [press, ...] the presses destroyed;
  "moving": 0 or 1, the arena only: the facing of the vehicle in layer A. The list then holds the vehicles, the arms and the claws
          as whole objects, and arena() takes them apart as the engine does; Picture.state is the list after that}

What it reads: v9h.bin by the index, the records, STKEY and the cells' ids (maps 1's and 2's cells from their own folders, map 4's
from its ZX0 pages); the patterns from their streams; the layers from the tile maps; the palettes from v9h.bin, v9k_scenes.inc
and jy3low.inc, line by line as the bands write them (the blank, MID from line 33, the car's from 120, LOW from 184: an entry a
line). Import it: Data() and Data.draw(state) -> Picture (ent: bank x 16 + entry of each pixel, rgb, who: the object's index + 1,
HUD for the HUD, -1 front, -2 back, 0 nothing; banks: the colours of each line; play: the same without the HUD's; count: the
sprites on each line; sprites: their list; mapped: the pixels of RoboCop's that went through M4_TMAP)."""
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jy3com as C  # noqa: E402

V, BANK = C.V, C.BANK
W, H = 256, 212
HUD = 999                                                  # Picture.who's number for the HUD
T0 = (0, 0, 0, 3, 4, 5, 6, 1, 2, 9, 10, 11, 3, 13, 14, 15)  # the top group's part 0: the glyph's pen -> bank 2's entry (M5_T0)


def asm_words(text, label):
    """The numbers of the db and dw lines after a label, up to the next label: a flat list."""
    m = re.search(rf"^{label}:.*\n?", text, re.M)
    at = m.start() + len(label) + 1
    out = []
    for i, ln in enumerate(text[at:].splitlines()):
        ln = ln.split(";")[0]
        if i and re.match(r"^\w+:", ln):
            break
        q = re.match(r"^\s*(db|dw)\s+(.*)$", ln)
        if q:
            out += [v.strip() for v in q.group(2).split(",")]
    return out


class Picture:
    pass


class Data:
    def __init__(self, g4=None):
        g = Path(g4 or C.G4)
        self.dir = g
        self.e, self.o = C.equates(g / "v9k.inc"), C.equates(g / "v9k4.inc")
        self.h = (g / "v9h.bin").read_bytes()
        e = self.e
        self.ent = struct.unpack_from(f"<{BANK // 2}H", self.h, e["V9_ENTAB_B"] * BANK)
        self.stk = struct.unpack_from(f"<{e['V9_NKEY']}H", self.h, e["V9_STK_B"] * BANK)
        js = json.loads((g / "v9game4.json").read_text())
        self.js = js
        self.store = C.stores()
        for p in js["cells"]["pages"]:
            raw = C.zx0.unpack((g / p["file"]).read_bytes())
            for k in range(len(raw) // 128):
                self.store[p["first"] + k] = raw[128 * k:128 * k + 128]
        self.pats = {}
        for nm in ("front4", "back4"):
            self.pats[nm] = self.patterns(b"".join(C.zx0.unpack((g / s["file"]).read_bytes()) for s in js["patterns"][nm]["streams"]))
        self.names = {"front4": self.layer("front4", 112, 32, "<u2"), "back4": self.layer("back4", 40, 16, np.uint8)}
        inc = (g / "v9k4.inc").read_text()
        self.inc = inc
        self.nop = []
        for k in (0, 1):
            w = [int(v) for v in asm_words(inc, f"m4_nop{k}")[1:]]
            self.nop.append(list(zip(w[::2], w[1::2])))
        self.gmap = np.array([[int(v) for v in asm_words(inc, f"M4_GMAP{b}")] for b in range(4)])
        self.tmap = np.array([int(v) for v in asm_words(inc, "M4_TMAP")])
        w = asm_words((g / "v9k_scenes.inc").read_text(), "scn_tab")
        n = len(w) // 79                                       # dw key, db 0, 16, 16, 45: 79 numbers
        self.scenes = [(int(w[79 * i]), np.array([0, 0, 0] + [int(v) for v in w[79 * i + 34:79 * i + 79]]).reshape(16, 3)) for i in range(n)]
        self.pal = np.frombuffer(self.h[e["V9_PAL"]:e["V9_PAL"] + 192], np.uint8).reshape(4, 16, 3).astype(np.int64)
        self._cells = {}
        # the HUD: map 1's glyphs and blocks, the bottom group by stretch, weapon 3's icon
        self.e1, self.h1 = C.equates(C.G1 / "v9k.inc"), (C.G1 / "v9h.bin").read_bytes()
        at = self.e1["V9_BLOCKS"]
        self.blocks = [tuple(self.h1[at + 1 + 4 * k:at + 5 + 4 * k]) for k in range(self.h1[at])]
        low = (g / "jy3low.inc").read_text()
        self.low_from = [int(v) for v in asm_words(low, "jy3low_from")]
        self.low_pb = [int(v) for v in asm_words(low, "jy3low_pb")]
        self.low_runs = []
        for lb in asm_words(low, "jy3low_run"):
            self.low_runs.append(self.parse(bytes(int(v) for v in asm_words(low, lb)), 0)[0])
        self.low_nib = np.array([int(v) for v in asm_words(low, "jy3low_nib")]).reshape(-1, 4, 16)
        hud = (g / "jy3hud.inc").read_text()
        self.hud_e = C.equates(g / "jy3hud.inc")
        self.icon = np.array([int(v) for v in asm_words(hud, "m4_wpi3")], np.uint8).tobytes()
        self.icon_col = [int(v) for v in asm_words(hud, "m4_wp3c")]

    # --- the arena (plan 3.5): layer A the vehicle that has its turn, layer B the scenery with the other one at its rest
    def arena_data(self):
        if not hasattr(self, "_ar"):
            g, o, js = self.dir, self.o, self.js["arena"]
            pa, pb = (self.patterns(b"".join(C.zx0.unpack((g / s["file"]).read_bytes()) for s in js[nm]["streams"])) for nm in ("arena4a", "arena4b"))
            na, nb = (g / "arena4an.bin").read_bytes(), np.frombuffer((g / "arena4bn.bin").read_bytes(), "<u2").astype(np.int64) - o["M4B_FIRST"]
            word = lambda at, n: np.frombuffer(na[at:at + 2 * n], "<u2").astype(np.int64) - o["M4A_FIRST"]                # noqa: E731
            rest = word(o["M4A_REST"], 8 * 180).reshape(2, 2, 2, 18, 10)
            rows = [word(o["M4A_ROWS0"], (o["M4A_ROWS1"] - o["M4A_ROWS0"]) // 2).reshape(-1, 8),
                    word(o["M4A_ROWS1"], (o["M4A_STRIP"] - o["M4A_ROWS1"]) // 2).reshape(-1, 8)]
            strips = np.frombuffer(na[o["M4A_STRIP"]:], np.uint8).reshape(2, 2, 29, 23)
            still = {(int(k[0]), int(k[2]) - 1): (v[0], v[1], nb[o[f"M4_AST{k[0]}{int(k[2]) - 1}"] // 2:][:v[2][0] * v[2][1]].reshape(v[2])) for k, v in js["still"].items()}
            self._ar = {"pa": pa, "pb": pb, "scen": nb[:27 * 32].reshape(27, 32), "rest": rest, "rows": rows, "strips": strips, "still": still}
            w = self.words("m4_clawf")
            self._ar["one"] = [(w[2 * i], w[2 * i + 1]) for i in range(4)]
        return self._ar

    def box(self, face, frame, k, claws):
        """The engine's work on one box: the claws ([(frame, place from the arm's x)], the back one first), the arm's lower end, the body's
        part over them. Returns the 40 x 64 pixels and whose they are (0 nobody, 1 + f a claw, 3 the arm, 4 the body)."""
        a, o = self.arena_data(), self.o
        sheet = a["pa"].reshape(28, 32, 8, 8).transpose(0, 2, 1, 3).reshape(224, 256).astype(np.int64)
        px, lb = np.zeros((40, 64), np.int64), np.zeros((40, 64), np.int64)

        def copy(name, dx, dy, w, h, what, sx=0, sy=0):                                   # LMMM with TP
            x, y = o[f"M4A_{name}X"] + sx, o[f"M4A_{name}Y"] + sy
            q = sheet[y:y + h, x:x + w]
            m = q > 0
            px[dy:dy + h, dx:dx + w][m] = q[m]
            lb[dy:dy + h, dx:dx + w][m] = what
        p, m = k & 3, k >> 2
        for f, d in claws:
            copy(f"CLAW{face}", 16 + d, 2 * p, 32, 32, 1 + f, sx=32 * f)
        copy(f"BAR{face}", 16, 0, 32, 16 + 2 * p, 3, sy=8 - 2 * p)
        n = min(5, 9 - m) if frame else 5                                                  # frame 1's own rows: the strip's 19 and 20
        copy(f"PART{face}0", 32 - 32 * face, 0, 32, 8 * n, 4, sy=8 * m)
        if n < 5:
            copy(f"PART{face}1", 32 - 32 * face, 8 * n, 32, 40 - 8 * n, 4, sy=8 * (m + n - 9))
        return px, lb

    def before_body(self, q, veh, face):
        """Whether a grenade goes before layer A: 0 no, 1 clear of the vehicle's body, 2 between its boom's tip and the rod (M4_TIP before it)."""
        g = self.e["V9_GR_BASE"]
        if isinstance(q[0], str) or not g <= q[0] < g + 4:
            return 0
        x = q[1] - (veh[1] - 47) if face == 0 else veh[1] + 48 - q[1]
        if 466 <= q[2] <= 508:
            return 2 if x < 19 else 0
        rows = range(max(0, (q[2] - 13 - 464) >> 3), min(17, (q[2] - 2 - 464) >> 3) + 1)
        edge = self.words("m4_vfront")
        return int(x + 6 < min((edge[r] for r in rows), default=112))

    def arena(self, state):
        """The state as the engine shows it in the arena: the objects left as sprites, layer A's picture and layer B's (212 x 256: entries,
        whose). state["moving"]: the facing of the vehicle in layer A. The owners' list goes on past the objects: the layers' own."""
        a, o = self.arena_data(), self.o
        cx, cy = state["cam"]
        objs, owners, mv = state["objs"], state["owners"], state["moving"]
        at = {}
        for i, q in enumerate(objs):
            for what, n in (("VEH", 4), ("ARM", 2), ("CLAW", 4)):
                if isinstance(q[0], int) and o[f"M4_{what}"] <= q[0] < o[f"M4_{what}"] + n:
                    k = q[0] - o[f"M4_{what}"]
                    at[(what, k) if what == "ARM" else (what, k >> 1) if what == "VEH" else (what, k >> 1, k & 1)] = i
        more = []                                                                          # the owners of what the layers show
        A, Aw = np.zeros((H, W), np.int64), np.zeros((H, W), np.int64)
        names = a["scen"].copy()
        Bw = np.zeros((H, W), np.int64)
        gone, sprites = set(), {}                                                          # objects the layers took; those that change
        n_out = []

        def label(i):
            more.append(owners[i])
            return -10 - len(more)                                                         # (made an index of the new owners' list at the end)
        for face in (0, 1):
            i = at.get(("VEH", face))
            if i is None:
                continue
            n, x, y, fl = objs[i]
            f, green = (n - o["M4_VEH"]) & 1, fl & 1
            arm, cl = at.get(("ARM", face)), {g: at[("CLAW", face, g)] for g in (0, 1) if ("CLAW", face, g) in at}
            rider = [o["M4_RIDER"] + face, x, y, fl]
            one = {}
            for g, j in cl.items():                                                        # a claw behind its arm in one column of sprites
                d = objs[j][1] - objs[arm][1] if arm is not None else 99
                if a["one"][2 * face + g][0] <= d <= a["one"][2 * face + g][1]:
                    one[j] = [o["M4_CLAWF"] + 2 * face + g, *objs[j][1:]]
            if face == mv:
                strip, boxed = 28 if green else 27, None
                if arm is not None and not green:
                    k, ax = objs[arm][2] - 519, objs[arm][1] - x
                    ds = [(g, objs[j][1] - objs[arm][1]) for g, j in sorted(cl.items(), key=lambda q: -q[1])]
                    if (ax == (48 if face else -48) and 0 <= k <= 52 and k % 2 == 0 and not objs[arm][3] & 1 and all(-16 <= d <= 16 for g, d in ds)
                            and all(objs[j][2] == objs[arm][2] + 16 and not objs[j][3] & 1 for j in cl.values())):
                        strip, boxed = k // 2, ds
                        gone |= {arm, *cl.values()}
                pic, lab = np.zeros((184, 144), np.int64), np.zeros((184, 144), np.int64)
                s0, r0 = (0, 64) if face == 0 else (80, 0)                                 # the strip's and the rest's first column
                pa = a["pa"].astype(np.int64)
                own = lambda nm: pa[nm].transpose(0, 2, 1, 3).reshape(8 * nm.shape[0], 8 * nm.shape[1])          # noqa: E731
                pic[40:, r0:r0 + 80] = own(a["rest"][green, face, f])
                lab[:] = 4 * (pic > 0)
                nums = a["strips"][face, f, strip]
                body = own(a["rows"][face][a["strips"][face, f, 28 if green else 27]])
                if boxed is not None:
                    px, lb = self.box(face, f, strip, boxed)
                b = 0
                for r in range(23):
                    if nums[r] == 255:
                        pic[8 * r:8 * r + 8, s0:s0 + 64], lab[8 * r:8 * r + 8, s0:s0 + 64] = px[8 * b:8 * b + 8], lb[8 * b:8 * b + 8]
                        b += 1
                    else:
                        q = own(a["rows"][face][nums[r]][None])
                        pic[8 * r:8 * r + 8, s0:s0 + 64] = q
                        lab[8 * r:8 * r + 8, s0:s0 + 64] = np.where(q == 0, 0, np.where(body[8 * r:8 * r + 8] > 0, 4, 3))
                wh = np.zeros(5, np.int64)
                wh[4] = label(i)
                if boxed is not None:
                    wh[3] = label(arm)
                    for g, j in cl.items():
                        wh[1 + g] = label(j)
                sx, sy = x - (79 if face == 0 else 63) - cx, 424 - cy - 36
                a0, a1, b0, b1 = max(0, sy), min(H, sy + 184), max(0, sx), min(W, sx + 144)
                A[a0:a1, b0:b1] = np.where(pic > 0, pic + 32 * green, 0)[a0 - sy:a1 - sy, b0 - sx:b1 - sx]
                Aw[a0:a1, b0:b1] = wh[lab][a0 - sy:a1 - sy, b0 - sx:b1 - sx]
                sprites[i] = [rider]
                if arm is not None and arm not in gone:
                    sprites.update({j: [q] for j, q in one.items()})
            elif x == (1791 if face else 2046):
                c, r, nm = a["still"][(face, f)]
                names[r:r + nm.shape[0], c:c + nm.shape[1]] = nm
                w = label(i)
                cov = self.words(f"m4_vcov{face}{f}")[1:]
                for j in range(0, len(cov), 3):
                    q = self.cell(self.rec(self.number(cov[j + 2]))[0][0]) > 0
                    ox, oy = cov[j] - cx, cov[j + 1] - cy - 36
                    a0, a1, b0, b1 = max(0, oy), min(H, oy + 16), max(0, ox), min(W, ox + 16)
                    Bw[a0:a1, b0:b1][q[a0 - oy:a1 - oy, b0 - ox:b1 - ox]] = w
                sprites[i] = ("cover", cov, rider) if not green else [list(objs[i])]
                sprites.update({j: [q] for j, q in one.items()})
        # the list: what the arcade draws behind layer A's vehicle goes behind the layer; the still one's covering cells before it
        new, own2, behind, tip = [], [], 0, False
        seq = [(i, q) for i, q in enumerate(objs) if i not in gone]
        for pos, (i, q) in enumerate(seq):
            s = sprites.get(i, [q])
            if isinstance(s, tuple):
                hit = []
                cov = s[1]
                later = [z for j, z0 in seq[pos + 1:] for z in (sprites.get(j, [z0]) if not isinstance(sprites.get(j), tuple) else [])]
                boxes = [(z[1] + dx, z[2] + dy) for z in later for pl, bk, flash, dx, dy in self.rec(self.number(z[0]))]
                for j in range(0, len(cov), 3):
                    if any(abs(cov[j] - bx) < 16 and abs(cov[j + 1] - by) < 16 for bx, by in boxes):
                        hit.append([cov[j + 2], cov[j], cov[j + 1], 0])
                s = [s[2]] + hit
            for z in s:
                k = self.before_body(z, objs[at[("VEH", mv)]], mv) if behind else 0
                if k == 2 and not tip:
                    v = objs[at[("VEH", mv)]]
                    new.append([o["M4_TIP"] + mv, v[1], v[2], v[3] & 1])
                    own2.append(owners[at[("VEH", mv)]])
                    tip = True
                new.append([z[0], z[1], z[2], z[3] | (0 if k else behind)])
                own2.append(owners[i])
            if i == at.get(("VEH", mv)):
                behind = 2
        n = len(new)
        for w in (Aw, Bw):
            m = w < -10
            w[m] = n - 10 - w[m]                                                           # the label -10 - k -> the list's number n + k
        B = a["pb"][names].transpose(0, 2, 1, 3).reshape(216, 256).astype(np.int64)[4:]
        return dict(state, objs=new, owners=own2 + more), (A, Aw), (B, Bw)

    def words(self, label):
        """The data after a label of v9k4.inc, its equates worked out."""
        out = []
        for v in asm_words(self.inc, label):
            n, _, i = v.partition("+")
            out.append((self.o[n] if n in self.o else int(n)) + int(i or 0))
        return out

    @staticmethod
    def patterns(raw):
        a = np.frombuffer(raw, np.uint8).reshape(-1, 8, 32, 4).transpose(0, 2, 1, 3).reshape(-1, 8, 4)
        return np.stack([a >> 4, a & 15], -1).reshape(-1, 8, 8)

    def layer(self, nm, cols, rows, typ, nop=()):
        """The names by world row and column (8 x 8), from the tile map."""
        m = np.frombuffer((self.dir / f"{nm}map.bin").read_bytes(), typ).astype(np.int64).copy()
        for off, t in nop:
            m[off] = t
        t = np.frombuffer((self.dir / f"{nm}tile.bin").read_bytes(), "<u2").reshape(-1, 4).astype(np.int64)
        q = t[m.reshape(cols, rows)]                           # column, row, (TL, BL, TR, BR)
        out = np.zeros((2 * rows, 2 * cols), np.int64)
        out[0::2, 0::2], out[1::2, 0::2], out[0::2, 1::2], out[1::2, 1::2] = (q[:, :, k].T for k in range(4))
        return out

    def rec(self, r):
        """A record's pieces [(place in the store, bank, flash, ox, oy)], the front one first."""
        b, a = struct.unpack_from("<BH", self.h, self.e["V9_INDEX_B"] * BANK + 3 * r)
        at = b * BANK + a - 0x8000
        out = []
        for i in range(self.h[at]):
            w, ox, oy = struct.unpack_from("<Hbb", self.h, at + 1 + 4 * i)
            out.append((w & 0xFFF, {0: 2, 0x1000: 3, 0x4000: 1, 0x5000: 0}[w & 0x5000], bool(w & 0x2000), ox, oy))
        return out

    def number(self, n):
        """A record's number from an ENTAB number or "ROBO+n", "BODY+n"."""
        if isinstance(n, str):
            t, i = n.split("+")
            r = struct.unpack_from("<H", self.h, self.e[f"V9_{t}"] + 2 * int(i))[0]
        else:
            r = self.ent[n]
        assert r != 0xFFFF, f"no record at {n}"
        return r

    def cell(self, place):
        if place not in self._cells:
            k = self.stk[place]
            assert k != 0xFFFF, f"an empty place of the store: {place}"
            self._cells[place] = C.flip(C.unpack(self.store[k >> 2]), k & 3)
        return self._cells[place]

    def scene(self, cx):
        return [b for k, b in self.scenes if cx >= k][-1]

    def layers(self, cam, nop=()):
        """The two layers' entries (bank 0) on the picture: front (0 transparent), back."""
        cx, cy = cam
        out = []
        for nm, wx, wy, x0, y0 in (("front4", cx, cy + 36, 256, 256), ("back4", 192 + (cx >> 2), 384 + (cy >> 2) + 36, 256, 512)):
            names = self.names[nm]
            if nm == "front4" and nop:
                names = self.layer(nm, 112, 32, "<u2", [p for k in nop for p in self.nop[k]])
            y, x = np.arange(wy, wy + H), np.arange(wx, wx + W)
            r, c = (y - y0) >> 3, (x - x0) >> 3
            ok = np.outer((r >= 0) & (r < names.shape[0]), (c >= 0) & (c < names.shape[1]))
            n = names[np.ix_(np.clip(r, 0, names.shape[0] - 1), np.clip(c, 0, names.shape[1] - 1))]
            px = self.pats[nm][n, (y & 7)[:, None], (x & 7)[None, :]]
            out.append(np.where(ok, px, 0))
        return out

    def sprites(self, state):
        """The picture's sprites in the table's order (the front one first): (x, y, place, bank, green, object's index, behind)."""
        cx, cy = state["cam"]
        out = []
        for i, (n, x, y, fl) in enumerate(state["objs"]):
            for place, bank, flash, ox, oy in self.rec(self.number(n)):
                if flash and not state.get("blink", 1):
                    continue
                sx, sy = x + ox - cx, y + oy - cy - 36
                if -16 < sx < W and -16 < sy < H:
                    out.append((sx, sy, place, bank, bool(fl & 1), i, bool(fl & 2)))
        return out

    def glyph(self, name):
        """A character of the HUD: its two parts' pens (2 x 8 x 8); None when map 1's glyphs do not have it."""
        if name not in self.e1:
            return None
        at = self.e1["V9_GLYPH"] + 65 * (self.e1[name] - 1) + 1
        a = np.frombuffer(self.h1[at:at + 64], np.uint8).reshape(2, 8, 4)
        return np.stack([a >> 4, a & 15], -1).reshape(2, 8, 8).astype(np.int64)

    def stretch(self, cx):
        return [i for i, x in enumerate(self.low_from) if cx >= x][-1]

    @staticmethod
    def weapon3(state):
        return any(r == 4 and w == 0x2074 for r, c, w in state.get("text", ()))

    HI15 = False

    def hud(self, state):
        """The HUD's sprites in their order: (x, y, 16 x 16 of bank x 16 + entry). His lives stand where the arcade's 1UP is."""
        if "text" not in state:
            return []
        g = {}
        for r, c, w in state["text"]:
            if 2 <= r <= 5 or r in (29, 30):
                g[(r - 2 if r < 6 else r - 25, c)] = f"GL_{'TOP' if r < 6 else 'BOT'}_{w:04X}"
        g = {k: v for k, v in g.items() if v not in ("GL_TOP_0080", "GL_TOP_0082")}
        g[(1, 1)], g[(1, 2)] = "GL_TOP_LIFE", "GL_TOP_0032"
        nib = self.low_nib[self.stretch(state["cam"][0])]
        pb = self.low_pb[2 * self.stretch(state["cam"][0]):][:2]
        out = []
        blocks = [(i, b) for i, b in enumerate(self.blocks)]
        w3 = self.weapon3(state)
        if w3:                                                 # weapon 3's icon is four characters wide: a block more
            e = self.hud_e
            blocks.insert(e["M4_WPBLK"] + 1, (-1, (2, 24, e["M4_WPX"], e["M4_WPY"])))
        blocks += [(-2, (0, 5, 40, 0)), (-3, (0, 14, 112, 0))]     # msx/v9k/v9text.asm's M2H_A and M2H_B: the score's and HI's
        half = [(-3, 1), (-3, 3)] if self.HI15 else []         # (round 7: HI's digits' blocks begin on column 15, so that column 14 stands alone)
        for i, (r, c, x, y) in blocks:
            cell = np.zeros((2, 16, 16), np.int64)
            for k in range(4):
                q = self.glyph(g.get((r + (k >> 1), c + (k & 1)), ""))
                if q is not None and (i, k) not in half:
                    cell[:, 8 * (k >> 1):8 * (k >> 1) + 8, 8 * (k & 1):8 * (k & 1) + 8] = q
            if w3 and i in (-1, self.hud_e["M4_WPBLK"]):
                cell[0] = C.unpack(self.icon[128 * (i < 0):128 * (i < 0) + 128])
            if r < 4:
                parts = [np.where(cell[0] > 0, 32 + np.array(T0)[cell[0]], 0), np.where(cell[1] > 0, cell[1], 0)]
            else:
                lo = [nib[1][cell[1]], nib[3][cell[1]]]
                parts = [np.where(q > 0, 16 * b + q, 0) for q, b in zip(lo, pb)]
            out += [(x, y, q) for q in parts if q.any()]
        return out

    def his(self, n):
        """Whether an object's number is RoboCop's (the head's two tables, weapon 3's), or the sniper's rifle's, which flies as high (step hw61r)."""
        return isinstance(n, str) or self.o["M4_ROBO3"] <= n < self.o["M4_ROBO3"] + 110 or n == self.o["M4_SOL"] + 5

    def draw(self, state, limit=None, hud=True):
        """limit: at most so many sprites a line (the V9990's 16), the later ones of the list lost; hud False: its sprites counted but
        not drawn (its colours are there all the same)."""
        p = Picture()
        if "moving" in state:
            state, (front, fw), (back, bw) = self.arena(state)
            ent = np.where(front > 0, front, back)
            who = np.where(front > 0, fw, np.where(bw > 0, bw, -2))
        else:
            front, back = self.layers(state["cam"], state.get("nop", ()))
            ent = np.where(front > 0, front, back)
            who = np.where(front > 0, -1, np.where(back > 0, -2, 0))
        p.state = state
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
            up = bank == 2 and not green and y < self.o["M4_TMAP_Y"] and self.his(state["objs"][i][0])
            if green:
                q, bank = self.gmap[bank][q], 2
            elif up:                                                   # his head in the top HUD band: bank 1, which no band there writes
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
        """The 64 colours (5 bits) of each line as the bands leave them; hud False: the play's alone (what its things are drawn for)."""
        cx = state["cam"][0]
        banks = self.pal.copy()
        if hud:
            for b, e, cols in self.run("V9_SW_BLANK", "V9_SW_MID"):
                banks[b, e:e + len(cols)] = cols
        banks[0] = self.scene(cx)
        if hud and self.weapon3(state):
            e = self.hud_e["M4_WPENT"]
            banks[e >> 4, e & 15] = self.icon_col[:3]
        banks[:, 0] = 0
        out = np.repeat(banks.reshape(1, 64, 3), H, 0)

        def band(line, runs):
            k = line + 1
            for b, e, cols in runs:
                for i, c in enumerate(cols):
                    out[k if hud else 0:, 16 * b + e + i] = c
                    k += 1
        band(self.o["M4_BL_MID"], self.run("V9_SW_MID", "V9_SW_LOW"))
        car = range(self.e["V9_CAR_BASE"], self.e["V9_CAR_BASE"] + 4)
        if any(o[0] in car for o in state["objs"]):
            for b, e, cols in self.run("V9_SW_CAR", "V9_SW_LT"):
                for i, c in enumerate(cols):
                    out[self.e["V9_BL_CAR"] + 1:, 16 * b + e + i] = c
        if hud:
            band(self.e["V9_BL_LOW"], self.low_runs[self.stretch(cx)])
        return out

    @staticmethod
    def parse(h, at):
        """A swap's runs [(bank, first entry, [colours])] and where they end."""
        n, out = h[at], []
        at += 1
        for _ in range(n):
            r14, k = h[at], h[at + 1]
            v = h[at + 2:at + 2 + k]
            out.append((r14 >> 6, r14 >> 2 & 15, [list(v[i:i + 3]) for i in range(0, k, 3)]))
            at += 2 + k
        return out, at

    def run(self, a, b):
        """A swap's runs of the head between two equates."""
        out, at = self.parse(self.h, self.e[a])
        assert at <= self.e[b]
        return out


def main(argv):
    from PIL import Image
    if len(argv) >= 4 and argv[1] == "--state":
        import jy3_state as ST
        print(json.dumps(ST.Moments(argv[2]).state(int(argv[3]))))
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    d = Data()
    if argv[1].endswith(".json"):
        st, out = json.loads(Path(argv[1]).read_text()), argv[2]
    else:
        import jy3_state as ST
        st, out = ST.Moments(argv[1]).state(int(argv[2])), argv[3] if len(argv) > 3 else None
    p = d.draw(st)
    print(f"camera {st['cam']}, {len(st['objs'])} objects, {len(p.sprites)} sprites, at most {int(p.count.max())} a line")
    if out:
        Image.fromarray(p.rgb).save(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
