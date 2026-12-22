#!/usr/bin/env python3
"""n4chk.py (nf4, 2026-12-19): round 5's pictures of a run (tools/v9k/jy4/j4run.tcl with ::j4_map {3 5}) against nf3's model.

    n4chk.py RUN ROM [--bad OUT.png] [--pics A-B] [--lines OUT.txt] [--spoil WHAT]
        RUN: the run's folder (j4.bin, j4.jyb); ROM: the ROM's prefix (its labels); --bad: a sheet of the frames that differ (the machine, the
        model, the difference); --lines: the table of the lines over 16 and of who stands there; --spoil: a fault put into the list before
        the comparison (depth, place, order, held, slab, crate, crateline, cratename: the check must then fail)

It is tools/v9k/jy4/j4chk.py with round 5's objects. For every picture: the list that the rules' bytes ask for (build/archive/nf2/iface.md 6, by
nf3's numbers), front to back with what stands behind layer A, written here anew, not taken from what the engine drew; its pieces, as the
model makes them, against the sprite table: each entry's place, cell, bank and its bit 5 (behind layer A), in order, none missing, none too
many: nobody and nothing is ever left out here. LINECNT is the table's count. For the frames: every pixel of the V9990's picture
(tools/v9k/jy4/fastp1.py) against the model's (tools/v9k/nf3/v9pic5.py) of that list, its camera and the HUD's characters made from the
rules' bytes; the same with the memory at the frame's last line (a tear). And the HUD's own sprites in every frame.

(nf9, 2026-12-19) The wooden crate on the roof is in layer A (msx/v9k/v9crate5.asm; a ROM without it: never) when the rules' bytes and the
camera's way say so (crates()): the table must then lack it and have nobody behind that layer, the frames must show it whole, and its names
must stand in the layer's memory 256 lines off its height, and nowhere a picture after the last one that shows them."""
import collections
import re
import struct
import sys
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[3]
for d in ("tools/v9k", "tools/v9k/jy4", "tools/v9k/nf3"):
    sys.path.insert(0, str(K / d))
import j4chk  # noqa: E402
import v9pic5  # noqa: E402

LATE, AR = 0x1B9F, 0x1B8A                                       # (msx/v9k/v9ram5.inc m5_late, v9ram4.inc M4_AR)
CRATE = 13                                                      # the roof's crate in the map's list of solids


class Data(v9pic5.Data):
    """The model with the lives of the state (its own are the arcade's 1UP's place, always 2): the digits of the score and of HI come as 90xxh."""
    lives = 2

    def colours(self, state, hud=True):
        """Under 0:30 TIME's pen is red (the arcade's hud_time $2292): one entry of the blank's runs, down to the MID band."""
        out = super().colours(state, hud)
        if hud and state.get("red"):
            e, at = self.e, 1
            for b, e0, cols in self.run("V9_SW_BLANK", "V9_SW_MID"):
                k = e["V9_TCOL"] - at - 3
                if 0 <= k < 3 * len(cols):
                    col = out[: self.o["N3_BL_MID"], 16 * b + e0 + k // 3]
                    col[:, 1:] = [e["V9_TRED"] & 255, e["V9_TRED"] >> 8]
                at += 2 + 3 * len(cols)
        return out

    def glyph(self, name):
        if name == "GL_TOP_0032":
            name = f"GL_TOP_003{self.lives}"
        elif name.startswith("GL_TOP_90"):
            name = "GL_TOP_00" + name[-2:]
        return super().glyph(name)


class Check(j4chk.Check):
    def red(self, p):
        """whether TIME stands under 0:30"""
        return p.b(self.L["t_min"]) == 0 and p.b(self.L["t_sec"]) < 0x30

    def __init__(self, run, rom, spoil=None):
        self.dir, self.L, self.spoil = Path(run), j4chk.labels(rom), spoil
        self.d = Data()
        self.d.arena = False
        self.testid = str(self.L["V9_TESTID"]) if self.L.get("V9_TESTID") else "44"
        self.o, self.e = self.d.o, self.d.e
        self.hooks, self.c6 = False, None
        h, at = self.d.h, self.e["V9_ETYPE"]
        self.ety = {t: (h[at + 4 * t] | h[at + 4 * t + 1] << 8, h[at + 4 * t + 2], h[at + 4 * t + 3]) for t in range(64)}
        self.lift = [j4chk.s8(int(v) & 255) for v in v9pic5.asm_words((K / "build/rom/T5_m4_lift.inc").read_text(), "m4_lift")]
        self.en = {k: self.L[f"en_{k}"] - self.L["en_on"] for k in ("type", "x", "y", "frame", "face", "hid", "pal", "flash", "f1e", "land", "dead")}
        self.tk, self.tkp = (0, 0), -1
        self.err, self.first = collections.Counter(), {}
        self.born, self.beh = {}, {}
        self.seen = collections.Counter()                        # what kinds were looked at (a run that never shows one proves nothing of it)
        far = Path(f"{rom}.far37.labels")
        self.rk = {k: int(v, 16) for k, v in re.findall(r"^(M5_RK|N3_RK_\w+):\s+equ\s+\$([0-9a-f]+)", far.read_text(), re.M)} if far.exists() else {}
        self.crate, self.rknames = {}, collections.Counter()
        far = Path(f"{rom}.far41.labels")                       # (hw63) m5_ec's place and flight 3's column; None: a ROM before it
        ec = {k: int(v, 16) for k, v in re.findall(r"^(m5_ec|M5_EC3):\s+equ\s+\$([0-9a-f]+)", far.read_text(), re.M)} if far.exists() else {}
        self.ec = (ec["m5_ec"], ec["M5_EC3"]) if len(ec) == 2 else None

    def gate(self):
        """whether the run (run()) was played with the crowd's gate, in words: with it switched off (msx/ram.inc W5_OFF: the runs beside MAME) the
        crowd is the arcade's, and who loses lines then says nothing about the game (hw62s)"""
        a = self.L.get("W5_OFF")
        if not a:
            return "no gate of round 5's in this ROM"
        off = sum(bool(q[0].b(a)) for q in self.done.values())
        return f"THE CROWD'S GATE OFF in {off} of {len(self.done)} pictures: the arcade's crowd, fuller than the game's ever is" if off else "the crowd's gate on, as it is played"

    # --- the roof's crate in layer A (step nf9)
    def prepare(self, pics):
        super().prepare(pics)
        self.crate = self.crates(pics) if self.rk else {}

    def crates(self, pics):
        """{picture: whether the crate is in layer A with it}: from the camera's x 1280 on; its columns in the ring of names, which holds
        x/8 - 1 to x/8 + 34 of every picture before this one (a new life's set-up: of its own place); not while he dies, nor with a
        window, the crane, nor in the tick that hits it (green), nor when it is broken."""
        L, ring, out = self.L, None, {}
        cols = [self.rk["N3_RK_X0"] // 8 + i for i in range(self.rk["N3_RK_W"])]
        for p in pics:
            x = p.w(L["cam_x"]) + 256
            own = {w & 63: w for w in range(x // 8 - 1, x // 8 + 35)}
            if p.b(L["r_state"]) == 6:
                out[p.n], ring = False, None
                continue
            ring = own if ring is None else ring
            green = p.b(L["m3_flt"]) and p.b(L["m3_fli"]) == CRATE + 1
            out[p.n] = bool(x >= 1280 and all(ring.get(w & 63) == w for w in cols) and p.b(L["ED_PH"]) < 2 and not p.b(L["flow"])
                            and not p.b(L["V9_HOLD"]) and p.b(L["H_BLK"] + L["SDO_ST"] + CRATE) and not green)
            ring = {**ring, **own}
        return out

    def crate_names(self, fr, n, x):
        """The crate's 5 x 4 names in layer A's memory, at a frame's first and last line: there with every picture that shows it, blank with the
        others, but for the one before and the one behind those: they are written while it stands, which does not show them."""
        if not self.rk or x < 1280:
            return
        r, c = (self.rk["N3_RK_Y0"] // 8 + 32) & 63, self.rk["N3_RK_X0"] // 8 & 63
        want = np.arange(20).reshape(4, 5) + self.rk["N3_RK_PAT"] + (self.spoil == "cratename")
        for v in (fr["v0"], fr["v1"]):
            q = np.frombuffer(bytes(v[0x7C000:0x7E000]), "<u2").reshape(64, 64)[r:r + 4, c:c + 5]
            near = self.crate.get(n - 1) or self.crate.get(n + 1)                                            # (put in, or taken out, while this one stands)
            ok = (q == want).all() if self.crate.get(n) else ((q == want) | (q == 0)).all() if near else not q.any()
            self.rknames["equal" if ok else "wrong"] += 1
            if not ok and len(self.rknames) < 4:
                self.rknames[f"first wrong {n}"] += 1

    # --- the list of a picture, front first: [number, x, y, flags]: flags 1 green, 2 behind layer A
    def objects(self, p):
        L, o, e, E = self.L, self.o, self.e, self.en
        N = lambda n: o["N3_" + n]                                                                           # noqa: E731
        out = []

        def put(what, n, x, y, fl=0):
            self.seen[what] += 1
            out.append([n, x, y, fl])
        ar = self.d.arena
        for i in range(7, -1, -1):                              # list 4: the explosions, HELP, the clamps and the slabs
            a = L["EX5"] + 8 * i
            if 1 <= p.b(a) <= 6:
                x, y = p.w(a + 2), p.w(a + 4)
                put("explosion", self.ety[0x0E][0] + 6 * (p.b(a) - 1), x, y, 0 if x >= 1024 or y >= 760 else 2)
        hos = L["H_BLK"]
        here = p.b(L["h_rec"]) == 0xFF
        if here and p.b(hos) and p.b(hos + E["type"]) == 4 and p.b(hos + E["land"]):
            put("HELP", N("HELP"), p.w(hos + E["x"]), p.w(hos + E["y"]))
        sl = L["SL_LEN"]
        for k in (4, 3, 2, 1, 0):
            a = L["fo_blk"] + sl * k
            if not p.b(L["LF_RAM"] + k) or p.b(a + E["hid"]) or p.b(a + E["dead"]):
                continue
            x, y, g = p.w(a + E["x"]), p.w(a + E["y"]), 1 if p.b(a + E["flash"]) else 0
            if k < 3:
                put("slab", N("SLAB"), x, y, g + (2 if k == 0 and y >= 768 and x >= 512 else 0))
            else:
                f, fr = p.b(a + E["face"]), p.b(a + E["frame"])
                assert f == k - 3 and fr in (1, 2), (p.n, k, f, fr)
                put(f"clamp {f}{fr}{'g' * g}", N("CLAMP") + 2 * f + fr - 1, x, y, g)
        n0 = len(out)
        rank = [1] * n0
        kinds = p.m(L["shot_kind3"], 32)                        # his shots: weapons 0 and 1, then 2 and 3
        special = []
        for i in range(L["NSHOTS"]):
            a = L["shots"] + L["SHOT_LEN"] * i
            c, x, y = p.b(a), p.w(a + 2), p.w(a + 5)
            if c == 0xFF:
                continue
            if 8 <= c < 16:
                special.append(("weapon 2", N("W2") + 2 * (c - 8), x, y))
            elif 48 <= c < 64:
                special.append(("weapon 3", N("W3") + 6 * (c - 48) + min(p.b(a + 7) >> 1, 5), x, y))
            elif kinds[c & 31] < 5:
                put("weapon 1" if c >= 16 else "weapon 0", e["V9_W1_BASE"] + c - 16 if 16 <= c < 32 else e["V9_SH_BASE"] + kinds[c & 31], x, y)
        if p.b(L["pk_f"]) >= 0xC0:                              # (nf8) a shot spent in this tick, at its last place
            c = p.b(L["sk_c"])
            put("weapon 1 spent" if c >= 16 else "weapon 0 spent", e["V9_W1_BASE"] + c - 16 if c >= 16 else e["V9_SH_BASE"] + kinds[c], p.w(L["pk_x"]), p.w(L["pk_y"]))
        for q in special:
            put(*q)
        tk, gren = p.b(L["cr_tk"]), []
        for i in reversed(range(20)):                           # the enemies' bullets: its muzzle flash, then the bullet, or its spark (nf8: the last slot first)
            a = L["eb_tab"] + 16 * i
            t, d, x, y, sp = p.b(a), p.b(a + 1), p.w(a + 3), p.w(a + 6), p.b(a + 12)
            if t != 3 or sp:
                self.born.pop(i, None)
            if not t:
                continue
            if 16 <= d < 20 and (not sp or t == 6):
                gren.insert(0, [e["V9_GR_BASE"] + d - 16, x, y + 7, 0])    # (m4_gren: the first slot first)
            if t >= 7:
                continue
            if sp and t != 6:
                put("spark", N("SPARK") + (5 <= d <= 8), x, y)
                continue
            if t == 3:
                self.fireball(p, i, a, d, x, y, tk, put)
                continue
            if d >= 16:
                continue
            m = p.b(a + 13)
            if t <= 2 and m < 2:                                # (nf8: in front of its bullet)
                vx, vy = j4chk.s16(p.w(a + 8)), j4chk.s16(p.w(a + 10))
                fx = int.from_bytes(p.m(a + 2, 3), "little") - (m + 1) * vx >> 8
                fy = int.from_bytes(p.m(a + 5, 3), "little") - (m + 1) * vy >> 8
                put("flash", e["V9_EBF_BASE"] + d, fx, fy)
            put("bullet", e["V9_EBD_BASE"] + d + (16 if t == 5 else 0), x, y)
        v = p.b(L["pk_vis"])                                    # his punch's spark
        if v & 0x20 and not p.b(L["pk_f"]) & 0x80:              # (hw63p) or that of a shot that flew up: upside down, one of the gunmen's cells
            put("spark up", N("SPARK") + 2, p.w(L["pk_x"]) - 1, p.w(L["pk_y"]) - 1)
        elif v:
            x, y = p.w(L["pk_x"]), p.w(L["pk_y"])
            if v & 8:
                q = p.m(L["shot_vel3"] + 4 * p.b(L["sk_c"]), 4)
                x, y = x + j4chk.s8(q[1]), y + j4chk.s8(q[3])
            put("punch", e["V9_EB_BASE"] + 8, x, y)
        me = self.robocop(p)
        out += me
        self.seen["RoboCop"] += bool(me)
        for q in gren:
            put("grenade", *q)
        slots = [L["sl_blk"] + sl * i for i in range(2)] + [L["XS_B2"] + sl * i for i in range(9)] + [4 + sl * i for i in range(6)] \
            + [L["XS_B5"] + sl * i for i in range(L.get("XS_N5", 0))] + ([hos] if here else [])
        live = [a for a in slots if p.b(a) and not p.b(a + E["hid"])]
        seen = []
        for a in live:
            t = p.b(a + E["type"])
            if t == 3:
                continue
            q = p.m(a + E["type"], E["face"] - E["type"] + 1) + p.m(a + E["pal"], E["f1e"] - E["pal"] + 1)
            if p.b(a + E["dead"]) and q in seen:                # (msx/v9k/v9r5.asm m4_vis: a dead man in another's very picture and place)
                continue
            seen.append(q)
            self.man(p, a, out)
        a = L["sl_blk"]                                         # the hostage's taker
        if p.b(a) and p.b(a + E["type"]) == 3:
            if p.b(L["tk_fl"]) and self.tkp != p.n:
                self.tk = (tk + 2 & 255, 1)
            on = 1 if self.tk[1] and (self.tk[0] - tk - 1 & 255) < 2 else 0
            if not on:
                self.tk = (0, 0)
            self.man(p, a, out, on)
        cx, cy = p.w(L["cam_x"]) + 256, p.w(L["cam_y"]) + 36
        if cx < 336 and cy >= 768:
            put("car", e["V9_CAR_BASE"] + (p.b(L["an_phase"]) & 3), 295, 991)
        for q in self.solids(p):
            put("solid", *q)
        lay = self.crate.get(p.n)
        self.seen["crate in layer A"] += bool(lay)
        if not ar and not lay:
            for q in out[n0:]:
                q[3] |= 2
        else:
            for q in out:
                q[3] &= ~2
        if self.spoil:
            self.spoiled(out, n0)
        return out

    def spoiled(self, out, n0):
        """A fault put into the list: the check must find it."""
        w = self.spoil
        if w == "depth" and len(out) > n0:
            out[-1][3] ^= 2
        elif w == "place" and len(out) > n0:
            out[-1][1] += 1
        elif w == "order" and len(out) > n0 + 1:
            out[-1], out[-2] = out[-2], out[-1]
        elif w in ("held", "slab", "clamp", "bar", "weapon"):
            a, b = {"held": ("HELD", 9), "slab": ("SLAB", 1), "clamp": ("CLAMP", 4), "bar": ("BAR", 5), "weapon": ("W2", 16)}[w]
            a = self.o["N3_" + a]
            out[:] = [q for q in out if not (isinstance(q[0], int) and a <= q[0] < a + b)]

    def man(self, p, a, out, flash=None):
        q = self.enemy(p, a, flash)
        if q:
            self.seen[f"${p.b(a + self.en['type']):02X}{' green' if q[3] & 1 else ''}"] += 1
            out.append(q)

    def fireball(self, p, i, a, d, x, y, tk, put):
        """The sniper's fire: n, the ticks since it was made, 1 in its first picture: the flash where it was made, 4 ticks in two pictures."""
        if d > 8:
            return
        vx, vy = (int.from_bytes(p.m(a + q, 2), "little", signed=True) for q in (8, 10))
        fx, fy = int.from_bytes(p.m(a + 2, 3), "little") - vx, int.from_bytes(p.m(a + 5, 3), "little") - vy
        m = p.b(a + 13)                                         # its moves, to 2: under that it is new, whatever stood in its place before
        if i not in self.born or self.born[i][2] != d or m < 2:
            self.born[i] = (tk - m - 1 & 255, (fx - m * vx >> 8, fy - m * vy >> 8), d)
        n = tk - self.born[i][0] & 255
        if n <= 4:
            put("fire's flash", self.o["N3_FBF" if n <= 2 else "N3_FBF2"] + d, *self.born[i][1])
        put("fireball", self.o["N3_FB"] + 6 * d + min(max(0, n - 2) // 3, 5), x, y)

    def robocop(self, p):
        L, o = self.L, self.o
        if p.b(L["r_invul"]) and p.n & 1 and not p.b(L["V9_HOLD"]):
            return []
        hurt = p.m(0x3900, 256)[self.hurt9]
        b = p.b(L["r_body"])
        green = 1 if hurt else 0                                # (nf8: msx/v9k/v9r5.asm m4r_g takes the count down by the parts it draws)
        x, y, left = p.w(L["rx"]), p.w(L["ry"]), p.b(L["r_left"]) & 1
        if p.b(L["r_state"]) == 3 and b == 0x1C:                # held by the clamps
            w = p.b(L["ST3_W"])
            w = w if w < 3 else 0
            c = p.b(L["r_dir"]) == 4
            self.seen[f"held {'crouched ' if c else ''}{w}{' green' if hurt >= 5 else ''}"] += 1
            return [[o["N3_HELD"] + (6 + w if c else 2 * w + (p.b(L["r_walk"]) >> 1 & 1)), x, y, 1 if hurt >= 5 else 0]]
        if b != 0xFF:
            return [[f"BODY+{(b - 0x1E) * 2 + left}", x, y, green]] if 0x1E <= b < 0x48 else []
        li, t = p.b(L["r_legs"]) - 0x0A, p.b(L["r_torso"])
        if not 0 <= li <= 10 or t not in j4chk.TORSOS:
            return []
        ti, fl = j4chk.TORSOS.index(t), p.b(L["r_flh"]) & 1
        if ti >= 6 and li < 8 and not p.b(L["r_aim"]):          # (hw63p) a punch while he aims up: legs $12 as the arcade's ($18FF4); "left" there is the
            self.seen["punch, the aim up"] += 1                 # torso a line lower, by the walk's phase ($19060)
            li, left = 8, li >> 1 & 1
        if p.b(L["wp_cur"]) == 3 and 1 <= ti <= 5:
            out = [[o["N3_BLAST"] + ti - 1, x, y + self.lift[li], green]] if fl else []
            return out + [[o["N3_ROBO3"] + (li * 5 + ti - 1) * 2 + left, x, y, green]]
        return [[f"ROBO+{((li * 9 + ti) * 2 + fl) * 2 + left}", x, y, green]]

    def gone(self, n, p):
        """(hw63) Layer A's columns that are empty as yet: the edge of flight 3 or 5 until the arcade makes it (msx/v9k/v9r5.asm m5_edg)."""
        if not self.ec:
            return ()
        c = (self.next.get(n) or p).b(self.ec[0]) + self.ec[1]
        return (c,) if c < 192 else ()

    def solids(self, p):
        """Round 4's, and at their places in the list the bars and (nf7) the label of the weapon that lies in the open (becomes $FE)."""
        L, o = self.L, self.o
        out = super().solids(p)
        who, tick = self.who, p.b(L["cr_tk"])
        for i in range(p.b(L["cr_jk"] + 1)):
            a = L["PAL_RAM"] + L["SDR_OBJ"] + 16 * i
            st = p.b(L["H_BLK"] + L["SDO_ST"] + i)
            mk = p.b(L["H_BLK"] + L["SDO_MK"] + i)
            if p.b(a + 1) == 1 and p.b(a + 2) == 0xFE and st and mk & 0x80 and not tick & 8 \
                    and not (p.b(L["H_BLK"] + L["SDO_PT"] + 2 * i + 1) & 0x80 and tick & 4):
                self.seen["label of the weapon in the open"] += 1
                at = sum(1 for k in who if k < i)
                out.insert(at, [o["M4_MARK"] + (mk & 7), p.w(a + L["SO_X"]), p.w(a + L["SO_Y"]), 0])
                who.insert(at, i)
            if p.b(a + 1) == 2 and 1 <= st <= 5 and not p.b(a + L["SO_HID"]):
                g = 1 if p.b(L["m3_flt"]) and p.b(L["m3_fli"]) == i + 1 else 0
                self.seen[f"bar {st}{' green' if g else ''}"] += 1
                at = sum(1 for k in who if k <= i)
                out.insert(at, [o["N3_BAR"] + st - 1, p.w(a + L["SO_X"]), p.w(a + L["SO_Y"]), g])
                who.insert(at, i)
        if self.crate.get(p.n) and self.spoil != "crate":
            at = who.index(CRATE)
            del out[at], who[at]
        return out

    def text(self, p):
        out = super().text(p)
        if p.b(self.L["wp_cur"]) == 2:
            for c, v in ((26, 0x306E), (27, 0x306C)):
                out += [[4, c, v], [5, c, v + 1]]
        return out

    def arena(self, p):
        """Whether the picture is the roof's: the crane's cab in layer A."""
        self.d.arena = bool((self.next.get(p.n) or p).b(AR))
        return self.d.arena

    # --- the table
    def table(self, p, objs, cam, blink):
        ns, first = p.e(0x3915)[0], self.nhud
        sat = p.e(0x3400, 500)
        key = struct.unpack("<256H", p.e(0x3100, 512))
        real, cnt = [], np.zeros(256, int)
        text = [i for i in range(17, ns) if key[sat[4 * i + 1]] >= 0xFF00 and not sat[4 * i + 3] & 0x30 and sat[4 * i] + 1 in (92, 108)] \
            if p.b(self.L["ED_PH"]) >= 3 else []                 # STAGE CLEAR (nf9: not his green cells that stand on those lines before it)
        self.letters[p.n] = [(sat[4 * i + 2], sat[4 * i] + 1) for i in text]
        first += len(text)
        for i in range(ns):
            y, s, x, at = sat[4 * i:4 * i + 4]
            if at & 0x10:
                continue
            y = y + 1 & 255
            y = y - 256 if y > 240 else y
            cnt[max(0, y):min(212, y + 16)] += 1
            if i >= first:
                xx = x + 256 * (at & 3)
                real.append((xx - 1024 if xx >= 512 else xx, y, 0xFFF if key[s] >= 0xFF00 else key[s] & 0xFFF, at >> 6, at >> 5 & 1))
        exp = []
        for i, (n, x, y, f) in enumerate(objs):
            his = isinstance(n, str) or self.d.his(n)
            for q in self.pieces(n, x - cam[0], y - cam[1] - 36, blink):
                green = f & 1
                up = q[3] == 2 and not green and q[1] < self.o["N3_TMAP_Y"] and his
                exp.append((q[0], q[1], 0xFFF if green or up else q[2], 2 if green else 1 if up else q[3], q[2], q[3], i, f >> 1 & 1))
        if (np.frombuffer(p.e(0x3D00, 212), np.uint8) != cnt[:212]).any():
            self.bad("LINECNT is not the table's", p)
        self.who5[p.n] = (objs, exp)
        return real, self.late(p, exp, objs, cnt), cnt[:212], first

    def late(self, p, exp, objs, cnt):
        """(msx/v9k/v9pic4.asm r4_solb) The bullets and their flashes last in the table when one of the lines looked at in their pieces (four, 5
        apart) has more than 16 sprites."""
        self.last = False
        bul = [q for q in exp if self.bullet(objs[q[6]][0])]
        if not bul or self.d.arena:
            return exp
        at = [y & 255 for q in bul for y in range(q[1], q[1] + 16, 5)]
        ns, last = p.e(0x3915)[0], p.e(0x39FF)[0] == p.e(0x3915)[0]
        over = any(cnt[y] > 16 for y in at if y < 212)
        if last and not over:
            self.bad("the bullets last, no line of theirs over 16", p)
        if not last and over and ns + len(bul) < 126:
            self.bad("the bullets not last, a line of theirs over 16", p)
        self.last = last
        return [q for q in exp if not self.bullet(objs[q[6]][0])] + bul if last else exp

    def bullet(self, n):
        o, e = self.o, self.e
        return isinstance(n, int) and (0 <= n - e["V9_EBD_BASE"] < 32 or 0 <= n - e["V9_EBF_BASE"] < 16 or 0 <= n - o["N3_SPARK"] < 2
                                       or o["N3_FB"] <= n < o["N3_FBF"] + 9 or 0 <= n - o["N3_FBF2"] < 9)

    def match(self, p, objs, real, exp):
        """real against exp: every entry, in order, its depth too. Nothing is left out."""
        for i in range(max(len(real), len(exp))):
            g, w = real[i] if i < len(real) else None, exp[i] if i < len(exp) else None
            if not g or not w:
                self.bad("the table has more" if g else "the table lacks", p, f"{len(real)} entries for {len(exp)}: {g or w} {objs[w[6]] if w else ''}")
                return set()
            if g[:2] != w[:2] or not (g[2:4] == w[2:4] or w[2] == 0xFFF and g[2:4] == w[4:6]):
                self.bad("the table", p, f"entry {i} {g} for {w} of {objs[w[6]]}")
                return set()
            if g[4] != w[7]:
                self.bad("the depth", p, f"entry {i} {g} for {w} of {objs[w[6]]}")
                return set()
        return set()

    def run(self, span=None):
        self.who5 = {}
        return super().run(span)

    def frames(self, limit=16):
        path = self.dir / "j4.jyb"
        self.nhudf, self.hudbad, self.seq = 0, [], []
        res, kept = [], (None, None)
        for fr in j4chk.frames(path):
            n = fr["n"]
            self.seq.append((fr["t"], n))
            if n not in self.done:
                continue
            p, cam, objs, blink, left = self.done[n]
            if p.b(self.L["V9_HOLD"]):                          # (a window's pictures: nothing of the play is shown yet)
                continue
            roof = self.arena(p)
            a, cnt = j4chk.fastp1.draw(fr["v0"], fr["segs"])
            b = a if fr["v1"] is fr["v0"] else j4chk.fastp1.draw(fr["v1"], fr["segs"])[0]
            st = {"cam": list(cam), "objs": objs, "behind": [bool(q[3] & 2) for q in objs], "blink": blink, "text": self.text(p),
                  "late": bool((self.next.get(n) or p).b(LATE)), "gone": self.gone(n, p), "red": self.red(p), "crate": self.crate.get(n) and self.spoil != "crateline"}
            self.crate_names(fr, n, cam[0])
            hud = self.d.hud(st)
            self.nhudf += 1
            q = int((self.layer(fr, len(hud)) != self.glyphs(hud)).sum()) if not self.letters[n] else 0      # (the letters lie among the HUD's entries)
            if q and fr["segs"][0][1][8] & 0x80:
                self.hudbad.append((n, q))
            if roof:                                            # (the cab is step nf6's)
                continue
            if kept[0] != n:
                kept = (n, self.d.draw(st, limit=limit))
            m = kept[1]
            want = (m.rgb.astype(int) + 4) * 31 // 255
            d, t = (a != want).any(2), (a != b).any(2)
            for x, y in self.letters[n]:
                d[y:y + 16, x:x + 16] = False
            res.append((n, int(d.sum()), int(t.sum()), d, a, want, m, fr, cam))
        return res

    def lines_table(self, out):
        """The lines over 16 and who stands there, for the crowd's gate: a stretch of pictures with the same people a row."""
        name = self.namer()
        rows, total = [], 0
        for n, cam, top, cnt, k in self.lines:
            if top <= 16 and k <= 125:
                continue
            total += 1
            objs, exp = self.who5[n]
            y = int(np.argmax(cnt))
            who = collections.Counter(q[6] for q in exp if q[1] <= y < q[1] + 16)
            hud = int(cnt[y]) - sum(who.values())
            lst = "; ".join(f"{name(objs[i])} ({objs[i][1]},{objs[i][2]}) {v}" for i, v in who.items())
            rows.append((n, cam, top, y, int((cnt > 16).sum()), k, hud, lst))
        with open(out, "w") as f:
            print(f"{self.dir.name}: {len(self.lines)} pictures, {total} with a line over 16 (or the table over 125)", file=f)
            print("picture, camera, most on a line, that line, lines over 16, the table's entries, the HUD's on that line: who", file=f)
            for r in rows:
                print(f"{r[0]:5d} {str(r[1]):12s} {r[2]:3d} line {r[3]:3d} {r[4]:3d} lines, {r[5]:3d} entries, HUD {r[6]}: {r[7]}", file=f)
        return total

    def namer(self):
        o, e = self.o, self.e
        types = sorted((b, f"${t:02X}") for t, (b, nf, fl) in self.ety.items() if fl & 0x80)
        own = sorted([(o["N3_" + k], k, n) for k, n in (("HELD", 9), ("SLAB", 1), ("CLAMP", 4), ("BAR", 5), ("W2", 16), ("FBF2", 9), ("W3", 96), ("FB", 96), ("FBF", 9),
                      ("SOL", 16), ("MARK", 5), ("SPARK", 4), ("HELP", 1), ("ROBO3", 110), ("BLAST", 5))]
                     + [(e["V9_" + k], k[:3], n) for k, n in (("EBD_BASE", 32), ("EBF_BASE", 16), ("GR_BASE", 4), ("SH_BASE", 5), ("W1_BASE", 16), ("CAR_BASE", 4), ("EB_BASE", 9))])

        def name(q):
            n = q[0]
            if isinstance(n, str):
                return "RoboCop"
            for a, k, c in own:
                if a <= n < a + c:
                    return k
            return [t for b, t in types if b <= n][-1]
        return name


def order(seq):
    """Frames in a row (tools/v9k/nf4/n4rows.tcl), [(time, picture)]: how many pairs, how many go back to an older picture, how many leave one out."""
    two = [(a[1], b[1]) for a, b in zip(seq, seq[1:]) if 0 < b[0] - a[0] < 0.02]
    return len(two), sum(b < a for a, b in two), sum(b > a + 1 for a, b in two)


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
    bad = [(q[0], q[1]) for q in r if q[1]]
    tear = [(q[0], q[2]) for q in r if q[2]]
    print(f"{len(r)} frames, {len(r) - len(bad)} equal in every pixel; differ: {bad[:30]}; torn: {tear[:20]}; "
          f"the HUD's sprites in {c.nhudf if r else 0} frames, {len(c.hudbad) if r else 0} wrong: {c.hudbad[:20] if r else []}; "
          f"the roof's crate in layer A in {sum(bool(v) for v in c.crate.values())} pictures, its names {dict(c.rknames)}")
    two, back, gone = order(c.seq) if r else (0, 0, 0)
    if two > 30:
        print(f"{two} pairs of frames in a row: {back} go back to an older picture, {gone} leave one out")
    if opt("--bad") and bad:
        ims, names = [], []
        for n, k, t, d, a, want, m, fr, cam in [q for q in r if q[1]][:12]:
            ims += [a, want, np.where(d[..., None], np.array([31, 0, 31]), a // 3)]
            names += [f"{n} cam {cam} {k} px", "the model", "where"]
        j4chk.fastp1.sheet(ims, names, 3, opt("--bad"))
    return 1 if c.err or bad or tear or (r and (c.hudbad or c.rknames["wrong"])) or two > 30 and back + gone else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
